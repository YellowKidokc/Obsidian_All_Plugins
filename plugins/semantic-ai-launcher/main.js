const {Plugin,Notice,TFolder,Modal,PluginSettingTab,Setting}=require('obsidian')

const tools=[
  ['paper-api','Paper API',16],
  ['ontology','Ontology',4],
  ['semantic-ai','Concept Maps',1],
  ['semantic-series-workspace','Series Workspace',0]
]
const series=['series-api','Series API',8]
const all=['all','Run ALL']
const generated=/(^|\/)(02_API|_SERIES|Ontology Records|Framework)(\/|$)/
const eligible=f=>f?.extension==='md' && !generated.test(f.path)

class Estimate extends Modal {
  constructor(app,summary,finish){
    super(app)
    this.summary=summary
    this.finish=finish
    this.approved=false
  }
  onOpen(){
    this.titleEl.setText('Confirm Semantic AI run')
    for(const text of this.summary)this.contentEl.createEl('p',{text})
    new Setting(this.contentEl)
      .addButton(b=>b.setButtonText('Cancel').onClick(()=>this.close()))
      .addButton(b=>b.setButtonText('Run on these notes').setCta().onClick(()=>{
        this.approved=true
        this.close()
      }))
  }
  onClose(){this.finish(this.approved)}
}

class Options extends PluginSettingTab {
  display(){
    this.containerEl.empty()
    new Setting(this.containerEl).setName('Include Series API after Run ALL')
      .setDesc('Also send the entire eligible series and its saved maps to DeepSeek for missing slots. Requires Series API. You will see a confirmation before starting.')
      .addToggle(t=>t.setValue(this.plugin.includeSeries).onChange(async v=>{
        this.plugin.includeSeries=v
        await this.plugin.saveData({includeSeries:v})
      }))
  }
  constructor(app,plugin){super(app,plugin);this.plugin=plugin}
}

module.exports=class Launcher extends Plugin {
  async onload(){
    this.includeSeries=(await this.loadData())?.includeSeries===true
    this.addSettingTab(new Options(this.app,this))
    this.registerEvent(this.app.workspace.on('file-menu',(menu,file)=>this.menu(menu,file)))
    this.registerEvent(this.app.workspace.on('editor-menu',(menu,editor,view)=>this.menu(menu,view.file)))
    for(const [id,name] of [all,...tools]){
      this.addCommand({id,name,callback:()=>this.run(id,this.app.workspace.getActiveFile())})
    }
  }

  onunload(){this.stopped=true;this.panel?.remove()}

  progress(stop){
    if(typeof document==='undefined')return
    this.panel?.remove()
    const panel=this.panel=document.body.createDiv({cls:'semantic-run-progress'})
    panel.setAttribute('role','region')
    panel.setAttribute('aria-label','Semantic AI progress')
    const header=panel.createDiv()
    header.createEl('strong',{text:'Semantic AI'})
    const time=header.createEl('small')
    const hide=header.createEl('button',{text:'Hide'})
    hide.onclick=()=>panel.hide()
    const note=panel.createDiv({cls:'semantic-note'})
    const step=panel.createEl('strong')
    const bar=panel.createEl('progress')
    const rows=new Map()
    const list=panel.createDiv()
    const cancel=panel.createEl('button',{text:'Stop after this tool'})
    cancel.onclick=()=>{stop();cancel.setText('Stopping after current tool…');cancel.disabled=true}
    const start=Date.now()
    const clock=setInterval(()=>{
      const sec=Math.floor((Date.now()-start)/1000)
      time.setText(Math.floor(sec/60)+'m '+sec%60+'s')
    },1000)
    return {
      begin:(file,i,total,plan)=>{
        note.setText(i+'/'+total+'  ·  '+file.name)
        note.title=file.path
        list.empty()
        rows.clear()
        for(const [,label] of plan)rows.set(label,list.createDiv({text:label+' · queued'}))
      },
      update:(label,message)=>{
        step.setText(message)
        const m=message.match(/(\d+)\/(\d+)/)
        if(m){bar.max=Number(m[2]);bar.value=Number(m[1])-1}
        else bar.removeAttribute('value')
        rows.get(label)?.setText(label+' · running')
      },
      done:(label,state)=>rows.get(label)?.setText(label+' · '+state),
      close:()=>{clearInterval(clock);panel.remove()}
    }
  }

  command(id){
    const manager=this.app.commands
    const name=id+':run-on-note'
    const command=manager.findCommand?.(name)??manager.commands?.[name]
    const enabled=this.app.plugins?.enabledPlugins
    if(enabled && !enabled.has(id))return
    if(typeof command?.callback?.forFile==='function')return command
  }

  menu(menu,file){
    if(!(file instanceof TFolder)&&!eligible(file))return
    menu.addItem(parent=>{
      parent.setTitle('Semantic AI').setIcon('brain')
      const sub=parent.setSubmenu()
      for(const [id,name] of [all,...tools]){
        if(id==='paper-api')sub.addSeparator()
        const unavailable=id!=='all'&&!this.command(id)
        sub.addItem(item=>item.setTitle(this.busy&&id==='all'?'Show progress':name).setDisabled((!!this.busy&&id!=='all')||unavailable)
          .onClick(()=>this.run(id,file)))
      }
    })
  }

  async confirm(files,plan,excluded){
    let tokens=0
    for(const f of files)tokens+=Math.ceil((await this.app.vault.cachedRead(f)).length/3.5)
    const active=plan.filter(([id])=>this.command(id))
    const calls=active.reduce((sum,t)=>sum+t[2],0)
    const summary=[
      files.length+' Markdown notes · '+excluded+' generated notes excluded.',
      'Available tools — '+active.map(t=>t[1]).join(', '),
      'Rough estimate — '+tokens.toLocaleString()+' source tokens. About '+(tokens*calls).toLocaleString()+' input tokens if each standard stage reads the text once.',
      'This excludes prompts, output, extra passes, cached work and other papers. Actual usage can differ substantially. Configured providers may charge you. Classifications are saved as proposals.'
    ]
    if(plan.includes(series))summary.push('Series API also reads other numbered papers and maps outside this selection. Their tokens are additional.')
    return new Promise(resolve=>new Estimate(this.app,summary,resolve).open())
  }

  async run(choice,target){
    if(this.busy){this.panel?.show();return}
    if(this.stopped)return
    this.busy=true
    const results=new Map(),errors=[]
    let status,progress,stop=false
    const count=(label,state)=>{
      progress?.done(label,state)
      const key=label+' — '+state
      results.set(key,(results.get(key)||0)+1)
    }
    try{
      const folder=target instanceof TFolder
      if(!folder&&!eligible(target))throw Error('Choose a Markdown manuscript.')
      const prefix=folder&&!target.isRoot()?target.path+'/':''
      const candidates=folder?this.app.vault.getMarkdownFiles().filter(f=>f.path.startsWith(prefix)):[target]
      const files=candidates.filter(eligible).sort((a,b)=>a.path.localeCompare(b.path))
      if(!files.length)throw Error('No eligible Markdown notes.')
      const plan=choice==='all'?[...tools]:tools.filter(t=>t[0]===choice)
      if(choice==='all'&&this.command('typed-links'))plan.push(['typed-links','Annotated copy',0])
      if(choice==='all'&&this.includeSeries)plan.push(series)
      const paths=new Map(files.map(f=>[f,f.path]))
      const allowed=new Set(plan.filter(t=>this.command(t[0])).map(t=>t[0]))
      if(allowed.size&&(folder||allowed.has(series[0]))&&!await this.confirm(files,plan,candidates.length-files.length))return
      progress=this.progress(()=>{stop=true})
      if(this.addStatusBarItem){
        status=this.addStatusBarItem()
        status.setAttribute('title','Show Semantic AI progress')
        status.onclick=()=>this.panel?.show()
      }
      let index=0
      const invoke=async([id,label],file)=>{
        if(this.stopped||stop)return
        status?.setText(`Semantic AI · ${index}/${files.length} · ${label}`)
        const show=message=>{
          this.currentStep=message
          progress?.update(label,message)
          status?.setText('Semantic AI · '+message)
        }
        show(label+' · checking saved work')
        const cmd=this.command(id)
        if(!cmd||!allowed.has(id)){count(label,'skipped (disabled, missing or outdated)');return}
        try{
          if(file.path!==paths.get(file)||this.app.vault.getAbstractFileByPath(file.path)!==file)throw Error('Note moved or removed')
          for(const leaf of this.app.workspace.getLeavesOfType('markdown')){
            if(leaf.view.file===file && typeof leaf.view.save==='function')await leaf.view.save()
          }
          if(this.stopped||stop)return
          // Obsidian returns a dispatch boolean. The registered callback supplies the
          // actual completion promise and binds the file for this synchronous dispatch.
          const state=await cmd.callback.forFile(file,()=>this.app.commands.executeCommandById(id+':run-on-note'),show)
          count(label,state||'completed')
        }catch(e){
          count(label,'failed')
          if(errors.length<5)errors.push(label+' / '+paths.get(file)+' — '+String(e?.message||e).trim().split('\n').pop().slice(0,180))
        }
      }
      const groups=new Set()
      for(const file of files){
        if(this.stopped||stop)break
        index++
        progress?.begin(file,index,files.length,plan)
        for(const tool of plan)if(tool!==series)await invoke(tool,file)
      }
      if(plan.includes(series)&&!stop){
        for(const f of files){
          if(!/(^|\/)\d+_([^/]+)\/01_[^/]+\.md$/i.test(f.path))continue
          const home=f.path.split('/').slice(0,-2).join('/')
          if(groups.has(home))continue
          groups.add(home)
          await invoke(series,f)
        }
        if(!groups.size)count(series[1],allowed.has(series[0])?'skipped (no numbered manuscript)':'skipped (disabled, missing or outdated)')
      }
      if(!this.stopped)new Notice(this.lastSummary=[(stop?'Stopped · ':'Semantic AI · ')+files.length+(files.length===1?' note':' notes'),...[...results].map(([k,n])=>k+' × '+n),...errors].join('\n'),18000)
    }catch(e){new Notice('Semantic AI · '+e.message,10000)}
    finally{progress?.close();status?.remove();this.currentStep=null;this.busy=false}
  }
}
