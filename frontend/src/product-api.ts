import {checkCase,type CaseInput,type Target} from './core-api.ts'

export const routes = ['user-analysis','user-context','user-reports','user-history','user-guide'] as const
export type Route = typeof routes[number]
export function route(hash:string): Route {
  return routes.find(r=>hash==='#'+r) ?? routes[0]
}
export type Capability = {release_id:string;scope:string;capabilities:{name:string;state:string}[]}
export function canUseCore(raw:unknown):raw is Capability {
  const c=raw as Capability
  return c?.scope==='SOFTWARE_INTERNAL' && Array.isArray(c.capabilities)
    && ['agent','rule_evaluator'].every(key=>c.capabilities.some(p=>p.name===key&&['READY','EXPERIMENT_ONLY'].includes(p.state)))
}
export const eventNames:Record<string,string>={
  INVESTMENT_CLAIM:'Lời mời đầu tư',DEPOSIT_REQUESTED:'Yêu cầu nạp tiền',DEPOSIT_REPORTED:'Đã nạp tiền',
  WITHDRAWAL_REQUESTED:'Yêu cầu rút tiền',WITHDRAWAL_BLOCKED_REPORTED:'Không rút được tiền',ADDITIONAL_FEE_REQUIRED:'Yêu cầu phí bổ sung'
}
export type Kind='message'|'url'|'event'|'snapshot'
export function source(kind:Kind,content=''){
  return {id:'s-'+crypto.randomUUID(),kind,content,speaker:'',date:'',event:'DEPOSIT_REPORTED',amount:'',currency:'VND',simulated:false,urlId:''}
}
export type Draft=ReturnType<typeof source>
export function buildCaseInput(rows:Draft[],caseId:string,revision=1):CaseInput {
  const c:CaseInput={case_id:caseId,revision,schema_version:'case-input-0.1.0',sources:[],messages:[],events:[],web_snapshots:[]}
  const links=rows.filter(r=>r.kind==='url')
  if(!rows.length||rows.length>64||links.length>16||rows.filter(r=>r.kind==='message').length>50||
     rows.filter(r=>r.kind==='event').length>50||rows.filter(r=>r.kind==='snapshot').length>10)
    throw Error('Tối đa 64 nguồn, 50 tin, 16 liên kết, 50 sự kiện và 10 bản chụp.')
  if(rows.reduce((n,r)=>n+(r.kind==='url'?0:Array.from(r.content).length),0)>10000)throw Error('Tổng văn bản vượt 10.000 ký tự.')
  for(const [i,r] of rows.entries()){
    if(!r.content.trim())throw Error('Hãy nhập nội dung nguồn '+(i+1)+'.')
    if(r.kind==='url'){
      const url=URL.parse(r.content)
      if(!url||!/^https?:\/\/[^/]/i.test(r.content)||/[\\|^<>"`{}]|%(?![0-9a-f]{2})/i.test(r.content)||
        (!url.hostname.startsWith('[')&&(url.hostname.replace(/\.$/,'').length>253||
         url.hostname.replace(/\.$/,'').split('.').some(part=>!/^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/i.test(part))))||
        !['http:','https:'].includes(url.protocol)||url.username||url.password||/\s/.test(r.content)||Array.from(r.content).length>2048)
        throw Error('Liên kết phải dùng http hoặc https, tối đa 2.048 ký tự và không chứa thông tin đăng nhập.')
    }
    const occurred={precision:r.date?'DATE' as const:'UNKNOWN' as const,on_date:r.date||null,at:null}
    const provenance=r.simulated?'SIMULATED':'USER_REPORTED'
    c.sources.push({source:{source_id:r.id,kind:r.kind==='url'?'URL':'TEXT',content:r.content},
      provenance:r.kind==='event'?provenance:'USER_PROVIDED'})
    if(r.kind==='message')c.messages.push({message_id:'m-'+r.id,source_id:r.id,speaker:r.speaker.trim()||null,occurred})
    if(r.kind==='snapshot')c.web_snapshots.push({snapshot_id:'w-'+r.id,text_source_id:r.id,
      url_source_id:r.urlId==='none'?null:r.urlId||(links.length===1?links[0].id:null)})
    if(r.kind==='event'){
      if(r.amount&&(!/^\d+(\.\d{1,8})?$/.test(r.amount)||r.amount.split('.')[0].length>16||Number(r.amount)<=0||r.amount.replace('.','').length>24||!/^[A-Z][A-Z0-9]{2,9}$/.test(r.currency)))
        throw Error('Nhập số tiền dương và mã tiền tệ hợp lệ, ví dụ VND.')
      c.events.push({event_id:'e-'+r.id,kind:r.event,source_ids:[r.id],provenance,occurred,amount:r.amount||null,currency:r.amount?r.currency:null})
    }
  }
  return checkCase(c)
}
export const current=(epoch:number,active:number,version:number,incoming:number)=>epoch===active&&incoming>=version
export const isExpired=(stamp:string|null)=>stamp!==null&&!(Date.parse(stamp)>Date.now())
export function transaction<T>(body:T){
  const key=crypto.randomUUID()
  return {key,body,retry:()=>({key,body}),confirm:(base:number,received:number)=>{
    if(base!==received)throw Error('Phiên đã thay đổi. Hãy tải lại trước khi sửa.')
  }}
}
export const answer=(choice:'skip'|'unknown')=>choice==='skip'?'skip':'unknown'
export type Fact={target_id:string;field:string;fact_id:string}
export function changeFact(action:'CORRECT'|'RETRACT',fact:Fact,value?:string){
  if(action==='CORRECT'&&!value?.trim())throw Error('Thiếu nội dung sửa.')
  return {action,target_id:fact.target_id,field:fact.field,fact_id:fact.fact_id,value:action==='RETRACT'?null:value??null}
}
export function riskText(level:Target['risk_level'],maturity:Target['risk_maturity'],status:Target['processing_status']){
  if(!level)return 'Chưa có mức đánh giá'
  const label={LOW:'Thấp',MEDIUM:'Trung bình',HIGH:'Cao'}[level]
  if(maturity==='FINAL'&&status==='COMPLETED')return label+' · Đã chốt'
  if(maturity!=='PROVISIONAL')return 'Trạng thái không khớp. Hãy tải lại.'
  return label+' · Tạm thời, chưa chốt'
}
export function referenceLabel(status:string){
  const state=({ACTIVE:'Còn quyền sử dụng',REVOKED:'Đã thu hồi',RIGHTS_EXPIRED:'Đã hết quyền sử dụng'} as Record<string,string>)[status]
  return (state||'Chưa kiểm được quyền nguồn')+' · Chỉ tham khảo, không xác minh vụ việc.'
}

export function cleanTarget(id:string){
  return id==='DEFAULT_TARGET'?'Khoản đang xét':'Khoản '+id
}
export function describe(reason:string,original:string){
  const reasons:Record<string,string>={
    MISSING_DECIDING_FACT:'Chưa đủ dữ kiện để chốt mức rủi ro. Hãy đối chiếu đoạn gốc và bổ sung điều còn thiếu.',
    BUDGET_EXHAUSTED:'Đã dùng hết lượt hỏi. Hãy xem lại dữ kiện trước khi quyết định.',
    BUDGET_EXHAUSTED_OR_ALREADY_ASKED:'Không còn câu hỏi mới có thể gửi trong phiên này.',
    CONFLICTING_FACTS:'Thông tin đang mâu thuẫn. Hãy kiểm tra và sửa dữ kiện liên quan.'
  }
  return reasons[reason]||(/^Khoản .*: trạng thái [A-Z_]+ /.test(original)?'Xem các dấu hiệu và thông tin còn thiếu của khoản này.':original||'Chưa có giải thích cho khoản này.')
}
export function suggestKind(enabled:boolean,recent:Kind[]):Kind|null {
  const last=recent.at(-1)
  return enabled&&last&&recent.at(-2)===last?last:null
}
export const fieldNames:Record<string,string>={fee:'Khoản phí',actor:'Người liên quan',recipient:'Người nhận',target:'Khoản đầu tư',source:'Nguồn',time:'Thời điểm',obligation:'Nghĩa vụ'}
