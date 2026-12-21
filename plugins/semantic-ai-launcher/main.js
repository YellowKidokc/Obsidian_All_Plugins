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

  onunload(){this.stopped=true}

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
        sub.addItem(item=>item.setTitle(name).setDisabled(!!this.busy||unavailable)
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
    if(this.busy||this.stopped)return
    this.busy=true
    const results=new Map(),errors=[]
    let status,stop=false
    const count=(label,state)=>{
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
      if(choice==='all'&&this.includeSeries)plan.push(series)
      const paths=new Map(files.map(f=>[f,f.path]))
      const allowed=new Set(plan.filter(t=>this.command(t[0])).map(t=>t[0]))
      if(allowed.size&&(folder||allowed.has(series[0]))&&!await this.confirm(files,plan,candidates.length-files.length))return
      if(this.addStatusBarItem){
        status=this.addStatusBarItem()
        status.setAttribute('title','Click to stop after the current tool')
        status.onclick=()=>{stop=true;status.setText('Stopping Semantic AI…')}
      }
      let index=0
      const invoke=async([id,label],file)=>{
        if(this.stopped||stop)return
        status?.setText(`Semantic AI · ${index}/${files.length} · ${label}`)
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
          const state=await cmd.callback.forFile(file,()=>this.app.commands.executeCommandById(id+':run-on-note'))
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
      if(!this.stopped)new Notice([(stop?'Stopped · ':'Semantic AI · ')+files.length+(files.length===1?' note':' notes'),...[...results].map(([k,n])=>k+' × '+n),...errors].join('\n'),18000)
    }catch(e){new Notice('Semantic AI · '+e.message,10000)}
    finally{status?.remove();this.busy=false}
  }
}
