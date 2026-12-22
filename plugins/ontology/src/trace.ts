import {App, MarkdownRenderChild, Plugin, TFile} from 'obsidian';
import {digest} from './workflow';

export type Row = Record<string,any>;
const ref=(s:string)=>s.slice(4,-2);
const needs=new Set(['depends_on','derived_from','presupposes']);
const evidence=new Set(['supports','independently_confirms']);
const statusColors:Record<string,string>={derived:'green',converged:'blue',open:'yellow',fitted:'purple',broke:'red',disputed:'orange',corrected:'cyan',superseded:'pink'};

export function analyze(rows:Row[],includeAPI:boolean){
  const visible=rows.filter(r=>includeAPI||r.layer==='framework');
  const nodes=new Map<string,Row>(visible.filter(r=>r.record==='object').map(n=>[n.id,n]));
  const edges=visible.filter(r=>r.record==='link'&&nodes.has(ref(r.from))&&nodes.has(ref(r.to)));
  const back=new Map<string,Set<string>>(), forward=new Map<string,Set<string>>();
  const incoming=new Set<string>(), support=new Map<string,Set<string>>();
  function add(m:Map<string,Set<string>>,a:string,b:string){
    if(!m.has(a))m.set(a,new Set());
    m.get(a)!.add(b);
  }
  for(const e of edges){
    const a=ref(e.from),b=ref(e.to);
    incoming.add(b);
    if(needs.has(e.type)){add(back,a,b);add(forward,b,a);}
    if(evidence.has(e.type)) add(support,b,a);
  }
  function walk(start:string,reverse=false){
    const queue=[start], seen=new Set(queue);
    const map=reverse?forward:back;
    for(const id of queue)for(const next of map.get(id)||[]){
      if(!seen.has(next)){seen.add(next);queue.push(next);}
    }
    return queue.slice(1);
  }
  const rooted=new Set([...nodes.values()].filter(n=>n.orders.includes(0)).map(n=>n.id));
  for(const id of rooted)for(const child of forward.get(id)||[])rooted.add(child);
  const claims=[...nodes.values()].filter(n=>/claim|premise|answer|conclusion|assertion|axiom/i.test(n.kind));
  const explicit=edges.filter(e=>e.type==='contradicts');
  const possible:Row[]=[];
  const statements=new Map<string,Row>();
  for(const n of nodes.values()) statements.set(n.title.toLowerCase().trim(),n);
  for(const [label,n] of statements){
    const positive=label.replace(/\bnot\s+|^no\s+/,'');
    if(positive!==label&&statements.has(positive)) possible.push(n,statements.get(positive)!);
  }
  return {nodes,edges,walk,rooted,health:{
    'No path to a declared root':claims.filter(n=>!rooted.has(n.id)),
    'Unjustified crossings':edges.filter(e=>e.flags.includes('unnamed_crossing')),
    'Declared contradictions':explicit,
    'API contradictions touching the framework':explicit.filter(e=>e.layer==='api'&&[ref(e.from),ref(e.to)].some(id=>nodes.get(id)?.layer==='framework')),
    'Missing independence rationale':edges.filter(e=>e.flags.includes('missing_independence')),
    'Possible conflicts • wording only':possible,
    'Thin support • at least two direct dependents and fewer than two supporting objects':
      claims.filter(n=>(forward.get(n.id)?.size||0)>=2&&(support.get(n.id)?.size||0)<2),
    'Orphans • no incoming link':[...nodes.values()].filter(n=>!incoming.has(n.id))
  }};
}

export function queueFor(rows:Row[]){
  const g=analyze(rows,true);
  const reach=new Map<string,Set<string>>();
  for(const e of g.edges){
    for(const [id,other] of [[ref(e.from),ref(e.to)],[ref(e.to),ref(e.from)]]){
      if(!reach.has(id))reach.set(id,new Set());
      if(g.nodes.get(other)?.layer==='framework')reach.get(id)!.add(other);
    }
  }
  return rows.filter(r=>r.layer==='api'&&r.review_state!=='rejected').map(row=>{
    const touched=new Set<string>();
    for(const id of row.record==='link'?[ref(row.from),ref(row.to)]:[row.id]){
      if(g.nodes.get(id)?.layer==='framework') touched.add(id);
      if(row.record==='object')for(const n of reach.get(id)||[]) touched.add(n);
      for(const n of g.walk(id,true)) if(g.nodes.get(n)?.layer==='framework') touched.add(n);
    }
    return {row,score:touched.size};
  }).sort((a,b)=>b.score-a.score);
}

export async function loadRows(app:App,folder:string){
  const path=folder+'ontology-snapshot.json';
  const seals:Record<string,{properties:string}>=JSON.parse(await app.vault.adapter.read(path));
  const rows:Row[]=[];
  for(const key of Object.keys(seals)){
    if(!/^[OL]-[a-zA-Z0-9_-]+$/.test(key))continue;
    const file=app.vault.getAbstractFileByPath(folder+key+'.md');
    if(!(file instanceof TFile))throw Error('Missing record '+key);
    const fm=app.metadataCache.getFileCache(file)?.frontmatter;
    if(!fm)throw Error('Properties unavailable for '+key);
    const data:Row={};
    for(const k of Object.keys(fm).sort())if(k!=='position')data[k]=fm[k];
    if(await digest(JSON.stringify(data))!==seals[key].properties)throw Error('Changed record '+key+'. Rebuild from reviewed sources.');
    rows.push(data);
  }
  return rows;
}

class Trace extends MarkdownRenderChild {
  api=false;
  active=false;
  generation=0;
  constructor(el:HTMLElement,private app:App,private path:string,private mode:string){super(el);}
  onload(){
    const folder=this.path.slice(0,this.path.lastIndexOf('/')+1);
    const refresh=()=>void this.render(folder);
    const button=this.containerEl.createEl('button',{text:'Open '+this.mode+' • local records'});
    button.onclick=()=>{this.active=true;refresh();};
    let timer:number;
    const changed=(p:string)=>{
      if(!this.active||p.slice(0,p.lastIndexOf('/')+1)!==folder)return;
      window.clearTimeout(timer);
      timer=window.setTimeout(refresh,300);
    };
    this.register(()=>{window.clearTimeout(timer);this.generation++;});
    this.registerEvent(this.app.metadataCache.on('changed',file=>changed(file.path)));
    this.registerEvent(this.app.vault.on('delete',file=>changed(file.path)));
    this.registerEvent(this.app.vault.on('modify',file=>{if(file.name==='ontology-snapshot.json')changed(file.path);}));
  }
  async render(folder:string){
    const el=this.containerEl, version=++this.generation;
    el.empty();
    let rows:Row[];
    try{rows=await loadRows(this.app,folder);}
    catch(e){if(version===this.generation)el.setText(String(e));return;}
    if(version!==this.generation)return;
    const line=(r:Row,detail='')=>{
      const link=el.createEl('a',{cls:'internal-link',text:(r.layer==='api'?'Proposed • ':'')+(r.title||r.type)+' · '+r.status});
      link.style.display='block';
      link.style.color='var(--color-'+(r.layer==='api'?'orange':statusColors[r.status]||'blue')+')';
      link.onclick=()=>void this.app.workspace.openLinkText(folder+(r.record==='link'?'L-':'O-')+r.id,this.path);
      if(detail)el.createEl('p',{text:detail});
    };
    const group=(title:string,items:Row[])=>{
      el.createEl('h4',{text:title+' ('+items.length+')'});
      for(const r of items)line(r,r.justification);
      if(!items.length)el.createEl('p',{text:'No matching record in this view.'});
    };
    if(this.mode==='health'){
      for(const api of [false,true]){
        el.createEl('h3',{text:api?'Research • both layers':'Framework'});
        for(const [label,items] of Object.entries(analyze(rows,api).health))group(label,items);
      }
      return;
    }
    if(this.mode==='queue'){
      for(const {row,score} of queueFor(rows))line(row,score+' framework objects affected');
      return;
    }
    if(this.mode==='runs'){
      const stats=new Map<string,number[]>();
      for(const row of rows)for(const run of row.runs||[row.run]){
        if(!run)continue;
        const counts=stats.get(run)||[0,0];
        counts[0]++;if(row.layer==='framework')counts[1]++;
        stats.set(run,counts);
      }
      for(const [id,[all,count]] of stats)el.createEl('p',{text:id+' • '+count+' promoted / '+all+' proposals'});
      return;
    }
    const toggle=el.createEl('button',{text:this.api?'Framework only':'Show API proposals'});
    toggle.onclick=()=>{this.api=!this.api;void this.render(folder);};
    const g=analyze(rows,this.api);
    const id=this.path.slice(folder.length+2,-3);
    if(this.mode==='link'){
      const e=g.edges.find(e=>e.id===id);
      if(!e){el.createEl('p',{text:'Outside the framework.'});return;}
      line(g.nodes.get(ref(e.from))!);line(e,e.justification);line(g.nodes.get(ref(e.to))!,e.source);
      return;
    }
    const node=g.nodes.get(id);
    if(!node){el.createEl('p',{text:'No accepted version in the framework.'});return;}
    line(node,node.plain);
    group('Backward • requirements',g.walk(id).map(k=>g.nodes.get(k)!));
    if(!g.rooted.has(id))el.createEl('p',{text:'No documented path to a declared root.'});
    group('Forward • dependent claims',g.walk(id,true).map(k=>g.nodes.get(k)!));
    const adjacent=g.edges.filter(e=>ref(e.from)===id||ref(e.to)===id);
    group('Sideways • bridges',adjacent.filter(e=>e.type==='corresponds_to'));
    group('Outward • evidence and challenges',adjacent.filter(e=>!needs.has(e.type)&&e.type!=='corresponds_to'));
    group('Reasons for direct dependencies',adjacent.filter(e=>needs.has(e.type)));
  }
}
export function registerTraces(plugin:Plugin,language='ontology-trace'){
  plugin.registerMarkdownCodeBlockProcessor(language,(source,el,ctx)=>{
    ctx.addChild(new Trace(el,plugin.app,ctx.sourcePath,source.trim()));
  });
}
