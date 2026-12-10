// Server-only diagnostic. Not deployed; invoke only from an authorized admin endpoint.
// GraphQL introspection can be disabled by the provider; absence is not proof of denial.
export async function probeShopee(){
 const appId=Deno.env.get('SHOPEE_APP_ID'),secret=Deno.env.get('SHOPEE_APP_SECRET');
 if(!appId||!secret)return {status:'missing_credentials'};
 const payload=JSON.stringify({query:'query { __schema { queryType { fields { name args { name type { kind name ofType { kind name ofType { kind name } } } } type { kind name ofType { kind name } } } } mutationType { fields { name } } } }'});
 const timestamp=Math.floor(Date.now()/1000);
 const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(appId+timestamp+payload+secret));
 const signature=Array.from(new Uint8Array(hash),b=>b.toString(16).padStart(2,'0')).join('');
 try{
 const res=await fetch('https://open-api.affiliate.shopee.com.br/graphql',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'SHA256 Credential='+appId+', Timestamp='+timestamp+', Signature='+signature},body:payload,signal:AbortSignal.timeout(15000)});
 if(!res.ok)return {status:'http_error',httpStatus:res.status};
 const body=await res.json();
 const schema=body?.data?.__schema;
 if(!schema||body.errors?.length)return {status:'schema_unavailable'};
 const fields=[...(schema.queryType?.fields??[]),...(schema.mutationType?.fields??[])].map(f=>f.name);
 return {status:'schema_visible',conversionReport:fields.includes('conversionReport'),generateShortLink:fields.includes('generateShortLink'),permissionVerified:false,conversionReportSchema:(schema.queryType?.fields??[]).filter(f=>f.name==='conversionReport').map(f=>({args:f.args,type:f.type}))};
 }catch{return {status:'request_failed'};}
}
