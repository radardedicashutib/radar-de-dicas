// Server-only; invoke exclusively after administrator authorization.
export async function generateShopeeLink(originUrl:unknown,subId:unknown){
 if(typeof originUrl!=='string'||originUrl.length>2048||typeof subId!=='string'||!/^[a-zA-Z0-9]{1,40}$/.test(subId))return {status:'invalid_input'};
 let url:URL;try{url=new URL(originUrl);}catch{return {status:'invalid_url'};}
 if(url.protocol!=='https:'||!['shopee.com.br','www.shopee.com.br'].includes(url.hostname)||url.username||url.password||url.port)return {status:'invalid_url'};
 const appId=Deno.env.get('SHOPEE_APP_ID'),secret=Deno.env.get('SHOPEE_APP_SECRET');
 if(!appId||!secret)return {status:'missing_credentials'};
 const payload=JSON.stringify({query:'mutation Generate($input: ShortLinkInput!) { generateShortLink(input:$input) { shortLink longLink } }',variables:{input:{originUrl:url.href,subIds:[subId]}}});
 const timestamp=Math.floor(Date.now()/1000);
 const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(appId+timestamp+payload+secret));
 const signature=Array.from(new Uint8Array(hash),b=>b.toString(16).padStart(2,'0')).join('');
 try{
 const res=await fetch('https://open-api.affiliate.shopee.com.br/graphql',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'SHA256 Credential='+appId+', Timestamp='+timestamp+', Signature='+signature},body:payload,signal:AbortSignal.timeout(10000)});
 if(!res.ok)return {status:'http_error',httpStatus:res.status};
 const body=await res.json();
 if(body.errors?.length)return {status:'generation_rejected'};
 const link=body.data?.generateShortLink;
 if(typeof link?.shortLink!=='string'||typeof link?.longLink!=='string')return {status:'unexpected_format'};
 for(const value of [link.shortLink,link.longLink]){const u=new URL(value);if(u.protocol!=='https:'||!(u.hostname==='shopee.com.br'||u.hostname.endsWith('.shopee.com.br')||u.hostname==='shope.ee'||u.hostname.endsWith('.shope.ee'))||u.username||u.password)return {status:'unexpected_link_host'};}
 return {status:'link_generated',permissionVerified:true,subId,shortLink:link.shortLink,longLink:link.longLink};
 }catch{return {status:'request_failed'};}
}
