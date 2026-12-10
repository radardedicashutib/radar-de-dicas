// Server-only diagnostic; invoke only from an authorized admin endpoint.
// GraphQL introspection can be disabled by the provider; absence is not proof of denial.
export async function probeShopee(){
 const appId=Deno.env.get('SHOPEE_APP_ID'),secret=Deno.env.get('SHOPEE_APP_SECRET');
 if(!appId||!secret)return {status:'missing_credentials'};
 const end=Math.floor(Date.now()/1000),start=end-7*86400;
 const payload=JSON.stringify({query:'query { paginationSchema: __type(name:"PageInfo") { fields { name } } querySchema: __schema { queryType { fields { name args { name } } } } conversionReport(purchaseTimeStart:'+start+', purchaseTimeEnd:'+end+', limit:20) { nodes { conversionStatus netCommission grossCommission estimatedTotalCommission totalCommission utmContent } pageInfo { page limit __typename } } }'});
 const timestamp=Math.floor(Date.now()/1000);
 const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(appId+timestamp+payload+secret));
 const signature=Array.from(new Uint8Array(hash),b=>b.toString(16).padStart(2,'0')).join('');
 try{
 const res=await fetch('https://open-api.affiliate.shopee.com.br/graphql',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'SHA256 Credential='+appId+', Timestamp='+timestamp+', Signature='+signature},body:payload,signal:AbortSignal.timeout(15000)});
 if(!res.ok)return {status:'http_error',httpStatus:res.status};
 const body=await res.json();
 if(body.errors?.length)return {status:'report_query_rejected',permissionVerified:false,errorCodes:body.errors.map(e=>String(e.extensions?.code??'unknown').slice(0,80))};
 const report=body.data?.conversionReport;
 if(!Array.isArray(report?.nodes))return {status:'unexpected_report_format'};
 return {status:'financial_sample',days:7,sampleCount:report.nodes.length,requestedLimit:20,completeReport:false,pagination:{page:report.pageInfo?.page??null,limit:report.pageInfo?.limit??null,possiblyMore:report.nodes.length>=20,availableFields:(body.data?.paginationSchema?.fields??[]).map(f=>f.name),availableArguments:(body.data?.querySchema?.queryType?.fields??[]).find(f=>f.name==='conversionReport')?.args?.map(a=>a.name)??[]},sample:report.nodes.map(n=>({conversionStatus:n.conversionStatus,netCommission:n.netCommission,grossCommission:n.grossCommission,estimatedTotalCommission:n.estimatedTotalCommission,totalCommission:n.totalCommission,trackingPresent:typeof n.utmContent==='string'&&n.utmContent.length>0}))};
 }catch{return {status:'request_failed'};}
}
