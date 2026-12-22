import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import common
mode=sys.argv[1] if len(sys.argv)>1 else 'launcher'
if mode=='install':
    import typed_gui
    root=common.window('Install plugins')
    root.withdraw()
    try:
        target=common.filedialog.askdirectory(title='Select a closed Obsidian vault')
        if target:
            rootdir=Path(target).resolve()
            common.closed()
            if not (rootdir/'.obsidian').is_dir():raise ValueError('Choose an existing vault. No vault was created.')
            if common.approve('Install suite in '+str(rootdir/'.obsidian/plugins')+' with backups. No automatic activation.'):
                typed_gui.install(rootdir)
                common.messagebox.showinfo('Installed','Open Community plugins and enable the tools you want.')
    except Exception as e:common.messagebox.showerror('Setup stopped',str(e))
    finally:root.destroy()
elif mode in ('launcher','typed_gui','vault_map','doctor','quantum_gui'):
    __import__(mode).main()
