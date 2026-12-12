import type {StudioData} from './types';
export async function api<T=unknown>(path:string,method='GET',body?:unknown):Promise<T>{
 const res=await fetch('/api'+path,{method,headers:body!==undefined&&!(body instanceof FormData)?{'Content-Type':'application/json'}:undefined,body:body===undefined?undefined:body instanceof FormData?body:JSON.stringify(body)});
 if(!res.ok){let msg=`Eroare HTTP ${res.status}`;try{const obj=await res.json();msg=typeof obj.detail==='string'?obj.detail:Array.isArray(obj.detail)?obj.detail.map((v:{loc:unknown[];msg:string})=>`${v.loc.at(-1)}: ${v.msg}`).join('; '):msg;}catch{/* non-JSON */}throw new Error(msg);}
 return res.json() as Promise<T>;
}
export async function loadStudio():Promise<StudioData>{
 const keys=['series','seasons','episodes','characters','media','costs','jobs','integrations','dashboard'] as const;
 const values=await Promise.all(keys.map(k=>api('/'+k)));
 return Object.fromEntries(keys.map((k,i)=>[k,values[i]])) as unknown as StudioData;
}
