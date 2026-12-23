import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {parseTimeline,appendMessage,seedCase,markedSource,readTimeline,sendCore} from './core-api.ts'

const fixture=JSON.parse(readFileSync(new URL('../tests/fixtures/core-timeline.json',import.meta.url),'utf8'))
test('timeline binds request, case, versions, targets and exact codepoint evidence',()=>{
 const x=parseTimeline(structuredClone(fixture.initial),'request-A')
 assert.equal(x.offset_unit,'CODE_POINT')
 const changes=[
  (v:any)=>{v.request_id='foreign'},
  (v:any)=>{const e=v.targets[0].evidence[0];e.availability='EXTERNAL';e.matched_text=null;e.reference.source_id='missing-source';e.reference.provenance='USER_PROVIDED'},
  (v:any)=>{v.receipt.state_version=99},
  (v:any)=>{v.receipt.result.case_id='foreign'},
  (v:any)=>{v.targets[0].target_id='foreign'},
  (v:any)=>{v.targets[0].evidence[0].matched_text='wrong'},
  (v:any)=>{v.receipt.result.targets[0].risk_maturity='SAFE'},
  (v:any)=>{v.case_input.sources[0].source.source_id=v.case_input.sources[1].source.source_id},
  (v:any)=>{v.receipt.result.turns_used=4},
  (v:any)=>{v.receipt.result.targets[0].pending_question_id=null},
 ]
 for(const change of changes){const raw=structuredClone(fixture.initial);change(raw);assert.throws(()=>parseTimeline(raw,'request-A'))}
})
test('source marking preserves emoji combining and literal markup',()=>{
 const text='a😀e\u0301<img>'
 const chunks=markedSource(text,{start:1,end:4})
 assert.equal(chunks.map(c=>c.text).join(''),text)
 assert.equal(chunks.filter(c=>c.marked)[0].text,'😀e\u0301')
 assert.throws(()=>markedSource(text,{start:1,end:99}))
})
test('append is immutable preserves profile/source order, unknown speaker and strict budgets',()=>{
 const original=fixture.initial.case_input
 const next=appendMessage(original,'Tin nhắn bổ sung.','','id')
 assert.equal(original.sources.length,4)
 assert.equal(next.messages.length,original.messages.length+1)
 assert.equal(next.messages.at(-1)?.speaker,null)
 assert.equal(next.messages.at(-1)?.occurred.precision,'UNKNOWN')
 assert.equal(next.case_id,original.case_id)
 assert.equal(next.revision,original.revision+1)
 assert.throws(()=>appendMessage(original,'   ','','id'))
 assert.throws(()=>appendMessage(original,'x'.repeat(10001),'','id'))
 const seeded=seedCase('request-A',[{source_id:'s',kind:'TEXT',content:'Văn bản'}, {source_id:'u',kind:'URL',content:'https://example.invalid'}])
 assert.equal(seeded.messages.length,1) // never make a URL into a text message
 assert.equal(seeded.messages[0].speaker,null)
})
test('uncertain retry pins same body/key; aborted reads propagate without using old scope',async()=>{
 const saved=globalThis.fetch;const calls:RequestInit[]=[]
 try{
  globalThis.fetch=async(_path,init)=>{calls.push(init!);if(calls.length===1)throw Error('lost');return Response.json(fixture.after_answer.receipt)}
  const pending={kind:'ANSWER' as const,requestId:'request-A',caseId:'request-A',key:'fixed',body:{
   expected_version:1,question_id:fixture.initial.receipt.result.targets[0].pending_question_id,answer_value:'UNKNOWN'}}
  await assert.rejects(sendCore('token',pending))
  await sendCore('token',pending)
  assert.equal(calls[0].body,calls[1].body)
  assert.equal((calls[0].headers as Record<string,string>)['Idempotency-Key'],(calls[1].headers as Record<string,string>)['Idempotency-Key'])
  globalThis.fetch=async()=>Response.json({...fixture.initial,request_id:'other'})
  await assert.rejects(readTimeline('token','request-A'))
  const controller=new AbortController();controller.abort()
  globalThis.fetch=async(_path,init)=>{assert.equal(init?.signal,controller.signal);throw new DOMException('Aborted','AbortError')}
  await assert.rejects(readTimeline('token','request-A',controller.signal),{name:'AbortError'})
 }finally{globalThis.fetch=saved}
})

test('declared timestamps follow backend INSTANT/DATE/UNKNOWN contract without invented time',()=>{
 const v=structuredClone(fixture.initial)
 v.case_input.messages[0].occurred={precision:'INSTANT',on_date:null,at:'2026-12-17T10:00:00+07:00'}
 assert.equal(parseTimeline(v,'request-A').case_input.messages[0].occurred.precision,'INSTANT')
 for(const time of [{precision:'DATETIME',on_date:null,at:'2026-12-17T10:00:00Z'},
  {precision:'UNKNOWN',on_date:'2026-12-17',at:null},
  {precision:'DATE',on_date:'2026-02-30',at:null},
  {precision:'INSTANT',on_date:null,at:'2026-12-17T10:00:00'}]){
   const bad=structuredClone(fixture.initial);bad.case_input.messages[0].occurred=time
   assert.throws(()=>parseTimeline(bad,'request-A'))
 }
})

test('KN reference metadata is separately bound and cannot become case verification',()=>{
 const raw=structuredClone(fixture.initial)
 const ref={purpose:'REFERENCE_ONLY',verification_status:'NOT_CASE_VERIFICATION',target_id:raw.receipt.result.targets[0].target_id,
  snapshot_hash:raw.receipt.result.snapshot_hash,status:'FOUND',query_code:'REMOTE_FEE_INFORMATION',question:'Quy định chung',
  as_of:'2026-12-17',release:'kn-uts-vlc-v1',citations:[{chunk_id:'consumer-37',instrument:'Luật',instrument_number:'19/2023/QH15',article:'Điều37',
  official_url:'https://vanban.chinhphu.vn/',effective_from:'2024-07-01',summary:'<img> nghĩa vụ thông tin'}],
  clauses:[{question:'Quy định chung',status:'CANDIDATE_RETURNED',citation_ids:['consumer-37'],reason:null}]}
 raw.receipt.result.targets[0].reference_context=ref
 assert.equal(parseTimeline(raw,'request-A').receipt.result.targets[0].reference_context?.status,'FOUND')
 for(const mutate of [
  (r:any)=>{r.target_id='foreign'},(r:any)=>{r.snapshot_hash='old'},
  (r:any)=>{r.purpose='CASE_VERIFICATION'},(r:any)=>{r.verification_status='VERIFIED'},
  (r:any)=>{r.citations[0].official_url='javascript:alert(1)'},(r:any)=>{r.citations[0].effective_from='2099-01-01'},
  (r:any)=>{r.clauses[0].citation_ids=['missing']},(r:any)=>{r.status='EMPTY'},
  (r:any)=>{r.release='other'},
  (r:any)=>{r.as_of='2099-01-01';r.citations[0].effective_from='2098-01-01'},
  (r:any)=>{r.status='PARTIAL';r.clauses[0].status='NO_CANDIDATE_RETURNED';r.clauses[0].citation_ids=[]},
  (r:any)=>{r.status='PARTIAL';r.clauses[0].status='NO_CANDIDATE_RETURNED'}
 ]){
  const x=structuredClone(raw);mutate(x.receipt.result.targets[0].reference_context)
  assert.throws(()=>parseTimeline(x,'request-A'))
 }
})
