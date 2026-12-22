import csv,html,json,os,shutil,subprocess,sys,time,threading,webbrowser
from pathlib import Path
from datetime import datetime
from urllib.parse import quote
import tkinter as tk
from tkinter import ttk,filedialog,messagebox,simpledialog

HOME=Path(__file__).resolve().parent
STORE=Path(os.getenv('LOCALAPPDATA') or Path.home())/'ObsidianSuite'
APP=Path(os.getenv('APPDATA') or Path.home()/'.config')/'obsidian'
NAS=Path(r'\\192.168.2.50\h_hp\Obsidian')
BG='#101822'
PANEL='#1b2938'
INK='#e3ebf2'
ACCENT='#79d9c3'
CSS='body{background:#101822;color:#e3ebf2;font:16px/1.55 system-ui;max-width:1100px;margin:auto;padding:4%}h2,a{color:#79d9c3}section,details{background:#1b2938;padding:16px;margin:8px 0;border-radius:10px}pre{white-space:pre-wrap;overflow-wrap:anywhere}summary{cursor:pointer}'
def stamp():return datetime.now().strftime('%Y%m%d-%H%M%S-%f')
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def size(n):return f'{n/1048576:,.2f} MB'
def dt(t):return datetime.fromtimestamp(t).strftime('%Y-%m-%d %H:%M:%S')
def open_path(p):
    if sys.platform=='win32':os.startfile(str(p))
    else:subprocess.Popen(['open' if sys.platform=='darwin' else 'xdg-open',str(p)])
def command(*args,timeout=12):
    r=subprocess.run(args,capture_output=True,text=True,errors='replace',timeout=timeout,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if r.returncode:raise RuntimeError((r.stderr or r.stdout or 'Command failed')[:400])
    return r.stdout.strip()
def running():
    if os.name=='nt':
        raw=command('tasklist','/V','/FO','CSV','/NH','/FI','IMAGENAME eq Obsidian.exe')
        if not raw:raise RuntimeError('Unknown process state')
        return {int(r[1]):r[5] for r in csv.reader(raw.splitlines()) if r and r[0].lower()=='obsidian.exe'}
    return {int(line.split()[0]):line.split()[1] for line in command('ps','-axo','pid=,stat=,comm=').splitlines() if line.split()[-1].lower()=='obsidian'}
def closed():
    if running():raise RuntimeError('Close Obsidian first. No changes made.')
def linked(p):return p.is_symlink() or bool(getattr(p.lstat(),'st_file_attributes',0)&0x400)
def approve(text):
    STORE.mkdir(parents=True,exist_ok=True)
    path=STORE/('Proposal-'+stamp()+'.txt')
    path.write_text(text,encoding='utf8')
    if not messagebox.askyesno('Approve this proposal?',text+'\n\nSaved in '+str(path),default='no'):return False
    with path.open('a',encoding='utf8') as f:f.write('\nApproved '+stamp())
    return True
def scan(root):
    root=Path(root)
    stats={};files=[];links=[];errors=[]
    def walk(d):
        total=count=0
        latest=d.stat().st_mtime
        try:
            for p in d.iterdir():
                try:
                    if linked(p):links.append(str(p));continue
                    if p.is_dir():n,c,t=walk(p)
                    elif p.is_file():
                        st=p.stat();n,c,t=st.st_size,1,st.st_mtime
                        files.append((str(p),n,t))
                    else:continue
                    total+=n;count+=c;latest=max(latest,t)
                except OSError as ex:errors.append(str(ex))
        except OSError as ex:errors.append(str(ex))
        stats[str(d)]=dict(bytes=total,count=count,modified=latest)
        return total,count,latest
    if linked(root):raise ValueError('Select a real folder, not a link')
    walk(root)
    return dict(folders=stats,files=files,links=links,errors=errors)
def frame(parent):
    f=ttk.Frame(parent);f.pack(fill='x',pady=4);return f
def guard(fn):
    def wrapped():
        try:return fn()
        except Exception as e:messagebox.showerror('Stopped',str(e))
    return wrapped
def btn(parent,text,fn):
    b=ttk.Button(parent,text=text,command=guard(fn));b.pack(side='left',padx=3,pady=3);return b
def label(parent,text,style='TLabel'):
    w=ttk.Label(parent,text=text,style=style,wraplength=930);w.pack(anchor='w',pady=6);return w
def table(root,names):
    area=ttk.Frame(root);area.pack(fill='both',expand=True,pady=8)
    tree=ttk.Treeview(area,columns=names)
    tree.column('#0',width=390)
    for k in names:tree.heading(k,text=k);tree.column(k,width=142)
    bar=ttk.Scrollbar(area,command=tree.yview);tree.configure(yscrollcommand=bar.set)
    bar.pack(side='right',fill='y');tree.pack(fill='both',expand=True)
    return tree
def background(win,job,finish):
    import queue
    result=queue.Queue()
    def work():
        try:result.put((job(),None))
        except Exception as e:result.put((None,str(e)))
    def poll():
        if result.empty():win.after(100,poll);return
        value,error=result.get()
        if error:messagebox.showerror('Stopped',error)
        else:guard(lambda:finish(value))()
    threading.Thread(target=work,daemon=True).start();poll()
def window(title):
    w=tk.Tk();w.title('Obsidian Suite  /  '+title);w.geometry('1040x710');w.configure(bg=BG,padx=22,pady=18)
    s=ttk.Style();s.theme_use('clam')
    s.configure('.',background=BG,foreground=INK,font=('Segoe UI' if os.name=='nt' else 'DejaVu Sans',10))
    s.configure('Heading.TLabel',font=('Segoe UI' if os.name=='nt' else 'DejaVu Sans',21,'bold'),foreground=ACCENT)
    s.configure('TButton',background=PANEL,padding=(11,7),borderwidth=0)
    s.map('TButton',background=[('active','#245363')])
    s.configure('Treeview',fieldbackground=PANEL,background=PANEL,rowheight=29,foreground=INK,borderwidth=0)
    s.configure('Treeview.Heading',background='#263c51',foreground=INK)
    s.map('Treeview',background=[('selected','#25645f')])
    label(w,title,'Heading.TLabel');return w
