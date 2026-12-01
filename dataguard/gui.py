import tkinter as tk
from tkinter import ttk,filedialog,messagebox
import json,os
from pathlib import Path
from .pro import *
class App:
    def __init__(self,root):
        self.root=root; root.title('DataGuard QA 2.0 | Professional Edition'); root.geometry('1100x760'); self.results=[]; self.rules=demo_rules(); self.target=tk.StringVar(); self.remote=tk.BooleanVar(); self.dark=False
        self.store=Path.home()/'.dataguard'; self.store.mkdir(exist_ok=True); self.hist=self.store/'history.sqlite'
        header=ttk.Frame(root,padding=14); header.pack(fill='x'); ttk.Label(header,text='DataGuard QA  /  Professional Edition',font=('Segoe UI',22,'bold')).pack(side='left'); ttk.Button(header,text='Toggle theme',command=self.theme).pack(side='right')
        self.tabs=ttk.Notebook(root); self.tabs.pack(fill='both',expand=True,padx=14,pady=10)
        self.pages={n:ttk.Frame(self.tabs,padding=16) for n in ['Dashboard','Connections','SQL Editor','Test Suites','Schema','History','About']}
        for n,p in self.pages.items(): self.tabs.add(p,text=n)
        p=self.pages['Connections']; ttk.Label(p,text='SQLite file or SQLAlchemy URL (use read-only database credentials)').pack(anchor='w'); ttk.Entry(p,textvariable=self.target,width=100,show='').pack(fill='x'); ttk.Checkbutton(p,text='Remote SQLAlchemy URL',variable=self.remote).pack(anchor='w'); self.btn(p,'Browse SQLite',self.browse); self.btn(p,'Test connection',self.check); self.btn(p,'Generate clean demo',lambda:self.make(False)); self.btn(p,'Generate faulty demo',lambda:self.make(True))
        p=self.pages['SQL Editor']; self.sql=tk.Text(p,height=7); self.sql.pack(fill='x'); self.sql.insert('1.0','SELECT * FROM customers'); self.btn(p,'Execute (first 500 rows)',self.execute); self.output=tk.Text(p); self.output.pack(fill='both',expand=True)
        p=self.pages['Test Suites']; self.editor=tk.Text(p,height=16); self.editor.pack(fill='both',expand=True); self.editor.insert('1.0',json.dumps(self.rules,indent=2)); self.btn(p,'Load JSON rules',self.load); self.btn(p,'Save JSON rules',self.save); self.btn(p,'Run validations',self.run); self.btn(p,'Export results (HTML / JSON / CSV / PDF)',self.export)
        p=self.pages['Dashboard']; self.summary=ttk.Label(p,text='No runs yet',font=('Segoe UI',22,'bold')); self.summary.pack(anchor='w'); self.chart=tk.Canvas(p,height=100,highlightthickness=0); self.chart.pack(fill='x'); self.tree=ttk.Treeview(p,columns=('name','status','actual','expected','ms'),show='headings'); self.tree.pack(fill='both',expand=True)
        for k in self.tree['columns']: self.tree.heading(k,text=k.upper()); self.tree.column(k,width=160)
        self.tree.tag_configure('FAIL',foreground='#dc2626'); self.tree.tag_configure('PASS',foreground='#16803c')
        p=self.pages['Schema']; self.btn(p,'Inspect schema',self.inspect); self.btn(p,'Compare with another SQLite file',self.diff); self.schema_text=tk.Text(p); self.schema_text.pack(fill='both',expand=True)
        p=self.pages['History']; self.btn(p,'Refresh history',self.refresh); self.history_text=tk.Text(p); self.history_text.pack(fill='both',expand=True); self.refresh()
        p=self.pages['About']; ttk.Label(p,text=f'DataGuard QA 2.0.0\n\nAuthor & Maintainer: {AUTHOR}\nContact: {EMAIL}\nMIT License\nGitHub: TihomirLazarevski/DataGuard-QA\n\nAI-assisted development. Use only authorized databases.',font=('Segoe UI',14)).pack(anchor='w')
        ttk.Label(root,text=f'© 2026 {AUTHOR}  •  Local database quality engineering',padding=10).pack(anchor='w'); self.theme()
    def btn(self,p,label,fn): ttk.Button(p,text=label,command=lambda:self.safe(fn)).pack(anchor='w',pady=4)
    def safe(self,fn):
        try: fn()
        except Exception as e: messagebox.showerror('DataGuard QA',type(e).__name__+': operation failed. Check configuration and permissions.')
    def db(self): return database(self.target.get(),self.remote.get())
    def browse(self):
        p=filedialog.askopenfilename();
        if p: self.target.set(p); self.remote.set(False)
    def check(self):
        with self.db() as db: query(db,'SELECT 1')
        messagebox.showinfo('Connection','Connection successful')
    def make(self,dirty):
        p=filedialog.asksaveasfilename(defaultextension='.db');
        if p: demo(p,dirty); self.target.set(p); self.remote.set(False); self.editor.delete('1.0','end'); self.editor.insert('1.0',json.dumps(demo_rules(),indent=2))
    def put(self,w,s): w.delete('1.0','end'); w.insert('1.0',s)
    def execute(self):
        with self.db() as db: cols,rows=query(db,self.sql.get('1.0','end').strip())
        self.put(self.output,' | '.join(cols)+'\n'+'\n'.join(' | '.join(map(str,r)) for r in rows))
    def load(self):
        p=filedialog.askopenfilename(filetypes=[('JSON','*.json')]);
        if p: self.put(self.editor,Path(p).read_text(encoding='utf8'))
    def save(self):
        p=filedialog.asksaveasfilename(defaultextension='.json');
        if p: Path(p).write_text(json.dumps(json.loads(self.editor.get('1.0','end')),indent=2),encoding='utf8')
    def run(self):
        rules=json.loads(self.editor.get('1.0','end'))
        if not isinstance(rules,list) or not rules: raise ValueError('Empty rules')
        with self.db() as db: self.results=validate(db,rules)
        save_run(self.hist,self.results); self.refresh(); self.render(); self.tabs.select(self.pages['Dashboard'])
    def render(self):
        n=len(self.results); p=sum(r['passed'] for r in self.results); self.summary.config(text=f'{n} checks   |   {p} passed   |   {n-p} failed   |   {p/n:.0%}' if n else 'No runs yet'); self.chart.delete('all'); self.chart.create_rectangle(10,20,10+600*p/max(n,1),55,fill='#16a34a',outline=''); self.chart.create_rectangle(10+600*p/max(n,1),20,610,55,fill='#dc2626',outline='')
        
        for item in self.tree.get_children(): self.tree.delete(item)
        for r in self.results:
            s='PASS' if r['passed'] else 'FAIL'; self.tree.insert('','end',values=(r['name'],s,r.get('actual',r.get('error')),r['expected'],r['duration_ms']),tags=(s,))
    def export(self):
        if not self.results: raise ValueError('Run tests first')
        p=filedialog.asksaveasfilename(defaultextension='.html',filetypes=[('HTML','*.html'),('JSON','*.json'),('CSV','*.csv'),('PDF','*.pdf')]);
        if p: export(p,self.results)
    def inspect(self):
        with self.db() as db: self.put(self.schema_text,json.dumps(schema(db),indent=2))
    def diff(self):
        p=filedialog.askopenfilename();
        if p:
            with self.db() as a,database(p) as b: self.put(self.schema_text,json.dumps(compare(schema(a),schema(b)),indent=2))
    def refresh(self): self.put(self.history_text,'\n'.join(f'{i} | {t} | {sum(x["passed"] for x in r)}/{len(r)} passed' for i,t,r in history(self.hist)))

    def theme(self):
        self.dark = not self.dark

        if self.dark:
            bg = "#0F172A"
            fg = "#F8FAFC"
            panel = "#1E293B"
            border = "#475569"
            muted = "#CBD5E1"
            accent = "#2563EB"
            hover = "#334155"
            success = "#4ADE80"
            danger = "#F87171"
        else:
            bg = "#F1F5F9"
            fg = "#0F172A"
            panel = "#FFFFFF"
            border = "#CBD5E1"
            muted = "#334155"
            accent = "#2563EB"
            hover = "#E2E8F0"
            success = "#15803D"
            danger = "#DC2626"

        s = ttk.Style()
        s.theme_use("clam")

        s.configure(
            ".",
            background=bg,
            foreground=fg,
            font=("Segoe UI", 10),
            bordercolor=border
        )

        s.configure("TFrame", background=bg)

        s.configure(
            "TLabel",
            background=bg,
            foreground=fg
        )

        # Navigation tabs
        s.configure(
            "TNotebook",
            background=bg,
            borderwidth=0
        )

        s.configure(
            "TNotebook.Tab",
            background=panel,
            foreground=muted,
            padding=(18, 12),
            font=("Segoe UI", 10, "bold"),
            borderwidth=0
        )

        s.map(
            "TNotebook.Tab",
            background=[
                ("selected", accent),
                ("active", hover)
            ],
            foreground=[
                ("selected", "#FFFFFF"),
                ("active", fg)
            ]
        )

        # Buttons
        s.configure(
            "TButton",
            background=accent,
            foreground="#FFFFFF",
            padding=(14, 9),
            font=("Segoe UI", 10, "bold"),
            borderwidth=0
        )

        s.map(
            "TButton",
            background=[
                ("pressed", "#1E40AF"),
                ("active", "#3B82F6")
            ],
            foreground=[
                ("active", "#FFFFFF")
            ]
        )

        # Input fields
        s.configure(
            "TEntry",
            fieldbackground=panel,
            foreground=fg,
            insertcolor=fg,
            padding=8
        )

        s.configure(
            "TCheckbutton",
            background=bg,
            foreground=fg
        )

        s.map(
            "TCheckbutton",
            background=[("active", bg)],
            foreground=[("active", fg)]
        )

        # Results table
        s.configure(
            "Treeview",
            background=panel,
            fieldbackground=panel,
            foreground=fg,
            rowheight=32,
            font=("Segoe UI", 10),
            borderwidth=0
        )

        s.configure(
            "Treeview.Heading",
            background=hover,
            foreground=fg,
            font=("Segoe UI", 10, "bold"),
            padding=10
        )

        s.map(
            "Treeview",
            background=[("selected", accent)],
            foreground=[("selected", "#FFFFFF")]
        )

        s.map(
            "Treeview.Heading",
            background=[("active", panel)],
            foreground=[("active", fg)]
        )

        self.tree.tag_configure(
            "PASS", foreground=success
        )

        self.tree.tag_configure(
            "FAIL", foreground=danger
        )

        self.root.configure(bg=bg)
        self.chart.configure(bg=bg)

        # SQL and JSON editors
        for w in [
            self.sql,
            self.output,
            self.editor,
            self.schema_text,
            self.history_text
        ]:
            w.configure(
                bg=panel,
                fg=fg,
                insertbackground=fg,
                selectbackground=accent,
                selectforeground="#FFFFFF",
                font=("Consolas", 11),
                relief="flat",
                borderwidth=0,
                padx=12,
                pady=12,
                highlightthickness=1,
                highlightbackground=border,
                highlightcolor=accent
            )

def main():
    root=tk.Tk(); App(root); root.mainloop()
if __name__=='__main__': main()
