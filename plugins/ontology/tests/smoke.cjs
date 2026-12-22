const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict'),Module=require('node:module');
const base=process.argv[2]||fs.mkdtempSync('/tmp/ontology-');
const old=Module._load;
const io=[],requests=[],messages=[],views=[];
let preview,fail=false;
class Plugin{
 async loadData(){return null}
 registerView(id){views.push(id)}
 registerMarkdownCodeBlockProcessor(){} registerEvent(){} addRibbonIcon(){} addSettingTab(){} addCommand(){} 
}
const source='I heard my child cry and knew I needed to go to him.';
const claims=['Did I go?','I had a reason to check','I heard a cry','Was the child afraid?','A caregiver should check a credible danger when safe'].map(label=>({label,quote:source}));
const objects=claims.map(({label},i)=>({label,kind:['Question','Answer','Source','Question','Claim'][i],plain:[
 'The speaker tells us what seemed necessary. We still do not know what happened next.',
 'There may be a good reason to act before we know exactly what went wrong.',
 'Someone reports hearing a sound. A recording might help us check that part of the story.',
 'Hunger could also explain the sound. We need more information.',
 'This adds a rule about caring for someone. A sound alone cannot tell us what we should do.'
][i],uses:i===4?[{role:'premise',quote:source},{role:'conclusion',quote:source}]:[],classes:['Reasoning'],domains:[],orders:[[3],[4],[2],[4],[1]][i],status:'open',review:'PRIVATE REVIEW'}));
const graph={objects,edges:[
 [0,1,'challenges','Wanting to help does not establish that the parent acted.'],
 [1,2,'depends_on','The reported sound is the starting point for concern.'],
 [1,4,'presupposes','A duty to act requires an additional premise.'],
 [3,2,'qualifies','A cry alone cannot tell us its cause.']
].map(([a,b,predicate,reason])=>({from:claims[a].label,to:claims[b].label,predicate,reason,quote:source,operation:'investigation',crossing:reason}))};
const replies=['Unknown.\n  No action stated.',claims,claims.map(c=>({label:c.label,answers:[null,null,null,null]})),graph,{objects:[],edges:[],updates:[]},'Series result'];
const obs={Plugin,MarkdownRenderChild:class{},PluginSettingTab:class{},ItemView:class{},Modal:class{open(){preview=this}},normalizePath:x=>x,
 Notice:class{constructor(m){messages.push(m)}hide(){}setMessage(){}},
 requestUrl:async p=>{
 const req=JSON.parse(p.body);requests.push(req.messages[0].content);
 if(fail) throw Error("provider failure");
 let answer=replies[(requests.length-1)%replies.length];
 return {status:200,json:{choices:[{message:{content:typeof answer==='string'?answer:JSON.stringify(answer)}}]}};
 }};
Module._load=function(name,...rest){return name==='obsidian'?obs:old.call(this,name,...rest)};
const Ontology=require('../main.js').default;
const file={path:'Note.md',extension:'md'};
let note=source;
const adapter={};
for(const [name,fn] of Object.entries({exists:fs.existsSync,mkdir:fs.mkdirSync,write:fs.writeFileSync,read:p=>fs.readFileSync(p,'utf8')})){
 adapter[name]=async(p,...args)=>{io.push(p);return fn(path.join(base,p),...args)};
}
async function load(){
 const plugin=new Ontology();
 plugin.manifest={dir:'plugin'};
 plugin.app={workspace:{on(){}},vault:{adapter,configDir:'config',read:async()=>note,cachedRead:async()=>note,process:async(f,fn)=>{note=fn(note)},create:adapter.write,getMarkdownFiles(){throw Error('startup scan')}}};
 await plugin.onload();
 plugin.settings.providers.openai.apiKey='mock';
 plugin.settings.paperTasks='\nFind definitions';
 plugin.settings.seriesTasks='Connect papers';
 plugin.settings.seriesContext='PRIVATE SERIES';
 return plugin;
}
(async()=>{
 const p=await load();assert.equal(requests.length+io.length,0);
 assert.ok(views.every(v=>v.startsWith('ontology-')));
 await Promise.all([p.runWhole(file),p.runWhole(file)]);
 assert.equal(requests.length,6,messages.join(' '));
 assert.ok(!requests.slice(0,3).some(t=>/Foundational|God is\.|PRIVATE SERIES/.test(t)));
 assert.equal(preview.calls[0].answer,replies[0]);assert.equal(preview.calls[4].stage,'API_02_DEFINITIONS');
 assert.equal(note,source);
 await preview.onConfirm();
 assert.ok(note.includes('<!--ontology:v1 ')&&!note.includes('PRIVATE'));
 const applied=note;
 await p.runWhole(file);await preview.onConfirm();assert.equal(note,applied);
 assert.equal(requests.length,6);
 fs.writeFileSync(path.join(base,file.path),note);
 await p.exportLocal(file);
 await p.onunload();
 io.length=0;
 const q=await load();assert.equal(io.length,0);
 await q.runWhole(file);assert.equal(requests.length,6);
 note+=' edit';await preview.onConfirm();assert.ok(note.endsWith(' edit'));
 note=source+" cancel";const before=requests.length;
 const pending=q.runWhole(file);q.cancelled=true;await pending;
 assert.equal(requests.length,before);
 assert.ok(applied.length-source.length<400);
 note=source+' new';fail=true;
 await q.runWhole(file);
 assert.equal(requests.length,before+1);
 await q.runWhole(file);
 assert.equal(requests.length,before+1);
 assert.match(messages.at(-1),/Incomplete/);
 fail=false;
 requests.length=0;
 q.settings.paperTasks=Array(14).fill('default').join('\n');
 q.settings.seriesTasks=Array(7).fill('default').join('\n');
 note=source+' all';
 graph.edges[0].crossing=null;
 replies.splice(4,2,...Array(14).fill({objects:[],edges:[],updates:[]}),...Array(7).fill('Proposal only'));
 await q.runWhole(file);
 assert.equal(requests.length,25,messages.at(-1));
 assert.equal(preview.calls.at(-1).stage,'SAPI_QUESTIONS');
 const pointer=preview.result.tags[0].metadata.record;
 const saved=await q.readRecord(pointer);
 assert.ok(saved.tags[0].metadata.edges[0].flags.includes('unnamed_crossing'));
 assert.equal(saved.tags[0].metadata.edges[0].crossing,'3 -> 4');
 assert.ok(!JSON.stringify(saved).includes('mock'));
 console.log('Passed incomplete-run lock, all 21 optional slots, crossing flag and compact pointer.');
 console.log('Passed cold start, repeated load, duplicate click, cache, preview, export, cancellation and stale write.',base)
})().catch(e=>{console.error(e,messages);process.exitCode=1})
