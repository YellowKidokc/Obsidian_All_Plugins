/**
 * Tag Writer Module
 * Handles reading, writing, and parsing semantic tags in notes
 */

import { TFile, Vault } from 'obsidian';
import { SemanticTag, TagType, ParsedTag } from '../types';
import { globalUUIDRegistry } from './uuid-generator';
import { ConceptRegistry } from './concept-registry';

// Global concept registry reference (set by plugin)
let conceptRegistry: ConceptRegistry | null = null;

/**
 * Set the global concept registry
 */
export function setConceptRegistry(registry: ConceptRegistry): void {
  conceptRegistry = registry;
}

/**
 * Get the global concept registry
 */
export function getConceptRegistry(): ConceptRegistry | null {
  return conceptRegistry;
}

/**
 * Create a semantic tag object (uses registry if available)
 */
export function createTag(
  type: TagType,
  label: string,
  parentUuid: string | null = null,
  customType?: string,
  sourceFile?: string
): SemanticTag {
  let uuid: string;

  // Use concept registry for consistent UUIDs
  if (conceptRegistry && sourceFile) {
    uuid = conceptRegistry.getOrCreateUUID(label, type, sourceFile);
  } else {
    // Fallback to simple UUID generation
    uuid = globalUUIDRegistry.generateUnique();
    globalUUIDRegistry.register(uuid, label);
  }

  return {
    type,
    uuid,
    label,
    parentUuid,
    customType
  };
}

/**
 * Create a tag with explicit registry usage
 */
export function createTagWithRegistry(
  registry: ConceptRegistry,
  type: TagType,
  label: string,
  sourceFile: string,
  parentUuid: string | null = null,
  customType?: string
): SemanticTag {
  const uuid = registry.getOrCreateUUID(label, type, sourceFile);

  return {
    type,
    uuid,
    label,
    parentUuid,
    customType
  };
}

export const START = '<!--ontology:v1 ';
export const END = ' :ontology-->';
// Only an explicitly named Ontology JSON block is eligible for migration.
// A SEMANTIC TAGS block belongs to Concept Maps, including on older notes.
const OLD_START='%%--- ONTOLOGY TAGS ---%%';
const OLD_END='%%--- END ONTOLOGY TAGS ---%%';
export function formatTag(tag: SemanticTag): string {
  return JSON.stringify(tag).replace(/[<>%]|-(?=-)/g, ch =>
    '\\u' + ch.charCodeAt(0).toString(16).padStart(4, '0'));
}

export function extractTagBlock(content: string): string | null {
  const legacy=content.includes(OLD_START);
  const left=legacy?OLD_START:START, right=legacy?OLD_END:END;
  const start=content.indexOf(left);
  if(start<0)return null;
  const end=content.indexOf(right,start+left.length);
  if(end<0 || (legacy && content.includes(START)) || content.lastIndexOf(left)!==start ||
     (start && content[start-1]!=='\n') || !/^(?:\r?\n|$)/.test(content.slice(end+right.length))){
    throw Error('Ambiguous Ontology metadata. Review the source before writing.');
  }
  return content.slice(start,end+right.length);
}

export function hasTagBlock(content: string): boolean {
  return Boolean(extractTagBlock(content));
}

export function parseTags(content: string): ParsedTag[] {
  const block = extractTagBlock(content);
  if (!block) return [];
  const tags = JSON.parse(block.startsWith(START) ? block.slice(START.length,-END.length) : block.slice(OLD_START.length,-OLD_END.length));
  const lineNumber = content.slice(0,content.indexOf(block)).split('\n').length;
  if (!Array.isArray(tags)) throw new Error('Invalid Ontology block');
  return tags.map((tag: SemanticTag) => {
    if (!tag || ![tag.type,tag.uuid,tag.label].every(v => typeof v === 'string' && v))
      throw new Error('Invalid Ontology object');
    globalUUIDRegistry.register(tag.uuid, tag.label);
    return {tag, lineNumber, raw: formatTag(tag)};
  });
}

export function removeTagBlock(content: string): string {
  const block = extractTagBlock(content);
  if (!block) return content;
  const i = content.indexOf(block);
  const prefix = content.slice(0,i).replace(/(?:\r?\n){2}$/, '');
  return prefix + content.slice(i + block.length);
}

export function cleanSource(content: string): string {
  return removeTagBlock(content).replace(/(?:\r?\n){0,2}%%--- SEMANTIC TAGS ---%%[\s\S]*?%%--- END SEMANTIC TAGS ---%%/g, '');
}

export function createTagBlock(tags: SemanticTag[]): string {
  return tags.length ? '\n\n' + START + '[' + tags.map(formatTag).join(',') + ']' + END : '';
}

export async function writeTags(vault: Vault, file: TFile, tags: SemanticTag[],
  append = true, expected?: string): Promise<void> {
  await vault.process(file, content => {
    if (expected !== undefined && expected !== content) throw new Error('Note changed. Run again.');
    const existing = parseTags(content);
    const merged = new Map<string, SemanticTag>();
    const fullRun=tags.some(t=>t.metadata?.record);
    if (append) for (const {tag} of existing) {
      if(!fullRun || !tag.metadata?.record) merged.set(tag.uuid,tag);
    }
    if(fullRun) {
      const metadata=tags.find(t=>t.metadata?.record)!.metadata!;
      const uuid=String(metadata.run);
      merged.set(uuid,{uuid,type:'OntologyRecord',label:'Research record',parentUuid:null,metadata});
    }
    for (const tag of tags) {
      if(tag.metadata?.record) continue;
      if (tag.metadata?.run || !merged.has(tag.uuid)) merged.set(tag.uuid, {...tag,metadata:{...tag.metadata,layer:'api',promoted_by:null,promoted_date:null}});
    }
    return removeTagBlock(content) + createTagBlock([...merged.values()]);
  });
}

/**
 * Read tags from a file
 */
export async function resolveTags(vault: Vault, content: string): Promise<ParsedTag[]> {
  const result:ParsedTag[]=[];
  for(const entry of parseTags(content)){
    const pointer=entry.tag.metadata?.record;
    if(!pointer){result.push(entry);continue;}
    if(typeof pointer!=='string'|| !/^Ontology Records\/[a-f0-9]{2}\/[a-f0-9]{64}\.md$/.test(pointer))
      throw new Error('Invalid record path');
    const data=await vault.adapter.read(pointer);
    const record=JSON.parse(data.slice(data.indexOf('\n')+1,data.lastIndexOf('\n')));
    if(record.run!==entry.tag.uuid || !Array.isArray(record.tags)) throw new Error('Mismatched record');
    const bytes=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(cleanSource(content)));
    const hash=Array.from(new Uint8Array(bytes), n=>n.toString(16).padStart(2,'0')).join('');
    if(record.sourceHash!==hash) {
      const legacy=removeTagBlock(content).replace(/%%--- SEMANTIC TAGS ---%%[\s\S]*?%%--- END SEMANTIC TAGS ---%%/g, '');
      const bytes=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(legacy));
      if(record.sourceHash!==Array.from(new Uint8Array(bytes),n=>n.toString(16).padStart(2,'0')).join(''))
        throw new Error('Source changed. Reclassify before export.');
    }
    for(const tag of record.tags) result.push({...entry,tag});
  }
  return result;
}

export async function readTags(vault: Vault, file: TFile): Promise<SemanticTag[]> {
  return (await resolveTags(vault,await vault.cachedRead(file))).map(pt=>pt.tag);
}

/**
 * Remove specific tags from a file
 */
export async function removeTags(
  vault: Vault,
  file: TFile,
  uuidsToRemove: string[]
): Promise<void> {
  await vault.process(file, (content) => {
    const remainingTags = parseTags(content)
      .filter(pt => !uuidsToRemove.includes(pt.tag.uuid))
      .map(pt => pt.tag);

    const stripped = removeTagBlock(content);

    return remainingTags.length > 0
      ? stripped + createTagBlock(remainingTags)
      : stripped;
  });
}

/**
 * Update a specific tag
 */
export async function updateTag(
  vault: Vault,
  file: TFile,
  uuid: string,
  updates: Partial<SemanticTag>
): Promise<void> {
  await vault.process(file, (content) => {
    const updatedTags = parseTags(content).map(pt =>
      // The UUID is the identity of the tag, so it is never overwritten.
      pt.tag.uuid === uuid ? { ...pt.tag, ...updates, uuid } : pt.tag
    );

    return removeTagBlock(content) + createTagBlock(updatedTags);
  });
}

/**
 * Get tag counts by type
 */
export function getTagCounts(tags: SemanticTag[]): Record<TagType, number> {
  const counts: Record<string, number> = {};

  for (const tag of tags) {
    const key = tag.customType ? `Custom:${tag.customType}` : tag.type;
    counts[key] = (counts[key] || 0) + 1;
  }

  return counts as Record<TagType, number>;
}

/**
 * Build tag hierarchy from flat list
 */
export function buildTagHierarchy(tags: SemanticTag[]): Map<string, SemanticTag[]> {
  const hierarchy = new Map<string, SemanticTag[]>();

  // Group by parent UUID
  for (const tag of tags) {
    const parentKey = tag.parentUuid || 'root';
    const children = hierarchy.get(parentKey) || [];
    children.push(tag);
    hierarchy.set(parentKey, children);
  }

  return hierarchy;
}

/**
 * Find related tags (same parent or child tags)
 */
export function findRelatedTags(tags: SemanticTag[], uuid: string): SemanticTag[] {
  const tag = tags.find(t => t.uuid === uuid);
  if (!tag) return [];

  const related: SemanticTag[] = [];

  // Find siblings (same parent)
  if (tag.parentUuid) {
    related.push(...tags.filter(t => t.parentUuid === tag.parentUuid && t.uuid !== uuid));
  }

  // Find children
  related.push(...tags.filter(t => t.parentUuid === uuid));

  // Find parent
  if (tag.parentUuid) {
    const parent = tags.find(t => t.uuid === tag.parentUuid);
    if (parent) related.push(parent);
  }

  return related;
}

/**
 * Toggle visibility of tag blocks in content (for display purposes)
 */
export function getContentWithTagVisibility(content: string, showTags: boolean): string {
  if (showTags) {
    return content;
  }

  // Hide the tag block by removing it from displayed content
  return removeTagBlock(content);
}
