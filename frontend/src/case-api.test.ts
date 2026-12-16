import { test } from 'node:test'
import assert from 'node:assert/strict'
import { feedback, historyItem, page, readFeedback } from './case-api.ts'

const f={feedback_id:'F',request_id:'R',p1_id:'P',input_revision:1,category:'OTHER',note:'Review',
 revision:1,status:'OPEN',created_at:'2026-01-01',reason:null,conclusion:null,reviewer_id:null,resolved_at:null}
const h={request_id:'R',label:'Case',metadata_revision:1,input_revision:1,
 created_at:'2026-01-01',expires_at:null,expired:true,p1:null}
test('history and feedback pages reject wrong shapes',()=>{
 assert.equal(historyItem(h).expired,true)
 assert.equal(feedback(f).status,'OPEN')
 for(const v of [{...h,p1:{calibrated_risk_score:3}},{...h,input_revision:0},{...h,expired:'yes'}])
   assert.throws(()=>historyItem(v))
 assert.throws(()=>feedback({...f,status:'RESOLVED'}))
 assert.throws(()=>feedback({...f,category:'unknown'}))
 assert.throws(()=>page({items:[h],next_cursor:3},historyItem))
 assert.equal(page({items:[h],next_cursor:null},historyItem).items.length,1)
})
test('feedback from a different case cannot enter the open case',async()=>{
 const saved=globalThis.fetch
 try{
  globalThis.fetch=async()=>Response.json({items:[f],next_cursor:null})
  await assert.rejects(readFeedback('other','account'))
  assert.equal((await readFeedback('R','account')).items.length,1)
 }finally{globalThis.fetch=saved}
})
