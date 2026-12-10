import {validateProduct} from './validator.mjs';
// The host must pass its existing authenticated Supabase client.
// Database RLS remains authoritative; this adapter never uses service keys.
export async function loadCatalog(db,{pageSize=200,maxPages=100}={}) {
 if(!Number.isInteger(pageSize)||pageSize<1||pageSize>500||!Number.isInteger(maxPages)||maxPages<1) throw new Error('Paginação inválida');
 const {data:auth,error:authError}=await db.auth.getUser();
 if(authError||!auth?.user) throw new Error('Entre novamente no Radar.');
 const rows=[];
 for(let page=0;page<maxPages;page++){
  const {data,error}=await db.from('produtos').select('id,nome,categoria,preco,comissao,vendas,ativo,link_afiliado,link_produto,shop_id,item_id,ultima_sincronizacao').eq('ativo',true).order('id').range(page*pageSize,(page+1)*pageSize-1);
  if(error) throw new Error('Não foi possível consultar o catálogo: '+error.message);
  rows.push(...(data||[]));
  if(!data||data.length<pageSize) return {products:rows.map(p=>({...p,diagnostic:validateProduct(p)})),complete:true};
 }
 return {products:rows.map(p=>({...p,diagnostic:validateProduct(p)})),complete:false};
}
export function selectCandidates(products,{minCommission=20,category='',query=''}={}){
 return products.filter(p=>p.diagnostic.eligible&&p.diagnostic.commission>=minCommission&&(!category||p.categoria===category)&&String(p.nome||'').toLocaleLowerCase('pt-BR').includes(query.toLocaleLowerCase('pt-BR'))).sort((a,b)=>b.diagnostic.partialScore-a.diagnostic.partialScore||b.diagnostic.commission-a.diagnostic.commission);
}
