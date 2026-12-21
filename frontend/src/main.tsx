import React, { useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import {UserFlow} from './UserFlow'
import {AdminWorkbench} from './AdminWorkbench'
const legacy=location.hash==='#workbench'
if(legacy)void import('./style.css')
import { AgentWorkbench } from './AgentWorkbench'
import { CaseHistory } from './CaseHistory'

type Health = {
  engine_id: string; version: string; model_ready: boolean; database_ready: boolean;
  rule_detectors_ready: boolean; knowledge_ready: boolean; policy_version: string;
}

function App() {
  const [health, setHealth] = useState<Health | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [updated, setUpdated] = useState('')

  async function refresh(signal?: AbortSignal) {
    setBusy(true); setError('')
    try {
      const response = await fetch('/api/v1/scam/health', { cache: 'no-store', signal })
      if (!response.ok) throw new Error('Backend chưa phản hồi hợp lệ.')
      const data: unknown = await response.json()
      if (typeof data !== 'object' || data === null || !('engine_id' in data) || data.engine_id !== 'ENG-01')
        throw new Error('Phản hồi không thuộc ENG01.')
      const result = data as Health
      for (const key of ['model_ready', 'database_ready', 'rule_detectors_ready', 'knowledge_ready'] as const)
        if (typeof result[key] !== 'boolean') throw new Error('Phản hồi thiếu trạng thái thành phần.')
      setHealth(result); setUpdated(new Date().toLocaleTimeString('vi-VN'))
    } catch (cause) {
      if (signal?.aborted) return
      setHealth(null); setError(cause instanceof Error ? cause.message : 'Không kết nối được backend.')
    } finally { if (!signal?.aborted) setBusy(false) }
  }

  useEffect(() => {
    const controller = new AbortController()
    void refresh(controller.signal)
    return () => controller.abort()
  }, [])

  const components = [
    ['Backend API', health !== null, 'Kết nối dịch vụ phân tích'],
    ['PostgreSQL', health?.database_ready ?? false, 'Database, pgvector và migration'],
    ['Mô hình', health?.model_ready ?? false, 'Artifact đã huấn luyện và hiệu chỉnh'],
    ['Rulebase', health?.rule_detectors_ready ?? false, 'Detector FIN / URL đã kích hoạt'],
    ['Knowledge', health?.knowledge_ready ?? false, 'Kho nguồn và giải thích đã rà soát'],
  ] as const

  return <main>
    <header><span className="brand">ENG01 <span>WORKBENCH</span></span><span className="tag">Môi trường local</span></header>
    <section className="intro"><span className="eyebrow">KHỞI TẠO DỰ ÁN</span><h1>Nền tảng cho một kết quả<br />có thể kiểm chứng.</h1><p>Kiểm tra kết nối và mức sẵn sàng của các thành phần trước khi bắt đầu phân tích nội dung đầu tư.</p></section>
    <section className="panel" aria-labelledby="status-title">
      <div className="panel-top"><div><h2 id="status-title">Trạng thái hệ thống</h2><p>{updated ? `Cập nhật lúc ${updated}` : 'Chưa nhận trạng thái từ backend'}</p></div><button disabled={busy} onClick={() => void refresh()}>{busy ? 'Đang kiểm tra…' : 'Kiểm tra lại'}</button></div>
      {error && <p className="error" role="alert">{error} Kiểm tra dịch vụ backend rồi thử lại.</p>}
      <div className="components">{components.map(([name, ready, description]) => <article key={name}><span className={`dot ${ready ? 'ready' : ''}`} aria-hidden="true" /><div><h3>{name}</h3><p>{description}</p></div><span className={ready ? 'state good' : 'state'}>{ready ? 'Sẵn sàng' : 'Chưa sẵn sàng'}</span></article>)}</div>
    </section>
    <CaseHistory />
    <AgentWorkbench />
    <aside><h2>Chặng hiện tại</h2><p>Đang thiết lập dữ liệu, Rulebase và mô hình đầu tiên. Chức năng chấm điểm sẽ được mở khi có artifact và kiểm thử phù hợp.</p><a href="http://127.0.0.1:8001/docs" target="_blank" rel="noreferrer">Xem hợp đồng API <span aria-hidden="true">↗</span></a></aside>
    <footer><span>{health ? `ENG01 ${health.version}` : 'ENG01'} · Investment Scam Analysis</span><span>Baseline {health?.policy_version ?? 'eng01-policy-1.0'}</span></footer>
  </main>
}

createRoot(document.getElementById('root')!).render(<React.StrictMode>{legacy?<App />:location.hash.startsWith('#admin')?<AdminWorkbench />:<UserFlow />}</React.StrictMode>)
