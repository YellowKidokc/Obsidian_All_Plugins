from common import *
sys.path.insert(0,str(HOME/'quantum'))
from quantum import Library

def main():
    w=window('Quantum Paper')
    lib=Library(STORE/'Quantum')
    label(w,'Register the original once. Select a paper and choose Show here too to add another folder membership. Double-click a row to open the original.')
    buttons=frame(w);status=label(w,'Local registry');tree=table(w,('Folder membership','Vault'))
    tree.heading('#0',text='Original manuscript')
    items={}
    def refresh():
        tree.delete(*tree.get_children());items.clear()
        with lib.connect() as db:
            papers=db.execute("select * from papers where status='active'").fetchall()
            places=db.execute('select * from locations').fetchall()
        for p in papers:
            for vault,folder in [(p['vault'],str(Path(p['path']).parent))]+[(loc['vault'],loc['folder']) for loc in places if loc['paper']==p['id']]:
                row=tree.insert('','end',text=p['path'],values=(folder or '/',lib.vault_root(vault).name))
                items[row]=dict(p)
        status.config(text=f'{len(papers)} originals   /   {len(items)} appearances')
    def vault_for(path):
        for parent in [path,*path.parents]:
            if (parent/'.obsidian').is_dir():return lib.add_vault(parent.name,parent),str(path.relative_to(parent))
        raise ValueError('Select a file or folder in an initialized vault.')
    def register():
        p=filedialog.askopenfilename(filetypes=[('Markdown','*.md')])
        if p:lib.register(*vault_for(Path(p)));refresh()
    def selected():
        if not tree.selection():raise ValueError('Select one original')
        return items[tree.selection()[0]]
    def show():
        p=selected()
        d=filedialog.askdirectory()
        if d:lib.show_here(p['id'],*vault_for(Path(d)));refresh()
    def launch():
        p=selected();open_path(lib.resolve(p['vault'],p['path']))
    btn(buttons,'Register original',register);btn(buttons,'Show here too',show)
    btn(buttons,'Open original',launch);btn(buttons,'Refresh list',refresh)
    tree.bind('<Double-1>',lambda e:guard(launch)())
    refresh();w.mainloop()
if __name__=='__main__':main()
