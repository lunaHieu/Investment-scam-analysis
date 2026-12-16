import { request } from './agent-api.ts'
export type P1 = { decision_status: string; calibrated_risk_score: number | null; policy_version: string }
export type HistoryItem = { request_id: string; label: string; metadata_revision: number; input_revision: number;
  created_at: string; expires_at: string | null; expired: boolean; p1: P1 | null;
  parent_request_id?:string|null;assessment_state?:string|null }
export type Feedback = { feedback_id: string; request_id: string; p1_id: string; input_revision: number;
  category: string; note: string; revision: number; status: 'OPEN' | 'RESOLVED'; created_at: string;
  reason: string | null; conclusion: string | null; reviewer_id: string | null; resolved_at: string | null }
export type Page<T> = { items: T[]; next_cursor: string | null }
const object = (v: unknown): v is Record<string, unknown> => !!v && typeof v === 'object'
const text = (v: unknown): v is string => typeof v === 'string'
const integer = (v: unknown) => Number.isInteger(v) && Number(v) > 0
export function feedback(v: unknown): Feedback {
  if (!object(v) || !['feedback_id','request_id','p1_id','category','note','created_at'].every(k=>text(v[k]))
    || !['INCORRECT_RESULT','MISSING_CONTEXT','OTHER'].includes(String(v.category))
    || !integer(v.input_revision) || !integer(v.revision) || !['OPEN','RESOLVED'].includes(String(v.status))
    || !['reason','conclusion','reviewer_id','resolved_at'].every(k=>v[k]===null||text(v[k]))
    || (v.status==='RESOLVED' && (!v.reason || !v.reviewer_id || !v.resolved_at ||
      !['CONFIRMED','CORRECTION_NEEDED','INSUFFICIENT_EVIDENCE'].includes(String(v.conclusion)))))
    throw Error('Dữ liệu phản hồi chưa hợp lệ.')
  return v as unknown as Feedback
}
export function historyItem(v: unknown): HistoryItem {
  if (!object(v) || !text(v.request_id) || !text(v.label) || !text(v.created_at)
    || !(v.expires_at===null||text(v.expires_at)) || typeof v.expired!=='boolean'
    || !integer(v.metadata_revision)||!integer(v.input_revision)
    || !(v.p1===null || (object(v.p1)&&text(v.p1.policy_version)
      && ['SAFE','WARNING','HIGH_RISK','ABSTAINED'].includes(String(v.p1.decision_status))
      && (v.p1.calibrated_risk_score===null || (typeof v.p1.calibrated_risk_score==='number'
      && Number.isFinite(v.p1.calibrated_risk_score)&&v.p1.calibrated_risk_score>=0&&v.p1.calibrated_risk_score<=1)))))
    throw Error('Dữ liệu lịch sử chưa hợp lệ.')
  return v as unknown as HistoryItem
}
export function page<T>(v: unknown, parse: (x: unknown)=>T): Page<T> {
  if (!object(v)||!Array.isArray(v.items)||v.items.length>20||!(v.next_cursor===null||text(v.next_cursor)))
    throw Error('Danh sách chưa hợp lệ.')
  return {items:v.items.map(parse),next_cursor:v.next_cursor}
}
export const casePath=(id:string)=>'/api/v1/scam/cases/'+encodeURIComponent(id)
export async function readHistory(token:string,cursor?:string) {
  return page(await request('/api/v1/scam/cases'+(cursor?'?cursor='+encodeURIComponent(cursor):''),token),historyItem)
}
export async function readFeedback(id:string,token:string,cursor?:string) {
  const data=page(await request(casePath(id)+'/feedback'+(cursor?'?cursor='+encodeURIComponent(cursor):''),token),feedback)
  if(data.items.some(f=>f.request_id!==id)) throw Error('Phản hồi thuộc hồ sơ khác.')
  return data
}
export function downloadCase(value:unknown,id:string) {
  if(!object(value)||value.request_id!==id||!text(value.label)||!integer(value.metadata_revision)
    || !('p1' in value))throw Error('Bản xuất chưa hợp lệ.')
  const url=URL.createObjectURL(new Blob([JSON.stringify(value,null,2)],{type:'application/json'}))
  const anchor=document.createElement('a')
  anchor.href=url;anchor.download='eng01-case.json';anchor.click()
  setTimeout(()=>URL.revokeObjectURL(url),1000)
}
