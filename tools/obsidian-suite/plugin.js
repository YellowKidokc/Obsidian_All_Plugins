import {Plugin,PluginSettingTab,Setting,Modal,ItemView,Notice} from 'obsidian'
import {spawn} from 'child_process'
import {join} from 'path'
import {registerTraces,loadRows} from '../../plugins/ontology/src/trace'
import jobs from './paper.json'

const folder='Ontology Records/Trace/'
const paper=[...Object.keys(jobs),'15_CONNECTION_MAP','16_PROCESS'].map(id=>'API_'+id)
const series='01_IDENTITY 02_CROSSLINK 03_CONTRADICTION 04_DEPENDENCY 05_CONSILIENCE 06_WORLDVIEW 07_QUESTIONS 08_WORD_MATRIX'.split(' ').map(id=>'SAPI_'+id)
const ref=s=>String(s).replace(/^\[\[(?:O-)?|\]\]$/g,'')
class Inspector extends ItemView {
  constructor(leaf){super(leaf);this.research=false;this.token=0}
  getViewType(){return 'proof-typed-links'}
  getDisplayText(){return 'Typed Links'}
  getIcon(){return 'git-fork'}
  onOpen(){
    this.contentEl.setText('Choose Inspect on a note to load its links.')
    this.registerEvent(this.app.workspace.on('file-open',file=>{if(file&&this.inspecting)this.inspect(file)}))
    return Promise.resolve()
  }
  async inspect(selected){
    this.file=selected;this.inspecting=true
    const current=++this.token
    this.contentEl.empty()
    const {app,contentEl:el,file}=this
    el.createEl('h2',{text:'Typed links'})
    const tools=el.createDiv(),results=el.createDiv()
    const search=tools.createEl('input',{placeholder:'Tag, ID, domain, title or relation'})
    let view='note',rows=[]
    try{
      if(await app.vault.adapter.exists(folder+'ontology-snapshot.json')){
        rows=(await loadRows(app,folder)).map(r=>({...r,path:folder+(r.record==='link'?'L-':'O-')+r.id+'.md'}))
      }
      for(const r of rows){
        for(const path of r.papers||[]){
          const source=app.vault.getAbstractFileByPath(path)
          const cache=source&&app.metadataCache.getFileCache(source)
          r.tags=[...(r.tags||[]),...(cache?.tags||[]).map(x=>x.tag),...[cache?.frontmatter?.tags||[]].flat()]
        }
      }
      for(const f of app.vault.getMarkdownFiles()){
        const m=app.metadataCache.getFileCache(f)?.frontmatter
        if(!m||m.ontology_schema||!['object','edge'].includes(m.record)||!m.id)continue
        // Interchange notes have no trusted crew ledger. Never elevate them through YAML.
        rows.push({...m,record:m.record==='edge'?'link':'object',path:f.path,layer:'api',review_state:m.review_status})
      }
    }catch(e){results.setText(String(e));return}
    if(current!==this.token)return
    const meta=file&&app.metadataCache.getFileCache(file)?.frontmatter
    const draw=()=>{
      results.empty()
      const released=rows.filter(r=>r.layer==='framework'&&r.visibility==='public')
      const publicIds=new Set(released.filter(r=>r.record==='object').map(r=>r.id))
      const visible=this.research?rows:released.filter(r=>r.record==='object'||(publicIds.has(ref(r.from))&&publicIds.has(ref(r.to))))
      const nodes=new Map(visible.filter(r=>r.record==='object').map(r=>[r.id,r]))
      const edges=visible.filter(r=>r.record==='link')
      const ids=new Set([...nodes.values()].filter(r=>r.id===meta?.id||r.papers?.includes(file?.path)||r.path===file?.path).map(r=>r.id))
      const query=search.value.trim().toLowerCase().replace(/^#/,'')
      let count=0
      if(view==='note')results.createEl('h4',{text:file?.basename||'Current note'})
      const direction=r=>r.record!=='link'?'':ids.has(ref(r.from))&&ids.has(ref(r.to))?'Within · ':ids.has(ref(r.from))?'Outgoing · ':ids.has(ref(r.to))?'Incoming · ':''
      
      function show(r){
        const link=results.createEl('button')
        const node=id=>nodes.get(ref(id))?.title||ref(id)
        link.setText(direction(r)+(r.layer==='api'?(r.review_state==='rejected'?'Rejected · ':'Proposal · '):'Framework · ')+(r.record==='link'?node(r.from)+' → '+r.type+' → '+node(r.to):r.title||r.id))
        if(r.layer==='api')link.style.color='var(--color-orange)'
        link.onclick=()=>void app.workspace.openLinkText(r.path,'')
        results.createEl('p',{text:[r.justification||r.plain,r.operation,r.crossing,r.crossing_reason].filter(Boolean).join(' · ')})
        count++
      }
      if(view==='ground'){
        const queue=[...ids],seen=new Set(queue)
        for(const id of queue){
          const n=nodes.get(id)
          if(n)show(n)
          for(const e of edges.filter(x=>ref(x.from)===id&&['derived_from','derives_from','depends_on','presupposes'].includes(x.type))){
            show(e)
            const target=ref(e.to)
            if(!seen.has(target)){seen.add(target);queue.push(target)}
          }
        }
        if(!queue.some(id=>nodes.get(id)?.order===0))results.createEl('p',{text:'No path to a declared ground.'})
      }else for(const r of visible){
        if(view==='note'&&!(r.record==='link'&&(ids.has(ref(r.from))||ids.has(ref(r.to))||r.id===meta?.id)))continue
        if(view==='rejected'&&r.review_state!=='rejected')continue
        if(view==='pending'&&(r.layer!=='api'||r.review_state==='rejected'))continue
        if(view==='crossings'&&!(r.record==='link'&&(r.crossing||nodes.get(ref(r.from))?.order!==nodes.get(ref(r.to))?.order)))continue
        if(query&&!JSON.stringify([r.title,r.id,r.classes,r.tags,r.domains,r.type,r.kind,r.topics,r.class]).toLowerCase().includes(query))continue
        show(r)
      }
      if(!count)results.createEl('p',{text:'No matching records. Refresh the trace or show research proposals.'})
    }
    for(const [id,title] of Object.entries({note:'Incoming & outgoing',ground:'Trace to ground',all:'All',pending:'Unreviewed',rejected:'Rejected',crossings:'Crossings'})){
      tools.createEl('button',{text:title}).onclick=()=>{view=id;if(id==='pending'||id==='rejected'){this.research=true;toggle.setText('Public only')}draw()}
    }
    const toggle=tools.createEl('button',{text:'Show research'})
    toggle.onclick=()=>{this.research=!this.research;toggle.setText(this.research?'Public only':'Show research');draw()}
    search.oninput=()=>{view='all';draw()}
    draw()
  }
}
class MatrixSearch extends Modal {
  constructor(app,file,root){super(app);this.file=file;this.root=root}
  async onOpen(){
    const {app,contentEl:el}=this
    el.createEl('h2',{text:'Word matrix • research candidates'})
    const path=(this.root||this.file?.parent?.parent?.path||'').replace(/^\/|\/$/g,'')
    const dir=(path?path+'/':'')+'_SERIES/30_API_RUNS/'
    const files=app.vault.getFiles().filter(f=>f.path.startsWith(dir+'SAPI_08_WORD_MATRIX__')&&f.name==='word_matrix.json')
      .sort((a,b)=>b.stat.mtime-a.stat.mtime)
    const file=files.find(f=>app.vault.getAbstractFileByPath(f.parent.path+'/receipt.json'))
    if(!file){el.createEl('p',{text:'No completed word matrix for this series.'});return}
    const rows=JSON.parse(await app.vault.read(file))
    const input=el.createEl('input',{placeholder:'Search phrase'})
    const filters=['series_id','paper_id','visibility','status'].map(key=>{
      const menu=el.createEl('select')
      menu.createEl('option',{text:'All '+key,value:''})
      for(const value of new Set(rows.map(row=>row[key]).filter(Boolean)))menu.createEl('option',{text:value,value})
      return [key,menu]
    })
    const list=el.createDiv()
    const norm=x=>String(x||'').trim().toLowerCase().replace(/\s+/g,' ')
    const draw=()=>{
      const q=norm(input.value);list.empty()
      if(!q)return
      const matches=[]
      for(const row of rows){
        if(filters.some(([key,m])=>m.value&&row[key]!==m.value))continue
        const hits={}
        for(const t of row.strong_tags){
          const name=norm(t.tag)
          if(name===q)hits.exact_phrase=100
          else if(name.includes(q))hits.strong_tag=Math.max(hits.strong_tag||0,75*t.weight*q.length/name.length)
        }
        if(hits.exact_phrase)delete hits.strong_tag
        for(const [k,v] of Object.entries({title:50,essence:35,descriptors:12,alt_text:10,filename:2})){
          if([row[k]].flat().some(s=>norm(s).includes(q)))hits[k]=v
        }
        const score=Object.values(hits).reduce((a,b)=>a+b,0)
        if(score)matches.push({row,score,hits})
      }
      for(const {row,score,hits} of matches.sort((a,b)=>b.score-a.score)){
        const button=list.createEl('button',{text:row.title||row.paper_id})
        button.onclick=()=>void app.workspace.openLinkText(row.paper_id,'')
        list.createEl('p',{text:score.toFixed(1)+' • '+Object.keys(hits).join(', ')+' • '+row.essence})
      }
    }
    input.oninput=draw
    for(const [,m] of filters)m.onchange=draw
  }
}
class Settings extends PluginSettingTab {
  constructor(app,plugin){super(app,plugin);this.plugin=plugin}
  display(){
    const el=this.containerEl,p=this.plugin
    el.empty()
    const field=(k,title,desc,area=false)=>{
      const row=new Setting(el).setName(title).setDesc(desc)
      const setup=t=>{
        if(k==='key')t.inputEl.type='password'
        if(area)t.inputEl.rows=6
        t.setValue(p.cfg[k]||'').onChange(async v=>{p.cfg[k]=v;await p.saveData(p.cfg)})
      }
      if(area)row.addTextArea(setup);else row.addText(setup)
    }
    if(p.mode!=='refresh'){
      field('key','DeepSeek API key','Prefer DEEPSEEK_API_KEY. A key entered here is saved as plaintext in this plugin’s local settings.')
      field('model','DeepSeek model','Default deepseek-chat. Run all makes paid requests. Fill missing reuses matching successful slots.')
      if(p.mode==='series'){
        field('seriesRoot','Series folder','Vault-relative. Leave empty for the parent of the active paper folder.')
        field('wordMatrix','SAPI_08 • word matrix','Extra instructions alongside the agreed specification.',true)
      }else field('process','API_16 • process','Extra instructions alongside the agreed specification.',true)
    }
    field('python','Python executable','Optional absolute path to Python 3.10 or newer.')
  }
}
export default class Suite extends Plugin {
  async onload(){
    this.mode=SUITE_MODE
    this.cfg=await this.loadData()||{}
    this.addSettingTab(new Settings(this.app,this))
    const cmd=(id,name,callback)=>this.addCommand({id,name,callback})
    const active=()=>this.app.workspace.getActiveFile()
    // The file is bound only during synchronous Obsidian dispatch. The promise
    // stays with the caller. No plugin instance, workspace event or global queue.
    let pending;
    const runNote = () => {
      if (pending) { pending(); return; }
      const file = this.app.workspace.getActiveFile();
      if (file?.extension === 'md') {
        void Promise.resolve(this.run(this.mode==="refresh"?"annotate":this.mode,"missing",file,true)).then(state => new Notice(String(state || 'Completed')),
          error => new Notice(String(error)));
      } else new Notice('Open a Markdown note first.');
    };
    runNote.forFile = (target, dispatch, progress) => {
      if (pending) throw Error('Command already dispatching');
      let completion;
      pending = () => {
        const file = target;
        pending = undefined;
        completion = Promise.resolve(this.run(this.mode==="refresh"?"annotate":this.mode,"missing",file,true,progress));
      };
      try { dispatch(); }
      finally { pending = undefined; }
      if (!completion) throw Error('Command did not start');
      return completion;
    };
    this.addCommand({id:'run-on-note', name:this.mode==='refresh'?'Build tagged Markdown, private HTML and annotated copy offline':'Run on this note and save proposals', callback:runNote});
    if(this.mode==='refresh'){
      registerTraces(this,'typed-links-trace')
      this.registerView('proof-typed-links',leaf=>new Inspector(leaf))
      const inspect=async()=>{
        const file=active()
        const ws=this.app.workspace
        const leaf=ws.getLeavesOfType('proof-typed-links')[0]||ws.getRightLeaf(false)
        if(!leaf)return
        await leaf.setViewState({type:'proof-typed-links',active:true})
        await ws.revealLeaf(leaf)
        await leaf.view.inspect(file)
      }
      cmd('inspect','Inspect incoming and outgoing links',inspect)
      this.addRibbonIcon('git-fork','Typed Links • Inspect',inspect)
      const refresh=()=>this.run('refresh')
      cmd('refresh','Refresh all traces and reports offline',refresh)
      this.addRibbonIcon('refresh-cw','Typed Links • Refresh offline',refresh)
      cmd('release','Publish cleared framework to local Markdown',()=>this.run('publish'))
      for(const name of ['Health','Promotion queue','Run outcomes'])cmd(name.toLowerCase().replace(' ','-'),'Open '+name,async()=>{
        const path=folder+name+'.md'
        if(await this.app.vault.adapter.exists(path))await this.app.workspace.openLinkText(path,'')
        else new Notice('Refresh traces first.')
      })
    }else{
      if(this.mode==='series')cmd('search-matrix','Search word matrix offline',()=>new MatrixSearch(this.app,active(),this.cfg.seriesRoot).open())
      const go=slot=>this.run(this.mode,slot,active())
      this.addRibbonIcon(this.mode==='paper'?'file-stack':'library-big',this.manifest.name+' • Run all via DeepSeek',()=>go('all'))
      cmd('all','Run all via DeepSeek',()=>go('all'))
      cmd('missing','Fill missing via DeepSeek',()=>go('missing'))
      for(const slot of this.mode==='paper'?paper:series)cmd(slot.toLowerCase().replaceAll('_','-'),'Run '+slot,()=>go(slot))
    }
    cmd('cancel','Stop current job',()=>{if(this.worker&&!this.local)this.worker.kill()})
  }
  onunload(){if(this.worker&&!this.local)this.worker.kill()}
  async run(mode,slot,file,quiet=false,progress=()=>{}){
    if(this.busy){if(quiet)throw Error('Job already running');new Notice('A job is already running.');return}
    const root=this.app.vault.adapter.getBasePath()
    const local=['refresh','publish','annotate'].includes(mode)
    if((!local||mode==='annotate')&&file?.extension!=='md'){if(quiet)throw Error('Invalid paper');new Notice('Open the manuscript first.');return}
    this.busy=true;this.local=local
    const note=quiet?{hide(){},setMessage(){}}:new Notice(this.manifest.name+' • Starting '+mode,0)
    const cfg=local?{root,mode,file:file?.path}:{...this.cfg,root,mode,slot,file:file.path}
    try{
      const interpreter=this.cfg.python?[this.cfg.python]:process.platform==='win32'?['py','python']:['python3','python']
      for(const exe of interpreter){
        try{
          const msg=await new Promise((resolve,reject)=>{
            const env={...process.env,PYTHONUTF8:'1'}
            if(local)delete env.DEEPSEEK_API_KEY
            const script=join(root,this.manifest.dir,'engine','jobs.py')
            const child=this.worker=spawn(exe,[...(exe==='py'?['-3']:[]),'-I','-S','-B','-X','utf8','-u',script],{windowsHide:true,env,shell:false})
            let err='',last=''
            child.stdout.on('data',b=>{last=b.toString().trim().split('\n').pop();note.setMessage(last);progress(last)})
            child.stderr.on('data',b=>err=(err+b).slice(-650))
            child.on('error',reject)
            child.stdin.on('error',()=>{})
            child.on('close',code=>code===0?resolve(last):reject(Error(err||'Stopped')))
            child.stdin.end(JSON.stringify(cfg))
          })
          // SMB may not emit file notifications for a Python worker's writes.
          const adapter=this.app.vault.adapter
          if(adapter.reconcileInternalFile && (mode==='paper'||mode==='annotate')){
            try{
              const dir=(file.parent?.isRoot()?'':file.parent.path+'/')+'02_API'
              if(mode==='annotate'){
                const folder=dir+'/Reading Copies'
                for(const path of (await adapter.list(folder)).files)
                  if(['Annotated','Tagged'].some(kind=>path.startsWith(folder+'/'+file.basename+' - '+kind)))await adapter.reconcileInternalFile(path)
              }else{
                for(const path of (await adapter.list(dir)).folders)
                  if(path.startsWith(dir+'/API_')&&!this.app.vault.getAbstractFileByPath(path))await adapter.reconcileInternalFile(path)
              }
            }catch{progress('Files saved. Refresh the file explorer to see them.')}
          }
          if(quiet&&mode==='annotate')return msg
          if(quiet)return /^0 slots completed/.test(msg)?'already current':'completed'
          new Notice(msg,10000)
          if(mode==='refresh')for(const leaf of this.app.workspace.getLeavesOfType('proof-typed-links')){
            if(leaf.view.inspecting)await leaf.view.inspect(leaf.view.file)
          }
          return
        }catch(e){if(e.code!=='ENOENT')throw e}
      }
      throw Error('Install Python 3.10+ or select its executable in settings.')
    }catch(e){if(quiet)throw e;new Notice(String(e),14000)}
    finally{note.hide();this.busy=false;this.worker=null}
  }
}
