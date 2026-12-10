// Server-only diagnostic. Not deployed; invoke only from an authorized admin endpoint.
// GraphQL introspection can be disabled by the provider; absence is not proof of denial.
export async function probeShopee(){
 const appId=Deno.env.get('SHOPEE_APP_ID'),secret=Deno.env.get('SHOPEE_APP_SECRET');
 if(!appId||!secret)return {status:'missing_credentials'};
 const end=Math.floor(Date.now()/1000),start=end-7*86400;
 const payload=JSON.stringify({query:'query { report: __type(name:"ConversionReport") { fields { name type { kind name ofType { kind name ofType { kind name } } } } } page: __type(name:"PageInfo") { fields { name type { kind name ofType { kind name } } } } }'});
 const timestamp=Math.floor(Date.now()/1000);
 const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(appId+timestamp+payload+secret));
 const signature=Array.from(new Uint8Array(hash),b=>b.toString(16).padStart(2,'0')).join('');
 try{
 const res=await fetch('https://open-api.affiliate.shopee.com.br/graphql',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'SHA256 Credential='+appId+', Timestamp='+timestamp+', Signature='+signature},body:payload,signal:AbortSignal.timeout(15000)});
 if(!res.ok)return {status:'http_error',httpStatus:res.status};
 const body=await res.json();
 if(body.errors?.length)return {status:'report_query_rejected',permissionVerified:false,errorCodes:body.errors.map(e=>String(e.extensions?.code??'unknown').slice(0,80))};
 const fields=body.data?.report?.fields;
 if(!Array.isArray(fields))return {status:'report_fields_unavailable'};
 const unwrap=t=>t?.name??(t?.ofType?unwrap(t.ofType):null);
 return {status:'report_fields_visible',fields:fields.map(f=>f.name+': '+unwrap(f.type)),pagination:(body.data?.page?.fields??[]).map(f=>f.name+': '+unwrap(f.type))};
 }catch{return {status:'request_failed'};}
}
