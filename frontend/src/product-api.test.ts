import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {createElement} from 'react'
import {renderToStaticMarkup} from 'react-dom/server'
import {suggestKind, describe, cleanTarget, buildCaseInput, source, answer, changeFact, riskText, canUseCore, route, current, isExpired, transaction, referenceLabel} from './product-api.ts'
import {markedSource} from './core-api.ts'
import {downloadCase} from './case-api.ts'

const fixture='tests/fixtures/b09-user-cases.json'
test('frozen matrix',()=>{
 const raw=readFileSync(fixture,'utf8')
 assert.equal(createHash('sha256').update(raw.replaceAll('\r\n','\n')).digest('hex'),readFileSync(fixture+'.sha256','utf8').trim())
 assert.equal(new Set(JSON.parse(raw).map((x:{id:string})=>x.id)).size,60)
})
const msg=source('message','😀 Á')
const url=source('url','https://example.invalid')
test('U01-07',()=>assert.throws(()=>buildCaseInput([{...msg,content:'😀'.repeat(10001)}],'q')))
test('U01-08',()=>assert.throws(()=>buildCaseInput(Array.from({length:17},()=>source('url',url.content)),'q')))
test('U01-09',()=>assert.equal(buildCaseInput([msg,{...source('event','Đã nạp'),simulated:true}],'q').events[0].provenance,'SIMULATED'))
test('U01-10',()=>{
 const c=buildCaseInput([url,source('snapshot','Điều lệ')],'q')
 assert.equal(c.web_snapshots[0].url_source_id,url.id)
 assert.equal(c.web_snapshots[0].text_source_id,c.sources[1].source.source_id)
})
test('U02-07',()=>assert.equal(current(1,1,4,3),false))
test('U02-08',()=>{
 const t=transaction('draft')
 assert.throws(()=>t.confirm(2,3));assert.equal(t.body,'draft')
})
test('U02-09',()=>assert.deepEqual(changeFact('RETRACT',{target_id:'a',fact_id:'b',field:'fee'}),{action:'RETRACT',target_id:'a',fact_id:'b',field:'fee',value:null}))
test('U02-10',()=>assert.notEqual(answer('skip'),answer('unknown')))
test('U03-07',()=>assert.equal(riskText('HIGH','PROVISIONAL','INCONCLUSIVE'),'Cao · Tạm thời, chưa chốt'))
test('U03-08',()=>assert.equal(riskText(null,null,'UNAVAILABLE'),'Chưa có mức đánh giá'))
test('U03-09',()=>assert.match(referenceLabel('ACTIVE'),/không xác minh/i))
test('U03-10',()=>assert.equal(markedSource(msg.content,{start:0,end:1})[1].text,'😀'))
test('U04-07',()=>assert.ok(isExpired('2000-01-01T00:00:00Z')))
test('U04-08',()=>assert.equal(current(1,2,1,2),false))
test('U04-09',()=>assert.throws(()=>downloadCase({request_id:'foreign',label:'x',metadata_revision:1,p1:null},'q'),/chưa hợp lệ/))
test('U04-10',()=>{const t=transaction(msg);assert.equal(t.retry().key,t.key);assert.deepEqual(t.retry().body,msg)})
test('U05-07',()=>assert.equal(canUseCore({capabilities:[{name:'agent',state:'UNAVAILABLE'}]}),false))
test('U05-08',()=>assert.throws(()=>buildCaseInput([source('url','javascript:void(0)')],'q')))
test('U05-09',()=>assert.equal(renderToStaticMarkup(createElement('pre',null,'<img>')),'<pre>&lt;img&gt;</pre>'))
test('U05-10',()=>assert.equal(route('#other'),'user-analysis'))

test('HAX 11/13/14: explain uncertainty and only suggest after opt-in and repeated actions',()=>{
 assert.equal(cleanTarget('DEFAULT_TARGET'),'Khoản đang xét')
 assert.match(describe('MISSING_DECIDING_FACT','raw'),/chưa đủ/i)
 assert.equal(suggestKind(false,['url','url']),null)
 assert.equal(suggestKind(true,['event','url']),null)
 assert.equal(suggestKind(true,['message','url','url']),'url')
})
