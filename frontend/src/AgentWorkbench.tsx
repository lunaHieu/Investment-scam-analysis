import { useEffect, useRef, useState } from 'react'
import { ApiError, knowledge, mutation, receipt, request, send } from './agent-api'
import type { Answer, Knowledge, Mutation, Receipt } from './agent-api'

const answers: Record<Answer, string> = { YES: 'Có', NO: 'Không', UNKNOWN: 'Chưa rõ', SKIPPED: 'Bỏ qua' }
const statuses = { ACTIVE: 'Đang bổ sung', COMPLETED: 'Đã trả lời đầy đủ', EARLY_STOPPED: 'Đã dừng sớm', CANCELLED: 'Đã hủy' }

export function AgentWorkbench() {
  const [caseId, setCaseId] = useState('')
  const [credential, setCredential] = useState('')
  const [token, setToken] = useState('')
  const [session, setSession] = useState<Receipt | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [pending, setPending] = useState<Mutation | null>(null)
  const [conflict, setConflict] = useState(false)
  const [edits, setEdits] = useState<Record<string, Answer>>({})
  const [query, setQuery] = useState('')
  const [evidence, setEvidence] = useState<Knowledge | null>(null)
  const epoch = useRef(0)
  const lock = useRef(false)
  const heading = useRef<HTMLHeadingElement>(null)

  useEffect(() => () => { epoch.current++ }, [])
  useEffect(() => {
    const dirty = Object.keys(edits).some(code => session?.facts.find(f => f.code === code)?.answer !== edits[code])
    if (!dirty && !pending) return
    const warn = (event: BeforeUnloadEvent) => { event.preventDefault(); event.returnValue = '' }
    window.addEventListener('beforeunload', warn)
    return () => window.removeEventListener('beforeunload', warn)
  }, [edits, pending, session])
  async function perform(work: () => Promise<void>) {
    if (lock.current) return
    lock.current = true
    setBusy(true); setError(''); setNotice('')
    try { await work() }
    catch (cause) {
      if (cause instanceof ApiError && cause.status === 409) setConflict(true)
      if (cause instanceof ApiError && [401, 404].includes(cause.status)) {
        setToken(''); setSession(null); setPending(null); setEvidence(null)
      }
      setError(cause instanceof Error ? cause.message : 'Không thể hoàn thành thao tác.')
    } finally { lock.current = false; setBusy(false) }
  }
  function logout() {
    epoch.current++
    setCredential(''); setToken(''); setSession(null); setEvidence(null)
    setPending(null); setConflict(false); setEdits({}); setError(''); setNotice('Đã ngắt kết nối.')
    setCaseId(''); setQuery('')
  }
  async function connect() {
    const generation = epoch.current
    const issued = await request('/api/v1/scam/cases/' + encodeURIComponent(caseId.trim()) + '/verification-token',
      credential.trim(), 'POST') as { token?: unknown }
    if (generation !== epoch.current) return
    if (typeof issued?.token !== 'string' || !/^[A-Za-z0-9_-]{43,128}$/.test(issued.token))
      throw new Error('Không nhận được token hợp lệ.')
    setCredential(''); setToken(issued.token)
    const start: Mutation = { path: '/api/v1/scam/verify/start', method: 'POST',
      body: { request_id: caseId.trim() }, key: crypto.randomUUID() }
    setPending(start)
    const data = await send(start, issued.token)
    if (generation !== epoch.current) return
    setSession(data); setPending(null); setConflict(false)
    heading.current?.focus()
  }
  async function update(m: Mutation) {
    setPending(m)
    const data = await send(m, token)
    setSession(data); setPending(null); setEdits({}); setNotice('Đã lưu câu trả lời.')
  }
  async function reload() {
    if (!session) return
    const data = receipt(await request('/api/v1/scam/verify/' + encodeURIComponent(session.session_id), token))
    setSession(data); setPending(null); setConflict(false); setEdits({}); setNotice('Đã tải phiên hiện hành.')
  }
  const next = session?.questions.find(q => !session.facts.some(f => f.code === q.code))
  const writable = session && ['ACTIVE', 'COMPLETED'].includes(session.status) && !conflict && !pending
  return <section className="agent panel" aria-labelledby="agent-title" aria-busy={busy}>
    <h2 id="agent-title" tabIndex={-1} ref={heading}>Bổ sung ngữ cảnh hồ sơ</h2>
    <p className="hint">Mở hồ sơ bằng credential tài khoản được cấp để trả lời các câu hỏi còn thiếu.</p>
    {!token && <form onSubmit={e => { e.preventDefault(); void perform(connect) }}>
      <label htmlFor="case-id">Mã hồ sơ</label>
      <input id="case-id" name="case-id" required maxLength={160} autoComplete="off" spellCheck={false}
        value={caseId} disabled={busy} onChange={e => setCaseId(e.target.value)} />
      <label htmlFor="account-credential">Credential tài khoản</label>
      <input id="account-credential" name="account-credential" type="password" required autoComplete="off"
        spellCheck={false} value={credential} disabled={busy} onChange={e => setCredential(e.target.value)} />
      <button disabled={busy}>{busy ? 'Đang kết nối…' : 'Mở hỏi đáp'}</button>
    </form>}
    {error && <p className="error" role="alert">{error}</p>}
    <p role="status" aria-live="polite">{notice}</p>
    {token && <div className="actions">
      {session && <button type="button" disabled={busy} onClick={() => void perform(reload)}>Tải phiên mới</button>}
      <button type="button" className="secondary" disabled={busy} onClick={logout}>Ngắt kết nối</button>
    </div>}
    {pending && !conflict && token && <div className="retry">
      <p>Yêu cầu đang chờ xác nhận. Gửi lại sẽ dùng cùng mã yêu cầu.</p>
      <button disabled={busy} onClick={() => void perform(async () => {
        const data = await send(pending, token)
        setSession(data); setPending(null); setEdits({})
      })}>Gửi lại yêu cầu</button>
    </div>}
    {session && <>
      <div className="session-summary">
        <p><strong>{statuses[session.status]}</strong> · {session.facts.length}/{session.questions.length} câu · phiên bản {session.revision}</p>
        <dl><div><dt>P1 tham chiếu</dt><dd>{session.p1_score_ref === null ? 'Chưa có điểm' : session.p1_score_ref.toFixed(2)}</dd></div>
          <div><dt>Chỉ số ngữ cảnh</dt><dd>{session.context_index === null ? 'Chưa đủ dữ kiện' : session.context_index.toFixed(2)}</dd></div></dl>
        <p className="hint">Chỉ số ngữ cảnh dùng chính sách heuristic. Giá trị 0 ghi nhận chưa có thêm dấu hiệu qua các câu trả lời rõ.</p>
      </div>
      {session.facts.map(f => <article className="answer" key={f.fact_id}>
        <h3>{session.questions.find(q => q.code === f.code)?.prompt}</h3>
        <p>Đã trả lời <strong>{answers[f.answer]}</strong></p>
        <p className="hint">Nguồn người dùng cung cấp · Chưa kiểm chứng</p>
        <details><summary>Mã nguồn câu trả lời</summary><code>{f.source_id}</code></details>
        {writable && <form onSubmit={e => { e.preventDefault()
          void perform(() => update(mutation(session, 'PATCH', 'answer', { code: f.code, answer: edits[f.code] ?? f.answer })))
        }}>
          <label htmlFor={'edit-' + f.code}>Sửa đáp án</label>
          <select id={'edit-' + f.code} name={'edit-' + f.code} disabled={busy}
            value={edits[f.code] ?? f.answer} onChange={e => setEdits({ ...edits, [f.code]: e.target.value as Answer })}>
            {Object.entries(answers).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
          </select>
          <button disabled={busy || !edits[f.code] || edits[f.code] === f.answer}>Lưu thay đổi</button>
        </form>}
      </article>)}
      {session.status === 'ACTIVE' && next && <fieldset disabled={busy || !writable}>
        <legend>{next.prompt}</legend>
        <div className="actions">{Object.entries(answers).map(([value, label]) =>
          <button type="button" key={value} onClick={() => void perform(() =>
            update(mutation(session, 'POST', 'answer', { code: next.code, answer: value })))}>{label}</button>)}</div>
      </fieldset>}
      {session.status === 'ACTIVE' && <button className="secondary" disabled={busy || !writable}
        onClick={() => void perform(() => update(mutation(session, 'POST', 'stop')))}>Dừng hỏi tại đây</button>}
      {session.status === 'EARLY_STOPPED' && <p className="hint">Các câu chưa trả lời vẫn thiếu dữ kiện.</p>}
    </>}
    <section className="knowledge" aria-labelledby="kn-title">
      <h3 id="kn-title">Tra cứu căn cứ</h3>
      <form onSubmit={e => { e.preventDefault(); void perform(async () => {
        setEvidence(null)
        setEvidence(knowledge(await request('/api/v1/agent/knowledge-preview', '', 'POST', { question: query.trim() })))
      }) }}>
        <label htmlFor="knowledge-question">Câu hỏi về căn cứ pháp lý</label>
        <textarea id="knowledge-question" name="knowledge-question" required maxLength={2000} rows={3}
          value={query} disabled={busy} onChange={e => { setQuery(e.target.value); setEvidence(null) }} />
        <button disabled={busy}>Tra cứu</button>
      </form>
      {evidence && <div aria-live="polite">
        <p className="knowledge-answer">{evidence.answer}</p>
        {evidence.citations.map(c => <article className="citation" key={c.chunk_id}>
          <h4>{c.instrument} · {c.article}</h4><p>{c.summary}</p>
          <p className="hint">Ngày áp dụng {c.effective_from}</p>
          <a href={c.official_url} target="_blank" rel="noopener noreferrer">Đọc nguồn chính thức</a>
        </article>)}
        {evidence.clauses.filter(c => c.status !== 'CANDIDATE_RETURNED').map((c, i) =>
          <p className="hint" key={i}>Cần bổ sung căn cứ cho “{c.question}”.</p>)}
      </div>}
    </section>
  </section>
}
