const { Plugin, ItemView, FuzzySuggestModal, Notice } = require("obsidian");
const TYPE = "descriptionary-study";
const modes = ["Heat map", "Frequency", "Bubbles"];
const ignored = new Set(("the and this that these they them their there then than with from into under between through when where what which while who one all his her him our your you has have had does did are was were been being not but its for can could would will may must should about also only other each first without before after such any over how those some same more out both even acts rather still keep test proposed scripture word original source ledger review challenge wording assessed decision suggested requirement earlier reference predicate scope boundary distinction check draft definition line term given notes candidate itself used use means than every because whose person someone whether only otherwise rule rom eph cor titus gal john luke rev heb tim pet acts matt phil col jas gen").split(" "));

function catalog(files) {
  return files.filter(f => /^ST · .+/.test(f.basename))
    .map(file => ({file, name:file.basename.slice(5)}))
    .sort((a,b) => a.name.localeCompare(b.name) || a.file.path.localeCompare(b.file.path));
}

function readings(markdown) {
  const clean = markdown.replace(/\r/g, "").replace(/^---\n[\s\S]*?\n---(?:\n|$)/, "")
    .replace(/^(`{3,}|~{3,}).*\n[\s\S]*?^\1\s*$/gm, "");
  const result = [];
  for (const block of clean.split(/^## /m).slice(1)) {
    const [heading,...lines] = block.trim().split("\n");
    if (/^Earlier mathematical status/.test(heading)) continue;
    const body = lines.filter(line => !/^(Source —|\*Source reading|\*Workbook predicate|\*\*Pending in ledger|\*\*Suggested test or requirement|\*\*Earlier partial predicate)/.test(line)).join("\n").trim();
    if (body) result.push({heading, body});
  }
  if (!result.length) {
    const body = clean.replace(/^# .*$/gm,"").trim();
    if (body) result.push({heading:"Entry",body});
  }
  return result;
}

function words(s) {
  return s.toLowerCase().normalize("NFC").match(/\p{L}+(?:['’\-]\p{L}+)*/gu) || [];
}
function analyze(name, parts) {
  const skip = new Set(words(name));
  const map = new Map();
  for (const {body} of parts) {
    const prose = body.replace(/\[\[(?:[^\]|]+\|)?([^\]]+)\]\]/g,"$1")
      .replace(/\[([^\]]+)\]\([^)]+\)/g,"$1").replace(/`[^`]*`/g,"")
      .replace(/^### .*$/gm,"").replace(/^\*\*[^*]+\*\* +/gm,"");
    for (const term of words(prose)) {
      if (term.length<3 || ignored.has(term) || skip.has(term)) continue;
      map.set(term,(map.get(term)||0)+1);
    }
  }
  return [...map].sort((a,b)=>b[1]-a[1] || a[0].localeCompare(b[0])).slice(0,12);
}

function shape(parent,tag,{attr}) {
  const node=parent.ownerDocument.createElementNS("http://www.w3.org/2000/svg",tag);
  for(const [key,value] of Object.entries(attr)) node.setAttribute(key,value);
  parent.appendChild(node);
  return node;
}

function graph(el, rows, mode) {
  if (!rows.length) return el.createEl("p",{text:"No matching words in the available readings."});
  const bubble = mode==="Bubbles";
  const cols = Math.min(4,rows.length);
  const height = bubble ? Math.ceil(rows.length/cols)*166 : rows.length*36+12;
  const svg = shape(el,"svg",{attr:{viewBox:"0 0 720 "+height,role:"img",
    "aria-label":rows.map(([word,n])=>word+" "+n).join(", ")}});
  const label = (x,y,value,size,anchor="start")=>{
    const text=shape(svg,"text",{attr:{x,y,"font-size":size,"text-anchor":anchor,fill:"#edf5fc"}});
    text.textContent=value;
    if (String(value).length*size*.62 > (bubble?166:217)) {
      text.setAttribute("textLength",bubble?"166":"217");
      text.setAttribute("lengthAdjust","spacingAndGlyphs");
    }
  };
  rows.forEach(([word,n],i)=>{
    const ratio=n/rows[0][1], color=i===0?"#f3ce83":"#74cfbd";
    if (bubble) {
      const x=360+(i%cols-(cols-1)/2)*178, y=65+Math.floor(i/cols)*166;
      shape(svg,"circle",{attr:{cx:x,cy:y,r:57*Math.sqrt(ratio),fill:color,"fill-opacity":.18,stroke:color,"stroke-width":2}});
      label(x,y+7,n,21,"middle");
      label(x,y+84,word,17,"middle");
    } else {
      const y=i*36+8;
      label(8,y+19,word,18);
      for (const [width,fill] of [[420,"#223849"],[420*ratio,color]])
        shape(svg,"rect",{attr:{x:238,y:y+3,width,height:17,rx:5,fill}});
      label(708,y+19,n,18,"end");
    }
  });
}

function studyOwner(items,name) {
  const candidates=items.filter(t=>t.name===name);
  if(candidates.length===1) return candidates[0];
  const primary=candidates.filter(t=>t.file.parent.path==="Spiritual Terms - Predicate Review 2026-12-16");
  return primary.length===1 ? primary[0] : null;
}

class Picker extends FuzzySuggestModal {
  constructor(view,items) {
    super(view.app);
    this.view=view;
    this.items=items;
    this.setPlaceholder("Find a term or source folder…");
  }
  getItems(){return this.items;}
  getItemText(t){return t.name+"  ·  "+t.file.parent.path;}
  onChooseItem(t){this.view.show(t);}
}

class Study extends ItemView {
  getViewType(){return TYPE;}
  getDisplayText(){return "Descriptionary";}
  getIcon(){return "chart-column";}
  async onOpen(){
    this.contentEl.addClass("descriptionary-study");
    this.mode=modes[0];
    await this.show();
  }
  async onClose(){this.request++;}
  async show(selected) {
    const ticket=this.request=(this.request||0)+1;
    const items=catalog(this.app.vault.getMarkdownFiles());
    const entry=items.find(t=>t.file===selected?.file) || items.find(t=>t.name==="Grace") || items[0];
    const root=this.contentEl;
    root.empty();
    root.createDiv({cls:"ds-kicker",text:"DESCRIPTIONARY   /   "+items.length+" ENTRIES"});
    root.createEl("button",{text:"Find a term…",cls:"mod-cta"}).onclick=()=>new Picker(this,items).open();
    root.createEl("button",{text:"Refresh"}).onclick=()=>this.show(entry);
    if (!entry) {
      root.createEl("p",{text:"Open a vault containing Markdown entries named ST · Term, then refresh."});
      return;
    }
    const {file,name}=entry;
    root.createEl("h2",{text:name});
    root.createDiv({cls:"ds-note",text:file.parent.path});
    const open=(f)=>this.app.workspace.getLeaf("tab").openFile(f);
    root.createEl("button",{text:"Source entry"}).onclick=()=>open(file);
    const unique=studyOwner(items,name)===entry;
    const asset=suffix=>unique && this.app.vault.getFileByPath("Search/"+name+suffix);
    const study=asset(" in context.md"), heat=asset(" word matrix.svg");
    if (study) root.createEl("button",{text:"Full study & passages"}).onclick=()=>open(study);
    let raw;
    try {raw=await this.app.vault.cachedRead(file);}
    catch {if(ticket===this.request) root.createEl("p",{text:"Source unavailable. Refresh to retry."});return;}
    if(ticket!==this.request) return;
    const parts=readings(raw), rows=analyze(name,parts);
    const tabs=root.createDiv({cls:"ds-tabs"});
    const chart=root.createDiv({cls:"ds-chart"});
    const caption=root.createDiv({cls:"ds-note"});
    const paint=mode=>{
      this.mode=mode;
      chart.empty();
      for(const button of tabs.children) button.setAttribute("aria-pressed",String(button.textContent===mode));
      if(mode===modes[0]){
        if(heat) chart.createEl("img",{attr:{src:this.app.vault.getResourcePath(heat),alt:name+" word matrix"}});
        else chart.createEl("p",{text:unique?"No saved matrix. Try Frequency or Bubbles.":"Multiple source entries share this name. Choose Frequency or Bubbles for this file."});
        caption.textContent=heat?"Saved study snapshot. See the full study for column definitions.":"";
      } else {
        graph(chart,rows,mode);
        caption.textContent="Top words in this source’s readings, including proposals and repeated passages. Common words and the title are excluded. "+(mode===modes[2]?"Circle area":"Bar length")+" shows frequency.";
      }
    };
    for(const mode of modes) tabs.createEl("button",{text:mode}).onclick=()=>paint(mode);
    paint(!heat && this.mode===modes[0]?modes[1]:this.mode);
    root.createEl("h3",{text:"Meanings & readings"});
    parts.forEach(({heading,body},i)=>{
      const section=root.createEl("details");
      section.open=i===0 || heading==="Finished page";
      section.createEl("summary",{text:heading});
      section.createDiv({cls:"ds-reading",text:body.replace(/^### /gm,"").replace(/\*\*|`/g,"")});
    });
  }
}
module.exports=class Descriptionary extends Plugin {
  onload(){
    this.registerView(TYPE,leaf=>new Study(leaf));
    const launch=async()=>{
      const w=this.app.workspace;
      const current=w.getActiveFile();
      let leaf=w.getLeavesOfType(TYPE)[0];
      if(!leaf){
        leaf=w.getLeaf("tab");
        await leaf.setViewState({type:TYPE,active:true});
      }
      await w.revealLeaf(leaf);
      const items=catalog(this.app.vault.getMarkdownFiles());
      const studyName=current?.path.match(/^Search\/(.+) in context\.md$/)?.[1];
      const match=items.find(t=>t.file===current) || studyOwner(items,studyName);
      if(match) await leaf.view.show(match);
      else if(items.length) new Picker(leaf.view,items).open();
      else new Notice("Descriptionary looks for ST · Term notes.");
    };
    this.addRibbonIcon("chart-column","Open Descriptionary",launch);
    this.addCommand({id:"open-study",name:"Open term study",callback:launch});
  }
};
