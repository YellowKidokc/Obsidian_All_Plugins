const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
class Element {
  constructor(tag,text){this.tag=tag;this.textContent=text;this.children=[];this.attrs={};this.ownerDocument={createElementNS:(_,t)=>new Element(t)}}
  setAttribute(k,v){this.attrs[k]=v}
  appendChild(el){this.children.push(el);return el}
  addClass(){}
  empty(){this.children=[]}
  createEl(t,{text,attr}={}){const e=new Element(t,text);Object.assign(e.attrs,attr);return this.appendChild(e)}
  createDiv(opts){return this.createEl("div",opts)}
  all(){return [this,...this.children.flatMap(x=>x.all())]}
}
const context={module:{},require(id){
  assert.equal(id,'obsidian');
  return {Plugin:class{},ItemView:class{},FuzzySuggestModal:class{}};
}};
vm.runInNewContext(fs.readFileSync(__dirname+'/main.js','utf8')+'\nthis.api={catalog,readings,analyze,Study}',context);
const {catalog,readings,analyze,Study}=context.api;
const record=(name,path='Terms')=>({path:path+'/ST · '+name+'.md',basename:'ST · '+name,parent:{path}});
const files=['Grace','Faith','Faith (gift)','Γ_sin',...Array.from({length:242},(_,i)=>'Term '+i)].map(n=>record(n));
files.push({basename:'Word matrix index'});
assert.equal(catalog(files).length,246);
const raw='---\ntags: [noise]\n---\n# Faith\n## Review draft\nTrust trust faith.\n\nSource — noise\n## July reference\nHope\n## Earlier mathematical status\nnoise';
assert.equal(JSON.stringify(analyze('Faith',readings(raw))),'[["trust",2],["hope",1]]');
(async()=>{
  const v=new Study(),root=v.contentEl=new Element("section");
  v.app={vault:{getMarkdownFiles:()=>files,cachedRead:async()=>raw,getFileByPath:p=>p.startsWith('Search/Faith ')?p:null,getResourcePath:p=>p}};
  await v.onOpen();
  const find=t=>root.all().find(x=>x.tag===t);
  await v.show({file:files[1]});
  const click=text=>root.all().find(x=>x.textContent===text).onclick();
  click('Heat map');
  assert.equal(find('img').attrs.src,'Search/Faith word matrix.svg');
  click('Bubbles');
  assert.equal(root.all().filter(e=>e.tag==='circle').length,2);
  click('Frequency');
  assert.equal(find('svg').attrs['aria-label'],'trust 2, hope 1');
  files.push(record('Faith','Archive'));
  await v.show({file:files[1]});
  click('Heat map');
  assert(!find('img'));
  files.length=0;
  await v.show();
  assert(find('p').textContent.includes('ST · Term'));
  console.log('Passed catalog, readings, charts, duplicate and empty vault tests');
})().catch(e=>{console.error(e);process.exitCode=1});
