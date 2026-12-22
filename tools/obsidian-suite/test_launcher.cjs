const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),Module=require('node:module')
const spawn=require('node:child_process').spawn
const dist=path.resolve(process.argv[2])
const base=fs.mkdtempSync(path.join(require('node:os').tmpdir(),'launcher-'))
const source=process.argv[3]?fs.readFileSync(process.argv[3],'utf8'):'# Sample\n\nEvery instrument needs calibration.\n'
const prose=source.replace(/(?:\r?\n){0,2}%%--- SEMANTIC TAGS ---%%[\s\S]*?%%--- END SEMANTIC TAGS ---%%/g,'')
const quote=source.split('\n').find(line=>line.trim().length>8&&!line.startsWith('#')).slice(0,60)
const notices=[],events={},commands={},enabledPlugins=new Set(),order=[],files=new Map()
class TFolder{constructor(path){this.path=path} isRoot(){return this.path==='/'}}
class TFile{constructor(path){this.path=path;this.extension='md'}}
const target=new TFile('Test/01_GOD_AS_ROOT/01_GI.01.GOD_AS_ROOT.md')
const other=new TFile('Other/Elsewhere.md')
const local=p=>path.join(base,p)
function create(p,text){
  fs.mkdirSync(path.dirname(local(p)),{recursive:true})
  fs.writeFileSync(local(p),text)
  const f=new TFile(p)
  files.set(p,f)
  return f
}
for(const f of [target,other]){create(f.path,f===target?source:'Other');files.set(f.path,f)}
const read=p=>fs.readFileSync(local(p),'utf8')
const adapter={getBasePath:()=>base,exists:async p=>fs.existsSync(local(p)),read:async p=>read(p),
 mkdir:async p=>fs.mkdirSync(local(p),{recursive:true}),write:async(p,s)=>create(p,s)}
const app={commands:{commands,findCommand:id=>commands[id],executeCommandById(id){
  order.push(id.split(':')[0]);commands[id].callback();return true
}},plugins:{enabledPlugins},workspace:{getActiveFile:()=>other,getLeavesOfType:()=>[],
 on:(k,v)=>{(events[k]??=[]).push(v)}},vault:{adapter,configDir:'config',on(){},
 read:async f=>read(f.path),cachedRead:async f=>read(f.path),readBinary:async f=>new TextEncoder().encode(read(f.path)).buffer,
 process:async(f,fn)=>fs.writeFileSync(local(f.path),fn(read(f.path))),create:async(p,s)=>create(p,s),
 createFolder:async p=>{await adapter.mkdir(p);files.set(p,new TFolder(p))},
 getAbstractFileByPath:p=>files.get(p),getMarkdownFiles:()=>[...files.values()].filter(f=>f.extension==='md')}}
class Plugin{
 async loadData(){return null}
 addCommand(c){commands[this.manifest.id+':'+c.id]=c}
 registerView(){} registerMarkdownCodeBlockProcessor(){} registerEvent(){} addRibbonIcon(){}
 addSettingTab(){} registerEditorExtension(){} registerMarkdownPostProcessor(){}
}
let approve=false,estimate,requests=0,ontologyCalls=0
class Blank{}
const obs={Plugin,TFile,TFolder,ItemView:Blank,MarkdownRenderChild:Blank,PluginSettingTab:Blank,
 Modal:class{open(){estimate=this.summary;this.finish(approve)}},
 Notice:class{constructor(s){notices.push(s)} hide(){}setMessage(){}},normalizePath:v=>v,
 requestUrl:async req=>{
   requests++
   const prompt=JSON.parse(req.body).messages.map(m=>m.content).join('')
   assert(!prompt.includes('<!--ontology:v1 ')&&!prompt.includes('%%--- SEMANTIC TAGS ---%%'))
   const label='Private ontology fixture'
   const responses=['Example',[{label,quote}],[{label,answers:[null,null,null,null]}],
     {objects:[{label,kind:'claim',classes:[],domains:[],orders:[1],status:'open',plain:'Example',review:'Review'}],edges:[]}]
   const answer=order.at(-1)==='semantic-ai'?[{type:'Claim',label:'Concept fixture'}]:responses[ontologyCalls++%4]
   assert(answer,'unexpected provider request')
   return {status:200,json:{choices:[{message:{content:JSON.stringify(answer)}}]}}
 }}
const original=Module._load
Module._load=function(name,...args){
 if(name==='obsidian')return obs
 if(name==='@codemirror/state')return {StateEffect:{define:()=>({})}}
 if(name==='@codemirror/view')return {ViewPlugin:{fromClass(){}},WidgetType:Blank}
 if(name==='child_process')return {spawn:()=>spawn('python',['-I','-B',path.join(__dirname,'test_launch_worker.py'),path.join(dist,'plugins',order.at(-1),'engine')])}
 return original.call(this,name,...args)
}
async function load(id){
 const dir=path.join(dist,'plugins',id)
 const mod=require(dir+'/main.js')
 const p=new (mod.default||mod)()
 p.manifest={...require(dir+'/manifest.json'),dir:'config/plugins/'+id}
 p.app=app;enabledPlugins.add(id)
 await p.onload()
 if(p.settings?.providers){
   p.settings.provider='openai'
   p.settings.providers.openai.apiKey='fixture'
   p.settings.paperTasks='';p.settings.seriesTasks=''
 }
 return p
}
class Menu {
 items=[]
 addSeparator(){this.items.push('-')}
 addItem(build){
   const item={setTitle(t){this.title=t;return this},setIcon(){return this},setDisabled(d){this.disabled=d;return this},
     onClick(fn){this.go=fn;return this},setSubmenu(){return this.sub=new Menu()}}
   build(item);this.items.push(item)
 }
}
function menu(event,file){
 const m=new Menu()
 assert.equal(events[event].length,1)
 events[event][0](m,...(event==='editor-menu'?[{}, {file}]:[file]))
 assert.equal(m.items.length,1)
 assert.equal(m.items[0].title,'Semantic AI')
 const items=m.items[0].sub.items
 assert.deepEqual(items.map(i=>i.title||i),['Run ALL','-','Paper API','Ontology','Concept Maps','Series Workspace'])
 return items
}
;(async()=>{
 const ids=['paper-api','ontology','semantic-ai','semantic-series-workspace']
 for(const id of ids) await load(id)
 const launcher=await load('semantic-ai-launcher')
 assert.equal(requests,0)
 assert.equal(Object.keys(commands).filter(k=>k.startsWith('semantic-ai-launcher:')).length,5)
 const folder=new TFolder('Test')
 await menu('file-menu',folder)[0].go()
 assert.equal(order.length,0);assert.match(estimate.join(' '),/tokens/)
 await menu('file-menu',target)[0].go()
 assert.deepEqual(order,ids)
 assert.equal(notices.length,1,notices.join('\n'))
 assert.doesNotMatch(notices[0],/failed|skipped/)
 const after=read(target.path)
 assert(after.startsWith(prose))
 for(const line of source.split('\n').filter(l=>l.startsWith('%%tag::')))assert(after.includes(line))
 assert.equal(read(other.path),'Other')
 assert.equal((after.match(/<!--ontology:v1 /g)||[]).length,1)
 const block=after.split('<!--ontology:v1 ')[1].split(' :ontology-->')[0]
 assert(!block.includes('Concept fixture'))
 const record=JSON.parse(block)[0].metadata.record
 assert(read(record).includes('Private ontology fixture')&&!read(record).includes('Concept fixture'))
 const semantic=after.split('%%--- SEMANTIC TAGS ---%%')[1]
 assert(semantic.includes('Concept fixture')&&!semantic.includes('Private ontology fixture'))
 assert.equal(fs.readdirSync(local('Test/01_GOD_AS_ROOT/02_API')).length,16)
 const output='Series Workspace Outputs'
 const draft=JSON.parse(read(output+'/'+fs.readdirSync(local(output))[0]))
 assert.equal(draft.source.quote,prose)
 await menu('editor-menu',target)[0].go()
 assert.equal(read(target.path),after)
 assert.equal(requests,5)
 assert.equal((notices.at(-1).match(/current/g)||[]).length,4,notices.at(-1))
 await load('series-api')
 launcher.includeSeries=true
 const second=create('Test/02_OTHER/01_OTHER.md',source)
 approve=true
 await menu('file-menu',folder)[0].go()
 assert.match(estimate.join(' '),/other numbered papers/)
 assert.doesNotMatch(notices.at(-1),/failed|skipped/)
 assert.deepEqual(order.slice(-9),[...ids,...ids,'series-api'])
 assert.equal(fs.readdirSync(local('Test/_SERIES/30_API_RUNS')).length,8)
 assert.equal(requests,10)
 assert.notEqual(read(second.path),after)
 // A named legacy JSON block and the current HTML comment must read identically.
 const legacy=after.replace('<!--ontology:v1 ','%%--- ONTOLOGY TAGS ---%%\n').replace(' :ontology-->','\n%%--- END ONTOLOGY TAGS ---%%')
 fs.writeFileSync(local(target.path),legacy)
 await menu('editor-menu',target)[3].go()
 assert.match(notices.at(-1),/already current/)
 assert.equal(read(target.path),legacy)
 fs.writeFileSync(local(target.path),after)
 launcher.includeSeries=false
 enabledPlugins.delete('ontology')
 assert(menu('file-menu',target)[3].disabled)
 create('Test/02_API/skip.md','Output')
 const broken=commands['paper-api:run-on-note'].callback
 broken.forFile=async()=>{throw Error('Simulated failure')}
 approve=true
 await menu('file-menu',folder)[0].go()
 assert.match(notices.at(-1),/Paper API — failed/)
 assert.match(notices.at(-1),/Ontology — skipped/)
 assert.match(notices.at(-1),/Concept Maps — already current/)
 assert.match(notices.at(-1),/2 notes/)
 enabledPlugins.add('ontology')
 fs.writeFileSync(local(target.path),'Updated paper\n\n'+after)
 await menu('editor-menu',target)[3].go()
 assert.match(notices.at(-1),/completed/)
 assert.equal(ontologyCalls,12)
 assert.equal(read(target.path).split('%%--- SEMANTIC TAGS ---%%')[1].split('%%--- END SEMANTIC TAGS ---%%')[0],
              semantic.split('%%--- END SEMANTIC TAGS ---%%')[0])
 console.log('PASS menus, palette, cancellation, 16 outputs, metadata isolation, draft, repeat, disabled and failed commands',source.length,'characters')
})().catch(e=>{console.error(e,notices);process.exitCode=1}).finally(()=>fs.rmSync(base,{recursive:true,force:true}))
