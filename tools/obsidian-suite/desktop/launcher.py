from common import *

def main():
    w=window('Obsidian Suite')
    w.geometry('920x735');w.minsize(790,680)
    family='Segoe UI' if os.name=='nt' else 'DejaVu Sans'
    tk.Label(w,text='LOCAL WORKSPACE     /     12 PLUGINS',font=(family,9,'bold'),bg=BG,fg=ACCENT).pack(anchor='w',pady=(0,19))
    def launch(key):
        if key=='files':
            path=HOME.parent/'tools/file-actions/shell.py'
            if not path.exists():path=HOME.parents[1]/'file-actions/shell.py'
            subprocess.Popen([sys.executable,'-I','-B',str(path)])
            return
        subprocess.Popen([sys.executable,'-I','-B',str(HOME/'start.py'),key])
    tools=[
        ('Install plugins','install','Choose a closed vault. Keep your settings and back up changed files.'),
        ('File Actions','files','Explore folders, check notes and preview file moves.'),
        ('Typed Links','typed_gui','Check a claim, stage a graph or refresh traces without a model.'),
        ('Quantum Paper','quantum_gui','Show one original paper in several folders.'),
        ('Vault map','vault_map','Compare folder snapshots and manage vault visibility.'),
        ('Startup doctor','doctor','Run 18 read-only checks before choosing a repair.')]
    for i,(name,key,desc) in enumerate(tools):
        row=tk.Frame(w,bg=PANEL,padx=19,pady=11)
        row.pack(fill='x',pady=(0,8))
        tk.Label(row,text=f'0{i+1}',font=(family,11,'bold'),bg=PANEL,fg=ACCENT).pack(side='left',padx=(0,18))
        action=tk.Button(row,text='Set up' if not i else 'Open',width=11,font=(family,10,'bold'),relief='flat',pady=6,
            bg=ACCENT if not i else '#293f52',fg=BG if not i else INK,activebackground='#96d8cb',cursor='hand2',
            command=guard(lambda key=key:launch(key)))
        action.pack(side='right')
        tk.Label(row,text=name,font=(family,12,'bold'),bg=PANEL,fg=INK).pack(anchor='w')
        tk.Label(row,text=desc,font=(family,10),wraplength=590,bg=PANEL,fg='#b5c5d6').pack(anchor='w')
    row=frame(w);btn(row,'Setup guide',lambda:open_path(HOME.parent/'README.md'))
    btn(row,'Local reports',lambda:(STORE.mkdir(parents=True,exist_ok=True),open_path(STORE)))
    w.mainloop()
if __name__=='__main__':main()
