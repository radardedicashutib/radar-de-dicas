import {generateShopeeLink} from './shopee-generate-link.ts';
import {inspectLinkSchema} from './shopee-link-schema.ts';
import {authorizeDiagnostic} from './admin-guard.ts';
import {probeShopee} from './shopee-capability.ts';
// Deployment adapter must provide trusted server-side Auth verification.
export function createDiagnosticHandler(getUser:(token:string)=>Promise<{id:string}|null>){
 return async (req:Request)=>{
 const reply=(status:number,data:unknown)=>Response.json(data,{status,headers:{'Cache-Control':'no-store'}});
 const auth=await authorizeDiagnostic(req,getUser);
 if(!auth.allowed)return reply(auth.status,{status:'access_denied'});
 if(Deno.env.get('GE_BOT_SHOPEE_DIAGNOSTIC_ENABLED')!=='true')return reply(503,{status:'diagnostic_disabled'});
 let body;try{body=await req.json();}catch{return reply(400,{status:'invalid_body'});}
 if(body?.action==='generate_link')return reply(200,await generateShopeeLink(body.originUrl,body.subId));
 if(body?.action==='link_schema')return reply(200,await inspectLinkSchema());
 const period=body?.period??'7';if(!['today','yesterday','7','15','30'].includes(period))return reply(400,{status:'invalid_period'});
 return reply(200,await probeShopee(period));
 };
}
