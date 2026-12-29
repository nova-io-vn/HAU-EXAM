package com.examservice.presentation.controller;
import com.examservice.application.service.*;import com.examservice.domain.model.ExamMatrixRule;import com.examservice.presentation.request.ExamRequests.*;import com.examservice.presentation.response.*;import com.examservice.presentation.response.ExamViews.*;import com.examservice.presentation.support.ActorResolver;import jakarta.validation.Valid;import java.util.*;import org.springframework.http.*;import org.springframework.security.core.annotation.AuthenticationPrincipal;import org.springframework.security.oauth2.jwt.Jwt;import org.springframework.web.bind.annotation.*;
@RestController @RequestMapping("/api/v1") public class ExamController{
 private final MatrixService matrices;private final TemplateService templates;private final ExamGenerationService exams;private final ExamPdfService pdf;private final ActorResolver actors;
 public ExamController(MatrixService m,TemplateService t,ExamGenerationService e,ExamPdfService p,ActorResolver a){matrices=m;templates=t;exams=e;pdf=p;actors=a;}
 @PostMapping("/exam-matrices")@ResponseStatus(HttpStatus.CREATED)public ApiResponse<MatrixView>createMatrix(@AuthenticationPrincipal Jwt j,@Valid@RequestBody MatrixRequest r){return ApiResponse.ok(MatrixView.from(matrices.save(null,r.name(),r.facultyId(),r.subjectId(),r.totalQuestions(),rules(r),actors.from(j))));}
 @PutMapping("/exam-matrices/{id}")public ApiResponse<MatrixView>updateMatrix(@PathVariable UUID id,@AuthenticationPrincipal Jwt j,@Valid@RequestBody MatrixRequest r){return ApiResponse.ok(MatrixView.from(matrices.save(id,r.name(),r.facultyId(),r.subjectId(),r.totalQuestions(),rules(r),actors.from(j))));}
 @GetMapping("/exam-matrices/{id}")public ApiResponse<MatrixView>getMatrix(@PathVariable UUID id,@AuthenticationPrincipal Jwt j){return ApiResponse.ok(MatrixView.from(matrices.get(id,actors.from(j))));}
 @GetMapping("/exam-matrices")public ApiResponse<List<MatrixView>>listMatrices(@AuthenticationPrincipal Jwt j){return ApiResponse.ok(matrices.list(actors.from(j)).stream().map(MatrixView::from).toList());}
 @PostMapping("/exam-matrices/{id}/validate")public ApiResponse<Boolean>validate(@PathVariable UUID id,@AuthenticationPrincipal Jwt j){matrices.validate(id,actors.from(j));return ApiResponse.ok(true);}
 @PostMapping("/exam-templates")@ResponseStatus(HttpStatus.CREATED)public ApiResponse<TemplateView>createTemplate(@AuthenticationPrincipal Jwt j,@Valid@RequestBody TemplateRequest r){return ApiResponse.ok(TemplateView.from(templates.create(r.name(),r.matrixId(),r.header(),r.instructions(),actors.from(j))));}
 @GetMapping("/exam-templates/{id}")public ApiResponse<TemplateView>getTemplate(@PathVariable UUID id,@AuthenticationPrincipal Jwt j){return ApiResponse.ok(TemplateView.from(templates.get(id,actors.from(j))));}
 @GetMapping("/exam-matrices/{id}/capacity")public ApiResponse<ExamGenerationService.CapacityAnalysis>capacity(@PathVariable UUID id,@RequestParam(defaultValue="1")int startCode,@RequestParam(defaultValue="1")int endCode,@AuthenticationPrincipal Jwt j){return ApiResponse.ok(exams.capacity(id,startCode,endCode,actors.from(j)));}
 @PostMapping("/exams/generate")@ResponseStatus(HttpStatus.CREATED)public ApiResponse<ExamView>generate(@AuthenticationPrincipal Jwt j,@Valid@RequestBody GenerateRequest r){var command=new ExamGenerationService.GenerateCommand(r.name(),r.examCode(),r.durationMinutes(),r.matrixId(),r.templateId(),r.resolvedStartCode(),r.resolvedEndCode(),r.shuffleQuestions(),r.shuffleAnswers(),r.allowQuestionReplacement());return ApiResponse.ok(ExamView.from(exams.generate(command,actors.from(j))));}
 @GetMapping("/exams")public ApiResponse<List<ExamView>>listExams(@AuthenticationPrincipal Jwt j){return ApiResponse.ok(exams.list(actors.from(j)).stream().map(ExamView::from).toList());}
 @GetMapping("/exams/{id}")public ApiResponse<ExamView>getExam(@PathVariable UUID id,@AuthenticationPrincipal Jwt j){return ApiResponse.ok(ExamView.from(exams.get(id,actors.from(j))));}
 @PutMapping("/exams/{id}")
 public ApiResponse<ExamView> updateExam(@PathVariable UUID id, @AuthenticationPrincipal Jwt jwt,
                                         @Valid @RequestBody UpdateExamRequest request) {
     return ApiResponse.ok(ExamView.from(exams.update(id, request.name(), request.durationMinutes(), actors.from(jwt))));
 }
 @DeleteMapping("/exams/{id}")
 public ApiResponse<Void> deleteExam(@PathVariable UUID id, @AuthenticationPrincipal Jwt jwt) {
     exams.delete(id, actors.from(jwt));
     return ApiResponse.ok(null);
 }
 @PutMapping("/exams/{id}/versions/{versionCode}/questions/{referenceId}")
 public ApiResponse<ExamView> replaceQuestion(@PathVariable UUID id, @PathVariable int versionCode,
                                              @PathVariable UUID referenceId, @AuthenticationPrincipal Jwt jwt,
                                              @RequestBody ReplaceQuestionRequest request) {
     return ApiResponse.ok(ExamView.from(exams.replaceQuestion(id, versionCode, referenceId,
             request.questionId(), actors.from(jwt))));
 }
 @PostMapping("/exams/{id}/versions")@ResponseStatus(HttpStatus.CREATED)public ApiResponse<ExamView>regenerate(@PathVariable UUID id,@AuthenticationPrincipal Jwt j){return ApiResponse.ok(ExamView.from(exams.regenerate(id,actors.from(j))));}
 @GetMapping("/exams/{id}/pdf")public ResponseEntity<byte[]>exportPdf(@PathVariable UUID id,@RequestParam(defaultValue="1")int version,@RequestParam(defaultValue="STUDENT_EXAM")ExamPdfService.ExportType type,@RequestParam(required=false)String deanTitle,@RequestParam(required=false)String deanName,@AuthenticationPrincipal Jwt j){var actor=actors.from(j);var result=pdf.export(exams.get(id,actor),version,type,actor.bearerToken(),new ExamPdfService.Signer(deanTitle,deanName));return ResponseEntity.ok().contentType(MediaType.APPLICATION_PDF).header(HttpHeaders.CONTENT_DISPOSITION,"attachment; filename=\""+result.filename()+"\"").body(result.bytes());}
 @GetMapping("/exams/{id}/pdf/all")public ResponseEntity<byte[]>exportAll(@PathVariable UUID id,@RequestParam(defaultValue="STUDENT_EXAM")ExamPdfService.ExportType type,@RequestParam(required=false)String deanTitle,@RequestParam(required=false)String deanName,@AuthenticationPrincipal Jwt j){var actor=actors.from(j);var result=pdf.exportAll(exams.get(id,actor),type,actor.bearerToken(),new ExamPdfService.Signer(deanTitle,deanName));return ResponseEntity.ok().contentType(MediaType.parseMediaType("application/zip")).header(HttpHeaders.CONTENT_DISPOSITION,"attachment; filename=\""+result.filename()+"\"").body(result.bytes());}
 private List<ExamMatrixRule>rules(MatrixRequest r){return r.rules().stream().map(x->new ExamMatrixRule(UUID.randomUUID(),x.chapterId(),x.topicId(),x.knowledgeItemId(),x.difficulty(),x.questionCount())).toList();}
}
