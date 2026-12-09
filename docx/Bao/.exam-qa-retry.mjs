import { writeFile } from 'node:fs/promises';
const base='http://localhost:8080/api/v1';
async function request(path,init){
  const response=await fetch(base+path,{...init,signal:AbortSignal.timeout(35000)});
  const correlation=response.headers.get('x-correlation-id');
  const mime=response.headers.get('content-type');
  const data=mime?.includes('application/pdf')
    ? {pdf:Buffer.from(await response.arrayBuffer()).subarray(0,5).toString()}
    : await response.json().catch(()=>({}));
  return {http:response.status,correlation,mime,code:data.code,message:data.message,data:data.data??data};
}
const session=await request('/auth/login',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({lecturerCode:'A130124',password:process.env.HAU_LOCAL_TEST_PASSWORD})});
if(session.http!==200) throw new Error('Login HTTP '+session.http);
const headers={'Authorization':'Bearer '+session.data.accessToken,'Content-Type':'application/json'};
const matrices=await request('/exam-matrices',{headers});
if(matrices.http!==200) throw new Error('List matrices HTTP '+matrices.http+' '+(matrices.code??''));
const list=matrices.data.items??matrices.data.content??matrices.data;
const matrix=list.find(m=>m.name.startsWith('Ma trận QA '));
if(!matrix) throw new Error('Missing local QA matrix');
const candidateResponse=await request('/questions/approved?subjectId='+matrix.subjectId+'&chapterId='+matrix.rules[0].chapterId+'&difficulty=MEDIUM&size=100', {headers});
const candidateDetail={http:candidateResponse.http,code:candidateResponse.code,
 fields:candidateResponse.data?.items?.map(q=>({
   id:typeof q.id,facultyId:typeof q.facultyId,subjectId:typeof q.subjectId,
   chapterId:typeof q.chapterId,topicId:typeof q.topicId,knowledgeItemId:typeof q.knowledgeItemId,
   difficulty:q.difficulty,status:q.status
 }))};
const tag=Date.now().toString(36).toUpperCase();
const generated=await request('/exams/generate',{method:'POST',headers,body:JSON.stringify({
  name:'Đề từ ma trận QA '+tag,examCode:'QA-'+tag,durationMinutes:15,matrixId:matrix.id,startCode:1,endCode:1,...(process.env.HAU_EXAM_LEGACY==='true'?{}:{shuffleQuestions:true,shuffleAnswers:true,allowQuestionReplacement:true}),
})});
const result={time:new Date().toISOString(),candidateDetail,generate:{http:generated.http,code:generated.code,message:generated.message,correlation:generated.correlation}};
if(generated.http===201){
  const examId=generated.data.id;
  const stored=await request('/exams/'+examId,{headers});
  const pdf=await request('/exams/'+examId+'/pdf',{headers});
  result.persisted=stored.http===200&&stored.data.id===examId;
  result.pdfHttp=pdf.http;
  result.pdfVerified=pdf.http===200&&pdf.data.pdf==='%PDF-';
}
if(generated.http!==201){
  const examList=await request('/exams',{headers});
  const existing=Array.isArray(examList.data)&&examList.data.find(exam=>exam.examCode?.startsWith('QA-'));
  if(existing){
    const exported=await request('/exams/'+existing.id+'/pdf',{headers});
    result.existingPdfHttp=exported.http;
    result.existingPdfVerified=exported.http===200&&exported.data.pdf==='%PDF-';
  }
}
await writeFile(process.env.HAU_EXAM_LEGACY==='true'?'docx/Bao/kiem-tra-sinh-de-mac-dinh.json':'docx/Bao/kiem-tra-sinh-de-lai.json',JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify(result,null,2));

