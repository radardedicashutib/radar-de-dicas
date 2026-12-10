import {probeMetaAds,readMetaCampaigns,probeMetaManagement,createPausedCampaign,createPausedAdSet,readMetaPages} from './meta-read.ts';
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
 if(body?.action==='meta_pages')return reply(200,await readMetaPages());
 if(body?.action==='meta_create_adset')return reply(200,await createPausedAdSet(body));
 if(body?.action==='meta_create_paused')return reply(200,await createPausedCampaign(body.account,body.name,body.confirmed));
 if(body?.action==='meta_management_check')return reply(200,await probeMetaManagement());
 if(body?.action==='meta_campaigns')return reply(200,await readMetaCampaigns(body.account,body.period));
 if(body?.action==='meta_accounts')return reply(200,await probeMetaAds());
 if(body?.action==='generate_link'){
 const result=await generateShopeeLink(body.originUrl,body.subId);
 if(result.status!=='link_generated')return reply(200,result);
 const userId=Deno.env.get('GE_BOT_ADMIN_USER_ID'),url=Deno.env.get('SUPABASE_URL'),key=Deno.env.get('SUPABASE_SERVICE_ROLE_KEY');
 if(!userId||!url||!key)return reply(200,{...result,historySaved:false,historyStatus:'configuration_missing'});
 try{
 const saved=await fetch(new URL('/rest/v1/ge_bot_campaign_links',url),{method:'POST',headers:{apikey:key,Authorization:'Bearer '+key,'Content-Type':'application/json',Prefer:'return=minimal'},body:JSON.stringify({user_id:userId,sub_id:result.subId,origin_url:body.originUrl,short_link:result.shortLink}),signal:AbortSignal.timeout(10000)});
 return reply(200,{...result,historySaved:saved.ok,historyStatus:saved.ok?'saved':saved.status===409?'duplicate_subid':'save_failed'});
 }catch{return reply(200,{...result,historySaved:false,historyStatus:'save_failed'});}
 }
 if(body?.action==='link_schema')return reply(200,await inspectLinkSchema());
 const period=body?.period??'7';if(!['today','yesterday','7','15','30'].includes(period))return reply(400,{status:'invalid_period'});
 return reply(200,await probeShopee(period));
 };
}
