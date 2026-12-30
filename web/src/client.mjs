import {createClient} from '@supabase/supabase-js';
export const db=createClient('https://uiruzglzulgxnmpvszre.supabase.co','sb_publishable_MoIFz1xLjEPOwSUu_BVFew_GppJz8g4');
export const emptyRecords=()=>({knowledge:[],lessons:[],assessments:[],tasks:[],events:[]});
export async function loadRecords(id){
 const keys=['knowledge','lessons','assessments','tasks','events'];
 const responses=await Promise.all(keys.map(k=>db.from('agent_'+k).select('*').eq('agent_id',id).order('created_at',{ascending:false}).limit(100)));
 for(const r of responses)if(r.error)throw r.error;
 return Object.fromEntries(keys.map((k,i)=>[k,responses[i].data]));
}
export function downloadJSON(data,name){const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
