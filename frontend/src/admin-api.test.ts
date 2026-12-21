import test from 'node:test'
import assert from 'node:assert/strict'
import {adminPage,canCompare,screen,exportCell} from './admin-api.ts'
test('Reject raw and invalid metadata pages',()=>{
 assert.throws(()=>adminPage({items:[],total:-1}))
 assert.throws(()=>adminPage({items:[{credential:'secret'}]}))
})
test('Compare only compatible metrics',()=>{
 const meta={split_sha256:'a',cohort:'b',metric_version:'1',label_version:'labels-v1',policy:'p',sample_count:5}
 assert(canCompare(meta,{...meta}))
 assert(!canCompare(meta,{...meta,split_sha256:'c'}))
})
test('All seventeen screens and finite navigation',()=>{
 for(let n=1;n<=17;n++)assert.equal(screen('A'+String(n).padStart(2,'0')).code,'A'+String(n).padStart(2,'0'))
 assert.equal(screen('bad').code,'A01')
})
test('CSV formulas escaped',()=>{assert.equal(exportCell('=1'),"'=1");assert.equal(exportCell('\u200b+1'),"'\u200b+1")})
