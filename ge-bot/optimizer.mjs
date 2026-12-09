// Advisory only. No API writes or budget changes.
export function recommend({spend,approved,pending,unknown,windowClosed,dataVerified=false,spendLimit,clicks,minClicks=100}){
 const result=(action,reason)=>({action,reason,automatic:false});
 if(![spend,approved,pending,unknown,spendLimit,clicks,minClicks].every(v=>typeof v==='number'&&Number.isFinite(v)&&v>=0)||spendLimit<=0||minClicks<=0)return result('review','Configuração ou indicadores incompletos.');
 if(spend>=spendLimit)return result('consider_pause','Limite de investimento atingido; revisar imediatamente.');
 if(!dataVerified||unknown>0)return result('review','Dados não conciliados.');
 if(!windowClosed||pending>0)return result('monitor','Atribuição ou aprovação ainda pendente.');
 if(clicks<minClicks||spend===0)return result('monitor','Amostra insuficiente.');
 const margin=approved-spend;
 if(margin<0)return result('consider_reduce','Comissões aprovadas abaixo do gasto.');
 if(margin/spend>=0.3)return result('consider_scale','Retorno positivo antes de outras despesas; revisar custos e risco.');
 return result('monitor','Retorno limitado; acompanhar.');
}
