import {ApiError} from './agent-api.ts'
import type {InputSource} from './assessment-api.ts'

export type Risk='LOW'|'MEDIUM'|'HIGH'
export type Processing='RUNNING'|'NEEDS_INPUT'|'COMPLETED'|'UNAVAILABLE'|'INCONCLUSIVE'|'OUT_OF_SCOPE'
export type CaseSource={source:InputSource;provenance:'USER_PROVIDED'|'USER_REPORTED'|'SIMULATED'}
export type Message={message_id:string;source_id:string;speaker:string|null;occurred:{precision:'UNKNOWN'|'DATE'|'INSTANT';on_date:string|null;at:string|null}}
export type CaseInput={schema_version:'case-input-0.1.0';case_id:string;revision:number;sources:CaseSource[];
 messages:Message[];events:{event_id:string;kind:string;source_ids:string[];provenance:'USER_REPORTED'|'SIMULATED';occurred:Message['occurred'];amount:string|null;currency:string|null}[];
 web_snapshots:{snapshot_id:string;text_source_id:string;url_source_id:string|null}[]}
export type Evidence={reference:{evidence_id:string;source_id:string;start:number;end:number;provenance:string;role:string|null};
 availability:'AVAILABLE'|'EXTERNAL';matched_text:string|null}
export type Action={action_id:string;target_id:string;message:string;evidence_ids:string[];lifecycle:'KEEP'|'REPLACE'|'REMOVE';advisory_only:boolean}
export type ReferenceContext={purpose:'REFERENCE_ONLY';verification_status:'NOT_CASE_VERIFICATION';target_id:string;snapshot_hash:string;
 status:'FOUND'|'PARTIAL'|'EMPTY'|'UNAVAILABLE'|'NOT_CONFIGURED'|'NOT_NEEDED';query_code:'REMOTE_FEE_INFORMATION';question:string;
 as_of:string|null;release:string|null;citations:{chunk_id:string;instrument:string;instrument_number:string;article:string;official_url:string;effective_from:string;summary:string}[];
 clauses:{question:string;status:'CANDIDATE_RETURNED'|'PARTIAL_MATCH'|'NO_CANDIDATE_RETURNED';citation_ids:string[];reason:string|null}[]}
export type Target={target_id:string;processing_status:Processing;processing_reason:string;risk_level:Risk|null;
 risk_maturity:'PROVISIONAL'|'FINAL'|null;session_closed:boolean;actions:Action[];removed_actions:Action[];
 pending_question_id:string|null;pending_question_field:string|null;pending_question_prompt:string|null;
 reference_context?:ReferenceContext|null;missing_facts:string[];conflicts:string[];explanation:string}
export type CoreReceipt={schema_version:'core-session.1';test_only:true;state_version:number;result:{
 case_id:string;revision:number;fact_version:number;snapshot_hash:string;config_version:string;
 processing_status:Processing;processing_reason:string;session_closed:boolean;case_level:Risk|null;
 turns_used:number;max_turns:number;targets:Target[]}}
export type Timeline={schema_version:'core-timeline.1';request_id:string;state_version:number;offset_unit:'CODE_POINT';
 receipt:CoreReceipt;case_input:CaseInput;targets:{target_id:string;evidence:Evidence[]}[]}
export type PendingCore={kind:'START'|'APPEND'|'ANSWER';requestId:string;caseId:string;key:string;
 body:{expected_version:number;case_input?:CaseInput;question_id?:string;answer_value?:string}}

const object=(x:unknown):x is Record<string,unknown>=>typeof x==='object'&&x!==null&&!Array.isArray(x)
const text=(x:unknown):x is string=>typeof x==='string'&&x.trim().length>0
const integer=(x:unknown,min=0):x is number=>Number.isSafeInteger(x)&&Number(x)>=min
const strings=(x:unknown):x is string[]=>Array.isArray(x)&&x.every(text)
const states:Processing[]=['RUNNING','NEEDS_INPUT','COMPLETED','UNAVAILABLE','INCONCLUSIVE','OUT_OF_SCOPE']
const id=(x:unknown):x is string=>text(x)&&x.length<=160&&/^[A-Za-z0-9][A-Za-z0-9_.:-]*$/.test(x)
function declaredTime(t:Message['occurred']){
 if(t.precision==='UNKNOWN')return t.on_date===null&&t.at===null
 if(t.precision==='DATE')return t.at===null&&typeof t.on_date==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(t.on_date)
  &&Number.isFinite(Date.parse(t.on_date))&&new Date(t.on_date).toISOString().slice(0,10)===t.on_date
 return t.precision==='INSTANT'&&t.on_date===null&&typeof t.at==='string'
  &&/(Z|[+-]\d{2}:\d{2})$/.test(t.at)&&Number.isFinite(Date.parse(t.at))
}
const risk=(x:unknown)=>x===null||['LOW','MEDIUM','HIGH'].includes(x as string)
const fail=():never=>{throw Error('Dữ liệu phiên hoặc bằng chứng không khớp. Hãy tải lại hồ sơ.')}

export function parseReceipt(value:unknown):CoreReceipt {
 if(!object(value))return fail()
 const x=value as CoreReceipt,r=x.result
 if(x.schema_version!=='core-session.1'||x.test_only!==true||!integer(x.state_version,1)||!object(r)
  ||!text(r.case_id)||!integer(r.revision,1)||!integer(r.fact_version)||!text(r.snapshot_hash)||!text(r.config_version)
  ||!states.includes(r.processing_status)||!text(r.processing_reason)||typeof r.session_closed!=='boolean'
  ||!risk(r.case_level)||!integer(r.max_turns)||r.max_turns>3||!integer(r.turns_used)||r.turns_used>r.max_turns
  ||!Array.isArray(r.targets)||new Set(r.targets.map(t=>t?.target_id)).size!==r.targets.length)return fail()
 for(const t of r.targets){
  if(!object(t)||!text(t.target_id)||!states.includes(t.processing_status)||!text(t.processing_reason)
   ||!risk(t.risk_level)||!(t.risk_maturity===null||['PROVISIONAL','FINAL'].includes(t.risk_maturity))
   ||typeof t.session_closed!=='boolean'||!strings(t.missing_facts)||!strings(t.conflicts)||typeof t.explanation!=='string'
   ||!Array.isArray(t.actions)||!Array.isArray(t.removed_actions))return fail()
  const question=[t.pending_question_id,t.pending_question_field,t.pending_question_prompt]
  if(!(question.every(q=>q===null)||question.every(text)))return fail()
  if(t.pending_question_id&&t.processing_status!=='NEEDS_INPUT')return fail()
  for(const a of [...t.actions,...t.removed_actions]){
   if(!object(a)||!text(a.action_id)||a.target_id!==t.target_id||!text(a.message)||!strings(a.evidence_ids)
    ||!['KEEP','REPLACE','REMOVE'].includes(a.lifecycle)||typeof a.advisory_only!=='boolean')return fail()
  }
 }
 if(r.targets.filter(t=>t.pending_question_id).length>1)return fail()
 return x
}

function checkReference(value:unknown,targetId:string,snapshot:string){
 if(value===null||value===undefined)return
 if(!object(value))return fail()
 const x=value as ReferenceContext
 const day=(d:unknown)=>typeof d==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(d)&&Number.isFinite(Date.parse(d))&&new Date(d).toISOString().slice(0,10)===d
 if(x.purpose!=='REFERENCE_ONLY'||x.verification_status!=='NOT_CASE_VERIFICATION'||x.target_id!==targetId||x.snapshot_hash!==snapshot
  ||x.query_code!=='REMOTE_FEE_INFORMATION'||!text(x.question)||x.question.length>2000
  ||!['FOUND','PARTIAL','EMPTY','UNAVAILABLE','NOT_CONFIGURED','NOT_NEEDED'].includes(x.status)
  ||!Array.isArray(x.citations)||x.citations.length>3||!Array.isArray(x.clauses)||x.clauses.length>8
  ||!(x.as_of===null||(day(x.as_of)&&x.as_of<=new Date(Date.now()+7*3600000).toISOString().slice(0,10)))||!(x.release===null||x.release==='kn-uts-vlc-v1'))return fail()
 const ids=new Set<string>(),linked=new Set<string>()
 for(const c of x.citations){
  if(!object(c)||![c.chunk_id,c.instrument,c.instrument_number,c.article,c.summary,c.official_url].every(text)
   ||ids.has(c.chunk_id)||!day(c.effective_from)||!x.as_of||c.effective_from>x.as_of
   ||Array.from(c.summary).length>8000||c.official_url.length>2000)return fail()
  try{const u=new URL(c.official_url);if(!['http:','https:'].includes(u.protocol)||!u.hostname||u.username||u.password)return fail()}catch{return fail()}
  ids.add(c.chunk_id)
 }
 for(const c of x.clauses){
  if(!object(c)||!text(c.question)||!strings(c.citation_ids)||c.citation_ids.some(i=>!ids.has(i))
   ||!['CANDIDATE_RETURNED','PARTIAL_MATCH','NO_CANDIDATE_RETURNED'].includes(c.status)
   ||!(c.reason===null||typeof c.reason==='string')||(c.status==='CANDIDATE_RETURNED'&&!c.citation_ids.length)
   ||(c.status==='NO_CANDIDATE_RETURNED'&&!!c.citation_ids.length))return fail()
  c.citation_ids.forEach(i=>linked.add(i))
 }
 if(linked.size!==ids.size)return fail()
 if(['FOUND','PARTIAL','EMPTY'].includes(x.status)){
  const expected=!ids.size?'EMPTY':x.clauses.every(c=>c.status==='CANDIDATE_RETURNED')?'FOUND':'PARTIAL'
  if(!x.as_of||x.release!=='kn-uts-vlc-v1'||!x.clauses.length||x.status!==expected)return fail()
 }else if(x.citations.length||x.clauses.length)return fail()
}

export function checkCase(value:unknown):CaseInput {
 if(!object(value))return fail()
 const c=value as CaseInput
 if(c.schema_version!=='case-input-0.1.0'||!text(c.case_id)||!integer(c.revision,1)
  ||!Array.isArray(c.sources)||!c.sources.length||c.sources.length>64||!Array.isArray(c.messages)||c.messages.length>50
  ||!Array.isArray(c.events)||c.events.length>50||!Array.isArray(c.web_snapshots)||c.web_snapshots.length>10)return fail()
 const ids=new Set<string>()
 for(const s of c.sources){
  if(!object(s)||!object(s.source)||!id(s.source.source_id)||ids.has(s.source.source_id)
   ||!['TEXT','URL'].includes(s.source.kind)||typeof s.source.content!=='string'||Array.from(s.source.content).length<1||Array.from(s.source.content).length>10000
   ||!['USER_PROVIDED','USER_REPORTED','SIMULATED'].includes(s.provenance))return fail()
  ids.add(s.source.source_id)
 }
 if(c.sources.filter(s=>s.source.kind==='URL').length>16
  ||c.sources.filter(s=>s.source.kind==='TEXT').reduce((n,s)=>n+Array.from(s.source.content).length,0)>10000)return fail()
 const mids=new Set<string>()
 for(const m of c.messages){
  if(!object(m)||!id(m.message_id)||mids.has(m.message_id)||!ids.has(m.source_id)
   ||!c.sources.some(s=>s.source.source_id===m.source_id&&s.source.kind==='TEXT')
   ||!(m.speaker===null||text(m.speaker))||!object(m.occurred)
   ||!declaredTime(m.occurred))return fail()
  mids.add(m.message_id)
 }
 for(const node of [...c.events,...c.web_snapshots]){
  if(!object(node))return fail()
  const key='event_id' in node?node.event_id:node.snapshot_id
  if(!id(key)||mids.has(key))return fail()
  mids.add(key)
  if('event_id' in node){
   if(!Array.isArray(node.source_ids)||!node.source_ids.length||node.source_ids.length>16
    ||!['USER_REPORTED','SIMULATED'].includes(node.provenance)||!object(node.occurred)||!declaredTime(node.occurred)
    ||typeof node.kind!=='string'||node.source_ids.some(k=>!ids.has(k)||
     (node.provenance!=='SIMULATED'&&c.sources.some(s=>s.source.source_id===k&&s.provenance==='SIMULATED'))))return fail()
  }else if(!c.sources.some(s=>s.source.source_id===node.text_source_id&&s.source.kind==='TEXT')||
    (node.url_source_id!==null&&!c.sources.some(s=>s.source.source_id===node.url_source_id&&s.source.kind==='URL')))return fail()
 }
 return c
}

export function parseTimeline(value:unknown,requestId:string):Timeline {
 if(!object(value))return fail()
 const v=value as Timeline
 if(v.schema_version!=='core-timeline.1'||v.request_id!==requestId||v.offset_unit!=='CODE_POINT'||!integer(v.state_version,1))return fail()
 const receipt=parseReceipt(v.receipt),c=checkCase(v.case_input)
 if(v.state_version!==receipt.state_version||c.case_id!==receipt.result.case_id||!Array.isArray(v.targets))return fail()
 for(const t of receipt.result.targets)checkReference(t.reference_context,t.target_id,receipt.result.snapshot_hash)
 const targets=new Set(receipt.result.targets.map(t=>t.target_id))
 if(v.targets.length!==targets.size||new Set(v.targets.map(t=>t?.target_id)).size!==targets.size)return fail()
 for(const t of v.targets){
  if(!object(t)||!targets.has(t.target_id)||!Array.isArray(t.evidence))return fail()
  for(const e of t.evidence){
   if(!object(e)||!object(e.reference))return fail()
   const r=e.reference
   if(!text(r.evidence_id)||!text(r.source_id)||!Number.isInteger(r.start)||!Number.isInteger(r.end)
    ||!text(r.provenance)||!(r.role===null||typeof r.role==='string'))return fail()
   const source=c.sources.find(s=>s.source.source_id===r.source_id)
   if(e.availability==='AVAILABLE'){
    if(!source||r.start<0||r.end<=r.start||r.end>Array.from(source.source.content).length
     ||Array.from(source.source.content).slice(r.start,r.end).join('')!==e.matched_text)return fail()
   }else if(e.availability!=='EXTERNAL'||e.matched_text!==null||source||['USER_PROVIDED','USER_REPORTED'].includes(r.provenance))return fail()
  }
 }
 return v
}

export function markedSource(content:string,span?:{start:number;end:number}){
 const points=Array.from(content)
 if(!span)return [{text:content,marked:false}]
 if(!integer(span.start)||!integer(span.end,1)||span.end<=span.start||span.end>points.length)return fail()
 return [{text:points.slice(0,span.start).join(''),marked:false},
  {text:points.slice(span.start,span.end).join(''),marked:true},
  {text:points.slice(span.end).join(''),marked:false}]
}

export function seedCase(requestId:string,sources:InputSource[]):CaseInput {
 const result:CaseInput={schema_version:'case-input-0.1.0',case_id:requestId,revision:1,
  sources:sources.map(s=>({source:{...s},provenance:'USER_PROVIDED'})),
  messages:sources.filter(s=>s.kind==='TEXT').map((s,i)=>({message_id:'message-'+(i+1),source_id:s.source_id,speaker:null,
   occurred:{precision:'UNKNOWN',on_date:null,at:null}})),events:[],web_snapshots:[]}
 return checkCase(result)
}
export function appendMessage(original:CaseInput,content:string,speaker:string,id:string):CaseInput {
 if(!content.trim())throw Error('Nhập nội dung tin nhắn cần bổ sung.')
 if(original.sources.length>=64||original.messages.length>=50
  ||original.sources.filter(s=>s.source.kind==='TEXT').reduce((n,s)=>n+Array.from(s.source.content).length,0)+Array.from(content).length>10000)
  throw Error('Phiên đã đạt giới hạn nội dung. Không thể bổ sung tin nhắn này.')
 const next=structuredClone(original),sourceId='ui-source-'+id,messageId='ui-message-'+id
 if(next.sources.some(s=>s.source.source_id===sourceId)||next.messages.some(m=>m.message_id===messageId))return fail()
 next.revision++;next.sources.push({source:{source_id:sourceId,kind:'TEXT',content},provenance:'USER_PROVIDED'})
 next.messages.push({message_id:messageId,source_id:sourceId,speaker:speaker.trim()||null,
  occurred:{precision:'UNKNOWN',on_date:null,at:null}})
 return checkCase(next)
}

function path(requestId:string){
 if(!text(requestId)||requestId.length>160||requestId==='.'||requestId==='..')return fail()
 return '/internal/v1/core/cases/'+encodeURIComponent(requestId)+'/session'
}
async function call(url:string,token:string,method:string,body:unknown,key:string|undefined,signal?:AbortSignal):Promise<unknown>{
 let response:Response
 try{response=await fetch(url,{method,cache:'no-store',signal,headers:{Authorization:'Bearer '+token,
  ...(body===undefined?{}:{'Content-Type':'application/json'}),...(key?{'Idempotency-Key':key}:{})},
  ...(body===undefined?{}:{body:JSON.stringify(body)})})
 }catch(error){if(signal?.aborted)throw error;throw Error('Kết nối bị gián đoạn. Hãy gửi lại đúng yêu cầu đang chờ.')}
 if(!response.ok)throw new ApiError(response.status)
 try{return await response.json()}catch{throw Error('Phản hồi chưa đọc được. Hãy tải lại phiên hoặc gửi lại yêu cầu đang chờ.')}
}
export async function readTimeline(token:string,requestId:string,signal?:AbortSignal){
 return parseTimeline(await call(path(requestId)+'/timeline',token,'GET',undefined,undefined,signal),requestId)
}
export async function sendCore(token:string,p:PendingCore,signal?:AbortSignal){
 const method=p.kind==='START'?'POST':p.kind==='APPEND'?'PUT':'POST'
 const url=path(p.requestId)+(p.kind==='ANSWER'?'/answers':'')
 const result=parseReceipt(await call(url,token,method,p.body,p.key,signal))
 if(result.result.case_id!==p.caseId||result.state_version!==p.body.expected_version+1)return fail()
 return result
}
