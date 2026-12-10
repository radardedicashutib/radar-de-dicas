// Server-only diagnostic; does not generate links or modify account data.
export async function inspectLinkSchema(){
 const appId=Deno.env.get('SHOPEE_APP_ID'),secret=Deno.env.get('SHOPEE_APP_SECRET');
 if(!appId||!secret)return {status:'missing_credentials'};
 const payload=JSON.stringify({query:'query { input: __type(name:"ShortLinkInput") { inputFields { name type { kind name ofType { kind name ofType { kind name ofType { kind name } } } } } } result: __type(name:"ShortLinkResult") { fields { name type { kind name ofType { kind name } } } } }'});
 const timestamp=Math.floor(Date.now()/1000);
 const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(appId+timestamp+payload+secret));
 const signature=Array.from(new Uint8Array(hash),b=>b.toString(16).padStart(2,'0')).join('');
 try{
 const res=await fetch('https://open-api.affiliate.shopee.com.br/graphql',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'SHA256 Credential='+appId+', Timestamp='+timestamp+', Signature='+signature},body:payload,signal:AbortSignal.timeout(10000)});
 if(!res.ok)return {status:'http_error',httpStatus:res.status};
 const body=await res.json();
 if(body.errors?.length)return {status:'schema_query_rejected'};
 const input=body.data?.input?.inputFields,result=body.data?.result?.fields;
 if(!Array.isArray(input)||!Array.isArray(result))return {status:'schema_unavailable'};
 return {status:'link_fields_visible',input,result,permissionVerified:false};
 }catch{return {status:'request_failed'};}
}
