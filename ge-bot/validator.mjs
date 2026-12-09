// Pure calculation module; no writes, ad actions or external calls.
export function validateProduct(p, now = Date.now()) {
  const positive = v => v != null && v !== '' && Number.isFinite(Number(v)) && Number(v)>0;
  const commission = positive(p.comissao) ? Number(p.comissao) : null;
  const sales = positive(p.vendas) ? Number(p.vendas) : null;
  const price = positive(p.preco) ? Number(p.preco) : null;
  const age = now - Date.parse(p.ultima_sincronizacao);
  const recent = Number.isFinite(age) && age>=0 && age<=7*86400000;
  let link=false; try { link=new URL(p.link_afiliado).protocol==='https:'; } catch {}
  const missing=[];
  if(commission===null) missing.push('comissao');
  if(sales===null) missing.push('vendas');
  if(price===null) missing.push('preco');
  if(!recent) missing.push('sincronizacao');
  if(!link) missing.push('link_afiliado');
  // Partial score only: rating, price competitiveness and attributable clicks
  // are not yet verified or joined. Do not present this as a full score.
  const partialScore = commission!==null && sales!==null
    ? Math.round(30*Math.min(commission/50,1)+25*Math.min(Math.log10(1+sales)/4,1)) : null;
  return {id:p.id, eligible:p.ativo===true && missing.length===0 && commission>=20,
    missing, partialScore, scoreMax:55, fullScore:null, commission, sales, price};
}
export function simulate({commission,conversionRate,cpc,clicks=100,approvalRate=1}) {
  if(![commission,conversionRate,cpc,clicks,approvalRate].every(Number.isFinite) ||
    commission<0 || cpc<0 || clicks<0 || conversionRate<0 || conversionRate>1 || approvalRate<0 || approvalRate>1)
    throw new RangeError('Invalid simulation inputs');
  const revenue=clicks*conversionRate*commission*approvalRate;
  const spend=clicks*cpc;
  return {revenue,spend,netBeforeOtherCosts:revenue-spend,breakEvenCpc:conversionRate*commission*approvalRate};
}
