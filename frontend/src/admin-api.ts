import {request} from './agent-api.ts'
export type Section='session'|'ops'|'sessions'|'agentops'|'sources'|'releases'|'audit'|'feedback'|'catalog'
export type Entry=Record<string,unknown>
export type Page={items:Entry[];total:number;offset:number;next_offset:number|null;as_of:string;snapshot_id:string;applied_filters:Entry;summary:{errors?:number|null;sample_count:number;mean_duration_ms:number|null}}
export const screens=[
 ['A01','Tổng quan vận hành','ops'],['A02','Giám sát phiên','sessions'],['A03','Luồng điều phối','sessions'],['A04','Trace và hồ sơ chạy','ops'],
 ['A05','AgentOps','agentops'],['A06','Rà soát lô CSV','batch'],['A07','Model registry','catalog','model'],
 ['A08','Đánh giá và thí nghiệm','catalog','evaluation'],['A09','Dữ liệu và lô xử lý','catalog','data'],['A10','Nguồn tham chiếu','sources'],
 ['A11','Tri thức và thẩm duyệt','releases','KN'],['A12','Phiên bản và phát hành','releases'],
 ['A13','Phản hồi và rà soát','feedback'],['A14','Chính sách mô phỏng','catalog','policy'],
 ['A15','Tích hợp MFI và API','catalog','integration'],['A16','Nhật ký thao tác','audit'],['A17','Cài đặt và riêng tư','session']
].map(([code,title,section,kind])=>({code,title,section,kind}))
export const screen=(code:string)=>screens.find(s=>s.code===code)??screens[0]
export function adminPage(raw:unknown):Page{
 const v=raw as Page
 if(!v||!Array.isArray(v.items)||!Number.isInteger(v.total)||v.total<0||!Number.isInteger(v.offset)||v.offset<0||
   !(v.next_offset===null||Number.isInteger(v.next_offset))||!v.snapshot_id||!Number.isFinite(Date.parse(v.as_of))||
   !v.summary||v.summary.sample_count!==v.total||!(v.summary.mean_duration_ms===null||
   typeof v.summary.mean_duration_ms==='number'&&Number.isFinite(v.summary.mean_duration_ms)&&v.summary.mean_duration_ms>=0))
   throw Error('Dữ liệu quản trị chưa hợp lệ.')
 return v
}
export async function readAdmin(token:string,query:Record<string,string|number|undefined>){
 const params=new URLSearchParams()
 for(const [k,v] of Object.entries(query))if(v!==undefined&&v!=='')params.set(k,String(v))
 return adminPage(await request('/internal/v1/admin/workspace?'+params,token))
}
export function canCompare(a:Entry,b:Entry){
 return ['split_sha256','cohort','metric_version','policy','sample_count','label_version'].every(k=>a[k]!==undefined&&a[k]===b[k])
}
export function exportCell(v:unknown){
 const text=String(v??'')
 return /^[\s\u200b-\u200f\ufeff]*[=+@-]/u.test(text)?"'"+text:text
}
export function saveJSON(value:unknown){
 const url=URL.createObjectURL(new Blob([JSON.stringify(value,null,2)],{type:'application/json'}))
 const link=document.createElement('a');link.href=url;link.download='eng01-admin-metadata.json';link.click()
 setTimeout(()=>URL.revokeObjectURL(url),0)
}

export async function collectSnapshot(page:Page,read:(query:Record<string,string|number|undefined>)=>Promise<Page>){
 const items:Entry[]=[]
 let offset:number|null=0
 while(offset!==null){
  const next=await read({...page.applied_filters as Record<string,string>,offset,snapshot_id:page.snapshot_id})
  if(next.snapshot_id!==page.snapshot_id||next.total!==page.total||next.offset!==offset)throw Error('Tập xuất đã thay đổi.')
  items.push(...next.items)
  if(next.next_offset!==null&&next.next_offset<=offset)throw Error('Phân trang không hợp lệ.')
  offset=next.next_offset
 }
 if(items.length!==page.total)throw Error('Bản xuất chưa đủ dữ liệu.')
 return {...page,items,offset:0,next_offset:null}
}

export function allowedScreens(person:Entry){
 const grants=Array.isArray(person.grants)?person.grants as string[]:[]
 if(person.role==='CASE_REVIEWER')return screens.filter(s=>['A13','A17'].includes(s.code))
 return screens.filter(s=>s.code==='A17'||(['A10','A11','A12'].includes(s.code)
   ?grants.some(g=>['KN_PREPARE','KN_REVIEW','RELEASE_ADMIN'].includes(g)):grants.includes('OPS_READ')))
}
