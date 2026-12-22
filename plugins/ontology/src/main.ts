import { registerTraces } from './trace';
/**
 * Ontology
 * Classifies notes against a taxonomy you define, writes the results back as
 * UUID-stamped tags, and draws the result as a graph.
 */

import {
  Plugin,
  TFile,
  TFolder,
  Notice,
  MarkdownView,
  Menu,
  Editor,
  WorkspaceLeaf
  , requestUrl
} from 'obsidian';

import {
  OntologySettings,
  TagType,
  SemanticTag,
  enabledCategoryIds,
  migrateSettings,
  getPreset
} from './types';

import { OntologySettingTab } from './settings';
import { PromptManager } from './ai/prompt-manager';
import { AIClassifier, BatchClassifier } from './ai/classifier';
import {
  writeTags,
  readTags,
  setConceptRegistry
} from './tagging/tag-writer';
import { ConceptRegistry } from './tagging/concept-registry';
import { MermaidView, MERMAID_VIEW_TYPE, createMermaidCodeBlock } from './ui/mermaid-view';
import {
  ClassificationResultModal,
  BatchProcessingModal,
  TagSelectionModal
} from './ui/result-panel';
import { VaultIndexer } from './indexing/vault-indexer';
import { writeIndexMarkdown, writeIndexJSON, writeIndexReport } from './indexing/markdown-exporter';
import { ConceptTrackerView, CONCEPT_TRACKER_VIEW_TYPE } from './ui/concept-tracker-view';
import {
  ConceptJourneyView,
  CONCEPT_JOURNEY_VIEW_TYPE,
  ConceptJourney,
  JourneyAnalysis
} from './ui/concept-journey-view';
import { SupraInfraqueGraphRegistry } from './epistemic/graph-registry';
import { writeGraphExports } from './epistemic/graph-exporter';
import {
  IndexConfirmationModal,
  IndexProgressModal,
  FolderSelectionModal
} from './ui/index-modal';

import { runPaper, digest } from './workflow';
import { END as TAG_BLOCK_END, cleanSource, removeTagBlock, resolveTags, parseTags } from './tagging/tag-writer';

export default class OntologyPlugin extends Plugin {
  settings: OntologySettings;
  promptManager: PromptManager;
  classifier: AIClassifier;
  vaultIndexer: VaultIndexer;
  conceptRegistry: ConceptRegistry;
  supraInfraqueGraph: SupraInfraqueGraphRegistry;

  async onload(): Promise<void> {
    await this.loadSettings();

    this.promptManager = new PromptManager(this.settings);
    this.classifier = new AIClassifier(this.settings, this.promptManager);
    this.vaultIndexer = new VaultIndexer(this.app.vault);

    // Shared registry so the same concept keeps the same UUID across notes.
    this.conceptRegistry = new ConceptRegistry(this.app.vault, this.manifest.dir);

    setConceptRegistry(this.conceptRegistry);
    this.supraInfraqueGraph = new SupraInfraqueGraphRegistry(this.app.vault, this.manifest.dir);


    this.registerView(
      MERMAID_VIEW_TYPE,
      (leaf: WorkspaceLeaf) => new MermaidView(leaf, this.settings)
    );

    this.registerView(
      CONCEPT_TRACKER_VIEW_TYPE,
      (leaf: WorkspaceLeaf) => new ConceptTrackerView(leaf, this.settings, (filePath) => {
        this.openFileByPath(filePath);
      })
    );

    this.registerView(
      CONCEPT_JOURNEY_VIEW_TYPE,
      (leaf: WorkspaceLeaf) => new ConceptJourneyView(leaf)
    );

    this.addSettingTab(new OntologySettingTab(this.app, this));

    this.addRibbonIcon('brain', 'Ontology', (evt: MouseEvent) => {
      this.showSemanticMenu(evt);
    });
    this.addRibbonIcon('vault', 'Ontology • Index whole vault', () => {
      void this.indexVault();
    });

    this.addRibbonIcon('workflow', 'Ontology • Classify whole paper', () => void this.runWhole(this.app.workspace.getActiveFile()));
    this.registerCommands();
    registerTraces(this);
    // The file is bound only during synchronous Obsidian dispatch. The promise
    // stays with the caller. No plugin instance, workspace event or global queue.
    let pending: (() => void) | undefined;
    const runNote = () => {
      if (pending) { pending(); return; }
      const file = this.app.workspace.getActiveFile();
      if (file?.extension === 'md') {
        void Promise.resolve(this.runWhole(file,true)).then(state => new Notice(String(state || 'Completed')),
          error => new Notice(String(error)));
      } else new Notice('Open a Markdown note first.');
    };
    runNote.forFile = (target: TFile, dispatch: () => unknown, progress?: (s:string)=>void) => {
      if (pending) throw Error('Command already dispatching');
      let completion: Promise<unknown> | undefined;
      pending = () => {
        const file = target;
        pending = undefined;
        completion = Promise.resolve(this.runWhole(file,true,progress));
      };
      try { dispatch(); }
      finally { pending = undefined; }
      if (!completion) throw Error('Command did not start');
      return completion;
    };
    this.addCommand({id:'run-on-note', name:'Run on this note and save proposals', callback:runNote});
  }

  private registryReady?: Promise<void>;
  private graphReady?: Promise<void>;
  private stopped = false;
  private registry() { return this.registryReady ??= this.conceptRegistry.load(); }
  private graph() { return this.graphReady ??= this.supraInfraqueGraph.load(); }

  async onunload(): Promise<void> {
    this.stopped = true;
    this.classifier?.stop();
    if (this.conceptRegistry?.isDirty()) {
      await this.conceptRegistry.save();
    }
    if (this.graphReady) await this.supraInfraqueGraph.save();
  }

  async loadSettings(): Promise<void> {
    this.settings = migrateSettings(await this.loadData());
  }

  async saveSettings(): Promise<void> {
    await this.saveData(this.settings);

    this.promptManager?.updateSettings(this.settings);
    this.classifier?.updateSettings(this.settings);

    for (const leaf of this.app.workspace.getLeavesOfType(MERMAID_VIEW_TYPE)) {
      const view = leaf.view;
      if (view instanceof MermaidView) {
        view.updateSettings(this.settings);
      }
    }
  }

  /* ---------------------------------------------------------------------- */
  /* Commands                                                               */
  /* ---------------------------------------------------------------------- */

  private registerCommands(): void {
    this.addCommand({id:'stop-paper', name:'Stop whole paper after current request',callback:()=>{this.cancelled=true;}});
    this.addCommand({id:'export-paper', name:'Export current paper and labels to private HTML (offline)',
      editorCallback: async (_editor: Editor, view: MarkdownView) => {
        if(!view.file) return;
        try { await this.exportLocal(view.file); } catch(e) {new Notice(this.errorMessage(e));}
      }});
    this.addCommand({
      id: 'whole-paper', name: 'Classify whole paper',
      editorCallback: (_editor: Editor, view: MarkdownView) => void this.runWhole(view.file)
    });
    this.addCommand({
      id: 'classify-note',
      name: 'Quick tags • categories first',
      editorCallback: async (_editor: Editor, view: MarkdownView) => {
        await this.runClassifier(view.file);
      }
    });

    this.addCommand({
      id: 'classify-note-choose-categories',
      name: 'Classify current note, choosing categories',
      editorCallback: async (_editor: Editor, view: MarkdownView) => {
        await this.runClassifierWithSelection(view.file);
      }
    });

    // One command per category, so any taxonomy gets its own shortcuts.
    // Registered from saved settings at load time; changing categories takes
    // effect after Obsidian reloads the plugin.
    for (const category of this.settings.categories) {
      this.addCommand({
        id: `classify-as-${category.id.toLowerCase()}`,
        name: `Classify as: ${category.name.toLowerCase()}`,
        editorCallback: async (_editor: Editor, view: MarkdownView) => {
          await this.classifyAs(view.file, category.id);
        }
      });
    }

    for (const classifier of this.settings.customClassifiers) {
      this.addCommand({
        id: `run-classifier-${classifier.id}`,
        name: `Run classifier: ${classifier.keyword}`,
        editorCallback: async (_editor: Editor, view: MarkdownView) => {
          await this.runCustomClassifier(view.file, classifier.keyword);
        }
      });
    }

    this.addCommand({
      id: 'toggle-tag-visibility',
      name: 'Toggle tag block visibility',
      callback: async () => {
        this.settings.showHiddenTags = !this.settings.showHiddenTags;
        await this.saveSettings();
        new Notice(this.settings.showHiddenTags ? 'Tag blocks shown' : 'Tag blocks hidden');
      }
    });

    this.addCommand({
      id: 'open-semantic-map',
      name: 'Open Ontology map for current note',
      editorCallback: async (_editor: Editor, view: MarkdownView) => {
        await this.openSemanticMap(view.file);
      }
    });

    this.addCommand({
      id: 'regenerate-graph',
      name: 'Regenerate graph for current note',
      editorCallback: async (_editor: Editor, view: MarkdownView) => {
        await this.regenerateGraph(view.file);
      }
    });

    this.addCommand({
      id: 'batch-classify-folder',
      name: 'Classify every note in the current folder',
      callback: async () => {
        const folder = this.app.workspace.getActiveFile()?.parent;
        if (folder) {
          await this.batchClassifyFolder(folder);
        } else {
          new Notice('Open a note first, so there is a folder to work on.');
        }
      }
    });

    this.addCommand({
      id: 'index-current-folder',
      name: 'Index the current folder',
      callback: async () => {
        const folder = this.app.workspace.getActiveFile()?.parent;
        if (folder) {
          await this.indexFolder(folder);
        } else {
          new Notice('Open a note first, so there is a folder to index.');
        }
      }
    });

    this.addCommand({
      id: 'index-and-export-current-folder',
      name: 'Index and save current folder Markdown index',
      callback: async () => {
        const folder = this.app.workspace.getActiveFile()?.parent;
        if (!folder) {
          new Notice('Open a note first, so there is a folder to index.');
          return;
        }

        try {
          const index = await this.vaultIndexer.buildIndex('folder', folder.path);
          const graphCount = await this.registerGraphForScope(folder.path);
          const markdownPath = await writeIndexMarkdown(this.app.vault, index, folder.path);
          const jsonPath = await writeIndexJSON(this.app.vault, index, folder.path);
          const graphPaths = await writeGraphExports(this.app.vault, this.supraInfraqueGraph, folder.path);
          const reportPath = await writeIndexReport(this.app.vault, index, folder.path, this.indexReportContext(this.supraInfraqueGraph.exportFolder(folder.path)));
          new Notice(`Saved ${markdownPath}, ${jsonPath}, ${reportPath}, ${graphPaths.markdownPath}, ${graphPaths.jsonPath} (${graphCount} notes)`);
          await this.openConceptTracker();
        } catch (error) {
          new Notice(`Index export failed: ${this.errorMessage(error)}`);
        }
      }
    });

    this.addCommand({
      id: 'index-choose-folder',
      name: 'Index a folder, choosing which',
      callback: async () => {
        await this.showFolderSelectionForIndex();
      }
    });

    this.addCommand({
      id: 'index-vault',
      name: 'Index the whole vault',
      callback: async () => {
        await this.indexVault();
      }
    });

    this.addCommand({
      id: 'open-concept-tracker',
      name: 'Open concept tracker',
      callback: async () => {
        await this.openConceptTracker();
      }
    });

    this.addCommand({
      id: 'open-concept-journey',
      name: 'Open concept journey',
      callback: async () => {
        await this.openConceptJourney();
      }
    });

    this.addCommand({
      id: 'show-registry-stats',
      name: 'Show concept registry statistics',
      callback: async () => {
        await this.registry();
        const stats = this.conceptRegistry.getStats();
        const typeBreakdown = Object.entries(stats.byType)
          .map(([type, count]) => `  ${type}: ${count}`)
          .join('\n');

        new Notice(
          `Concepts: ${stats.totalConcepts}\n` +
          `With aliases: ${stats.withAliases}\n` +
          `Updated: ${new Date(stats.lastUpdated).toLocaleString()}\n` +
          `By category:\n${typeBreakdown}`,
          10000
        );
      }
    });

    this.addCommand({
      id: 'export-registry',
      name: 'Export concept registry',
      callback: async () => {
        await this.registry();
        const filename = `ontology-registry-${new Date().toISOString().split('T')[0]}.json`;

        if (this.app.vault.getAbstractFileByPath(filename)) {
          new Notice(`${filename} already exists. Delete or rename it first.`);
          return;
        }

        await this.app.vault.create(filename, this.conceptRegistry.exportJSON());
        new Notice(`Exported to ${filename}`);
      }
    });

    this.addCommand({
      id: 'save-registry',
      name: 'Save concept registry',
      callback: async () => {
        await this.registry();
        await this.conceptRegistry.save();
        new Notice('Concept registry saved');
      }
    });

    this.addCommand({
      id: 'supra-infraque-register-note',
      name: 'Supra Infraque: register current note as candidate object',
      editorCallback: async (_editor: Editor, view: MarkdownView) => {
        if (!view.file) {
          new Notice('No note is open.');
          return;
        }
        await this.graph();
        const object = await this.supraInfraqueGraph.registerNote(view.file);
        new Notice(`Registered ${object.humanCode} as a proposed candidate; source note unchanged.`);
      }
    });

    this.addCommand({
      id: 'supra-infraque-export-folder',
      name: 'Supra Infraque: export current folder graph',
      callback: async () => {
        const folder = this.app.workspace.getActiveFile()?.parent;
        if (!folder) {
          new Notice('Open a note first, so there is a folder to export.');
          return;
        }
        await this.graph();
        const paths = await writeGraphExports(this.app.vault, this.supraInfraqueGraph, folder.path);
        new Notice(`Saved ${paths.markdownPath} and ${paths.jsonPath}`);
      }
    });

    this.addCommand({
      id: 'supra-infraque-sync-graph',
      name: 'Supra Infraque: sync graph to PostgreSQL helper',
      callback: async () => {
        await this.syncSupraInfraqueGraph();
      }
    });

    this.addCommand({
      id: 'supra-infraque-bridge-dossier',
      name: 'Supra Infraque: build neutral bridge dossier proposal',
      editorCallback: async (_editor: Editor, view: MarkdownView) => {
        await this.buildBridgeDossierProposal(view.file);
      }
    });
  }

  /* ---------------------------------------------------------------------- */
  /* Menus                                                                  */
  /* ---------------------------------------------------------------------- */

  private showSemanticMenu(evt: MouseEvent): void {
    const menu = new Menu();

    menu.addItem((item) => {
      item
        .setTitle('Classify current note')
        .setIcon('brain')
        .onClick(async () => {
          await this.runClassifier(this.app.workspace.getActiveFile());
        });
    });

    menu.addItem((item) => {
      item
        .setTitle('Classify, choosing categories')
        .setIcon('tag')
        .onClick(async () => {
          await this.runClassifierWithSelection(this.app.workspace.getActiveFile());
        });
    });

    menu.addItem((item) => {
      item
        .setTitle('Open Ontology map')
        .setIcon('git-branch')
        .onClick(async () => {
          await this.openSemanticMap(this.app.workspace.getActiveFile());
        });
    });

    menu.addSeparator();

    menu.addItem((item) => {
      item
        .setTitle('Open concept tracker')
        .setIcon('search')
        .onClick(async () => {
          await this.openConceptTracker();
        });
    });

    menu.addItem((item) => {
      item
        .setTitle('Open concept journey')
        .setIcon('route')
        .onClick(async () => {
          await this.openConceptJourney();
        });
    });

    menu.addItem((item) => {
      item
        .setTitle('Index the whole vault')
        .setIcon('vault')
        .onClick(async () => {
          await this.indexVault();
        });
    });

    menu.showAtMouseEvent(evt);
  }

  /* ---------------------------------------------------------------------- */
  /* Classification                                                         */
  /* ---------------------------------------------------------------------- */

  private running = false;
  private cancelled = false;

  private async exportLocal(file:TFile) {
    const vault=this.app.vault;
    const raw=await vault.read(file);
    const tags=(await resolveTags(vault,raw)).map(t=>t.tag);
    const body=removeTagBlock(raw);
    const html='<!doctype html><meta charset="utf-8"><title>Private research</title><pre style="white-space:pre-wrap">'+
      body.replace(/&/g,'&amp;').replace(/</g,'&lt;')+'</pre><script type="application/json" id="ontology-v1">'+
      JSON.stringify({body,tags}).replace(/</g,'\\u003c')+'</script>';
    const out=file.path.slice(0,-3)+'.ontology-private-'+Date.now()+'.html';
    await vault.create(out,html);
    new Notice('Private export saved to '+out);
  }

  private async readRecord(path:string) {
    const data=await this.app.vault.adapter.read(path);
    return JSON.parse(data.slice(data.indexOf('\n')+1,data.lastIndexOf('\n')));
  }

  async runWhole(file: TFile | null, quiet=false,progress:(s:string)=>void=()=>{}): Promise<void | string> {
    if (!file || file.path.startsWith('Ontology Records/') || file.extension !== 'md') { if(quiet)throw Error('Invalid paper'); new Notice('Open a Markdown paper first.'); return; }
    if (this.running || this.stopped) { if(quiet)throw Error('A paper is already running'); new Notice('A paper is already running.'); return; }
    this.running = true;
    this.cancelled=false;
    const notice = quiet ? {hide(){},setMessage(_s:string){}} : new Notice('Ontology • Checking for saved results…', 0);
    try {
      const path = file.path;
      const raw = await this.app.vault.read(file);
      if(!raw.trim()) throw new Error("Empty paper");
      const s = migrateSettings(JSON.parse(JSON.stringify(this.settings)));
      if(s.seriesTasks.trim()&&!s.seriesContext.trim())s.seriesContext='Only this paper is available. Leave comparisons to other papers open.';
      const ai = new AIClassifier(s, new PromptManager(s));
      const profile=s.providers[s.provider];
      const baseKey=await digest(JSON.stringify([3,cleanSource(raw),s.provider,profile.model,profile.endpoint,
        s.categories,s.topics,s.enableTopics,s.topicPrompt,s.systemContext,s.plainQuestions,s.rootDeclaration,
        s.paperTasks,s.seriesContext,s.seriesTasks]));
      const adapter = this.app.vault.adapter;
      const root='Ontology Records';
      const legacy=root+'/'+baseKey.slice(0,2)+'/'+baseKey+'.md';
      // Keep pre-launcher receipts for the same paper. Distinct files may have identical text.
      let key=await digest(JSON.stringify([baseKey,path]));
      if(await adapter.exists(legacy)){
        const previous=await this.readRecord(legacy);
        if(!previous.path || previous.path===path)key=baseKey;
      }
      let resume:any[]=[];
      // Keep failed attempts for inspection. Only reuse responses matching exact prompts.
      for(let attempt=0;attempt<8;attempt++){
        const prevPath=root+'/'+key.slice(0,2)+'/'+key+'.md';
        if(!await adapter.exists(prevPath))break;
        const prev=await this.readRecord(prevPath);
        if(prev.tags || !prev.calls?.length || prev.path!==path || prev.sourceHash!==await digest(cleanSource(raw)))break;
        const last=prev.calls.at(-1);
        resume=prev.calls.slice(0,-1);
        if(last.stage?.startsWith('Warrant and classification ') || last.stage?.startsWith('API_')){
          try {
            const parsed=JSON.parse(last.answer.trim().replace(/^```(?:json)?\s*|\s*```$/gi,''));
            if(Array.isArray(parsed.objects)&&Array.isArray(parsed.edges))resume.push(last);
          }catch{ /* Truncated JSON must be regenerated. */ }
        }
        key=await digest(JSON.stringify([key,attempt?'resume':'literal-spans-1']));
      }
      const folder=root+'/'+key.slice(0,2), location=folder+'/'+key+'.md';
      const check=()=>{if(this.cancelled||this.stopped)throw new Error('Run stopped. No further requests.');};
      const preview=async (result:{tags:SemanticTag[],calls:{stage:string,answer:string}[]})=>{
        check();
        if(file.path!==path) throw new Error('Paper moved. See the saved run.');
        const compact=result.tags.map(t=>({...t,metadata:{record:location,run:t.metadata!.run}}));
        if(quiet){
          if(!compact.length)throw Error('No ontology labels returned');
          if(parseTags(raw).some(({tag})=>tag.metadata?.record===location && tag.uuid===compact[0].metadata.run))return;
          await writeTags(this.app.vault,file,compact,true,raw);
          return;
        }
        this.showResult(file,compact,()=>false,raw,result.calls);
      };
      if(await adapter.exists(location)){
        const cached=await this.readRecord(location);
        if(!cached.tags) throw new Error('Incomplete run retained. Review or move '+location+' before retrying.');
        if(cached.sourceHash!==await digest(cleanSource(raw))) throw Error('Stale record. Review '+location);
        if(cached.path!==path) throw Error('Identical paper cached under a different path. Review '+location);
        await preview(cached);
        if(quiet)return "already current";
        return;
      }
      const valid=ai.validateConfiguration();
      if(!valid.valid) throw new Error(valid.error);
      await this.registry();
      for(const dir of [root,folder]) if(!await adapter.exists(dir)) await adapter.mkdir(dir);
      let started = false;
      const result = await runPaper(raw,path,s,async (prompt,stage,current,total)=>{
        check();
        if(!started){
          await adapter.write(location,'```json\n{"state":"started"}\n```');
          started=true;
        }
        check();
        progress('Ontology '+current+'/'+total+' · '+stage);
        const prior=resume.find(c=>c.stage===stage && c.answer?.trim());
        if(prior && prior.promptHash===await digest(prompt))return prior.answer;
        const answer=await ai.complete(prompt,8192);
        return answer;
      },async (record:any)=>{
        const stored=record;
        const data='```json\n'+JSON.stringify(stored,null,2)+'\n```';
        await adapter.write(location,data);
        notice.setMessage('Ontology • '+record.calls.length+' calls saved');
      });
      await this.conceptRegistry.save();
      await preview(result);
      if(quiet)return result.held.length?`completed · ${result.held.length} proposals held for review`:"completed";
    } catch(e){if(quiet)throw e;new Notice(this.errorMessage(e),10000);}
    finally {notice.hide();this.running=false;}
  }

  async runClassifier(file: TFile | null): Promise<void> {
    await this.runClassifierWithTypes(file, enabledCategoryIds(this.settings));
  }

  async runClassifierWithSelection(file: TFile | null): Promise<void> {
    if (!file) {
      new Notice('No note is open.');
      return;
    }

    new TagSelectionModal(
      this.app,
      this.settings.categories,
      enabledCategoryIds(this.settings),
      async (types) => {
        await this.runClassifierWithTypes(file, types);
      }
    ).open();
  }

  async runClassifierWithTypes(file: TFile | null, types: TagType[]): Promise<void> {
    await this.registry();
    if (!file) {
      new Notice('No note is open.');
      return;
    }

    const validation = this.classifier.validateConfiguration();
    if (!validation.valid) {
      new Notice(`Cannot classify: ${validation.error}. Check the plugin settings.`);
      return;
    }

    const notice = new Notice('Classifying…', 0);

    try {
      const content = await this.app.vault.cachedRead(file);
      const result = await this.classifier.classify(cleanSource(content), types, file.path);
      notice.hide();

      if (result.tags.length === 0) {
        new Notice('Nothing matched the selected categories.');
        return;
      }

      this.showResult(file, result.tags, () => this.settings.autoGenerateMermaid);
    } catch (error) {
      notice.hide();
      new Notice(this.errorMessage(error), 10000);
    }
  }

  async classifyAs(file: TFile | null, type: TagType): Promise<void> {
    await this.registry();
    if (!file) {
      new Notice('No note is open.');
      return;
    }

    const validation = this.classifier.validateConfiguration();
    if (!validation.valid) {
      new Notice(`Cannot classify: ${validation.error}. Check the plugin settings.`);
      return;
    }

    const notice = new Notice('Classifying…', 0);

    try {
      const content = await this.app.vault.cachedRead(file);
      const result = await this.classifier.classifySingleType(cleanSource(content), type, file.path);
      notice.hide();

      if (result.tags.length === 0) {
        new Notice(`No ${this.promptManager.getTagTypeName(type).toLowerCase()} found.`);
        return;
      }

      this.showResult(file, result.tags, () => false);
    } catch (error) {
      notice.hide();
      new Notice(this.errorMessage(error), 10000);
    }
  }

  async runCustomClassifier(file: TFile | null, keyword: string): Promise<void> {
    await this.registry();
    if (!file) {
      new Notice('No note is open.');
      return;
    }

    const notice = new Notice(`Running "${keyword}"…`, 0);

    try {
      const content = await this.app.vault.cachedRead(file);
      const result = await this.classifier.classifyCustom(cleanSource(content), keyword, file.path);
      notice.hide();

      if (result.tags.length === 0) {
        new Notice(`"${keyword}" found nothing.`);
        return;
      }

      this.showResult(file, result.tags, () => false);
    } catch (error) {
      notice.hide();
      new Notice(this.errorMessage(error), 10000);
    }
  }

  /** Preview the tags, then write them if the user confirms. */
  private showResult(file: TFile, tags: SemanticTag[], wantsDiagram: () => boolean, expected?: string, calls?: {stage:string,answer:string}[]): void {
    new ClassificationResultModal(
      this.app,
      this.settings,
      { tags },
      file.path,
      async () => {
        try { await writeTags(this.app.vault, file, tags, true, expected); }
        catch(e) { new Notice(this.errorMessage(e)); return; }
        new Notice(`Applied ${tags.length} tag${tags.length === 1 ? '' : 's'}`);

        if (this.conceptRegistry.isDirty()) {
          await this.conceptRegistry.save();
        }

        if (wantsDiagram()) {
          if (this.settings.mermaidPosition === 'panel') {
            await this.openSemanticMap(file);
          } else {
            await this.appendMermaid(file, tags);
          }
        }
      }, calls
    ).open();
  }

  private errorMessage(error: unknown): string {
    return error instanceof Error ? error.message : 'Something went wrong.';
  }

  /* ---------------------------------------------------------------------- */
  /* Graph                                                                  */
  /* ---------------------------------------------------------------------- */

  async openSemanticMap(file: TFile | null): Promise<void> {
    if (!file) {
      new Notice('No note is open.');
      return;
    }

    const leaf = await this.revealLeaf(MERMAID_VIEW_TYPE);
    if (!leaf) {
      return;
    }

    const view = leaf.view;
    if (view instanceof MermaidView) {
      const tags = await readTags(this.app.vault, file);
      view.setTags(tags, file.path);
    }
  }

  async regenerateGraph(file: TFile | null): Promise<void> {
    if (!file) {
      new Notice('No note is open.');
      return;
    }

    const tags = await readTags(this.app.vault, file);

    if (tags.length === 0) {
      new Notice('This note has no tags yet.');
      return;
    }

    if (this.settings.mermaidPosition === 'panel') {
      await this.openSemanticMap(file);
    } else {
      await this.appendMermaid(file, tags);
    }
  }

  /**
   * Replace the note's diagram block with a fresh one.
   *
   * Uses Vault.process so the read and write are one atomic step, which keeps
   * a concurrent edit from being overwritten.
   */
  private async appendMermaid(file: TFile, tags: SemanticTag[]): Promise<void> {
    let mermaidBlock = createMermaidCodeBlock(tags, this.settings.graphDirection, this.settings);

    if (!mermaidBlock) {
      return;
    }

    await this.app.vault.process(file, (data) => {
      mermaidBlock = '\n\n<!--ontology-diagram-->\n' + mermaidBlock + '\n<!--end-ontology-diagram-->';
      // Drop any block this plugin wrote previously.
      const content = data.replace(/\n\n<!--ontology-diagram-->[\s\S]*?<!--end-ontology-diagram-->/g, '');

      const tagBlockIndex = content.indexOf('\n\n<!--ontology:v1 ');
      if (tagBlockIndex !== -1) {
        return content.slice(0, tagBlockIndex) + mermaidBlock + content.slice(tagBlockIndex);
      }

      return content.trimEnd() + mermaidBlock;
    });
  }

  /* ---------------------------------------------------------------------- */
  /* Batch processing                                                       */
  /* ---------------------------------------------------------------------- */

  async batchClassifyFolder(folder: TFolder): Promise<void> {
    await this.registry();
    const validation = this.classifier.validateConfiguration();
    if (!validation.valid) {
      new Notice(`Cannot classify: ${validation.error}. Check the plugin settings.`);
      return;
    }

    const prefix = folder.isRoot() ? '' : `${folder.path}/`;
    const files = this.app.vault.getMarkdownFiles().filter(f=>!f.path.startsWith('Ontology Records/') && !this.app.metadataCache.getFileCache(f)?.frontmatter?.ontology_schema)
      .filter(f => f.path.startsWith(prefix));

    if (files.length === 0) {
      new Notice('No markdown notes in that folder.');
      return;
    }

    const types = enabledCategoryIds(this.settings);

    const fileContents = await Promise.all(
      files.map(async f => ({
        path: f.path,
        content: cleanSource(await this.app.vault.cachedRead(f))
      }))
    );

    const estimator = new BatchClassifier(this.classifier, () => undefined);
    const estimate = estimator.estimateBatchCost(fileContents, types);

    const modal = new BatchProcessingModal(
      this.app,
      files,
      {
        inputTokens: Math.round(estimate.totalTokens / 1.2),
        estimatedOutputTokens: Math.round(estimate.totalTokens - estimate.totalTokens / 1.2),
        estimatedCost: estimate.estimatedCost
      },
      this.settings.showTokenEstimate,
      async () => {
        let totalTags = 0;

        const processor = new BatchClassifier(
          this.classifier,
          (file, status, counts) => {
            modal.updateProgress(file, status, counts);
            if (counts) {
              totalTags += Object.values(counts).reduce((a, b) => a + b, 0);
            }
          }
        );

        modal.onCancelRun(() => processor.cancel());

        const results = await processor.processFiles(fileContents, types);

        for (const [path, result] of results) {
          if (result.tags.length === 0) {
            continue;
          }
          const file = this.app.vault.getAbstractFileByPath(path);
          if (file instanceof TFile) {
            await writeTags(this.app.vault, file, result.tags);
          }
        }

        if (this.conceptRegistry.isDirty()) {
          await this.conceptRegistry.save();
        }

        modal.complete(totalTags);
      }
    );

    modal.open();
  }

  /* ---------------------------------------------------------------------- */
  /* Indexing                                                               */
  /* ---------------------------------------------------------------------- */

  async indexFolder(folder: TFolder): Promise<void> {
    const estimate = await this.vaultIndexer.estimateIndexCost('folder', folder.path);

    new IndexConfirmationModal(
      this.app,
      'folder',
      folder.path,
      estimate,
      async () => {
        await this.runIndexing('folder', folder.path);
      }
    ).open();
  }

  async indexVault(): Promise<void> {
    const estimate = await this.vaultIndexer.estimateIndexCost('vault');

    new IndexConfirmationModal(
      this.app,
      'vault',
      '/',
      estimate,
      async () => {
        await this.runIndexing('vault');
      }
    ).open();
  }

  private async runIndexing(scope: 'folder' | 'vault', folderPath?: string): Promise<void> {
    const progressModal = new IndexProgressModal(this.app);
    progressModal.open();

    try {
      const index = await this.vaultIndexer.buildIndex(
        scope,
        folderPath,
        (current, total, fileName) => {
          progressModal.updateProgress(current, total, fileName);
        }
      );

      const graphFolder = folderPath || '';
      const graphCount = await this.registerGraphForScope(graphFolder);
      const graphPaths = await writeGraphExports(this.app.vault, this.supraInfraqueGraph, graphFolder);
      const reportPath = await writeIndexReport(this.app.vault, index, graphFolder, this.indexReportContext(this.supraInfraqueGraph.exportFolder(graphFolder)));

      progressModal.complete({
        files: index.metadata.totalFiles,
        concepts: index.metadata.totalConcepts,
        relations: index.relations.length,
        timeMs: index.metadata.processingTimeMs || 0
      });

      new Notice(`Supra Infraque exported ${graphCount} note${graphCount === 1 ? '' : 's'} to ${graphPaths.markdownPath}; report: ${reportPath}`);
      if (this.settings.enablePostgresSync) await this.syncSupraInfraqueGraph();

      await this.openConceptTracker();
    } catch (error) {
      progressModal.close();
      new Notice(`Indexing failed: ${this.errorMessage(error)}`);
    }
  }

  private async registerGraphForScope(folderPath: string): Promise<number> {
    await this.graph();
    const files = this.app.vault.getMarkdownFiles().filter(f=>!f.path.startsWith('Ontology Records/') && !this.app.metadataCache.getFileCache(f)?.frontmatter?.ontology_schema).filter((file) =>
      !folderPath || file.path === folderPath || file.path.startsWith(`${folderPath}/`)
    );
    return this.supraInfraqueGraph.registerFolder(files, (file) => readTags(this.app.vault, file));
  }

  private indexReportContext(graph: object) {
    const preset = getPreset(this.settings.presetId);
    return {
      presetName: preset?.name || this.settings.presetId || 'custom',
      axis2Label: this.settings.axis2Label || 'Topics',
      enabledCategories: this.settings.categories.filter((category) => category.enabled !== false).map((category) => category.name),
      enabledTopics: this.settings.enableTopics ? this.settings.topics.filter((topic) => topic.enabled !== false).map((topic) => topic.name) : [],
      graph: graph as Record<string, unknown>
    };
  }

  private async syncSupraInfraqueGraph(): Promise<void> {
    await this.graph();
    const serviceUrl = (this.settings.pythonServiceUrl || '').replace(/\/$/, '');
    const connection = this.settings.postgresConnections.find((item) => item.id === this.settings.activeConnectionId);
    if (!serviceUrl || !connection?.connectionString) {
      new Notice('Set the PostgreSQL helper URL and an active connection first.');
      return;
    }
    try {
      const response = await requestUrl({
        url: `${serviceUrl}/sync/graph`,
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          connectionString: connection.connectionString,
          vaultId: this.app.vault.getName(),
          graph: this.supraInfraqueGraph.getData()
        }),
        throw: false
      });
      const result = response.json;
      if (response.status !== 200 || !result?.success) {
        new Notice(`Graph sync failed: ${result?.detail || result?.error || `HTTP ${response.status}`}`);
        return;
      }
      new Notice(`Graph sync complete: ${result.recordsUpserted || 0} records.`);
    } catch (error) {
      new Notice(`Could not reach PostgreSQL helper: ${this.errorMessage(error)}`);
    }
  }

  private async buildBridgeDossierProposal(file: TFile | null): Promise<void> {
    if (!file) {
      new Notice('No note is open.');
      return;
    }
    const validation = this.classifier.validateConfiguration();
    if (!validation.valid) {
      new Notice(`Cannot build bridge dossier: ${validation.error}.`);
      return;
    }
    try {
      const content = await this.app.vault.read(file);
      const response = await this.classifier.complete(this.promptManager.buildBridgeDossierPrompt(content), 8192);
      const safeName = file.basename.replace(/[^A-Za-z0-9_-]+/g, '-').replace(/^-|-$/g, '').slice(0, 80) || 'note';
      const folderPath = file.parent?.path ? `${file.parent.path}/ONTOLOGY_SUPRA_INFRAQUE` : 'ONTOLOGY_SUPRA_INFRAQUE';
      try { await this.app.vault.createFolder(folderPath); } catch { /* generated folder already exists */ }
      const outputPath = `${folderPath}/BRIDGE_DOSSIER_PROPOSAL_${safeName}_${Date.now()}.md`;
      const proposal = [
        `# Bridge Dossier Proposal: ${file.basename}`,
        '', '- Status: CANDIDATE', `- Source: [[${file.path.replace(/\.md$/i, '')}]]`,
        `- Generated: ${new Date().toISOString()}`,
        '- Boundary: AI proposal only; no bridge, proof, evidence, or identity claim is admitted by this file.',
        '', '## Neutral BRQ Responses', '', '~~~json', response.trim(), '~~~', ''
      ].join('\n');
      await this.app.vault.create(outputPath, proposal);
      new Notice(`Saved neutral bridge dossier proposal: ${outputPath}`);
    } catch (error) {
      new Notice(`Bridge dossier failed: ${this.errorMessage(error)}`);
    }
  }

  async showFolderSelectionForIndex(): Promise<void> {
    const folders = this.app.vault.getAllLoadedFiles()
      .filter((f): f is TFolder => f instanceof TFolder);

    new FolderSelectionModal(
      this.app,
      folders,
      async (folder) => {
        await this.indexFolder(folder);
      }
    ).open();
  }

  /* ---------------------------------------------------------------------- */
  /* Views                                                                  */
  /* ---------------------------------------------------------------------- */

  /** Find or create a leaf of the given type in the right sidebar. */
  private async revealLeaf(viewType: string): Promise<WorkspaceLeaf | null> {
    const existing = this.app.workspace.getLeavesOfType(viewType)[0];

    if (existing) {
      this.app.workspace.revealLeaf(existing);
      return existing;
    }

    const leaf = this.app.workspace.getRightLeaf(false);
    if (!leaf) {
      new Notice('Could not open the side panel.');
      return null;
    }

    await leaf.setViewState({ type: viewType, active: true });
    this.app.workspace.revealLeaf(leaf);
    return leaf;
  }

  private openFileByPath(filePath: string): void {
    const file = this.app.vault.getAbstractFileByPath(filePath);
    if (file instanceof TFile) {
      this.app.workspace.getLeaf().openFile(file);
    }
  }

  async openConceptTracker(): Promise<void> {
    const leaf = await this.revealLeaf(CONCEPT_TRACKER_VIEW_TYPE);
    const view = leaf?.view;

    if (view instanceof ConceptTrackerView) {
      view.setIndex(this.vaultIndexer.getIndex());
    }
  }

  async openConceptJourney(): Promise<void> {
    await this.registry();
    const leaf = await this.revealLeaf(CONCEPT_JOURNEY_VIEW_TYPE);
    const view = leaf?.view;

    if (!(view instanceof ConceptJourneyView)) {
      return;
    }

    view.setDataSources(
      this.conceptRegistry,
      this.vaultIndexer.getIndex(),
      (filePath: string) => this.openFileByPath(filePath),
      async (journey: ConceptJourney): Promise<JourneyAnalysis> => this.analyzeConceptJourney(journey),
      async (journey: ConceptJourney): Promise<void> => this.generateConceptForwardLinks(journey)
    );
  }

  /* ---------------------------------------------------------------------- */
  /* Concept journeys                                                       */
  /* ---------------------------------------------------------------------- */

  private async analyzeConceptJourney(journey: ConceptJourney): Promise<JourneyAnalysis> {
    const validation = this.classifier.validateConfiguration();
    if (!validation.valid) {
      throw new Error(`Cannot analyse: ${validation.error}.`);
    }

    const prompt = this.promptManager.buildConceptJourneyPrompt(
      journey.concept,
      journey.aliases,
      journey.occurrences.map(o => ({
        file: o.fileName,
        type: o.tag.type,
        label: o.tag.label
      }))
    );

    const response = await this.classifier.complete(prompt, 2048);

    let jsonStr = response.trim();

    const fenced = jsonStr.match(/```(?:json)?\s*([\s\S]*?)```/);
    if (fenced) {
      jsonStr = fenced[1].trim();
    }

    const objectMatch = jsonStr.match(/\{[\s\S]*\}/);
    if (objectMatch) {
      jsonStr = objectMatch[0];
    }

    try {
      const analysis = JSON.parse(jsonStr);

      return {
        narrative: typeof analysis.narrative === 'string' ? analysis.narrative : 'No narrative returned.',
        contradictions: Array.isArray(analysis.contradictions) ? analysis.contradictions : [],
        gaps: Array.isArray(analysis.gaps) ? analysis.gaps : [],
        suggestions: Array.isArray(analysis.suggestions) ? analysis.suggestions : []
      };
    } catch {
      throw new Error('The model did not return valid JSON for this analysis.');
    }
  }

  /**
   * Link each occurrence of a concept to the next one, so a note points at
   * where the idea is picked up again.
   */
  private async generateConceptForwardLinks(journey: ConceptJourney): Promise<void> {
    if (journey.occurrences.length < 2) {
      new Notice('A concept needs at least two occurrences to link them up.');
      return;
    }

    let linksAdded = 0;

    for (let i = 0; i < journey.occurrences.length - 1; i++) {
      const current = journey.occurrences[i];
      const next = journey.occurrences[i + 1];

      const file = this.app.vault.getAbstractFileByPath(current.file);
      if (!(file instanceof TFile)) {
        continue;
      }

      const forwardLink = `\n%%ontology-forward-link::${journey.concept}::[[${next.fileName}]]%%`;
      let added = false;

      await this.app.vault.process(file, (content) => {
        if (content.includes(`forward-link::${journey.concept}`)) {
          return content;
        }

        added = true;

        const tagBlockEnd = content.indexOf(TAG_BLOCK_END);
        if (tagBlockEnd !== -1) {
          const cut = tagBlockEnd + TAG_BLOCK_END.length;
          return content.slice(0, cut) + forwardLink + content.slice(cut);
        }

        return content.trimEnd() + forwardLink;
      });

      if (added) {
        linksAdded++;
      }
    }

    new Notice(`Added ${linksAdded} forward link${linksAdded === 1 ? '' : 's'} for "${journey.concept}"`);
  }
}
