from common import *
engine=HOME.parent/'plugins'/'typed-links'/'engine'
sys.path[:0]=[str(engine/'lib'),str(engine/'typed-links'),str(engine),str(HOME.parent)]
from check import graph,trace
from api15_bridge import convert
from install import install
from local import rebuild

def main():
    w=window('Typed Links')
    label(w,'Check a dedicated folder of interchange notes, stage a graph as proposals, or refresh an installed vault. No model calls.')
    top=frame(w);actions=frame(w)
    status=label(w,'Choose a task. The full sidebar is available inside Obsidian.')
    out=tk.Text(w,wrap='word',bg=PANEL,fg=INK,padx=12,pady=12,relief='flat');out.pack(fill='both',expand=True)
    def show(value):
        out.delete('1.0','end');out.insert('1.0',json.dumps(value,indent=2,ensure_ascii=False));status.config(text='Finished locally')
    def check():
        d=filedialog.askdirectory(title='Dedicated typed-link notes only')
        if not d:return
        rows=graph(Path(d),{})
        key=simpledialog.askstring('Trace','Object ID to trace in research view (blank for summary)')
        show(trace(rows,key,'research') if key else {'count':len(rows),'ids':list(rows)})
    def bridge():
        src=filedialog.askopenfilename(title='API_15 graph.json',filetypes=[('JSON','*.json')])
        if not src:return
        paper=filedialog.askopenfilename(title='Exact source manuscript',filetypes=[('Markdown','*.md')])
        if not paper:return
        target=STORE/('Staged-'+stamp());show(convert(Path(src),target,datetime.now().date().isoformat(),Path(paper)))
        open_path(target)
    def vault(mode):
        d=filedialog.askdirectory(title='An existing vault')
        if not d:return
        root=Path(d).resolve()
        if not (root/'.obsidian').is_dir():raise ValueError('Select an initialized vault.')
        if mode=='install':
            closed()
            if approve('Install all suite files into '+str(root/'.obsidian/plugins')+' with backups. No automatic activation.'):
                install(root);show('Installed. Enable selected plugins in Community plugins.')
        else:
            status.config(text='Building traces…')
            background(w,lambda:rebuild(root,'refresh'),lambda _:show('Updated Ontology Records/Trace'))
    btn(top,'Install suite',lambda:vault('install'));btn(top,'Refresh offline',lambda:vault('refresh'))
    btn(actions,'Check / trace interchange',check);btn(actions,'Stage API_15 graph',bridge)
    w.mainloop()
if __name__=='__main__':main()
