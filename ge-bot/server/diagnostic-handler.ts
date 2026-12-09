import {authorizeDiagnostic} from './admin-guard.ts';
import {probeShopee} from './shopee-capability.ts';
// Deployment adapter must provide trusted server-side Auth verification.
export function createDiagnosticHandler(getUser:(token:string)=>Promise<{id:string}|null>){
 return async (req:Request)=>{
 const reply=(status:number,data:unknown)=>Response.json(data,{status,headers:{'Cache-Control':'no-store'}});
 const auth=await authorizeDiagnostic(req,getUser);
 if(!auth.allowed)return reply(auth.status,{status:'access_denied'});
 if(Deno.env.get('GE_BOT_SHOPEE_DIAGNOSTIC_ENABLED')!=='true')return reply(503,{status:'diagnostic_disabled'});
 return reply(200,await probeShopee());
 };
}
