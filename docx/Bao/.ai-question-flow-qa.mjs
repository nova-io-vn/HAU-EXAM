import {readFile,writeFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
const base='http://localhost:8080/api/v1';
async function api(path,token,body,method='GET'){
  const headers={};
  if(token) headers.Authorization='Bearer '+token;
  if(body) headers['Content-Type']='application/json';
  const res=await fetch(base+path,{method,headers,body:body&&JSON.stringify(body),signal:AbortSignal.timeout(20000)});
  const payload=await res.json();
  return {http:res.status,code:payload.code,message:payload.message,data:payload.data};
}
const result={time:new Date().toISOString()};
try {
  const user=await api('/auth/login',null,{lecturerCode:'C130124',password:process.env.HAU_LOCAL_TEST_PASSWORD},'POST');
  assert.equal(user.http,200);
  const pilot=JSON.parse(await readFile('docx/Bao/ket-qua-pilot-rag.json','utf8'));
  const bankPath='/questions?size=100&source=AI&subjectId='+pilot.task.subjectId+'&chapterId='+pilot.task.chapterId;
  let resultApi=await api(bankPath,user.data.accessToken);
  for(let n=0;n<7&&[500,502,503,504].includes(resultApi.http);n++){
    await new Promise(resolve=>setTimeout(resolve,3000));
    resultApi=await api(bankPath,user.data.accessToken);
  }
  result.questionBankHttp=resultApi.http;
  assert.equal(resultApi.http,200,'Question bank must be reachable through Gateway');
  const questions=resultApi.data?.items??[];
  result.pilotCompleted=pilot.attempts.filter(a=>a.status==='COMPLETED').length;
  result.importedAi=questions.length;
  result.statuses=questions.reduce((acc,item)=>({...acc,[item.status]:(acc[item.status]??0)+1}),{});
  const chosen=pilot.attempts.find(a=>a.provider==='OPENAI'&&a.contextMode==='AUDITED_RAG');
  const content=chosen?.candidates[0]?.question;
  const q=questions.find(item=>item.content===content);
  result.auditedGptCandidateFound=Boolean(q);
  result.importsByProvider=Object.fromEntries(['GEMINI','OPENAI'].map(provider=>[provider,pilot.attempts.filter(a=>a.provider===provider&&questions.some(item=>item.content===a.candidates[0]?.question)).length]));
  assert.ok(q,'Audited GPT candidate not found in Question Service');
  await new Promise(resolve=>setTimeout(resolve,1000));
  const subject=await api('/auth/login',null,{lecturerCode:'A130124',password:process.env.HAU_LOCAL_TEST_PASSWORD},'POST');
  assert.equal(subject.http,200);
  if(q.status==='DRAFT'){
    const submitted=await api('/questions/'+q.id+'/submit',user.data.accessToken,undefined,'POST');
    result.submitHttp=submitted.http;
    assert.equal(submitted.http,200);
  }
  if(q.status==='DRAFT'||q.status==='PENDING_REVIEW'){
    const approved=await api('/questions/'+q.id+'/approve',subject.data.accessToken,{reason:'Kiểm thử quy trình AI cục bộ'},'POST');
    result.approvalHttp=approved.http;
    result.approvalCode=approved.code;
    result.approvalMessage=approved.message;result.approvalDetails=approved.http>=400?approved.data:undefined;
    assert.equal(approved.http,200);
  }
  result.finalStatus=(await api('/questions/'+q.id,user.data.accessToken)).data?.status;
  assert.equal(result.finalStatus,'APPROVED');
}catch(error){result.issue=error.message;}
await writeFile('docx/Bao/kiem-tra-ai-vao-ngan-hang.json',JSON.stringify(result,null,2)+'\n');
console.log(result);

