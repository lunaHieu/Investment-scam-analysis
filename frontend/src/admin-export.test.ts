import test from 'node:test'
import assert from 'node:assert/strict'
import {collectSnapshot} from './admin-api.ts'
test('Export begins at zero and uses the original filters after navigation',async()=>{
 const offsets:number[]=[]
 const page={items:[{id:'2'}],total:2,offset:1,next_offset:null,as_of:'2026-01-01T00:00:00Z',snapshot_id:'q',applied_filters:{section:'ops',search:'locked'},summary:{sample_count:2,mean_duration_ms:null}}
 const result=await collectSnapshot(page,async query=>{
  offsets.push(Number(query.offset));assert.equal(query.search,'locked')
  return {...page,offset:Number(query.offset),items:[{id:String(Number(query.offset)+1)}],next_offset:Number(query.offset)===0?1:null}
 })
 assert.deepEqual(offsets,[0,1]);assert.equal(result.items.length,2)
})
