import {createDiagnosticHandler} from './diagnostic-handler.ts';
const handler=createDiagnosticHandler(async token=>{
 const url=Deno.env.get('SUPABASE_URL');
 const key=Deno.env.get('SUPABASE_ANON_KEY');
 if(!url||!key)return null;
 const res=await fetch(new URL('/auth/v1/user',url),{headers:{apikey:key,Authorization:'Bearer '+token},signal:AbortSignal.timeout(10000)});
 if(!res.ok)return null;
 const user=await res.json();
 return typeof user.id==='string'?{id:user.id}:null;
});
Deno.serve(async req=>{
 const origin=req.headers.get('Origin');
 const allowed=Deno.env.get('GE_BOT_ALLOWED_ORIGIN');
 if(origin&&origin!==allowed)return new Response(null,{status:403});
 const headers=new Headers({'Vary':'Origin'});
 if(origin&&origin===allowed){
 headers.set('Access-Control-Allow-Origin',origin);
 headers.set('Access-Control-Allow-Headers','authorization, apikey, content-type, x-client-info');
 headers.set('Access-Control-Allow-Methods','POST, OPTIONS');
 }
 if(req.method==='OPTIONS')return new Response(null,{status:204,headers});
 const response=await handler(req);
 for(const [k,v] of response.headers)headers.set(k,v);
 return new Response(response.body,{status:response.status,headers});
});
