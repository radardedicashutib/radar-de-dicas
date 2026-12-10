// Admin-only bounded pagination test; never expose cursor or order identifiers.
export async function probeShopee(){
 const appId=Deno.env.get('SHOPEE_APP_ID'),secret=Deno.env.get('SHOPEE_APP_SECRET');
 if(!appId||!secret)return {status:'missing_credentials'};
 const end=Math.floor(Date.now()/1000),start=end-7*86400;
 const sample=[];let cursor='',pages=0,more=true,stopReason='page_limit';const seen=new Set<string>();
 try{
 for(let i=0;i<3;i++){
 const args='purchaseTimeStart:'+start+', purchaseTimeEnd:'+end+', limit:20'+(cursor?', scrollId:'+JSON.stringify(cursor):'');
 const payload=JSON.stringify({query:'query { conversionReport('+args+') { nodes { conversionStatus netCommission grossCommission estimatedTotalCommission totalCommission utmContent } pageInfo { page limit hasNextPage scrollId } } }'});
 const timestamp=Math.floor(Date.now()/1000);
 const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(appId+timestamp+payload+secret));
 const signature=Array.from(new Uint8Array(hash),b=>b.toString(16).padStart(2,'0')).join('');
 const res=await fetch('https://open-api.affiliate.shopee.com.br/graphql',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'SHA256 Credential='+appId+', Timestamp='+timestamp+', Signature='+signature},body:payload,signal:AbortSignal.timeout(10000)});
 if(!res.ok){stopReason='http_'+res.status;break;}
 const body=await res.json();if(body.errors?.length){stopReason='query_rejected';break;}
 const report=body.data?.conversionReport;if(!Array.isArray(report?.nodes)){stopReason='unexpected_format';break;}
 pages++;sample.push(...report.nodes.map(n=>({conversionStatus:n.conversionStatus,netCommission:n.netCommission,grossCommission:n.grossCommission,estimatedTotalCommission:n.estimatedTotalCommission,totalCommission:n.totalCommission,trackingPresent:typeof n.utmContent==='string'&&n.utmContent.length>0})));
 if(report.pageInfo?.hasNextPage===false){more=false;stopReason='last_page';break;}
 const next=report.pageInfo?.scrollId;if(typeof next!=='string'||!next||seen.has(next)){stopReason='cursor_missing_or_repeated';break;}seen.add(next);cursor=next;
 }
 }catch{stopReason='request_failed';}
 if(!pages)return {status:stopReason};
 return {status:'financial_sample',days:7,sampleCount:sample.length,requestedLimit:20,completeReport:false,pagination:{page:pages,limit:20,possiblyMore:more,stopReason},sample};
}
