import { request } from './agent-api.ts'
export type Intake = { request_id: string; parent_request_id: string|null; input_revision:number;
  state:'CONTEXT_REVIEW_REQUIRED'|'MODEL_UNAVAILABLE'|'ABSTAINED';
  gate1:'UNDETERMINED'|'PASSED_INPUT_SIZE'|'INSUFFICIENT_CONTEXT';
  guidance:string;char_count:number;word_count:number;has_url:boolean;
  result:null|{request_id:string;status:string;p1_assessment:{decision_status:string;calibrated_risk_score:number|null};
    xai_tier1:{evidence_spans:Span[]};abstention_guidance:{explanation:string}|null} }
export type Span={source_id:string;start_idx:number;end_idx:number;matched_text:string}
export type InputSource={source_id:string;kind:'TEXT'|'URL';content:string}
export type IntakeWrite={text?:string;url?:string;parent_request_id?:string;expected_input_revision?:number}
export type PendingIntake={body:IntakeWrite;key:string}
const object=(x:unknown):x is Record<string,unknown>=>!!x&&typeof x==='object'
export function intake(value:unknown):Intake {
  const x=value as Intake
  if(!object(value)||typeof x.request_id!=='string'||!(x.parent_request_id===null||typeof x.parent_request_id==='string')
    || !Number.isInteger(x.input_revision)||x.input_revision<1||typeof x.guidance!=='string'
    || !['CONTEXT_REVIEW_REQUIRED','MODEL_UNAVAILABLE','ABSTAINED'].includes(x.state)
    || !['UNDETERMINED','PASSED_INPUT_SIZE','INSUFFICIENT_CONTEXT'].includes(x.gate1)
    || !Number.isInteger(x.char_count)||x.char_count<0||!Number.isInteger(x.word_count)||x.word_count<0
    || typeof x.has_url!=='boolean')throw Error('Assessment trả về chưa hợp lệ.')
  if(x.result!==null){
    const r=x.result
    if(!object(r)||r.request_id!==x.request_id||r.status!=='ABSTAINED'
      ||!object(r.p1_assessment)||r.p1_assessment.decision_status!=='ABSTAINED'||r.p1_assessment.calibrated_risk_score!==null
      ||!object(r.xai_tier1)||!Array.isArray(r.xai_tier1.evidence_spans)
      ||!object(r.abstention_guidance)||typeof r.abstention_guidance.explanation!=='string')
      throw Error('Kết quả Cổng 1 trả về chưa hợp lệ.')
  }
  if((x.state==='ABSTAINED')!==(x.result!==null))throw Error('Trạng thái assessment không khớp.')
  return x
}
export async function createIntake(token:string,pending:PendingIntake) {
  return intake(await request('/api/v1/scam/case-assessments',token,'POST',pending.body,pending.key))
}
export async function readIntake(token:string,id:string) {
  const raw=await request('/api/v1/scam/case-assessments/'+encodeURIComponent(id),token)
  if(!object(raw)||!Array.isArray(raw.sources))throw Error('Nguồn đầu vào chưa hợp lệ.')
  const assessment=intake(raw.assessment)
  if(assessment.request_id!==id)throw Error('Assessment thuộc hồ sơ khác.')
  const sources=raw.sources as InputSource[]
  if(!sources.length||sources.some(s=>!object(s)||!['TEXT','URL'].includes(s.kind)||typeof s.source_id!=='string'||typeof s.content!=='string')
     ||new Set(sources.map(s=>s.source_id)).size!==sources.length)throw Error('Nguồn đầu vào chưa hợp lệ.')
  if(assessment.result){
    const spans=assessment.result.xai_tier1.evidence_spans
    if(spans.some(span=>!sources.some(source=>source.source_id===span.source_id)))
      throw Error('Bằng chứng thuộc nguồn khác.')
    for(const source of sources)sourceSegments(source,spans)
  }
  return {assessment,sources}
}
export function sourceSegments(source:InputSource,spans:Span[]) {
  const points=Array.from(source.content)
  const selected=spans.filter(s=>s.source_id===source.source_id).sort((a,b)=>a.start_idx-b.start_idx)
  const pieces:{text:string;marked:boolean}[]=[]
  let end=0
  for(const span of selected) {
    if(!Number.isInteger(span.start_idx)||!Number.isInteger(span.end_idx)||span.start_idx<end
      ||span.end_idx<=span.start_idx||span.end_idx>points.length
      ||points.slice(span.start_idx,span.end_idx).join('')!==span.matched_text)
      throw Error('Vị trí bằng chứng không khớp nguồn.')
    if(span.start_idx>end)pieces.push({text:points.slice(end,span.start_idx).join(''),marked:false})
    pieces.push({text:span.matched_text,marked:true});end=span.end_idx
  }
  if(end<points.length)pieces.push({text:points.slice(end).join(''),marked:false})
  return pieces
}
