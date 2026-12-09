const R={ids:{},errors:[],notes:[]};
const step=async(label,fn)=>{try{return await fn();}catch(e){R.errors.push(label+': '+(e&&e.message?e.message:String(e)));return null;}};
const _cols=await figma.variables.getLocalVariableCollectionsAsync(); const _cn={}; for(const c of _cols)_cn[c.id]=c.name;
const ALLV=await figma.variables.getLocalVariablesAsync(); const VV={},BYID={}; for(const v of ALLV){VV[_cn[v.variableCollectionId]+'/'+v.name]=v;BYID[v.id]=v;}
const PFX={T:'Tema',A:'EMPRESAX status & séries',P:'Primitivos',D:'Dashboard',E:'Tema escuro'};
const V=k=>{const v=VV[PFX[k[0]]+'/'+k.slice(2)]; if(!v) throw new Error('var '+k); return v;};
const paint=k=>figma.variables.setBoundVariableForPaint({type:'SOLID',color:{r:0,g:0,b:0}},'color',V(k));
const rad=(n,k)=>{for(const c of ['topLeftRadius','topRightRadius','bottomLeftRadius','bottomRightRadius']) n.setBoundVariable(c,V(k));};
const padH=(n,k)=>{n.setBoundVariable('paddingLeft',V(k));n.setBoundVariable('paddingRight',V(k));};
const padV=(n,k)=>{n.setBoundVariable('paddingTop',V(k));n.setBoundVariable('paddingBottom',V(k));};
const pad=(n,k)=>{padH(n,k);padV(n,k);};
const gap=(n,k)=>n.setBoundVariable('itemSpacing',V(k));
const stroke=(n,k)=>{n.strokes=[paint(k)];n.strokeAlign='INSIDE';n.setBoundVariable('strokeWeight',V('P:traco/fino'));};
const side=(n,k,s)=>{n.strokes=[paint(k)];n.strokeAlign='INSIDE';n.strokeTopWeight=s==='top'?1:0;n.strokeBottomWeight=s==='bottom'?1:0;n.strokeLeftWeight=0;n.strokeRightWeight=0;};
const TS={}; for(const s of await figma.getLocalTextStylesAsync()) TS[s.name]=s;
const ES={}; for(const s of await figma.getLocalEffectStylesAsync()) ES[s.name]=s;
await Promise.all([figma.loadFontAsync({family:'Arimo',style:'Regular'}),figma.loadFontAsync({family:'Arimo',style:'Bold'})]);
const txt=async(s,st,col,name)=>{const t=figma.createText(); await t.setTextStyleIdAsync(TS[st].id); t.characters=s; t.fills=[paint(col)]; t.name=name; return t;};
const tf=async(par,s,st,col,name)=>{const t=await txt(s,st,col,name); par.appendChild(t); t.textAutoResize='HEIGHT'; t.layoutSizingHorizontal='FILL'; return t;};
const th=async(par,s,st,col,name)=>{const t=await txt(s,st,col,name); par.appendChild(t); return t;};
const AL=(d,name)=>{const f=figma.createAutoLayout(d); f.name=name; f.fills=[]; return f;};
const N=id=>figma.getNodeByIdAsync(id);
const props=n=>{const p={}; n.name.split(', ').forEach(x=>{const i=x.indexOf('='); p[x.slice(0,i)]=x.slice(i+1);}); return p;};
const pick=(set,q)=>{const c=set.children.find(c=>{const p=props(c); return Object.keys(q).every(k=>p[k]===q[k]);}); if(!c) throw new Error('variante '+set.name+' '+JSON.stringify(q)); return c;};
const recolor=(inst,k)=>{for(const n of inst.findAll(n=>n.type==='VECTOR'||n.type==='ELLIPSE'||n.type==='RECTANGLE'||n.type==='LINE'||n.type==='BOOLEAN_OPERATION')){ if(n.strokes&&n.strokes.length) n.strokes=[paint(k)]; }};
const K={btn:'Rótulo#5:0',badge:'Texto#6:0',kT:'Título#7:5',kV:'Valor#7:18',kD:'Denominador#7:31',kR:'Referência#7:44',kS:'Mostrar selo#7:57',inL:'Rótulo#8:12',inV:'Valor#8:17',inH:'Ajuda#8:22',inSH:'Mostrar ajuda#8:27',inE:'Mensagem de erro#8:38',selL:'Rótulo#8:32',selV:'Valor#8:35',chk:'Rótulo#9:0',sw:'Rótulo#9:7',prL:'Rótulo#11:4',prV:'Valor em texto#11:9',cell:'Texto#11:18',topT:'Título#12:33',topA:'Mostrar ação#12:37',navL:'Rótulo#12:27',navI:'Ícone#12:30',hP:'Nome da página#12:0',hA:'Nome da área#12:3',hR:'Referência#12:6',hF:'Fonte#12:9',hM:'Mostrar meta#12:12',menu:'Rótulo#12:15',b1:'Nível 1#11:0',b2:'Nível 2#11:1',b3:'Atual#11:2',alT:'Título#8:0',alD:'Descrição#8:6'};
const vis=(n,root)=>{while(n&&n!==root){if(n.visible===false)return false;n=n.parent;}return true;};
const audit=(root)=>{const out=[];const rb=root.absoluteBoundingBox;
  for(const t of root.findAllWithCriteria({types:['TEXT']})){ if(!vis(t,root))continue; const b=t.absoluteBoundingBox; if(!b)continue;
    if(t.width<4) out.push('fino:'+t.name);
    if(typeof t.fontSize==='number'&&t.fontSize<14) out.push('fonte'+t.fontSize+':'+t.name);
    if(b.x<rb.x-1||b.y<rb.y-1||b.x+b.width>rb.x+rb.width+1||b.y+b.height>rb.y+rb.height+1) out.push('fora:'+t.name+':'+t.characters.slice(0,24));
    let p=t.parent; while(p&&p!==root){ if(p.type!=='GROUP'&&p.absoluteBoundingBox){const pb=p.absoluteBoundingBox; if(b.x+b.width>pb.x+pb.width+1||b.y+b.height>pb.y+pb.height+1||b.x<pb.x-1){out.push('transborda:'+t.name+'>'+p.name+':'+t.characters.slice(0,20)); break;}} p=p.parent; }
  }
  for(const f of root.findAllWithCriteria({types:['FRAME','INSTANCE']})){ if(!vis(f,root)||f.parent===root.parent)continue; const p=f.parent; if(!p||!p.absoluteBoundingBox||p===root.parent)continue; const b=f.absoluteBoundingBox,pb=p.absoluteBoundingBox; if(b&&(b.x+b.width>pb.x+pb.width+1||b.y+b.height>pb.y+pb.height+1)) out.push('caixa-transborda:'+f.name+'>'+p.name+' '+Math.round(b.width)+'x'+Math.round(b.height)); }
  return Array.from(new Set(out)).slice(0,25);};
const go=async(node,dest,screen,label)=>{const act=t=>[{trigger:{type:'ON_CLICK'},actions:[{type:'NODE',destinationId:dest.id,navigation:'NAVIGATE',transition:t,preserveScrollPosition:false}]}];
  try{await node.setReactionsAsync(act({type:'DISSOLVE',easing:{type:'EASE_OUT'},duration:0.2}));return label;}catch(e1){}
  try{await node.setReactionsAsync(act(null));return label+'(s/trans)';}catch(e2){R.errors.push('link '+label+': '+e2.message);}
  try{const b=node.absoluteBoundingBox,sb=screen.absoluteBoundingBox; const h=figma.createFrame(); h.name='área de toque — '+label; h.fills=[]; screen.appendChild(h); h.layoutPositioning='ABSOLUTE'; h.x=b.x-sb.x; h.y=b.y-sb.y; h.resize(b.width,b.height); await h.setReactionsAsync(act(null)); return label+'(hotspot)';}catch(e3){R.errors.push('hotspot '+label+': '+e3.message);} return null;};
