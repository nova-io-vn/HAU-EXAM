package com.aiservice.application.service;

import com.aiservice.application.port.out.*;
import com.aiservice.domain.exception.*;
import com.aiservice.infrastructure.persistence.entity.TextbookStructureDraftEntity;
import com.aiservice.infrastructure.persistence.repository.TextbookStructureDraftRepository;
import java.io.*;import java.time.*;import java.util.*;import java.util.regex.*;
import org.springframework.stereotype.Service;import org.springframework.transaction.annotation.Transactional;import tools.jackson.databind.ObjectMapper;

@Service public class TextbookStructureService{
 private final long maxDocumentBytes;
 private final TextbookStructureDraftRepository repo;private final StoragePort storage;private final List<DocumentTextExtractor> extractors;private final TaxonomyImportPort taxonomy;private final ObjectMapper mapper;private final Clock clock;
 public TextbookStructureService(TextbookStructureDraftRepository repo,StoragePort storage,List<DocumentTextExtractor> extractors,TaxonomyImportPort taxonomy,ObjectMapper mapper,Clock clock,
     @org.springframework.beans.factory.annotation.Value("${ai.document.max-size-bytes:31457280}") long maxDocumentBytes){this.maxDocumentBytes=maxDocumentBytes;this.repo=repo;this.storage=storage;this.extractors=extractors;this.taxonomy=taxonomy;this.mapper=mapper;this.clock=clock;}
 @Transactional public View upload(UUID owner,UUID subject,String name,String type,long size,InputStream input){validate(name,type,size);try{byte[] bytes=input.readAllBytes();if(bytes.length<5||bytes[0]!='%'||bytes[1]!='P'||bytes[2]!='D'||bytes[3]!='F'||bytes[4]!='-')throw new UnsupportedDocumentException("TEXTBOOK_PDF_SIGNATURE_INVALID");var stored=storage.store(name,new ByteArrayInputStream(bytes));Instant now=Instant.now(clock);var e=new TextbookStructureDraftEntity();e.id=UUID.randomUUID();e.subjectId=subject;e.ownerId=owner;e.originalFileName=name;e.storageKey=stored.key();e.status="PROCESSING";e.extractedText="";e.structureJson="{\"chapters\":[]}";e.createdAt=now;e.updatedAt=now;repo.save(e);try{var extractor=extractors.stream().filter(x->x.supports(name,"application/pdf")).findFirst().orElseThrow(()->new UnsupportedDocumentException("PDF extractor unavailable"));e.extractedText=extractor.extract(name,"application/pdf",new ByteArrayInputStream(bytes));Structure structure=parse(e.extractedText);e.structureJson=mapper.writeValueAsString(structure);e.status="READY";}catch(RuntimeException ex){e.status="FAILED";e.processingError=safe(ex.getMessage());}e.updatedAt=Instant.now(clock);return view(repo.save(e));}catch(IOException ex){throw new UnsupportedDocumentException("Unable to read textbook PDF");}}
 @Transactional(readOnly=true)public List<View> list(UUID owner,UUID subject){return repo.findAllByOwnerIdAndSubjectIdOrderByCreatedAtDesc(owner,subject).stream().map(this::view).toList();}
 @Transactional(readOnly=true)public View get(UUID id,UUID owner){return view(owned(id,owner));}
 @Transactional public View confirm(UUID id,UUID owner,Structure edited,String token){var e=owned(id,owner);if(!"READY".equals(e.status))throw new IllegalArgumentException("Only READY textbook structure can be confirmed");validate(edited);taxonomy.confirm(e.subjectId,edited,token);try{e.structureJson=mapper.writeValueAsString(edited);}catch(Exception ex){throw new IllegalArgumentException("Invalid structure");}e.status="CONFIRMED";e.updatedAt=Instant.now(clock);return view(repo.save(e));}
 @Transactional(readOnly=true)public Source source(UUID id,UUID owner){var e=owned(id,owner);return new Source(e.originalFileName,storage.read(e.storageKey));}
 private TextbookStructureDraftEntity owned(UUID id,UUID owner){return repo.findById(id).filter(e->e.ownerId.equals(owner)).orElseThrow(()->new NotFoundException("Textbook draft not found"));}
 private void validate(String name,String type,long size){if(name==null||!name.toLowerCase(Locale.ROOT).endsWith(".pdf")||!"application/pdf".equalsIgnoreCase(type))throw new UnsupportedDocumentException("Only application/pdf .pdf textbooks are accepted");if(size<=0||size>maxDocumentBytes)throw new UnsupportedDocumentException("Textbook PDF size is invalid");}
 private static final Pattern CHAPTER = Pattern.compile(
     "(?iu)^(?:chương|chuong|chapter|bài|bai)\\s*(\\d{1,3}|[ivxlcdm]+)(?=$|[\\s.:–—-])[\\s.:–—-]*(.*)$");
 private static final Pattern TOPIC = Pattern.compile(
     "(?iu)^(?:chủ đề|chu de|topic)\\s*(?:\\d+(?:\\.\\d+)*)?[\\s.:–—-]*(.+)$");
 private static final Pattern NUMBERED = Pattern.compile(
     "^(\\d{1,3})\\.(\\d{1,3})(?:\\.(\\d{1,3}))?[.):]?\\s+([\\p{L}].*)$");

 // PDF text extraction often separates the dots of a contents leader with spaces.
 private static final Pattern PAGE_LEADER = Pattern.compile(
     "(?U)(?:[.·•…‥⋯]\\s*){2,}\\d{1,5}\\s*$|[…⋯]\\s*\\d{1,5}\\s*$");

 static Structure parse(String text) {
     String[] lines = java.text.Normalizer.normalize(text, java.text.Normalizer.Form.NFC)
         .replace('\u00a0',' ').lines().map(line -> PAGE_LEADER.matcher(line.trim().replaceAll("\\s+", " ")).replaceFirst("").trim())
         .filter(line -> !line.isEmpty()).toArray(String[]::new);
     Map<String,MutableChapter> chapters = new LinkedHashMap<>();
     MutableChapter chapter = null;
     int anonymous = 0;
     boolean hasChapters = Arrays.stream(lines).anyMatch(line -> line.matches("(?iu)^(chương|chuong|chapter)\\s*(\\d+|[ivxlcdm]+)\\b.*"));
     for (int index=0; index<lines.length; index++) {
         String line = lines[index];
         if (line.length()>180) continue;
         Matcher heading = CHAPTER.matcher(line);
         Matcher numbered = NUMBERED.matcher(line);
         Matcher named = TOPIC.matcher(line);
         if (heading.matches() && !(hasChapters && line.matches("(?iu)^b[àa]i.*"))) {
             String id = heading.group(1).toUpperCase(Locale.ROOT);
             String title = heading.group(2);
             if (title.isBlank() && index+1<lines.length) {
                 String next = lines[index+1];
                 if (next.matches("\\p{L}.{2,118}") && !CHAPTER.matcher(next).matches()
                         && !TOPIC.matcher(next).matches() && !next.endsWith(".")) title=next;
             }
             chapter = chapters.computeIfAbsent(id, key -> new MutableChapter("CH"+key,"Chương "+key));
             if (!title.isBlank() && chapter.name.equals("Chương "+id)) chapter.name=title;
         } else if (numbered.matches()) {
             String id = numbered.group(1);
             if (chapter==null || (chapter.code.matches("CH\\d+") && !chapter.code.equals("CH"+id))) {
                 if (hasChapters && !chapters.containsKey(id)) continue;
                 chapter=chapters.computeIfAbsent(id,key -> new MutableChapter("CH"+key,"Chương "+key));
             }
             String code = "T"+id+"."+numbered.group(2);
             MutableTopic topic=chapter.topics.stream().filter(t -> t.code.equals(code)).findFirst().orElse(null);
             if (topic==null) {
                 topic=new MutableTopic(code,"Mục "+code.substring(1));
                 chapter.topics.add(topic);
             }
             if (numbered.group(3)==null) {
                 if (topic.name.startsWith("Mục ")) topic.name=numbered.group(4);
             } else {
                 String itemCode="KI"+code.substring(1)+"."+numbered.group(3);
                 if (topic.items.stream().noneMatch(item -> item.code().equals(itemCode)))
                     topic.items.add(new Item(itemCode,numbered.group(4),0,0,0));
             }
         } else if (named.matches()) {
             if (chapter==null) chapter=chapters.computeIfAbsent("1",key -> new MutableChapter("CH1","Nội dung giáo trình"));
             String name=named.group(1);
             if (chapter.topics.stream().noneMatch(t -> t.name.equalsIgnoreCase(name)))
                 chapter.topics.add(new MutableTopic("TD"+(++anonymous),name));
         }
     }
     for (var c:chapters.values()) {
         if (c.topics.isEmpty()) c.topics.add(new MutableTopic("T"+c.code.substring(2)+".1",c.name));
         for (var t:c.topics) if (t.items.isEmpty())
             t.items.add(new Item("KI"+t.code.substring(1)+".1",t.name,0,0,0));
     }
     return new Structure(chapters.values().stream().map(c -> new Chapter(c.code,c.name,
         c.topics.stream().map(t -> new Topic(t.code,t.name,List.copyOf(t.items))).toList())).toList());
 }
 private void validate(Structure s){if(s==null||s.chapters()==null||s.chapters().isEmpty())throw new IllegalArgumentException("At least one chapter is required");for(var c:s.chapters()){required(c.code());required(c.name());if(c.topics()==null||c.topics().isEmpty())throw new IllegalArgumentException("Each chapter requires a topic");for(var t:c.topics()){required(t.code());required(t.name());if(t.items()==null||t.items().isEmpty())throw new IllegalArgumentException("Each topic requires a knowledge item");for(var i:t.items()){required(i.code());required(i.name());if(i.targetEasy()<0||i.targetMedium()<0||i.targetHard()<0)throw new IllegalArgumentException("Targets cannot be negative");}}}}
 private View view(TextbookStructureDraftEntity e){try{return new View(e.id,e.subjectId,e.originalFileName,e.status,mapper.readValue(e.structureJson,Structure.class),e.processingError,e.createdAt,e.updatedAt);}catch(Exception ex){throw new IllegalStateException("Stored textbook structure is invalid");}}
 private String blank(String v,String f){return v==null||v.isBlank()?f:v.trim();}private void required(String v){if(v==null||v.isBlank())throw new IllegalArgumentException("Structure code and name are required");}private String safe(String v){return v==null?"Processing failed":v.substring(0,Math.min(1000,v.length()));}
 private static class MutableChapter{String code,name;List<MutableTopic>topics=new ArrayList<>();MutableChapter(String c,String n){code=c;name=n;}}private static class MutableTopic{String code,name;List<Item>items=new ArrayList<>();MutableTopic(String c,String n){code=c;name=n;}}
 public record Structure(List<Chapter>chapters){}public record Chapter(String code,String name,List<Topic>topics){}public record Topic(String code,String name,List<Item>items){}public record Item(String code,String name,int targetEasy,int targetMedium,int targetHard){}public record View(UUID id,UUID subjectId,String originalFileName,String status,Structure structure,String processingError,Instant createdAt,Instant updatedAt){}public record Source(String filename,InputStream data){}

 @Transactional public void delete(UUID id, UUID owner) {
     var draft = owned(id,owner);
     if ("PROCESSING".equals(draft.status)) throw new IllegalArgumentException("Giáo trình đang xử lý.");
     repo.delete(draft);
     storage.deleteAfterCommit(draft.storageKey);
 }
}
