const fs=require('fs'),assert=require('assert/strict'),Module=require('module'),path=require('path');
const old=Module._load,dist=process.argv[2];
let requests=0,spawns=0,scans=0;
class Plugin{
  async loadData(){return {}}
  addSettingTab(s){this.settings=s}
  addCommand(c){this.commands[c.id]=c}
  addRibbonIcon(id,label,fn){this.ribbons.push(fn)}
  registerMarkdownCodeBlockProcessor(){}
  registerView(){}
}
class Blank {}
const obs={Plugin,Modal:Blank,ItemView:Blank,MarkdownRenderChild:Blank,PluginSettingTab:Blank,Notice:class{hide(){}setMessage(){}},requestUrl:()=>requests++}
Module._load=function(name,...args){
 if(name==='obsidian')return obs
 if(name==='child_process')return {spawn(...args){
    spawns++;
    assert(args[1].includes('-I')&&!args[2].shell)
    const p=new (require('events').EventEmitter)
    p.stdin=new (require('events').EventEmitter)
    p.stdout=new (require('events').EventEmitter)
    p.stderr=new (require('events').EventEmitter)
    p.stdin.end=s=>{p.conf=JSON.parse(s);setImmediate(()=>p.emit('close',0))}
    return p
 }}
 return old.call(this,name,...args)
}
;(async()=>{
for(const [id,total] of [['paper-api',19],['series-api',12],['typed-links',7]]){
 const pkg=path.join(dist,'plugins',id)
 const Tool=require(pkg+'/main.js').default
 const p=new Tool()
 p.manifest={...require(pkg+'/manifest.json'),dir:'config/plugins/'+id}
 p.commands={};p.ribbons=[]
 p.app={workspace:{getActiveFile:()=>({path:'02_Test/01_Paper.md',extension:'md'}),getLeavesOfType:()=>[]},vault:{getMarkdownFiles(){scans++},adapter:{getBasePath:()=>'/tmp/Vault'}}}
 const before=spawns;await p.onload()
 assert.equal(scans+requests+spawns-before,0)
 assert.equal(Object.keys(p.commands).length,total)
 p.cfg.key='local-secret'
 const cmd=p.commands[id==='typed-links'?'refresh':'all']
 const run=cmd.callback()
 const cfg=p.worker.conf
 assert.equal(cfg.mode,{'paper-api':'paper','series-api':'series','typed-links':'refresh'}[id])
 if(cfg.mode==='refresh')assert.equal(cfg.key,undefined)
 else assert.equal(cfg.file,'02_Test/01_Paper.md')
 await cmd.callback()
 await run
 assert.equal(spawns-before,1)
 p.onunload()
 console.log('PASS',id,'startup, command registration, explicit action and duplicate lock')
}
})().catch(e=>{console.error(e);process.exitCode=1})
