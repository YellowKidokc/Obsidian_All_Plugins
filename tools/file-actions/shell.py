"""Portable Tk front end. No automatic scan or saved folder history."""
import os, queue, subprocess, sys, threading
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
sys.path.insert(0,str(Path(__file__).resolve().parent))
import actions as a

BG, PANEL, BOX, INK, MUTED, TEAL = '#101923','#172432','#233648','#edf4fa','#acc0d2','#7ce1c3'
FONT='Segoe UI' if os.name=='nt' else 'DejaVu Sans'

def open_item(path):
    try:
        if os.name=='nt': os.startfile(str(path))
        else: subprocess.Popen(['open' if sys.platform=='darwin' else 'xdg-open',str(path)])
    except OSError as e: messagebox.showerror('Open',str(e))

def label(box,text,size=10,color=INK,bold=False,**kw):
    return tk.Label(box,text=text,font=(FONT,-round(size*1.32),'bold' if bold else 'normal'),
                    fg=color,bg=box['bg'],anchor='w',**kw)

def button(box,text,cmd,primary=False,**kw):
    return tk.Button(box,text=text,command=cmd,relief='flat',bd=0,highlightthickness=0,padx=12,pady=6,
        font=(FONT,-13,'bold' if primary else 'normal'),cursor='hand2',disabledforeground='#7791a4',
        bg=TEAL if primary else BOX,fg=BG if primary else INK,activebackground=TEAL,activeforeground=BG,**kw)

class Shell:
    def __init__(self,w,key='snapshot',source=''):
        self.w=w
        w.title('File Actions   /   Obsidian Suite')
        w.geometry('1120x800')
        w.minsize(930,680)
        w.config(bg=BG)
        w.protocol('WM_DELETE_WINDOW',self.close)
        self.busy=False
        self.undo=[]
        self.events=queue.Queue()
        self.stop=threading.Event()
        self.nav={}
        sidebar=tk.Frame(w,bg=PANEL,width=218)
        sidebar.pack(side='left',fill='y')
        sidebar.pack_propagate(False)
        label(sidebar,'File Actions',17,INK,True).pack(anchor='w',padx=19,pady=(18,3))
        for i,(k,(title,_)) in enumerate(a.TOOLS.items()):
            if i in (0,7,10):
                label(sidebar,{0:'EXPLORE',7:'OBSIDIAN',10:'ORGANIZE'}[i],9,TEAL,True).pack(anchor='w',padx=19,pady=(13,5))
            b=button(sidebar,title,lambda k=k:self.choose(k),anchor='w')
            b.config(pady=3)
            b.pack(fill='x',padx=8,pady=1)
            self.nav[k]=b
        main=tk.Frame(w,bg=BG,padx=24,pady=19)
        main.pack(fill='both',expand=True)
        label(main,'LOCAL TOOLS     /     FILE ACTIONS',9,TEAL,True).pack(anchor='w')
        self.title=label(main,'',21,INK,True)
        self.title.pack(anchor='w',pady=(6,0))
        self.desc=label(main,'',10,MUTED,wraplength=630,justify='left')
        self.desc.pack(anchor='w',pady=(2,16))
        panel=tk.Frame(main,bg=PANEL,padx=14,pady=12)
        panel.pack(fill='x')
        panel.columnconfigure(1,weight=1)
        self.fields=[]
        self.inputs=[]
        self.controls=[]
        for i,(name,value) in enumerate([('Input folder',source),('Save results in',''),('Files','*'),('Compare with',''),('Find',''),('Replace with','')]):
            var=tk.StringVar(value=value)
            self.fields.append(var)
            var.trace_add('write',self.reset)
            l=label(panel,name,10,INK,True,width=16)
            e=tk.Entry(panel,textvariable=var,bg=BG,fg=INK,insertbackground=TEAL,font=(FONT,-13),highlightthickness=0,relief='flat')
            l.grid(row=i,column=0,sticky='w')
            e.grid(row=i,column=1,sticky='ew',ipady=7,pady=4)
            self.inputs.append([l,e])
            self.controls.append(e)
            if i in (0,1,3):
                b=button(panel,'Browse',lambda v=var:self.pick(v))
                b.grid(row=i,column=2,padx=(10,0))
                self.inputs[-1].append(b)
                self.controls.append(b)
        self.hint=label(panel,'',9,MUTED,wraplength=600,justify='left')
        self.hint.grid(row=6,column=0,columnspan=3,sticky='w',pady=(6,0))
        bar=tk.Frame(main,bg=BG)
        bar.pack(fill='x',pady=14)
        self.go=button(bar,'',self.start,True)
        self.go.pack(side='left')
        self.open=button(bar,'Open results',lambda:open_item(self.run))
        self.open.pack(side='left',padx=7)
        self.view=button(bar,'View report',self.report)
        self.view.pack(side='left')
        self.reverse=button(bar,'Preview undo',self.reverse_plan)
        self.reverse.pack(side='right')
        bottom=tk.Frame(main,bg=BG)
        bottom.pack(side='bottom',fill='x',pady=(12,0))
        self.status=label(bottom,'',10,MUTED,wraplength=530,justify='left')
        self.status.pack(side='left',fill='x',expand=True)
        self.apply=button(bottom,'Approve selected',self.approve)
        self.apply.pack(side='right')
        style=ttk.Style(w)
        style.theme_use('clam')
        style.configure('Treeview',background=PANEL,fieldbackground=PANEL,foreground=INK,rowheight=29,
                        borderwidth=0,font=(FONT,-13))
        style.configure('Treeview.Heading',background=BOX,foreground=INK,relief='flat',font=(FONT,-13,'bold'),padding=7)
        style.map('Treeview',background=[('selected','#285452')])
        style.map('Treeview.Heading',background=[('active','#345067')])
        box=tk.Frame(main,bg=BG)
        box.pack(fill='both',expand=True)
        box.columnconfigure(0,weight=1)
        box.rowconfigure(0,weight=1)
        self.tree=t=ttk.Treeview(box,show='headings',columns=('type','path','detail'),height=5)
        for c,name,width in zip(t['columns'],['Finding','Path','Details or destination'],[165,255,315]):
            t.column(c,width=width,minwidth=100)
            t.heading(c,text=name,anchor='w')
        t.grid(row=0,column=0,sticky='nsew')
        for h,orient in enumerate(['vertical','horizontal']):
            scroll=ttk.Scrollbar(box,orient=orient,command=t.xview if h else t.yview)
            scroll.grid(row=h,column=1-h,sticky='ew' if h else 'ns')
            t.configure(**{('x' if h else 'y')+'scrollcommand':scroll.set})
        t.bind('<Double-1>',self.inspect)
        t.bind('<<TreeviewSelect>>',self.selection)
        t.bind('<Control-a>',lambda _:t.selection_set(t.get_children()[:len(self.moves)]))
        self.choose(key)
        w.after(100,self.poll)

    def pick(self,var):
        path=filedialog.askdirectory()
        if path: var.set(path)

    def choose(self,key):
        if self.busy: return
        self.key=key
        for k,b in self.nav.items():
            b.config(bg=BOX if k==key else PANEL,fg=TEAL if k==key else INK)
        self.title.config(text=a.TOOLS[key][0])
        self.desc.config(text=a.TOOLS[key][1])
        for i,widgets in enumerate(self.inputs):
            show=i<2 or (i==2 and key not in ('snapshot','coverage','links')) or (i==3 and key=='compare') or (i>=4 and key=='replace')
            for widget in widgets:
                if show: widget.grid()
                else: widget.grid_remove()
        self.reset()

    def reset(self,*_):
        self.run=None
        self.moves=[]
        self.tree.delete(*self.tree.get_children())
        self.go.config(text='Preview changes' if self.key in a.PLAN else 'Start watch' if self.key=='watch' else 'Run '+a.TOOLS[self.key][0].lower())
        self.apply.config(state='disabled')
        self.reverse.config(state='normal' if self.undo else 'disabled')
        self.open.config(state='disabled')
        self.view.config(state='disabled')
        source,output=[v.get() for v in self.fields[:2]]
        where=output or (str(Path(source).with_name(Path(source).name+' - Results')) if source and Path(source).name else 'Beside the input folder by default')
        self.hint.config(text='Results  /  '+where+('\nFiles  /  * for all files or *.md;*.txt' if self.key not in ('snapshot','coverage','links') else ''))
        self.status.config(text='Preview only until you approve selected rows.' if self.key in a.PLAN else 'Ready   ·   No changes to source files.')

    def lock(self,watch=False):
        self.busy=True
        for b in self.controls+[self.open,self.apply,self.view,self.reverse]: b.config(state='disabled')
        self.go.config(state='normal' if watch else 'disabled',text='Stop watch' if watch else 'Working…')
        self.status.config(text='Working locally…')

    def start(self):
        if self.busy:
            self.stop.set()
            self.go.config(state='disabled')
            return
        self.reset()
        opts=[v.get() for v in self.fields]
        if self.key in ('snapshot','coverage','links'): opts[2]='*'
        self.stop.clear()
        self.lock(self.key=='watch')
        self.background(lambda:a.run_action(self.key,*opts,stop=self.stop,notify=lambda s:self.events.put(('info',s))))

    def background(self,func):
        def work():
            try: self.events.put(('ok',func()))
            except Exception as e: self.events.put(('error',str(e)))
        threading.Thread(target=work,daemon=False).start()

    def poll(self):
        while not self.events.empty():
            kind,data=self.events.get()
            if kind=='info':
                self.status.config(text=data)
                continue
            self.busy=False
            for b in self.controls+[self.go]: b.config(state='normal')
            last=self.run
            self.reset()
            if kind=='error':
                messagebox.showerror('Stopped',data+('\nCheck for a partial move journal in '+str(last) if last else ''))
                continue
            self.show(data)
        self.w.after(100,self.poll)

    def show(self,data):
        self.run,rows,self.moves=data
        if self.moves:
            self.tree.heading('path',text='From')
            self.tree.heading('detail',text='To')
            self.tree.column('path',width=345)
            self.tree.column('detail',width=500)
        else:
            self.tree.heading('path',text='Path')
            self.tree.heading('detail',text='Details or destination')
            self.tree.column('path',width=255)
            self.tree.column('detail',width=315)
        for i,m in enumerate(self.moves): self.tree.insert('','end',iid=str(i),values=(m.reason,m.source,m.target))
        for row in rows[:2000]: self.tree.insert('','end',values=row)
        self.open.config(state='normal')
        self.view.config(state='normal')
        if self.moves:
            self.status.config(text=f'{len(self.moves):,} proposed, {len(rows):,} warnings. Double-click to inspect.\nCtrl+A selects all proposals. Ctrl / Shift selects individual rows.')
        else:
            self.status.config(text=f'{len(rows):,} rows'+(' (first 2,000 shown)' if len(rows)>2000 else '')+'  ·  '+self.run.name)

    def report(self):
        f='proposal.csv' if self.moves else 'tree.html' if (self.run/'tree.html').exists() else 'report.csv'
        open_item(self.run/f)

    def inspect(self,event):
        item=self.tree.identify_row(event.y)
        if item: messagebox.showinfo('Row details','\n\n'.join(map(str,self.tree.item(item,'values'))))

    def selected(self):
        return [self.moves[int(i)] for i in self.tree.selection() if i.isdecimal() and int(i)<len(self.moves)]

    def selection(self,*_):
        n=len(self.selected())
        self.apply.config(state='normal' if n and not self.busy else 'disabled',text=f'Approve selected ({n})' if n else 'Approve selected')

    def approve(self):
        selected=self.selected()
        if not selected or self.busy: return
        if not messagebox.askyesno('Confirm reviewed proposal',f'Move or rename {len(selected)} selected files?\n\nConfirm you reviewed the source and destination rows. Obsidian links will not be rewritten. Close Obsidian first.\n\nJournal folder\n{self.run}',default='no'): return
        self.lock()
        run=self.run
        self.undo=[]
        def perform():
            self.undo_root=run.parent
            self.undo=a.apply_reviewed(selected,run)
            return run,[('Moved',m.source,m.target) for m in selected],[]
        self.background(perform)

    def reverse_plan(self):
        self.reset()
        run=a.new_run(self.undo_root,'undo')
        self.show(a.sheet(run,[],self.undo))

    def close(self):
        if self.busy:
            self.stop.set()
            self.status.config(text='Wait for the current operation to finish before closing.')
        else: self.w.destroy()

if __name__=='__main__':
    w=tk.Tk()
    args=sys.argv[1:]
    key=args.pop(0) if args and args[0] in a.TOOLS else 'snapshot'
    Shell(w,key,args[0] if args else '')
    w.mainloop()
