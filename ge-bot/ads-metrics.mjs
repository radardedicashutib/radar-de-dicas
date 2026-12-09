// Internal metrics model. Provider authentication and ingestion remain pending.
export function campaignMetrics({spend,impressions,linkClicks,currency}){
 if(currency!=='BRL')throw new Error('Moeda não suportada');
 if(![spend,impressions,linkClicks].every(v=>typeof v==='number'&&Number.isFinite(v)&&v>=0)||!Number.isInteger(impressions)||!Number.isInteger(linkClicks))throw new Error('Indicadores inválidos');
 return {spend,impressions,linkClicks,currency,cpc:linkClicks?spend/linkClicks:null,ctr:impressions?100*linkClicks/impressions:null,cpm:impressions?1000*spend/impressions:null,mode:'read_only'};
}
