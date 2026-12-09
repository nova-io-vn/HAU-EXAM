import assert from 'node:assert/strict';
import {readFile,writeFile} from 'node:fs/promises';
const env=Object.fromEntries((await readFile('.env','utf8')).split(/\r?\n/).flatMap(line=>{
  const m=/^(RABBITMQ_(?:USERNAME|PASSWORD))=(.*)$/.exec(line);
  return m?[[m[1],m[2].trim().replace(/^(['"])(.*)\1$/,'$2')]]:[];
}));
assert.ok(env.RABBITMQ_USERNAME&&env.RABBITMQ_PASSWORD,'Local RabbitMQ credentials unavailable');
const pilot=JSON.parse(await readFile('docx/Bao/ket-qua-pilot-rag.json','utf8'));
const target=new Set(pilot.attempts.filter(a=>a.provider==='GEMINI'&&a.status==='COMPLETED').map(a=>a.jobId));
const base='http://localhost:15672/api';
async function management(path,body){
  const response=await fetch(base+path,{method:'POST',headers:{
    Authorization:'Basic '+Buffer.from(env.RABBITMQ_USERNAME+':'+env.RABBITMQ_PASSWORD).toString('base64'),
    'Content-Type':'application/json'
  },body:JSON.stringify(body),signal:AbortSignal.timeout(20000)});
  if(!response.ok) throw new Error('Local RabbitMQ management HTTP '+response.status);
  return response.json();
}
const listed=await management('/queues/%2F/question.ai-generation.dlq/get',{
  count:100,ackmode:'ack_requeue_true',encoding:'auto',truncate:100000,
});
const seen=new Set();
const result={startedAt:new Date().toISOString(),originalEventsRequeued:true,expectedPilotEvents:target.size,republished:0};
for(const message of listed){
  const envelope=JSON.parse(message.payload);
  const job=envelope.payload?.jobId;
  if(envelope.eventType!=='AI_GENERATION_COMPLETED'||!target.has(job)||seen.has(envelope.eventId)) continue;
  seen.add(envelope.eventId);
  const published=await management('/exchanges/%2F/ai.exchange/publish',{
    properties:{content_type:'application/json',delivery_mode:2},
    routing_key:'ai.generation.completed',payload:message.payload,payload_encoding:'string',
  });
  assert.equal(published.routed,true);
  result.republished++;
}
await writeFile('docx/Bao/kiem-tra-replay-ai-local.json',JSON.stringify(result,null,2)+'\n');
console.log(result);

