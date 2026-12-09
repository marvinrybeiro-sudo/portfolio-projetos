// Protótipo B v3 — Controle de Andaimes. Tudo vem de window.DADOS (dados.js <- dados.json v2.3). Nada inventado.
// Preços de contrato por classificação: valores informados na regra (documentacao-regras.md); conferem com `preco` de linhas_tag.
(function(){
'use strict';
const D=window.DADOS, MC=D.mensal_classificacao, KP=D.kpis_mes;
const MESES=[...new Set(KP.map(r=>r.mes))].sort();
const ULT=MESES[MESES.length-1];
const NM=['jan','fev','mar','abr','mai','jun','jul','ago','set','out','nov','dez'];
const rotMes=m=>NM[+m.slice(5)-1]+'/'+m.slice(2,4);
const DIRS=['REFINARIA','PORTO','REDUÇÃO','PAE'], DIRN={REFINARIA:'Refinaria',PORTO:'Porto','REDUÇÃO':'Redução',PAE:'PAE'};
const ak=r=>r.diretoria+'|'+r.area, kDir=k=>k.slice(0,k.indexOf('|')), kAre=k=>k.slice(k.indexOf('|')+1);
const HOM=(()=>{const c={};D.dim_area.forEach(a=>{(c[a.area]=c[a.area]||new Set()).add(a.diretoria)});return new Set(Object.keys(c).filter(n=>c[n].size>1))})();
const cut=(s,n)=>s.length>n?s.slice(0,n-1)+'…':s;
const nomeArea=(k,n)=>cut(kAre(k),n)+(HOM.has(kAre(k))?' ('+DIRN[kDir(k)]+')':'');
const PERM=['RECOBRANÇA','FIXO'], NOVO=['HORA NORMAL','HORA EXTRA','NOTURNO'], MONT=[...NOVO,'AJUSTE'];
const PRECO={'HORA NORMAL':'R$ 10,00/ml','HORA EXTRA':'R$ 14,50/ml','NOTURNO':'R$ 11,20/ml','NOTURNO EX':'R$ 16,80/ml','RECOBRANÇA':'R$ 1,85/ml','FIXO':'R$ 4,60/ml','SPOT':'valor fechado','HH NORMAL AUT':'valor fechado'};
const TIPO={'HORA NORMAL':'novo','HORA EXTRA':'novo','NOTURNO':'novo','NOTURNO EX':'novo','RECOBRANÇA':'perm','FIXO':'fixo','SPOT':'out','HH NORMAL AUT':'out'};
const COR={novo:'var(--azul)',perm:'var(--perm)',fixo:'var(--fixo)',out:'var(--cinza)'};
const CLS=D.classificacoes.map(c=>c.classificacao);
const st={pag:'mensal',mes:ULT,dir:null,area:null,cls:null,tag:null,q:''};
const f1=(v,d=1)=>v.toLocaleString('pt-BR',{minimumFractionDigits:d,maximumFractionDigits:d});
const brl=v=>'R$ '+f1(v,2);
const rs=v=>v>=1e6?'R$ '+f1(v/1e6,2)+' mi':v>=1e3?'R$ '+Math.round(v/1e3).toLocaleString('pt-BR')+' mil':'R$ '+Math.round(v).toLocaleString('pt-BR');
const pct=(v,d=0)=>f1(v*100,d)+'%';
const n0=v=>Math.round(v).toLocaleString('pt-BR');
const lc=c=>c==='SPOT'?'SPOT':c.startsWith('HH')?c:c.toLowerCase();
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const fData=s=>s?s.slice(8,10)+'/'+s.slice(5,7)+'/'+s.slice(0,4):'—';
const nz=s=>String(s).toUpperCase().replace(/\s+/g,''), nz2=s=>nz(s).replace(/[^A-Z0-9ÀÁÂÃÇÉÊÍÓÔÕÚ]/g,'');

// ------------------------------------------------------------------ agregação (mensal_classificacao)
const okR=(r,ig={})=>(ig.dir||!st.dir||r.diretoria===st.dir)&&(ig.area||!st.area||ak(r)===st.area)&&(ig.cls||!st.cls||r.classificacao===st.cls);
const CACHE=new Map();
function soma(mes,ig={}){
  const key=[mes,ig.dir,ig.area,ig.cls,st.dir,st.area,st.cls].join('~'); if(CACHE.has(key))return CACHE.get(key);
  const o={tot:0,perm:0,rec:0,fix:0,novo:0,outros:0,and:0,mlm:0,ml:0};
  for(const r of MC){ if(r.mes!==mes||!okR(r,ig))continue;
    o.tot+=r.valor;o.and+=r.andaimes;o.ml+=r.ml_fisico;
    if(MONT.includes(r.grupo))o.mlm+=r.ml_fisico;
    if(r.grupo==='RECOBRANÇA'){o.rec+=r.valor}else if(r.grupo==='FIXO'){o.fix+=r.valor}else if(NOVO.includes(r.grupo))o.novo+=r.valor;else o.outros+=r.valor; }
  o.perm=o.rec+o.fix;
  // sem Área/Classificação: usa o valor exato de kpis_mes (a soma de linhas arredondadas difere em centavos)
  if(!(st.area&&!ig.area)&&!(st.cls&&!ig.cls)){const d=ig.dir?null:st.dir, k=KP.find(x=>x.mes===mes&&x.diretoria===(d||'Total'));
    if(k){o.tot=k.valor;o.perm=k.custo_permanencia;o.and=k.andaimes;o.mlm=k.ml_montado;o.ml=k.ml_fisico;}}
  CACHE.set(key,o);return o;
}
const dirVazia=()=>st.dir==='PAE';
const msgVazio=t=>dirVazia()?`<div class="vazio">PAE não teve lançamentos em 2026 (a diretoria fica no filtro, com zero). Use “Limpar”.</div>`:`<div class="vazio">${t} Use “Limpar”.</div>`;
function escopo(semCls){return [st.dir?DIRN[st.dir]:null,st.area?nomeArea(st.area,30):null,st.cls&&!semCls?lc(st.cls):null].filter(Boolean).join(' · ');}
const dica=document.getElementById('dica');
function tipAll(root){root.querySelectorAll('[data-tip]').forEach(el=>{el.addEventListener('mousemove',e=>{dica.style.display='block';dica.textContent=el.dataset.tip;dica.style.left=Math.min(e.clientX+14,innerWidth-340)+'px';dica.style.top=(e.clientY+14)+'px'});el.addEventListener('mouseleave',()=>dica.style.display='none')})}
const tp=t=>` data-tip="${esc(t)}"`;
const T=(x,y,t,o={})=>`<text x="${x}" y="${y}" font-size="${o.s||16}" fill="${o.f||'var(--texto)'}" ${o.b?'font-weight="bold"':''} ${o.a?`text-anchor="${o.a}"`:''}>${esc(t)}</text>`;
const delta=(a,b)=>b?`${a<b?'▼':'▲'} ${f1(Math.abs(a/b-1)*100)}% vs ${rotMes(MESES[MESES.indexOf(st.mes)-1])}`:'primeiro mês do ano';

// ------------------------------------------------------------------ TAGs
const TAGS=D.tags, TIDX=new Map(TAGS.map(t=>[nz(t.chave),t])), LT=D.linhas_tag.por_chave;
function achar(q){const a=nz(q),b=nz2(q); if(!a)return[];
  const ex=TIDX.get(a); const out=[];
  if(ex)out.push(ex);
  const pre=[],inc=[];
  for(const t of TAGS){ if(t===ex)continue; const c=nz(t.chave),c2=nz2(t.chave); if(c.startsWith(a)||(b&&c2.startsWith(b)))pre.push(t);else if(c.includes(a)||(b&&c2.includes(b)))inc.push(t);}
  const o=(x,y)=>y.valor_ano-x.valor_ano; return out.concat(pre.sort(o),inc.sort(o));
}
function tagsFiltradas(){ // TAGs que aparecem no recorte atual (Diretoria / Área / Classificação); valor = total da TAG
  return TAGS.filter(t=>t.chave!=='(SEM TAG)'&&(!st.dir||t.diretorias.includes(st.dir))&&(!st.area||t.areas.some(a=>a.diretoria+'|'+a.area===st.area))&&(!st.cls||(t.valor_por_classificacao[st.cls]||0)>0))
    .map(t=>({t,v:st.cls?t.valor_por_classificacao[st.cls]:t.valor_ano})).sort((a,b)=>b.v-a.v);
}

// ------------------------------------------------------------------ estrutura
function topo(){
  const ab=[['mensal','Visão mensal'],['classif','Classificação'],['perm','Permanência'],['areas','Áreas'],['tag','TAG'],['doc','Documentação']];
  return `<div class="topo"><div class="marca"><img src="img/empresax-assinatura-cor-456.png" alt="EMPRESAX"><span><b>Controle de</b>Andaimes</span></div>
  <nav class="abas">${ab.map(([k,t])=>`<button class="aba" data-pag="${k}" ${st.pag===k?'aria-current="page"':''}>${t}</button>`).join('')}</nav></div>`;
}
function filtros(){
  const ativo=st.dir||st.area||st.cls||st.tag||st.q||st.mes!==ULT;
  const areas=DIRS.map(d=>{const l=D.dim_area.filter(a=>a.diretoria===d).sort((x,y)=>x.area.localeCompare(y.area,'pt'));
    if(st.dir&&st.dir!==d)return '';
    return `<optgroup label="${d}">${l.length?l.map(a=>{const k=d+'|'+a.area;return `<option value="${esc(k)}" ${st.area===k?'selected':''}>${esc(cut(a.area,26))}</option>`}).join(''):'<option disabled>sem lançamentos em 2026</option>'}</optgroup>`}).join('');
  return `<div class="filtros">
   <div class="grp" role="group" aria-label="Mês"><span class="rot">Mês</span>${MESES.map(m=>`<button class="pilula mes" data-mes="${m}" aria-pressed="${st.mes===m}" aria-label="${rotMes(m)}" title="${rotMes(m)}">${NM[+m.slice(5)-1]}</button>`).join('')}</div>
   <div class="grp" role="group" aria-label="Diretoria"><span class="rot">Diretoria</span>${DIRS.map(d=>`<button class="pilula" data-dir="${d}" aria-pressed="${st.dir===d}"${d==='PAE'?' title="PAE: sem lançamentos em 2026"':''}>${DIRN[d]}</button>`).join('')}</div>
   <select id="selArea" class="sel" aria-label="Área" title="Área"><option value="">Área: todas</option>${areas}</select>
   <select id="selCls" class="sel" aria-label="Classificação de cobrança" title="Classificação de cobrança"><option value="">Classificação: todas</option>${CLS.map(c=>`<option ${st.cls===c?'selected':''}>${c}</option>`).join('')}</select>
   <div class="busca"><input id="busca" type="search" placeholder="Buscar TAG…" aria-label="Buscar por TAG" autocomplete="off" value="${esc(st.q)}"><div id="sug" role="listbox"></div></div>
   <button class="limpar" id="limpar" ${ativo?'':'disabled'}>Limpar</button></div>`;
}

// ------------------------------------------------------------------ 1 VISÃO MENSAL
function pgMensal(){
  const a=soma(st.mes), i=MESES.indexOf(st.mes), ant=i>0?soma(MESES[i-1]):null, ex=escopo();
  if(!a.tot) return msgVazio(`Sem cobrança em ${rotMes(st.mes)} com estes filtros.`);
  const p=a.perm/a.tot;
  const head=`${ex?ex+': em ':'Em '}${rotMes(st.mes)} gastamos <span>${rs(a.tot)}</span> — <span class="perm">${pct(p)} é andaime que continuou montado</span>`;
  const k=(cl,n,r,d,tt)=>`<div class="kpi ${cl}"${tp(tt)}><div class="n">${n}</div><div class="r">${r}</div><div class="d">${d}</div></div>`;
  const kp=`<div class="kpis">
   ${k('',rs(a.tot),'Valor do mês',ant&&ant.tot?delta(a.tot,ant.tot):'primeiro mês do ano',brl(a.tot))}
   ${k('p',rs(a.perm),'Permanência (recobrança + fixo)',pct(p)+' do valor do mês',brl(a.perm))}
   ${k('',n0(a.and),'Andaimes cobrados',ant&&ant.and?delta(a.and,ant.and)+' · SPOT fora':'SPOT fora da contagem','Linhas sem SPOT')}
   ${k('',n0(a.mlm)+' <small>ml</small>','Metro linear montado',ant&&ant.mlm?delta(a.mlm,ant.mlm):'HH e SPOT fora do ml','Hora normal + hora extra + noturno + ajuste')}</div>`;
  return `<h1 class="manchete">${head}</h1>${kp}<div class="blk" style="top:168px;height:300px">${graficoMeses()}</div>
   <div class="blk" style="top:484px;left:0;width:720px;height:248px">${pequenoDir()}</div>
   <div class="blk" style="top:484px;left:768px;width:720px;height:248px">${pequenoAreas()}</div>`;
}
function graficoMeses(){
  const dados=MESES.map(m=>({m,...soma(m)})), W=1488, H=268, top=26, base=H-30, mx=Math.max(...dados.map(d=>d.tot))||1;
  const step=W/dados.length, bw=Math.min(84,step*0.6), sc=v=>v/mx*(base-top-6);
  let s=`<div class="leg"><b>Valor por mês e tipo de cobrança</b><span><i style="background:var(--perm)"></i>Permanência</span><span><i style="background:var(--azul)"></i>Novo (montagem)</span><span><i style="background:var(--cinza)"></i>HH, ajuste e SPOT</span><span class="dim">R$ ${mx<1e6?'mil':'milhões'} · clique num mês</span></div>
  <svg width="${W}" height="${H}" role="img" aria-label="Valor mensal por tipo de cobrança">`;
  dados.forEach((d,k)=>{const x=k*step+(step-bw)/2, sel=d.m===st.mes; let y=base;
    s+=`<g class="clicavel" data-m="${d.m}"${tp(`${rotMes(d.m)}: ${brl(d.tot)} · permanência ${rs(d.perm)} · novo ${rs(d.novo)} · HH, ajuste e SPOT ${rs(d.outros)}`)}>`;
    s+=`<rect x="${k*step+3}" y="${top-14}" width="${step-6}" height="${base-top+44}" fill="${sel?'#E6EEF6':'transparent'}" rx="6"/>`;
    for(const [v,c] of [[d.perm,'var(--perm)'],[d.novo,'var(--azul)'],[d.outros,'var(--cinza)']]){const h=sc(v); if(h<=0)continue; y-=h; s+=`<rect x="${x}" y="${y}" width="${bw}" height="${h}" fill="${c}"/>`;}
    s+=T(x+bw/2,y-6,d.tot?(mx<1e6?Math.round(d.tot/1e3):f1(d.tot/1e6,2)):'—',{a:'middle',b:sel})+T(x+bw/2,base+22,rotMes(d.m),{a:'middle',f:sel?'var(--azul)':'var(--texto2)',b:sel})+'</g>';});
  return s+`<line x1="0" x2="${W}" y1="${base}" y2="${base}" stroke="var(--divisor)"/></svg>`;
}
function pequenoDir(){
  const l=DIRS.map(d=>{const g=KP.find(x=>x.mes===st.mes&&x.diretoria===d); let v=g?g.valor:0;
    if(st.area||st.cls){v=0;for(const r of MC)if(r.mes===st.mes&&r.diretoria===d&&(!st.area||ak(r)===st.area)&&(!st.cls||r.classificacao===st.cls))v+=r.valor;}
    return {d,v}}), tot=l.reduce((s,r)=>s+r.v,0)||1, mx=Math.max(...l.map(r=>r.v))||1, rh=44, W=720;
  let s=`<div class="leg"><b>Valor por diretoria em ${rotMes(st.mes)}</b><span class="dim">clique para filtrar</span></div><svg width="${W}" height="${rh*4+8}" role="img" aria-label="Valor por diretoria">`;
  l.forEach((r,k)=>{const y=k*rh+4,w=(W-300)*r.v/mx,sel=st.dir===r.d,fade=st.dir&&!sel;
    s+=`<g class="clicavel" data-dir2="${r.d}" opacity="${fade?.6:1}"${tp(`${DIRN[r.d]}: ${brl(r.v)}${r.d==='PAE'?' · sem lançamentos em 2026':''}`)}>${sel?`<rect x="-6" y="${y}" width="${W}" height="${rh-4}" fill="var(--azul10)" rx="6"/>`:''}`+T(0,y+27,DIRN[r.d],{b:sel});
    s+=r.v>0?`<rect x="110" y="${y+8}" width="${Math.max(w,2)}" height="26" rx="3" fill="var(--azul)"/>`+T(118+w,y+27,rs(r.v)+'  ·  '+pct(r.v/tot))
      :T(110,y+27,r.d==='PAE'?'sem lançamentos em 2026':'sem cobrança no mês',{f:'var(--texto2)'});
    s+='</g>';});
  return s+'</svg>';
}
function topAreasMes(ig={}){const mp={};
  for(const r of MC){if(r.mes!==st.mes||!okR(r,{area:true,...ig}))continue;const k=ak(r);mp[k]=(mp[k]||0)+r.valor}
  return Object.entries(mp).map(([k,v])=>({k,v})).sort((a,b)=>b.v-a.v);}
function pequenoAreas(){
  const l=topAreasMes(), t5=l.slice(0,5), tot=l.reduce((s,r)=>s+r.v,0)||1, mx=t5.length?t5[0].v:1, rh=40, W=720;
  let s=`<div class="leg"><b>5 maiores áreas em ${rotMes(st.mes)}</b><span class="dim">${pct(t5.reduce((s,r)=>s+r.v,0)/tot)} do valor${st.dir?' da '+DIRN[st.dir]:''} · clique para filtrar</span></div><svg width="${W}" height="${rh*5+8}" role="img" aria-label="Maiores áreas do mês">`;
  t5.forEach((r,k)=>{const y=k*rh+4,w=(W-380)*r.v/mx,sel=st.area===r.k;
    s+=`<g class="clicavel" data-area="${esc(r.k)}" opacity="${st.area&&!sel?.6:1}"${tp(`${kAre(r.k)} · ${DIRN[kDir(r.k)]} · ${brl(r.v)}`)}>${sel?`<rect x="-6" y="${y}" width="${W}" height="${rh-4}" fill="var(--azul10)" rx="6"/>`:''}`+T(0,y+25,nomeArea(r.k,27),{b:sel})+`<rect x="300" y="${y+7}" width="${Math.max(w,2)}" height="24" rx="3" fill="${k===0?'var(--azul)':'var(--cinza)'}"/>`+T(308+w,y+25,rs(r.v))+'</g>';});
  return s+'</svg>';
}

// ------------------------------------------------------------------ 2 CLASSIFICAÇÃO
function pgClassif(){
  const mp={}; for(const c of CLS)mp[c]={c,v:0,ml:0,and:0};
  for(const r of MC){if(r.mes!==st.mes||!okR(r,{cls:true}))continue;const o=mp[r.classificacao];o.v+=r.valor;o.ml+=r.ml_fisico;o.and+=r.andaimes}
  const l=Object.values(mp).sort((a,b)=>b.v-a.v), tot=l.reduce((s,r)=>s+r.v,0);
  if(!tot) return msgVazio(`Sem cobrança em ${rotMes(st.mes)} com estes filtros.`);
  const mx=l[0].v, W=760, rh=56, ex=escopo(true);
  const head=`${ex?ex+': em ':'Em '}${rotMes(st.mes)}, <span>${lc(l[0].c)}</span> é a maior classificação — ${pct(l[0].v/tot)} do valor (${rs(l[0].v)})`;
  let s=`<svg width="${W}" height="${rh*8+30}" role="img" aria-label="Valor por classificação de cobrança no mês">`;
  s+=T(0,16,'Classificação · preço do contrato',{s:14,f:'var(--texto2)'})+T(W-170,16,'valor',{s:14,f:'var(--texto2)',a:'end'})+T(W-100,16,'%',{s:14,f:'var(--texto2)',a:'end'})+T(W,16,'ml',{s:14,f:'var(--texto2)',a:'end'});
  l.forEach((r,k)=>{const y=k*rh+26,w=(W-450)*r.v/mx,sel=st.cls===r.c,tipo=TIPO[r.c];
    const tt=`${r.c}: ${brl(r.v)} (${pct(r.v/tot,1)} do mês) · ${r.ml?f1(r.ml,0)+' ml físico':'fora do ml físico'} · ${n0(r.and)} andaimes · preço ${PRECO[r.c]}`;
    s+=`<g class="clicavel" data-cls="${r.c}" opacity="${st.cls&&!sel?.6:1}"${tp(tt)}>${sel?`<rect x="-6" y="${y-2}" width="${W+12}" height="${rh-3}" fill="var(--azul10)" rx="6"/>`:''}`;
    s+=T(0,y+22,r.c,{b:sel||k===0})+T(0,y+41,PRECO[r.c],{s:14,f:'var(--texto2)'});
    s+=`<rect x="190" y="${y+8}" width="${Math.max(w,r.v>0?2:0)}" height="30" rx="3" fill="${COR[tipo]}"/>`;
    s+=T(W-170,y+29,r.v?rs(r.v):'—',{a:'end',b:k===0})+T(W-100,y+29,r.v?(r.v/tot<0.005?'<1%':pct(r.v/tot)):'—',{a:'end'})+T(W,y+29,r.ml?n0(r.ml):'—',{a:'end',f:r.ml?'var(--texto)':'var(--texto2)'})+'</g>';});
  s+='</svg>';
  // evolução: 4 maiores do ano (filtros atuais, sem Classificação)
  const ano={}; for(const r of MC){if(!okR(r,{cls:true}))continue;ano[r.classificacao]=(ano[r.classificacao]||0)+r.valor}
  const ord=CLS.slice().sort((a,b)=>(ano[b]||0)-(ano[a]||0)), g4=ord.slice(0,4), resto=ord.slice(4);
  const ser={}; for(const c of ord)ser[c]=MESES.map(m=>MC.reduce((s,r)=>s+(r.mes===m&&r.classificacao===c&&okR(r,{cls:true})?r.valor:0),0));
  const gmx=Math.max(...g4.flatMap(c=>ser[c]))||1, cw=324, ch=150;
  let e=g4.map((c,k)=>{const x=(k%2)*(cw+40),y=Math.floor(k/2)*(ch+80);
    let q=`<g transform="translate(${x},${y})">`+T(0,16,c,{b:true})+T(cw,16,rs(ano[c]||0)+' no ano',{a:'end',f:'var(--texto2)',s:14});
    ser[c].forEach((v,i)=>{const bw=cw/11,h=v/gmx*(ch-30),sel=MESES[i]===st.mes;
      q+=`<rect x="${i*bw+3}" y="${24+(ch-30-h)}" width="${bw-6}" height="${Math.max(h,v>0?1:0)}" fill="${COR[TIPO[c]]}"${sel?' stroke="var(--texto)" stroke-width="2"':''}><title>${rotMes(MESES[i])}: ${brl(v)}</title></rect>`;
      q+=T(i*bw+bw/2,ch+10+14,NM[+MESES[i].slice(5)-1][0],{a:'middle',s:14,f:sel?'var(--azul)':'var(--texto2)',b:sel});});
    return q+`<line x1="0" x2="${cw}" y1="${24+ch-30}" y2="${24+ch-30}" stroke="var(--divisor)"/></g>`}).join('');
  const rsum=resto.reduce((s,c)=>s+(ano[c]||0),0);
  const evo=`<div class="aviso" style="margin:0 0 6px"><b style="color:var(--texto)">Evolução mensal das 4 maiores do ano</b> · mesma escala (máx. ${rs(gmx)}), mês selecionado em destaque</div><svg width="${cw*2+40}" height="${(ch+80)*2-20}" role="img" aria-label="Evolução mensal das 4 maiores classificações">${e}</svg>
   <div class="aviso">Outras 4 (${resto.map(lc).join(', ')}): ${rs(rsum)} no ano.</div>`;
  const anoTot=MESES.reduce((s,m)=>s+soma(m,{cls:true}).tot,0);
  const spotMes=mp.SPOT.v;
  return `<h1 class="manchete">${head}</h1>
   <div class="blk" style="top:60px;left:0;width:780px"><div class="aviso" style="margin:0 0 4px"><b style="color:var(--texto)">Valor por classificação em ${rotMes(st.mes)}</b> · clique numa barra para filtrar todas as páginas</div>${s}</div>
   <div class="blk" style="top:60px;left:800px;width:688px">${evo}</div>
   <div class="blk aviso2" style="top:664px;left:0;width:1488px"><b>SPOT</b> e <b>HH NORMAL AUT</b> têm valor fechado (sem preço por ml): entram no valor, ficam fora do metro linear; SPOT também fora da contagem de andaimes${spotMes?` (SPOT em ${rotMes(st.mes)}: ${brl(spotMes)})`:''}. Soma das 8 classificações em jan–${rotMes(ULT).slice(0,3)}: ${brl(anoTot)}.</div>`;
}

// ------------------------------------------------------------------ 3 PERMANÊNCIA
function pgPerm(){
  const gp=PERM.filter(g=>!st.cls||g===st.cls);
  const src=st.area?D.faixas_idade_area:D.faixas_idade_diretoria, ordem=D.meta.faixas;
  const fx=src.filter(r=>r.mes===st.mes&&gp.includes(r.grupo)&&(st.area?ak(r)===st.area:(!st.dir||r.diretoria===st.dir)));
  let g=ordem.map(nome=>({nome,rec:fx.filter(r=>r.faixa===nome&&r.grupo==='RECOBRANÇA').reduce((s,r)=>s+r.valor,0),fix:fx.filter(r=>r.faixa===nome&&r.grupo==='FIXO').reduce((s,r)=>s+r.valor,0)})).map(r=>({...r,v:r.rec+r.fix})).filter(r=>r.nome!=='Sem data'||r.v>0);
  const T_=g.reduce((s,r)=>s+r.v,0);
  if(!T_) return msgVazio(`Sem custo de permanência em ${rotMes(st.mes)} com estes filtros.`);
  const X=Math.max(...g.map(r=>r.v)), MA=g.reduce((a,b)=>b.v>a.v?b:a,g[0]), a=soma(st.mes), ex=escopo();
  const head=`${ex?ex+': ':''}${rotMes(st.mes)}: <span class="perm">${pct(MA.v/T_)} da permanência vem de andaimes com ${MA.nome}</span> (${rs(T_)} no total)`;
  const W=700, rh=42;
  let s=`<svg width="${W}" height="${rh*g.length+4}" role="img" aria-label="Custo de permanência por idade">`;
  g.forEach((r,k)=>{const y=k*rh+2,wr=(W-300)*r.rec/X,wf=(W-300)*r.fix/X,m=r.nome===MA.nome;
    s+=`<g${tp(`${r.nome}: recobrança ${brl(r.rec)} · fixo ${brl(r.fix)}`)}>`+T(0,y+27,r.nome,{b:m})+`<rect x="150" y="${y+6}" width="${wr}" height="30" fill="var(--perm)"/><rect x="${150+wr}" y="${y+6}" width="${wf}" height="30" fill="var(--fixo)"/>`+T(158+wr+wf,y+27,rs(r.v)+'  ·  '+pct(r.v/T_),{b:m})+'</g>';});
  s+='</svg>';
  // recobrança × fixo por mês
  const rf=MESES.map(m=>({m,...soma(m)})), mxr=Math.max(...rf.map(d=>d.perm))||1, W2=700,H2=190,base=H2-26,step=W2/11,bw=step*0.62;
  let c=`<svg width="${W2}" height="${H2}" role="img" aria-label="Recobrança e fixo por mês">`;
  rf.forEach((d,k)=>{const x=k*step+(step-bw)/2,sel=d.m===st.mes,hr=d.rec/mxr*(base-26),hf=d.fix/mxr*(base-26);
    c+=`<g class="clicavel" data-m="${d.m}"${tp(`${rotMes(d.m)}: recobrança ${brl(d.rec)} · fixo ${brl(d.fix)}`)}><rect x="${k*step+2}" y="4" width="${step-4}" height="${H2-8}" fill="${sel?'#E6EEF6':'transparent'}" rx="5"/><rect x="${x}" y="${base-hr}" width="${bw}" height="${hr}" fill="var(--perm)"/><rect x="${x}" y="${base-hr-hf}" width="${bw}" height="${hf}" fill="var(--fixo)"/>`+T(x+bw/2,base-hr-hf-5,d.perm?Math.round(d.perm/1e3):'—',{a:'middle',s:14,b:sel})+T(x+bw/2,H2-6,NM[+d.m.slice(5)-1],{a:'middle',s:14,f:sel?'var(--azul)':'var(--texto2)',b:sel})+'</g>';});
  c+=`<line x1="0" x2="${W2}" y1="${base}" y2="${base}" stroke="var(--divisor)"/></svg>`;
  // top assets
  const esc_=st.area?kDir(st.area):st.dir||'Total';
  let top=D.top_assets_permanencia.filter(r=>r.mes_ate===st.mes&&r.escopo===esc_); if(st.area)top=top.filter(r=>ak(r)===st.area);
  top=top.slice(0,8);
  const cards=top.length?top.map((r,k)=>`<div class="card clicavel" data-tag="${esc(r.tag)}"${tp('Abrir a TAG '+r.tag)}><div class="pos">${k+1}</div><div class="mid"><div class="tag">${esc(r.tag)}</div><div class="sub" title="${esc(r.area)}">${esc(cut(r.area,22))}</div><div class="sub">${DIRN[r.diretoria]||r.diretoria} · ${r.idade_meses_no_ultimo_mes} meses</div></div><div class="v">${rs(r.valor_permanencia_acum)}</div></div>`).join(''):'<div class="vazio" style="padding:20px 0;grid-column:1/-1">Nenhum asset desta área entre os maiores da diretoria (a réplica traz 15 por diretoria).</div>';
  return `<h1 class="manchete">${head}</h1>
   <div class="blk" style="top:58px;left:0;width:720px"><div class="leg"><b>Custo de permanência por idade, ${rotMes(st.mes)}</b><span><i style="background:var(--perm)"></i>Recobrança</span><span><i style="background:var(--fixo)"></i>Fixo</span></div>${s}</div>
   <div class="blk" style="top:58px;left:768px;width:720px"><div class="leg"><b>Recobrança × fixo por mês</b><span class="dim">R$ mil · clique num mês</span></div>${c}
     <div class="aviso" style="margin-top:6px">${rotMes(st.mes)}: recobrança ${rs(a.rec)} (R$ 1,85/ml) · fixo ${rs(a.fix)} (R$ 4,60/ml)</div></div>
   <div class="blk" style="top:408px;left:0;width:1488px"><div class="leg"><b>8 assets que mais custaram em permanência, jan–${rotMes(st.mes)}</b><span class="dim">acumulado por TAG${st.cls?' · não segue a Classificação':''} · clique para abrir a TAG</span></div><div class="cards">${cards}</div></div>`;
}

// ------------------------------------------------------------------ 4 ÁREAS
function pgAreas(){
  const l=topAreasMes(), tot=l.reduce((s,r)=>s+r.v,0), t10=l.slice(0,10);
  if(!t10.length) return msgVazio('Sem dados com estes filtros.');
  const mx=t10[0].v, rh=60, W=1488, hx=840, cw=56, hh=rh*10+44;
  const mat=t10.map(r=>MESES.map(m=>MC.reduce((s,x)=>s+(x.mes===m&&ak(x)===r.k&&(!st.cls||x.classificacao===st.cls)?x.valor:0),0)));
  const hmx=Math.max(...mat.flat())||1;
  const head=`${rotMes(st.mes)}: <span>${esc(nomeArea(t10[0].k,50))}</span> é a maior área — ${pct(t10[0].v/tot)} do valor${st.dir?' da '+DIRN[st.dir]:''}${st.cls?' ('+st.cls.toLowerCase()+')':''}`;
  let s=`<svg width="${W}" height="${hh}" role="img" aria-label="10 maiores áreas e mapa de calor por mês">`;
  s+=T(0,16,'10 maiores áreas em '+rotMes(st.mes),{s:14,f:'var(--texto2)'})+T(hx-12,16,'valor no mês',{s:14,f:'var(--texto2)',a:'end'})+T(hx,16,'Mapa de calor: valor por mês, R$ mil (mais escuro = mais)',{s:14,f:'var(--texto2)'});
  MESES.forEach((m,i)=>s+=T(hx+i*cw+cw/2+ (i==0?0:0),38,NM[+m.slice(5)-1],{s:14,a:'middle',f:m===st.mes?'var(--azul)':'var(--texto2)',b:m===st.mes}));
  t10.forEach((r,k)=>{const y=k*rh+46,w=(hx-330-210)*r.v/mx,sel=st.area===r.k;
    s+=`<g class="clicavel" data-area="${esc(r.k)}"${tp(`${kAre(r.k)} · ${DIRN[kDir(r.k)]} · ${brl(r.v)} em ${rotMes(st.mes)}`)} opacity="${st.area&&!sel?.6:1}">${sel?`<rect x="-8" y="${y}" width="${W+8}" height="${rh-6}" fill="var(--azul10)" rx="6"/>`:''}`;
    s+=T(0,y+24,cut(kAre(r.k),29),{b:k===0,s:16})+T(0,y+44,DIRN[kDir(r.k)],{s:14,f:'var(--texto2)'})+`<rect x="330" y="${y+8}" width="${Math.max(w,2)}" height="34" rx="3" fill="${k===0?'var(--azul)':'var(--cinza)'}"/>`+T(338+w,y+32,rs(r.v)+' · '+pct(r.v/tot),{b:k===0});
    mat[k].forEach((v,i)=>{const t=Math.sqrt(v/hmx), bin=t<.2?0:t<.4?1:t<.6?2:t<.8?3:4, bg=v>0?['#E3ECF5','#B9D2E8','#8DB4DA','#2E6DAD','#0057A5'][bin]:'#EEF2F5', sm=MESES[i]===st.mes;
      s+=`<g${tp(`${kAre(r.k)} · ${rotMes(MESES[i])}: ${brl(v)}`)}><rect x="${hx+i*cw+1}" y="${y+4}" width="${cw-2}" height="${rh-14}" rx="3" fill="${bg}"${sm?' stroke="var(--azul)" stroke-width="2"':''}/>`+(v>0?T(hx+i*cw+cw/2,y+rh/2+2,Math.round(v/1e3),{s:14,a:'middle',f:bin>=3?'#fff':'var(--texto)'}):T(hx+i*cw+cw/2,y+rh/2+2,'–',{s:14,a:'middle',f:'var(--texto2)'}))+'</g>';});
    s+='</g>';});
  s+='</svg>';
  return `<h1 class="manchete">${head}</h1><div class="blk" style="top:56px;left:0">${s}</div><div class="aviso2 blk" style="top:710px;left:0;width:1488px">Nomes de Área como na fonte (cortados, nome completo na dica). Clique numa linha para filtrar por área. ${l.length>10?`Mais ${l.length-10} áreas fora do top 10.`:''}</div>`;
}

// ------------------------------------------------------------------ 5 TAG
function barrasMes(t,W,H,sel,mini){const mx=Math.max(...t.valor_mes)||1, step=W/11, bw=step*0.62, base=mini?H-2:H-24;
  let s=`<svg width="${W}" height="${H}" role="img" aria-label="Valor por mês da TAG">`;
  t.valor_mes.forEach((v,i)=>{const h=v/mx*(base-(mini?4:22)),x=i*step+(step-bw)/2,on=MESES[i]===sel;
    s+=`<g${tp(`${rotMes(MESES[i])}: ${brl(v)}`)}>${on?`<rect x="${i*step+1}" y="2" width="${step-2}" height="${H-4}" fill="#E6EEF6" rx="4"/>`:''}<rect x="${x}" y="${base-h}" width="${bw}" height="${Math.max(h,v>0?1:0)}" fill="var(--azul)"/>`+(!mini?T(x+bw/2,base-h-5,v?(v>=1e3?Math.round(v/1e3):f1(v/1e3,1)):'',{s:14,a:'middle',b:on}):'')+(!mini?T(x+bw/2,H-6,NM[+MESES[i].slice(5)-1],{s:14,a:'middle',f:on?'var(--azul)':'var(--texto2)',b:on}):'')+'</g>';});
  return s+`<line x1="0" x2="${W}" y1="${base}" y2="${base}" stroke="var(--divisor)"/></svg>`;
}
function pgTag(){
  if(!st.tag)return tagLista();
  const t=TIDX.get(nz(st.tag)); if(!t) return `<h1 class="manchete">Nenhuma TAG encontrada para “${esc(st.q||st.tag)}”</h1><div class="aviso">A busca ignora maiúsculas e espaços. Tente uma parte da TAG (ex.: EQ-100) ou escolha uma das mais caras.</div><div class="blk" style="top:100px">${tagCards(tagsFiltradas().slice(0,10))}</div>`;
  const cl=Object.entries(t.valor_por_classificacao).sort((a,b)=>b[1]-a[1]), tt=t.valor_ano;
  const head=`<span>${esc(t.tag)}</span>: ${rs(tt)} em 2026, ${cl.length?pct(cl[0][1]/tt)+' em '+lc(cl[0][0]):''}`;
  const areas=t.areas.map(a=>a.area), dirs=t.diretorias.map(d=>DIRN[d]);
  const st_=(r,v,x)=>`<div class="st"${x?tp(x):''}><div class="r">${r}</div><div class="v">${v}</div></div>`;
  const hdr=`<div class="tagh">${st_('Diretoria',esc(dirs.join(', ')))}${st_('Área'+(areas.length>1?'s':''),esc(cut(areas[0],26))+(areas.length>1?` <small>+${areas.length-1}</small>`:''),areas.join(' · '))}${st_('1ª data de início',fData(t.primeira_data_inicio))}${st_('WOs',t.n_wos)}${st_('Meses cobrados',t.meses_cobrados+' de 11')}${st_('Valor no ano','<b>'+rs(tt)+'</b>',brl(tt))}${st_('ml físico · andaimes',n0(t.ml_fisico)+' · '+t.andaimes,t.linhas+' linhas')}
   <div class="flags">${t.tem_spot?'<span class="flag spot">◆ Tem SPOT</span>':''}${t.em_permanencia_ultimo_mes?`<span class="flag perm">Em permanência em ${rotMes(ULT)}</span>`:''}${t.grafias.length>1?`<span class="flag">Grafias: ${esc(t.grafias.join(' | '))}</span>`:''}</div></div>`;
  const mx=cl.length?cl[0][1]:1, W=640;
  let b=`<svg width="${W}" height="${cl.length*38+4}" role="img" aria-label="Valor por classificação">`;
  cl.forEach(([c,v],k)=>{const y=k*38+2,w=(W-330)*v/mx; b+=`<g${tp(`${c}: ${brl(v)} (${pct(v/tt,1)})`)}>`+T(0,y+24,c)+`<rect x="150" y="${y+5}" width="${Math.max(w,2)}" height="24" rx="3" fill="${COR[TIPO[c]]}"/>`+T(158+w,y+24,rs(v)+' · '+pct(v/tt))+'</g>';});
  b+='</svg>';
  const ln=(LT[t.chave]||[]).slice().sort((x,y)=>y[0].localeCompare(x[0])||y[5]-x[5]);
  const rows=ln.map(r=>{const [m,wo,c,ml,pr,v,ds]=r, semml=c==='SPOT'||c==='HH NORMAL AUT';
    return `<tr class="${m===st.mes?'sel':''}"><td>${rotMes(m)}</td><td>${wo||'—'}</td><td class="${c==='SPOT'?'spot':''}">${c==='SPOT'?'◆ ':''}${c}</td><td class="num"${semml?tp('Fora do ml físico: valor fechado'):''}>${semml?'—':f1(ml,0)}</td><td class="num">${f1(v,2)}</td><td title="${esc(ds)}">${esc(cut(ds,60))}</td></tr>`}).join('');
  return `<h1 class="manchete">${head}</h1>${hdr}
   <div class="blk" style="top:196px;left:0;width:720px"><div class="leg"><b>Valor por mês</b><span class="dim">R$ mil · mês selecionado em destaque</span></div>${barrasMes(t,700,176,st.mes)}</div>
   <div class="blk" style="top:196px;left:768px;width:720px"><div class="leg"><b>Valor por classificação</b></div>${b}</div>
   <div class="blk" style="top:420px;left:0;width:1488px;height:312px"><div class="leg"><b>Linhas lançadas (${ln.length})</b><span class="dim">mais recentes primeiro · valor em R$ · ml físico</span></div>
    <div class="lista"><table><thead><tr><th>Mês</th><th>WO</th><th>Classificação</th><th class="num">ml</th><th class="num">Valor</th><th>Descrição</th></tr></thead><tbody>${rows||'<tr><td colspan="6">Sem linhas.</td></tr>'}</tbody></table></div></div>`;
}
function tagCards(l){return `<div class="cards5">${l.map(({t,v},k)=>`<div class="tcard clicavel" data-tag="${esc(t.chave)}"${tp(`${t.tag}: ${brl(t.valor_ano)} no ano · ${t.meses_cobrados} meses cobrados`)}><div class="tn">${k+1}. ${esc(cut(t.tag,22))}${t.tem_spot?' <span class="spot">◆ SPOT</span>':''}</div><div class="ts">${esc(t.diretorias.map(d=>DIRN[d]).join(', '))} · ${esc(cut(t.areas[0]?t.areas[0].area:'',22))}</div><div class="tv">${rs(v)}</div>${barrasMes(t,250,150,st.mes,true)}<div class="ts" style="margin-top:4px">${t.meses_cobrados} de 11 meses cobrados</div></div>`).join('')}</div>`}
function tagLista(){
  const l=tagsFiltradas(), ex=escopo();
  if(!l.length) return msgVazio('Nenhuma TAG neste recorte.');
  return `<h1 class="manchete">${ex?ex+': as':'As'} 10 TAGs mais caras de 2026 — <span>${esc(l[0].t.tag)}</span> lidera com ${rs(l[0].v)}</h1>
   <div class="aviso" style="margin-top:6px">Digite uma TAG na busca (maiúsculas e espaços não importam; Enter abre) ou clique num atalho. Valor = total da TAG no ano${st.cls?` em ${lc(st.cls)}`:''}; ${DIRS.some(d=>st.dir===d)||st.area?'a Diretoria/Área seleciona as TAGs que passaram por ela. ':''}${TAGS.length.toLocaleString('pt-BR')} TAGs no total.</div>
   <div class="blk" style="top:84px">${tagCards(l.slice(0,10))}</div>`;
}

// ------------------------------------------------------------------ 6 DOCUMENTAÇÃO
function pgDoc(){
  const c=D.correcoes[0]||{}, R=D.regras_aplicadas, rm=R.remapeadas_para_refinaria;
  const m5830=R.metragem_x_pecas.find(x=>x.linha===5830)||{};
  const spot=R.grupos.find(g=>g.grupo==='SPOT')||{};
  return `<h1 class="manchete">Como os números são calculados</h1><div class="doc">
  <div class="c"><h3>Fontes</h3><ul><li>Planilha financeira da Refinaria (REFINARIA, PORTO e PAE)</li><li>Planilha financeira da Redução</li><li>Base geral: só de/para e histórico 2023–2025</li></ul><p class="peq">Vale a planilha crua, lida a cada mês. Ciclo 21–20: o mês é o de fechamento.</p></div>
  <div class="c"><h3>4 diretorias</h3><p>REFINARIA, PORTO, REDUÇÃO e PAE. PAE está no filtro, mas sem lançamentos em 2026.</p><p>ALMOXARIFADO e OFICINA CENTRAL da Refinaria foram para <b>REFINARIA</b> (${rm.reduce((s,r)=>s+r.linhas_2026,0)} linhas, ${brl(rm.reduce((s,r)=>s+r.valor_2026,0))}).</p><p class="peq">Área = texto da fonte, sem padronizar.</p></div>
  <div class="c"><h3>Classificação de cobrança</h3><p>É a coluna da planilha: ${CLS.map(lc).join(', ')}. Define o preço por ml.</p><p class="peq">Hora normal 10,00 · hora extra 14,50 · noturno 11,20 · noturno extra 16,80 · recobrança 8,00 · fixo 4,60. Ajuste e HH podem vir com classificação hora normal.</p></div>
  <div class="c"><h3>Permanência</h3><p>Andaime que continua montado e é cobrado de novo: <b>recobrança</b> + <b>fixo</b>, mostrados separados.</p><p class="peq">Fixo dentro da permanência: a confirmar.</p></div>
  <div class="c"><h3>SPOT</h3><p>Valor global combinado: ${spot.linhas} lançamentos, ${brl(spot.valor)} em 2026. Entra no valor; fica fora da contagem de andaimes e do metro linear.</p><p class="peq">HH também fica fora do ml (a confirmar).</p></div>
  <div class="c"><h3>Linhas corrigidas</h3><p><b>Linha ${c.linha_arquivo_ref||6037}</b> (set/26): metragem digitada ${f1(c.original||17519,0)} ml; soma das peças ${f1(c.corrigido||61.15,2)} ml. Aplicada.</p><p><b>Linha 5830</b> (ago/26): metragem ${f1(m5830.metragem||0,2)} ml × peças ${f1(m5830.soma_pecas||0,0)} ml. Aberta, não corrigida (L5830).</p></div>
  <div class="c"><h3>Busca por TAG</h3><p>${TAGS.length.toLocaleString('pt-BR')} TAGs. A busca ignora maiúsculas e espaços (chave normalizada); Enter abre o detalhe.</p><p class="peq">Grafias diferentes da mesma TAG viram uma só. Linhas sem TAG ficam fora.</p></div>
  <div class="c"><h3>Limites e pendências</h3><ul><li>3 nomes ambíguos (Geraldo Amorim, Denis Lobo, José × José Sales)</li><li>CAPEX só no histórico 2023–2025, sem divisão por grupo</li><li>Áreas genéricas × detalhadas não unificadas</li></ul></div>
  </div><div class="aviso">Dados: réplica das regras ${D.meta.versao_regras.split(' ')[0]}, gerada em ${D.meta.gerado_em}. Valores em R$; mês = fechamento.</div>`;
}
function notas(){
  return `<h2>Notas do protótipo B (v3)</h2>
  <h3>O que vira Deneb e o que vira nativo</h3><table><tr><th>Elemento</th><th>Vira</th></tr>
  <tr><td>Colunas empilhadas por mês; barras por diretoria, área, classificação, idade; evolução por classificação; mapa de calor; mini-barras da TAG</td><td>Deneb (clique filtra)</td></tr>
  <tr><td>Manchete</td><td>Cartão nativo com medida de texto</td></tr>
  <tr><td>4 números</td><td>Cartões nativos</td></tr>
  <tr><td>Cartões Top assets / atalhos de TAG</td><td>Deneb ou cartão com tabela (a decidir)</td></tr>
  <tr><td>Linhas da TAG</td><td>Tabela nativa (campos de linhas_tag)</td></tr>
  <tr><td>Filtros Mês, Diretoria, Área, Classificação</td><td>Segmentadores nativos</td></tr>
  <tr><td>Busca por TAG</td><td>Segmentador de lista com busca; Enter = drill-through para a página TAG</td></tr>
  <tr><td>Abas</td><td>Navegador de páginas nativo</td></tr>
  <tr><td>Documentação</td><td>Caixas de texto nativas</td></tr></table>
  <h3>Pendências</h3><ul><li>FIXO na permanência, HH fora do ml, 3 nomes ambíguos, CAPEX só no histórico, linha 5830: a confirmar.</li><li>Medida a gerar: textos dinâmicos da manchete; Top N de assets por Área/Classificação no modelo; TAGs por Diretoria com valor por diretoria.</li></ul><p>Detalhes em NOTAS.md.</p>`;
}

// ------------------------------------------------------------------ render e eventos
const PAG={mensal:pgMensal,classif:pgClassif,perm:pgPerm,areas:pgAreas,tag:pgTag,doc:pgDoc};
function render(){
  const p=document.getElementById('palco'); CACHE.clear();
  p.innerHTML=topo()+filtros()+`<div class="conteudo">${PAG[st.pag]()}</div>`;
  tipAll(p);
  p.querySelectorAll('[data-m]').forEach(g=>g.addEventListener('click',()=>{st.mes=g.dataset.m;render()}));
}
function sug(){
  const box=document.getElementById('sug'); if(!box)return; const l=achar(st.q).slice(0,8);
  if(!st.q.trim()){box.style.display='none';box.innerHTML='';return}
  box.style.display='block';
  box.innerHTML=l.length?l.map((t,i)=>`<div class="op${i===sugI?' on':''}" role="option" data-tag="${esc(t.chave)}"><b>${esc(t.tag)}</b><span>${esc(t.diretorias.map(d=>DIRN[d]).join(', '))} · ${rs(t.valor_ano)}${t.tem_spot?' · ◆ SPOT':''}</span></div>`).join(''):'<div class="op nada">Nenhuma TAG encontrada</div>';
}
let sugI=0;
function abrirTag(ch){const t=TIDX.get(nz(ch)); st.tag=t?t.chave:ch; st.q=t?t.tag:ch; st.pag='tag'; render();}
const palco=document.getElementById('palco');
palco.addEventListener('click',e=>{
  const b=e.target.closest('[data-pag],[data-mes],[data-dir],[data-dir2],[data-area],[data-cls],[data-tag],#limpar'); if(!b){const s=document.getElementById('sug');if(s&&!e.target.closest('.busca'))s.style.display='none';return}
  if(b.dataset.pag){st.pag=b.dataset.pag;if(st.pag==='tag'&&st.q.trim()&&!st.tag){const r=achar(st.q);if(r.length)st.tag=r[0].chave}else if(st.pag==='tag'&&!st.q.trim())st.tag=null}
  else if(b.dataset.mes)st.mes=b.dataset.mes;
  else if(b.dataset.dir||b.dataset.dir2){const d=b.dataset.dir||b.dataset.dir2;st.dir=st.dir===d?null:d;if(st.dir&&st.area&&kDir(st.area)!==st.dir)st.area=null}
  else if(b.dataset.area)st.area=st.area===b.dataset.area?null:b.dataset.area;
  else if(b.dataset.cls)st.cls=st.cls===b.dataset.cls?null:b.dataset.cls;
  else if(b.dataset.tag!==undefined){abrirTag(b.dataset.tag);return}
  else if(b.id==='limpar'){st.dir=st.area=st.cls=st.tag=null;st.q='';st.mes=ULT}
  render();
});
palco.addEventListener('change',e=>{
  if(e.target.id==='selArea'){st.area=e.target.value||null;render()}
  if(e.target.id==='selCls'){st.cls=e.target.value||null;render()}
});
palco.addEventListener('input',e=>{if(e.target.id==='busca'){st.q=e.target.value;sugI=0;sug()}});
palco.addEventListener('keydown',e=>{
  if(e.target.id!=='busca')return; const n=Math.min(8,achar(st.q).length);
  if(e.key==='ArrowDown'){sugI=(sugI+1)%Math.max(n,1);sug();e.preventDefault()}
  else if(e.key==='ArrowUp'){sugI=(sugI+n-1)%Math.max(n,1);sug();e.preventDefault()}
  else if(e.key==='Escape'){st.q='';e.target.value='';sug()}
  else if(e.key==='Enter'){const r=achar(st.q); if(r.length)abrirTag(r[Math.min(sugI,r.length-1)].chave); else if(st.q.trim()){st.tag='?'+st.q;st.pag='tag';render()}}
});
function escala(){const a=document.getElementById('area'),p=document.getElementById('palco'),e=Math.min(a.clientWidth/1600,a.clientHeight/900);p.style.transform=`translate(${(a.clientWidth-1600*e)/2}px,${(a.clientHeight-900*e)/2}px) scale(${e})`;}
addEventListener('resize',escala);
const nt=document.getElementById('notas'),bn=document.getElementById('btnNotas');nt.innerHTML=notas();
bn.onclick=()=>{const o=nt.classList.toggle('aberto');bn.setAttribute('aria-expanded',o)};
const q=new URLSearchParams(location.search);
['pag','mes','dir','area','cls'].forEach(k=>{if(q.get(k))st[k]=q.get(k)});
if(q.get('tag')){const t=TIDX.get(nz(q.get('tag')));st.tag=t?t.chave:q.get('tag');st.q=t?t.tag:q.get('tag');st.pag='tag'}
if(q.get('q')){st.q=q.get('q');}
if(q.get('notas'))bn.click();
window.addEventListener('error',e=>{document.title='ERRO JS: '+e.message});
if(q.get('autotest')){const res=[];const combos=[{},{dir:'PAE'},{dir:'REFINARIA',cls:'SPOT'},{dir:'PORTO',area:'PORTO|CC: 0101 - MANUTENÇÃO PORTO',cls:'RECOBRANÇA'},{mes:'2026-01',cls:'NOTURNO EX'},{dir:'REDUÇÃO',mes:'2026-03'},{cls:'HH NORMAL AUT'}];
  for(const pg of Object.keys(PAG))for(const c of combos){Object.assign(st,{pag:pg,mes:ULT,dir:null,area:null,cls:null,tag:null,q:''},c);try{render();if(!document.querySelector('.conteudo').innerHTML.length)throw new Error('vazio')}catch(e){res.push(pg+JSON.stringify(c)+': '+e.message)}}
  try{Object.assign(st,{pag:'mensal',mes:ULT,dir:null,area:null,cls:null,tag:null,q:''});render();const i=document.getElementById('busca');i.value=' eq-100 tq-01 ';i.dispatchEvent(new Event('input',{bubbles:true}));i.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}));if(st.pag!=='tag'||!document.querySelector('.tagh'))throw new Error('busca nao abriu TAG: '+st.pag+' '+st.tag);
   i.value='';}catch(e){res.push('busca: '+e.message)}
  try{Object.assign(st,{pag:'tag',tag:null,q:''});render();document.querySelector('.tcard').click();if(!st.tag)throw new Error('atalho nao abriu');document.querySelector('[data-cls]'),0;st.pag='classif';render();document.querySelector('[data-cls="FIXO"]').dispatchEvent(new MouseEvent('click',{bubbles:true}));if(st.cls!=='FIXO')throw new Error('clique em classificacao nao filtrou');}catch(e){res.push('cliques: '+e.message)}
  st.pag='doc';st.cls=null;st.tag=null;render();document.querySelector('.conteudo').innerHTML='<h1 class="manchete">AUTOTESTE: '+(res.length?res.length+' ERROS — '+esc(res.join(' | ')):'tudo ok ('+Object.keys(PAG).length*combos.length+' telas + busca + cliques)')+'</h1>';escala();}
else try{render();if(q.get('q'))sug();}catch(e){document.getElementById('palco').textContent='ERRO '+e.message+' '+(e.stack||'');console.error(e)}escala();
})();
