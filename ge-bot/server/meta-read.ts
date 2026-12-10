// Server-only capability probe; never return credentials.
export async function probeMetaAds(){
 const token=Deno.env.get('GE_BOT_META_READ_TOKEN')?.trim();
 if(!token)return {status:'authorization_required',permissionVerified:false};
 if(!/^[A-Za-z0-9_-]+$/.test(token))return {status:'token_format_invalid',permissionVerified:false};
 try{
 const url=new URL('https://graph.facebook.com/v27.0/me/adaccounts');
 url.searchParams.set('fields','id,name,currency,account_status');
 url.searchParams.set('limit','100');
 const response=await fetch(url,{headers:{Authorization:'Bearer '+token},signal:AbortSignal.timeout(10000)});
 let data;try{data=await response.json();}catch{return {status:'meta_non_json_http_'+response.status,permissionVerified:false};}
 if(!response.ok||data.error)return {status:'meta_http_'+response.status+'_code_'+(Number.isInteger(data.error?.code)?data.error.code:'unknown'),permissionVerified:false};
 if(!Array.isArray(data.data))return {status:'unexpected_response',permissionVerified:false};
 return {status:'accounts_retrieved',permissionVerified:true,accounts:data.data.map((a:{id:string,name:string,currency:string,account_status:number})=>({id:a.id,name:a.name,currency:a.currency,accountStatus:a.account_status})),hasMore:Boolean(data.paging?.next)};
 }catch(e){return {status:e instanceof Error&&['TimeoutError','AbortError'].includes(e.name)?'meta_timeout':'meta_network_error',permissionVerified:false};}
}

export async function readMetaCampaigns(account:unknown,period:unknown){
 if(typeof account!=='string'||!/^act_\d{5,30}$/.test(account)||!['last_7d','last_30d','yesterday'].includes(String(period)))return {status:'invalid_parameters'};
 const accounts=await probeMetaAds();
 if(accounts.status!=='accounts_retrieved')return {status:accounts.status};
 const selected=accounts.accounts?.find(a=>a.id===account);
 if(!selected)return {status:'account_not_authorized'};
 const token=Deno.env.get('GE_BOT_META_READ_TOKEN')?.trim();
 const url=new URL('https://graph.facebook.com/v27.0/'+account+'/insights');
 for(const [k,v] of Object.entries({level:'campaign',fields:'campaign_id,campaign_name,spend,impressions,clicks,inline_link_clicks,date_start,date_stop',date_preset:String(period),limit:'100'}))url.searchParams.set(k,v);
 try{
 const res=await fetch(url,{headers:{Authorization:'Bearer '+token},signal:AbortSignal.timeout(10000)});
 let data;try{data=await res.json();}catch{return {status:'meta_non_json_http_'+res.status};}
 if(!res.ok||data.error||!Array.isArray(data.data))return {status:'provider_denied'};
 const num=(v:unknown)=>typeof v==='string'&&v.trim()!==''&&Number.isFinite(Number(v))&&Number(v)>=0?Number(v):null;
 const campaigns=data.data.map((c:Record<string,unknown>)=>({id:String(c.campaign_id??''),name:String(c.campaign_name??''),spend:num(c.spend),impressions:num(c.impressions),clicks:num(c.clicks),linkClicks:num(c.inline_link_clicks),start:c.date_start,end:c.date_stop}));
 return {status:'campaigns_retrieved',currency:selected.currency,campaigns,hasMore:Boolean(data.paging?.next)};
 }catch(e){return {status:e instanceof Error&&['TimeoutError','AbortError'].includes(e.name)?'meta_timeout':'meta_network_error'};}
}

export async function probeMetaManagement(){
 const token=Deno.env.get('GE_BOT_META_MANAGEMENT_TOKEN')?.trim();if(!token||! /^[A-Za-z0-9_-]+$/.test(token))return {status:'management_token_missing_or_invalid',permissionVerified:false};
 try{const res=await fetch('https://graph.facebook.com/v27.0/me/permissions',{headers:{Authorization:'Bearer '+token},signal:AbortSignal.timeout(10000)});const data=await res.json();if(!res.ok||!Array.isArray(data.data))return {status:'management_provider_denied',permissionVerified:false};const granted=data.data.some((p:{permission:string,status:string})=>p.permission==='ads_management'&&p.status==='granted');return {status:granted?'management_authorized':'management_not_granted',permissionVerified:granted};}catch{return {status:'management_probe_failed',permissionVerified:false};}
}

export async function createPausedCampaign(account:unknown,name:unknown,confirmed:unknown){
 if(confirmed!==true||typeof account!=='string'||!/^act_\d{5,30}$/.test(account)||typeof name!=='string'||name.trim().length<3||name.length>120)return {status:'invalid_parameters'};
 const permission=await probeMetaManagement();if(!permission.permissionVerified)return {status:permission.status};
 const accounts=await probeMetaAds();if(!accounts.accounts?.some(a=>a.id===account&&a.currency==='BRL'&&a.accountStatus===1))return {status:'account_not_authorized'};
 const token=Deno.env.get('GE_BOT_META_MANAGEMENT_TOKEN')?.trim();
 try{const res=await fetch('https://graph.facebook.com/v27.0/'+account+'/campaigns',{method:'POST',headers:{Authorization:'Bearer '+token,'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({name:name.trim(),objective:'OUTCOME_TRAFFIC',status:'PAUSED',special_ad_categories:'[]',is_adset_budget_sharing_enabled:'0'}),signal:AbortSignal.timeout(15000)});const data=await res.json();if(!res.ok||data.error)return {status:'meta_creation_denied',code:data.error?.code??null,subcode:data.error?.error_subcode??null};if(typeof data.id!=='string'||!/^\d+$/.test(data.id))return {status:'creation_unconfirmed_do_not_retry'};return {status:'campaign_created_paused',id:data.id};}catch{return {status:'creation_unconfirmed_do_not_retry'};}
}

export async function createPausedAdSet(body:Record<string,unknown>){
 const id=body.campaign, min=Number(body.min), max=Number(body.max), budget=Number(body.budget), days=Number(body.days);
 if(body.confirmed!==true||typeof id!=='string'||!/^\d{5,30}$/.test(id)||!Number.isInteger(min)||!Number.isInteger(max)||min<18||max>65||min>max||budget!==30||days!==3)return {status:'invalid_parameters'};
 const permission=await probeMetaManagement();if(!permission.permissionVerified)return {status:permission.status};
 const token=Deno.env.get('GE_BOT_META_MANAGEMENT_TOKEN')?.trim();const headers={Authorization:'Bearer '+token};
 const base='https://graph.facebook.com/v27.0/';
 try{
 const cr=await fetch(base+id+'?fields=id,account_id,status,effective_status,objective',{headers,signal:AbortSignal.timeout(10000)});const c=await cr.json();
 if(!cr.ok||c.id!==id||c.status!=='PAUSED'||c.effective_status!=='PAUSED'||c.objective!=='OUTCOME_TRAFFIC'||!/^\d+$/.test(String(c.account_id)))return {status:'campaign_not_verified_paused'};
 const account='act_'+c.account_id;const ar=await fetch(base+account+'?fields=id,currency,account_status',{headers,signal:AbortSignal.timeout(10000)});const a=await ar.json();if(!ar.ok||a.error)return {status:'management_account_check_denied',code:a.error?.code??null};if(a.id!==account||a.currency!=='BRL'||Number(a.account_status)!==1)return {status:'management_account_not_eligible'};
 const existing=await fetch(base+id+'/adsets?fields=id,name,status&limit=1',{headers,signal:AbortSignal.timeout(10000)});const ex=await existing.json();if(!existing.ok||!Array.isArray(ex.data))return {status:'existing_check_failed'};if(ex.data.length||ex.paging?.next)return {status:'adset_already_exists',id:ex.data[0]?.id};
 const start=new Date(Date.now()+3600000),end=new Date(start.getTime()+days*86400000);
 const params=new URLSearchParams({name:'GE - Teste de tráfego 3 dias',campaign_id:id,status:'PAUSED',lifetime_budget:'3000',start_time:start.toISOString(),end_time:end.toISOString(),billing_event:'IMPRESSIONS',optimization_goal:'LINK_CLICKS',bid_strategy:'LOWEST_COST_WITHOUT_CAP',destination_type:'WEBSITE',targeting:JSON.stringify({geo_locations:{countries:['BR']},age_min:min,age_max:max,publisher_platforms:['facebook','instagram'],targeting_automation:{advantage_audience:0}})});
 const res=await fetch(base+account+'/adsets',{method:'POST',headers:{...headers,'Content-Type':'application/x-www-form-urlencoded'},body:params,signal:AbortSignal.timeout(15000)});const d=await res.json();if(!res.ok||d.error)return {status:'meta_adset_denied',code:d.error?.code??null,subcode:d.error?.error_subcode??null};if(typeof d.id!=='string'||!/^\d+$/.test(d.id))return {status:'creation_unconfirmed_do_not_retry'};
 const vr=await fetch(base+d.id+'?fields=id,status,effective_status,lifetime_budget,start_time,end_time',{headers,signal:AbortSignal.timeout(10000)});const v=await vr.json();return {status:vr.ok&&v.status==='PAUSED'?'adset_created_paused':'adset_created_verify_manually',id:d.id,start:start.toISOString(),end:end.toISOString()};
 }catch{return {status:'creation_unconfirmed_do_not_retry'};}
}

export async function readMetaPages(){
 const token=Deno.env.get('GE_BOT_META_MANAGEMENT_TOKEN')?.trim();
 if(!token||!/^[A-Za-z0-9_-]+$/.test(token))return {status:'management_token_missing_or_invalid'};
 try{
 const url=new URL('https://graph.facebook.com/v27.0/me/accounts');
 url.searchParams.set('fields','id,name,tasks');
 url.searchParams.set('limit','100');
 const res=await fetch(url,{headers:{Authorization:'Bearer '+token},signal:AbortSignal.timeout(10000)});
 const data=await res.json();
 if(!res.ok||data.error||!Array.isArray(data.data))return {status:'pages_provider_denied',code:data.error?.code??null};
 const pages=data.data.filter((p:any)=>typeof p.id==='string'&&/^\d+$/.test(p.id)&&Array.isArray(p.tasks)&&p.tasks.includes('ADVERTISE')).map((p:any)=>({id:p.id,name:String(p.name??''),canAdvertise:true}));
 return {status:'pages_retrieved',pages,hasMore:Boolean(data.paging?.next)};
 }catch{return {status:'pages_probe_failed'};}
}
