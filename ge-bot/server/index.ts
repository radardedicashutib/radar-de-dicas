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
Deno.serve(handler);
