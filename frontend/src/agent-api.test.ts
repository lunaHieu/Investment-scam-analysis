import { test } from 'node:test'
import assert from 'node:assert/strict'
import { ApiError, receipt, request, send, mutation, knowledge } from './agent-api.ts'

const base = {
  session_id: 'session', revision: 2, input_revision: 1, status: 'ACTIVE',
  context_index: null, p1_score_ref: 0.6,
  questions: [{code:'CTX_R07',prompt:'Phí rút?'}], facts: [],
}
test('valid receipt and partial facts; reject malformed response', () => {
  assert.equal(receipt(base).revision, 2)
  for (const update of [{revision:0}, {status:'MISSING'}, {context_index:NaN}, {questions:[{},{}]},
    {facts:[{code:'CTX_R02',answer:'YES'}]}, {facts: [null]}])
    assert.throws(() => receipt({...base,...update}))
})
test('retry sends identical key and payload; edit pins revision', async () => {
  const saved = globalThis.fetch
  const calls: RequestInit[] = []
  globalThis.fetch = async (_url, init) => {
    calls.push(init!)
    if (calls.length === 1) throw Error('connection lost after commit')
    return Response.json({...base, revision:3})
  }
  try {
    const action = mutation(receipt(base), 'PATCH','answer', {code:'CTX_R07',answer:'NO'})
    await assert.rejects(send(action,'secret'))
    assert.equal((await send(action,'secret')).revision,3)
    assert.deepEqual(calls[0],calls[1])
    assert.equal(JSON.parse(calls[1].body as string).expected_revision,2)
    assert.equal((calls[1].headers as Record<string,string>).Authorization,'Bearer secret')
  } finally { globalThis.fetch=saved }
})
test('401 404 409 503 remain distinguishable', async () => {
  const saved=globalThis.fetch
  try {
    for (const status of [401,404,409,503]) {
      globalThis.fetch=async()=>new Response('{}',{status})
      await assert.rejects(request('/test','x'), e=>e instanceof ApiError && e.status===status)
    }
    globalThis.fetch=async()=>new Response('invalid')
    await assert.rejects(request('/test','x'))
  } finally {globalThis.fetch=saved}
})
test('knowledge links must use http or https; unknown status rejected',()=>{
  const value={status:'EVIDENCE_FOUND',answer:'Test',clauses:[],citations:[{
    chunk_id:'a',instrument:'Law',article:'1',official_url:'https://example.org',
    effective_from:'2026-01-01',summary:'Text'}]}
  assert.equal(knowledge(value).citations.length,1)
  assert.throws(()=>knowledge({...value,status:'invented'}))
  assert.throws(()=>knowledge({...value,citations:[{...value.citations[0],official_url:'javascript:alert(1)'}]}))
})
