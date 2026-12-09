const R={errors:[],diag:{},removed:0,seg:0,hex:0,left:[]};
const page=await figma.getNodeByIdAsync('2:3'); await figma.setCurrentPageAsync(page);
const _cols=await figma.variables.getLocalVariableCollectionsAsync(); const _cn={}; for(const c of _cols)_cn[c.id]=c.name;
const ALLV=await figma.variables.getLocalVariablesAsync(); const VV={},BYID={}; for(const v of ALLV){VV[_cn[v.variableCollectionId]+'/'+v.name]=v;BYID[v.id]=v;}
const h2=n=>Math.round(n*255).toString(16).padStart(2,'0');
const hexOf=v=>{let x=v; for(let i=0;i<8;i++){const val=Object.values(x.valuesByMode)[0]; if(val&&val.type==='VARIABLE_ALIAS'){x=BYID[val.id]; if(!x) return null; continue;} if(val&&typeof val==='object'&&'r' in val) return ('#'+h2(val.r)+h2(val.g)+h2(val.b)).toUpperCase(); return null;} return null;};
const LIGHT=ALLV.filter(v=>(_cn[v.variableCollectionId]==='Tema'||_cn[v.variableCollectionId]==='EMPRESAX status & séries')&&v.resolvedType==='COLOR'&&VV['Tema escuro/'+v.name]);
const isFg=n=>/foreground|texto/.test(n);
const byHex={}; for(const v of LIGHT){const h=hexOf(v); if(!h) continue; (byHex[h]=byHex[h]||[]).push(v.name);}
const pickName=(h,text)=>{const c=byHex[h]; if(!c) return null; const pref=c.filter(n=>text?isFg(n):!isFg(n)); const order=text?['foreground','card-foreground','muted-foreground','primary']:['background','card','muted','primary']; for(const o of order) if(pref.includes(o)) return o; return (pref[0]||c[0]);};
const toDark=(p,text)=>{ if(p.type!=='SOLID') return null;
  if(p.boundVariables&&p.boundVariables.color){const v=BYID[p.boundVariables.color.id]; const cn=v&&_cn[v.variableCollectionId]; if(cn==='Tema escuro') return null; if(v&&VV['Tema escuro/'+v.name]) return figma.variables.setBoundVariableForPaint(p,'color',VV['Tema escuro/'+v.name]); }
  const h=('#'+h2(p.color.r)+h2(p.color.g)+h2(p.color.b)).toUpperCase(); const nm=pickName(h,text); if(nm){R.hex++; return figma.variables.setBoundVariableForPaint(p,'color',VV['Tema escuro/'+nm]);} return null; };
await Promise.all([figma.loadFontAsync({family:'Arimo',style:'Regular'}),figma.loadFontAsync({family:'Arimo',style:'Bold'})]);
const dark=await figma.getNodeByIdAsync('22:1013');
// diagnóstico
try{ const t=dark.findAll(n=>n.type==='TEXT'&&n.characters==='Vencidas')[0]; if(t) R.diag.kpiTitle={fills:JSON.stringify(t.fills).slice(0,300),bv:JSON.stringify(t.boundVariables||{}).slice(0,300)}; }catch(e){R.errors.push('diag '+e.message);}
const nodes=[dark].concat(dark.findAll(()=>true));
for(const x of nodes){
  try{
    if(x.type==='TEXT'){
      const segs=x.getStyledTextSegments(['fills']);
      for(const s of segs){ const nf=s.fills.map(p=>toDark(p,true)||p); if(nf.some((p,i)=>p!==s.fills[i])){ x.setRangeFills(s.start,s.end,nf); R.seg++; } }
    } else if('fills' in x && Array.isArray(x.fills) && x.fills.length){ const nf=x.fills.map(p=>toDark(p,false)||p); if(nf.some((p,i)=>p!==x.fills[i])) x.fills=nf; }
    if('strokes' in x && Array.isArray(x.strokes) && x.strokes.length){ const nf=x.strokes.map(p=>toDark(p,x.type==='VECTOR')||p); if(nf.some((p,i)=>p!==x.strokes[i])) x.strokes=nf; }
  }catch(e){R.errors.push('remap '+x.name+': '+e.message);}
}
// textos ainda claros/escuros sem ligação ao Tema escuro
for(const t of dark.findAllWithCriteria({types:['TEXT']})){ try{ const f=t.fills; if(Array.isArray(f)&&f[0]&&f[0].type==='SOLID'){ const b=f[0].boundVariables&&f[0].boundVariables.color; const v=b&&BYID[b.id]; if(!v||_cn[v.variableCollectionId]!=='Tema escuro') R.left.push(t.characters.slice(0,20)+':'+(v?_cn[v.variableCollectionId]+'/'+v.name:'sem var')); } }catch(e){} }
R.left=R.left.slice(0,15);
// limpar áreas de toque sem reação
for(const id of ['22:396','22:531','22:829','22:1013']){ const s=await figma.getNodeByIdAsync(id); if(!s) continue; for(const h of s.children.filter(n=>n.name.indexOf('área de toque')===0)){ if(!h.reactions||h.reactions.length===0){ h.remove(); R.removed++; } } }
R.flow=page.flowStartingPoints;
return R;
