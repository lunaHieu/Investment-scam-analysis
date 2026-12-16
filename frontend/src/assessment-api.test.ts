import { test } from 'node:test'
import assert from 'node:assert/strict'
import { intake, sourceSegments, createIntake, readIntake } from './assessment-api.ts'
const result={request_id:'A',parent_request_id:null,input_revision:1,state:'MODEL_UNAVAILABLE',
 gate1:'PASSED_INPUT_SIZE',guidance:'Need model',char_count:4,word_count:1,has_url:true,result:null}
test('intake validates capability state without assigning a score',()=>{
 assert.equal(intake(result).result,null)
 for(const update of [{state:'SAFE'},{input_revision:0},{has_url:'yes'},{result:{}},{state:'ABSTAINED'}])
  assert.throws(()=>intake({...result,...update}))
})
test('highlight preserves original Unicode code points and refuses wrong evidence',()=>{
 const source={source_id:'text',kind:'TEXT' as const,content:'a😀e\u0301<test>'}
 assert.deepEqual(sourceSegments(source,[{source_id:'text',start_idx:1,end_idx:4,matched_text:'😀e\u0301'}]),
  [{text:'a',marked:false},{text:'😀e\u0301',marked:true},{text:'<test>',marked:false}])
 for(const span of [{start_idx:1,end_idx:3,matched_text:'😀'}, {start_idx:-1,end_idx:2,matched_text:'a😀'}])
  assert.throws(()=>sourceSegments(source,[{...span,source_id:'text'}]))
})
test('assessment retry preserves body and key; foreign detail is rejected',async()=>{
 const saved=globalThis.fetch;const calls:RequestInit[]=[]
 try{
  globalThis.fetch=async(_url,init)=>{calls.push(init!);if(calls.length===1)throw Error('lost');return Response.json(result)}
  const pending={body:{text:'x'},key:'same'}
  await assert.rejects(createIntake('owner',pending))
  await createIntake('owner',pending);assert.deepEqual(calls[0],calls[1])
  globalThis.fetch=async()=>Response.json({assessment:result,sources:[{source_id:'text',kind:'TEXT',content:'original'}]})
  await assert.rejects(readIntake('owner','foreign'))
  assert.equal((await readIntake('owner','A')).sources[0].content,'original')
 }finally{globalThis.fetch=saved}
})
