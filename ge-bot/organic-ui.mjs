// Session-only draft: no public storage of subscriber metrics.
const drafts=[];
export function renderOrganic(panel,onPrepare){
 const h=document.createElement('h3');h.textContent='Meus Produtos Validados';const note=document.createElement('p');note.textContent='Candidatos à validação. Dados informados manualmente; rascunhos desta sessão, ainda sem armazenamento permanente.';panel.append(h,note);
 const form=document.createElement('form'), fields=[['name','Produto','text',true],['views','Visualizações orgânicas','number',true],['sales','Vendas confirmadas','number',false],['commission','Comissão por venda (R$)','number',false],['video','Link do vídeo','url',false],['affiliate','Link de afiliado','url',false]];
 for(const [name,label,type,required] of fields){const l=document.createElement('label');l.textContent=label;const x=document.createElement('input');Object.assign(x,{name,type,required});if(type==='number'){x.min='0';x.step=name==='commission'?'0.01':'1'}l.append(x);form.append(l)}
 const b=document.createElement('button');b.textContent='Adicionar candidato';form.append(b);const list=document.createElement('div');panel.append(form,list);
 function draw(){list.replaceChildren();for(const p of [...drafts].sort((a,b)=>Number(b.views)-Number(a.views))){const a=document.createElement('article');const t=document.createElement('h4');t.textContent=p.name;const d=document.createElement('p');d.textContent=Number(p.views).toLocaleString('pt-BR')+' visualizações | Vendas: '+(p.sales||'não informadas')+' | Comissão: '+(p.commission||'não informada');a.append(t,d);const prepare=document.createElement('button');prepare.type='button';prepare.textContent='Preparar divulgação';prepare.onclick=()=>onPrepare?.(p);a.append(prepare);list.append(a)}}
 form.onsubmit=e=>{e.preventDefault();const p=Object.fromEntries(new FormData(form));if(!p.name.trim())return;drafts.push(p);form.reset();draw()};draw();
}
