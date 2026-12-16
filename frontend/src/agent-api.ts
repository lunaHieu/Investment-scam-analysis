export type Answer = 'YES' | 'NO' | 'UNKNOWN' | 'SKIPPED'
export type Receipt = {
  session_id: string; revision: number; input_revision: number
  status: 'ACTIVE' | 'COMPLETED' | 'EARLY_STOPPED' | 'CANCELLED'
  context_index: number | null; p1_score_ref: number | null
  questions: { code: string; prompt: string }[]
  facts: { code: string; answer: Answer; source_id: string; fact_id: string;
    provenance: 'user_reported'; verification_status: 'UNVERIFIED' }[]
}
export type Citation = { chunk_id: string; instrument: string; article: string; official_url: string;
  effective_from: string; summary: string }
export type Knowledge = { status: string; answer: string; citations: Citation[]; clauses: { question: string; status: string }[] }
export class ApiError extends Error {
  status: number
  constructor(status: number) {
    super(({401: 'Credential đã hết hạn hoặc không hợp lệ. Hãy kết nối lại.',
      404: 'Hồ sơ hoặc phiên không khả dụng, hết hạn, hoặc xác minh chưa được bật.',
      409: 'Phiên đã thay đổi. Hãy tải phiên mới trước khi tiếp tục.',
      503: 'Dịch vụ đang tạm gián đoạn. Bạn có thể thử lại.'} as Record<number, string>)[status]
      ?? 'Yêu cầu chưa được chấp nhận. Hãy kiểm tra thông tin.')
    this.status = status
  }
}
export async function request(path: string, token: string, method = 'GET', body?: unknown, key?: string): Promise<unknown> {
  let response: Response
  try {
    response = await fetch(path, { method, cache: 'no-store', headers: {
      ...(token ? { Authorization: 'Bearer ' + token } : {}),
      ...(body !== undefined ? { 'Content-Type': 'application/json' } : {}),
      ...(key ? { 'Idempotency-Key': key } : {}),
    }, ...(body !== undefined ? { body: JSON.stringify(body) } : {}),
    })
  } catch { throw new Error('Kết nối bị gián đoạn. Hãy gửi lại yêu cầu hoặc tải phiên mới.') }
  if (!response.ok) throw new ApiError(response.status)
  try { return await response.json() }
  catch { throw new Error('Dịch vụ trả dữ liệu không đọc được. Hãy tải lại phiên.') }
}
const object = (x: unknown): x is Record<string, unknown> => typeof x === 'object' && x !== null
export function receipt(value: unknown): Receipt {
  const x = value as Receipt
  const score = (n: unknown) => n === null || (typeof n === 'number' && Number.isFinite(n) && n >= 0 && n <= 1)
  if (!object(value) || typeof x.session_id !== 'string' || !Number.isInteger(x.revision) || x.revision < 1
    || !Number.isInteger(x.input_revision) || x.input_revision < 1
    || !['ACTIVE','COMPLETED','EARLY_STOPPED','CANCELLED'].includes(x.status)
    || !score(x.context_index) || !score(x.p1_score_ref) || !Array.isArray(x.questions) || x.questions.length > 3
    || !Array.isArray(x.facts) || x.facts.length > 3
    || !x.questions.every(q => object(q) && typeof q.code === 'string' && typeof q.prompt === 'string')
    || new Set(x.questions.map(q => q.code)).size !== x.questions.length
    || !x.facts.every(f => object(f) && x.questions.some(q => q.code === f.code)
      && ['YES','NO','UNKNOWN','SKIPPED'].includes(f.answer) && typeof f.source_id === 'string'
      && typeof f.fact_id === 'string' && f.provenance === 'user_reported' && f.verification_status === 'UNVERIFIED')
    || new Set(x.facts.map(f => f.code)).size !== x.facts.length)
    throw new Error('Dữ liệu phiên chưa hợp lệ. Hãy tải lại trước khi trả lời.')
  return x
}
export function knowledge(value: unknown): Knowledge {
  const x = value as Knowledge
  if (!object(value) || !['EVIDENCE_FOUND','PARTIAL_EVIDENCE','NO_EVIDENCE'].includes(x.status)
    || typeof x.answer !== 'string' || !Array.isArray(x.citations) || !Array.isArray(x.clauses)
    || !x.citations.every(c => object(c) && ['chunk_id','instrument','article','official_url','effective_from','summary']
      .every(key => typeof (c as unknown as Record<string, unknown>)[key] === 'string')
      && /^https?:\/\//.test(c.official_url))
    || !x.clauses.every(c => object(c) && typeof c.question === 'string' && typeof c.status === 'string'))
    throw new Error('Dữ liệu căn cứ chưa hợp lệ.')
  return x
}
export type Mutation = { path: string; method: string; body: unknown; key: string }
export function mutation(session: Receipt, method: string, action: string, extra = {}): Mutation {
  return { path: '/api/v1/scam/verify/' + encodeURIComponent(session.session_id) + '/' + action,
    method, body: { expected_revision: session.revision, ...extra }, key: crypto.randomUUID() }
}
export async function send(m: Mutation, token: string) {
  return receipt(await request(m.path, token, m.method, m.body, m.key))
}
