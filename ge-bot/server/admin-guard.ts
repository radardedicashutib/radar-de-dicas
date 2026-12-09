// Server-only guard. Caller must supply a trusted Supabase Auth getUser adapter.
export async function authorizeDiagnostic(req:Request, getUser:(token:string)=>Promise<{id:string}|null>){
 if(req.method!=='POST')return {allowed:false,status:405};
 const adminId=Deno.env.get('GE_BOT_ADMIN_USER_ID');
 if(!adminId)return {allowed:false,status:503};
 const match=req.headers.get('Authorization')?.match(/^Bearer ([^\s]+)$/i);
 if(!match)return {allowed:false,status:401};
 try{
 const user=await getUser(match[1]);
 if(!user)return {allowed:false,status:401};
 if(user.id!==adminId)return {allowed:false,status:403};
 return {allowed:true,status:200};
 }catch{return {allowed:false,status:401};}
}
