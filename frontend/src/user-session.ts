import {request,ApiError} from './agent-api.ts'
import {readIntake,createIntake,type Intake} from './assessment-api.ts'
import {readHistory,casePath,type HistoryItem} from './case-api.ts'
import {readTimeline,sendCore,parseReceipt,type Timeline,type PendingCore} from './core-api.ts'
import {buildCaseInput,transaction,type Draft} from './product-api.ts'
import type {Rights} from './EvidenceView'
import type {State,Operation} from './ContextPanel'

export type FileView={item:HistoryItem;detail:Awaited<ReturnType<typeof readIntake>>;timeline:Timeline|null;facts:State|null;rights:Rights[]}
export const sessionPath=(id:string)=>'/internal/v1/core/cases/'+encodeURIComponent(id)+'/session'
export async function loadFile(token:string,item:HistoryItem,signal:AbortSignal,minimum=0):Promise<FileView>{
  const id=item.request_id
  const detail=await readIntake(token,id)
  if(detail.assessment.input_revision!==item.input_revision)throw new ApiError(409)
  let timeline:Timeline|null=null,facts:State|null=null,rights:Rights[]=[]
  try{timeline=await readTimeline(token,id,signal)}
  catch(e){if(minimum||!(e instanceof ApiError&&e.status===404))throw e}
  if(timeline){
    if(timeline.state_version<minimum)throw new ApiError(409)
    const result=timeline.receipt.result
    try{
      const state=await request(sessionPath(id)+'/facts',token) as State
      if(state.schema_version==='agent-state.1'&&state.case_id===result.case_id&&Array.isArray(state.facts)&&
        state.facts.every(f=>f.owner_id===state.owner_id&&f.case_id===state.case_id&&typeof f.fact_id==='string'))facts=state
    }catch(e){if(e instanceof ApiError&&[401,403,404].includes(e.status))throw e}
    if(result.targets.some(t=>t.reference_context?.citations.length)){
      try{
        const raw=await request(casePath(id)+'/reference-status',token) as {request_id:string;references:Rights[]}
        if(raw.request_id===id&&Array.isArray(raw.references))rights=raw.references
      }catch(e){if(e instanceof ApiError&&[401,403].includes(e.status))throw e}
    }
    // AgentState.version and CORE state_version count different things.
    // Confirm the enclosing receipt after reading auxiliary views.
    const head=parseReceipt(await request(sessionPath(id),token))
    if(head.state_version!==timeline.state_version||head.result.case_id!==result.case_id||
       head.result.snapshot_hash!==result.snapshot_hash)throw new ApiError(409)
  }
  return {item,detail,timeline,facts,rights}
}

// Each attempt resumes the last unconfirmed step. Keys and payloads never change on replay.
export function prepare(rows:Draft[],core:boolean,parent?:Intake){
  const c=buildCaseInput(rows,'draft')
  const first=(kind:'TEXT'|'URL')=>c.sources.find(s=>s.source.kind===kind)?.source.content
  if(!core&&(rows.some(r=>r.kind==='event'||r.kind==='snapshot'||r.speaker||r.date)||rows.length>new Set(rows.map(r=>r.kind)).size))
    throw Error('Chưa thể lưu đủ nguồn. Hãy giữ bản nháp và thử lại khi có phiên thử nghiệm.')
  const intake=transaction({text:first('TEXT'),url:first('URL'),include_explanation:false,
    parent_request_id:parent?.request_id,expected_input_revision:parent?.input_revision})
  const key=crypto.randomUUID()
  let saved:Intake|undefined,version=0
  return {
    saved:()=>saved,
    async run(token:string,signal:AbortSignal){
      if(!saved)saved=await createIntake(token,intake.retry())
      signal.throwIfAborted()
      const id=saved.request_id
      if(core&&!version){
        const receipt=await sendCore(token,{requestId:id,caseId:id,kind:'START',key,
          body:{expected_version:0,case_input:{...c,case_id:id}}},signal)
        version=receipt.state_version
      }
      const list=await readHistory(token)
      const item=list.items.find(x=>x.request_id===id)
      if(!item||item.input_revision!==saved.input_revision)throw new ApiError(409)
      return loadFile(token,item,signal,version)
    }
  }
}

export function mutate(view:FileView,command:PendingCore|Operation){
  const t=view.timeline!
  const key=crypto.randomUUID(),id=view.item.request_id
  let confirmed=false
  return async(token:string,signal:AbortSignal)=>{
    if(!confirmed){
      const receipt='action' in command
        ?parseReceipt(await request(sessionPath(id)+'/facts',token,'POST',{expected_version:t.state_version,operations:[command]},key))
        :await sendCore(token,command,signal)
      if(receipt.result.case_id!==t.case_input.case_id||receipt.state_version!==t.state_version+1)throw new ApiError(409)
      confirmed=true
    }
    return loadFile(token,view.item,signal,t.state_version+1)
  }
}
