// Server-only capability probe; never return credentials.
export async function probeMetaAds(){
 const token=Deno.env.get('GE_BOT_META_READ_TOKEN');
 if(!token)return {status:'authorization_required',permissionVerified:false};
 try{
 const url=new URL('https://graph.facebook.com/v27.0/me/adaccounts');
 url.searchParams.set('fields','id,name,currency,account_status');
 url.searchParams.set('limit','100');
 const response=await fetch(url,{headers:{Authorization:'Bearer '+token},signal:AbortSignal.timeout(10000)});
 const data=await response.json();
 if(!response.ok||data.error)return {status:'provider_denied',permissionVerified:false};
 if(!Array.isArray(data.data))return {status:'unexpected_response',permissionVerified:false};
 return {status:'accounts_retrieved',permissionVerified:true,accounts:data.data.map((a:{id:string,name:string,currency:string,account_status:number})=>({id:a.id,name:a.name,currency:a.currency,accountStatus:a.account_status})),hasMore:Boolean(data.paging?.next)};
 }catch{return {status:'provider_unavailable',permissionVerified:false};}
}
