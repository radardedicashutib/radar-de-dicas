// Server-only diagnostic; does not generate links or modify account data.
export async function inspectLinkSchema(){
 const appId=Deno.env.get('SHOPEE_APP_ID'),secret=Deno.env.get('SHOPEE_APP_SECRET');
 if(!appId||!secret)return {status:'missing_credentials'};
 const payload=JSON.stringify({query:'query { __schema { mutationType { fields { name args { name type { kind name ofType { kind name ofType { kind name } } } } type { kind name ofType { kind name } } } } } }'});
 const timestamp=Math.floor(Date.now()/1000);
 const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(appId+timestamp+payload+secret));
 const signature=Array.from(new Uint8Array(hash),b=>b.toString(16).padStart(2,'0')).join('');
 try{
 const res=await fetch('https://open-api.affiliate.shopee.com.br/graphql',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'SHA256 Credential='+appId+', Timestamp='+timestamp+', Signature='+signature},body:payload,signal:AbortSignal.timeout(10000)});
 if(!res.ok)return {status:'http_error',httpStatus:res.status};
 const body=await res.json();
 if(body.errors?.length)return {status:'schema_query_rejected'};
 const fields=body.data?.__schema?.mutationType?.fields;
 if(!Array.isArray(fields))return {status:'schema_unavailable'};
 const field=fields.find(f=>f.name==='generateShortLink');
 return {status:field?'link_schema_visible':'link_schema_not_found',field:field??null,permissionVerified:false};
 }catch{return {status:'request_failed'};}
}
