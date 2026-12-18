import { TFile, Vault } from 'obsidian';

const start = '<!-- concept-dashboard:start -->';
const end = '<!-- concept-dashboard:end -->';
const owner = (tag: string) => '<!-- tag:' + encodeURIComponent(tag) + ' -->';

export function dashboardTag(text: string): string | null {
    const parts = text.split(start);
    if (parts.length !== 2 || text.split(end).length !== 2 || !parts[1].includes(end)) return null;
    const match = parts[1].match(/^\r?\n<!-- tag:([^ ]+) -->\r?\n/);
    if (!match) return null;
    try { return decodeURIComponent(match[1]); } catch { return null; }
}

export function mergeDashboard(old: string | null, tag: string, markdown: string): string {
    if (markdown.includes(start) || markdown.includes(end)) throw Error('Reserved dashboard marker in source');
    const block = [start, owner(tag), markdown, end].join('\n');
    if (old === null) return block + '\n';
    if (dashboardTag(old) !== tag) throw Error('Existing file is unmanaged, damaged or belongs to another tag. Move it before generating.');
    return old.slice(0, old.indexOf(start)) + block + old.slice(old.indexOf(end) + end.length);
}

export async function saveDashboard(vault: Vault, path: string, tag: string, markdown: string) {
    const file = vault.getAbstractFileByPath(path);
    if (!file) return vault.create(path, mergeDashboard(null, tag, markdown));
    if (!(file instanceof TFile)) throw Error('Dashboard path is a folder');
    await vault.process(file, old => mergeDashboard(old, tag, markdown));
}
