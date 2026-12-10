// Normalized internal model, not a claim about Shopee API response fields.
// Only verified provider adapters may populate these records.
export function reconcileCampaign({subId,spend,conversions,clickWindowEnd,now=Date.now()}) {
 if(typeof subId!=='string'||!subId||!Number.isFinite(spend)||spend<0||!Array.isArray(conversions)) throw new Error('Dados inválidos');
 const latest=new Map();
 for(const c of conversions){
  if(c.subId!==subId||!c.id)continue;
  const updated=Date.parse(c.updatedAt);
  if(!Number.isFinite(updated))throw new Error('Conversão sem data válida');
  const prev=latest.get(c.id);
  if(!prev||updated>Date.parse(prev.updatedAt))latest.set(c.id,c);
 }
 const totals={approved:0,pending:0,cancelled:0,unknown:0};
 for(const c of latest.values()){
  if(!Number.isFinite(c.commission)||c.commission<0)throw new Error('Comissão inválida');
  const status=['approved','pending','cancelled'].includes(c.status)?c.status:'unknown';
  totals[status]+=c.commission;
 }
 const end=Date.parse(clickWindowEnd);
 const windowClosed=Number.isFinite(end)&&now>=end;
 return {subId,spend,...totals,approvedNetBeforeOtherCosts:totals.approved-spend,windowClosed,
 decision:'manual_review',automaticOptimization:false};
}

// Internal tracking identifiers; not a Shopee link generator.
export function campaignSubId(channel, campaign, variant='01') {
 const channels=['meta','whatsapp','instagram','facebook','organic'];
 if(!channels.includes(channel))throw new Error('Canal inválido');
 const slug=String(campaign).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,'').slice(0,24);
 if(!slug||!/^\d{2,4}$/.test(variant))throw new Error('Campanha ou variante inválida');
 return 'ge'+channel+slug+variant;
}
