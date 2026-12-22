import {useEffect,useRef,useState} from 'react'
import {ApiError,request} from './agent-api'
type State={state:'RUNNING'|'PAUSED';epoch:number;valid_until:string|null;reason_code:string}
export function PilotControl({token,canControl}:{token:string;canControl:boolean}){
 const [disabled,setDisabled]=useState(false)
 const [state,setState]=useState<State|null>(null),[error,setError]=useState(''),[busy,setBusy]=useState(false),[reason,setReason]=useState('')
 const version=useRef(0)
 useEffect(()=>{const n=++version.current;setState(null);setError('');setDisabled(false);void request('/internal/v1/pilot/status',token).then(v=>{if(n===version.current)setState(v as State)}).catch(e=>{if(n===version.current){if(e instanceof ApiError&&e.status===404)setDisabled(true);else setError(e.message)}});return()=>{version.current++}},[token])
 async function control(action:'PAUSE'|'RESUME'){
  if(!state||busy||!canControl)return
  if(!/^[A-Z][A-Z0-9_]{0,63}$/.test(reason)){setError('Nhập mã lý do bằng chữ hoa, số hoặc dấu gạch dưới.');return}
  if(!confirm(action==='PAUSE'?'Tạm dừng tiếp nhận và đánh giá mới?':'Tiếp tục phiên chạy thử trong tối đa 30 phút?'))return
  const n=version.current;setBusy(true);setError('')
  try{const next=await request('/internal/v1/pilot/control',token,'POST',{action,expected_epoch:state.epoch,reason_code:reason,lease_seconds:1800},crypto.randomUUID());if(n===version.current)setState(next as State)}
  catch(e){if(n===version.current){setState(null);setError((e as Error).message+' Tải lại trạng thái trước khi gửi lệnh khác.')}}
  finally{if(n===version.current)setBusy(false)}
 }
 return <section aria-label="Điều khiển chạy thử nội bộ"><h2>Chạy thử nội bộ</h2>
  <p role="status">{state?`Trạng thái ${state.state} · Phiên bản ${state.epoch} · Lý do ${state.reason_code??'Chưa khởi tạo'}`:disabled?'Chạy thử nội bộ chưa được bật.':'Chưa xác nhận trạng thái'}</p>
  {state?.valid_until&&<p>Hạn phiên {state.valid_until}</p>}
  {error&&<p role="alert">{error}</p>}
  <p>Tiếp tục phiên giữ nguyên cấu hình AI và hạn mức. Quyền xem, xóa và thu hồi vẫn được kiểm tra khi tạm dừng.</p>
  {canControl&&<><label>Mã lý do<input value={reason} maxLength={64} onChange={e=>setReason(e.target.value)}/></label>
  <button disabled={busy||!state} onClick={()=>void control('PAUSE')}>Tạm dừng chạy thử</button>
  <button disabled={busy||!state||state.state==='RUNNING'} onClick={()=>void control('RESUME')}>Tiếp tục chạy thử</button></>}
 </section>
}
