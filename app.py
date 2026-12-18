import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from pathlib import Path
import re, webbrowser
from urllib.parse import quote
from toolkit import Vault, GROUPS, generate, strength, estimate
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

BG='#0c141c'; PANEL='#111d2e'; CYAN='#00b9e8'
class App:
    def __init__(self,root,vault):
        self.root=root; self.vault=vault
        root.title('Cyber Privacy Toolkit'); root.geometry('1050x650'); root.configure(bg=BG)
        style=ttk.Style(); style.theme_use('clam'); style.configure('.',background=PANEL,foreground='white',fieldbackground=BG); style.configure('TNotebook',background=BG); style.configure('TNotebook.Tab',padding=(15,10)); style.map('TNotebook.Tab',background=[('selected','#23516a')]); style.configure('Treeview',background='#182638',fieldbackground='#182638',foreground='white',rowheight=28)
        tk.Label(root,text='Cyber Privacy Toolkit',font=('Arial',23,'bold'),bg=PANEL,fg='white',anchor='w',padx=20,pady=15).pack(fill='x')
        self.tabs=ttk.Notebook(root); self.tabs.pack(fill='both',expand=True,padx=12,pady=10)
        for name,fn in [('Password Vault',self.vault_tab),('Generator',self.generator),('Analyzer',self.analyzer),('Footprint Scanner',self.footprint),('Dashboard',self.dashboard)]:
            frame=ttk.Frame(self.tabs,padding=18); self.tabs.add(frame,text=name); fn(frame)
    def title(self,f,t): tk.Label(f,text=t,bg=PANEL,fg=CYAN,font=('Arial',17,'bold')).pack(anchor='w',pady=(0,15))
    def button(self,f,t,fn): return ttk.Button(f,text=t,command=fn)
    def vault_tab(self,f):
        self.title(f,'Add Password'); bar=ttk.Frame(f); bar.pack(fill='x'); fields=[]
        for i,label in enumerate(['Website','Username','Password']):
            ttk.Label(bar,text=label).grid(row=0,column=i*2,padx=4); e=ttk.Entry(bar,show='*' if i==2 else '',width=22); e.grid(row=0,column=i*2+1,padx=4); fields.append(e)
        def save():
            try: self.vault.add(*(e.get() for e in fields)); [e.delete(0,'end') for e in fields]; refresh()
            except ValueError as e: messagebox.showerror('Vault',str(e))
        self.button(f,'Save',save).pack(anchor='w',pady=8)
        controls=ttk.Frame(f); controls.pack(fill='x',pady=8); ttk.Label(controls,text='Search').pack(side='left'); search=ttk.Entry(controls); search.pack(side='left',padx=8)
        cols=('ID','Website','Username','Password','Strength','Date'); tree=ttk.Treeview(f,columns=cols,show='headings');
        for c in cols: tree.heading(c,text=c); tree.column(c,width=100 if c=='ID' else 145)
        tree.pack(fill='both',expand=True)
        def refresh(*_):
            tree.delete(*tree.get_children()); q=search.get().lower()
            for id,w,u,s,d in self.vault.rows():
                if q in (w+' '+u).lower(): tree.insert('', 'end',values=(id,w,u,'********',s,d))
        def selected():
            sel=tree.selection(); return int(tree.item(sel[0],'values')[0]) if sel else None
        def delete():
            id=selected()
            if id is not None and messagebox.askyesno('Delete','Delete selected record?'): self.vault.delete(id); refresh()
        def delete_all():
            if messagebox.askyesno('Delete','Delete all saved credentials?'): self.vault.delete(); refresh()
        def reveal():
            id=selected()
            if id is not None: messagebox.showinfo('Saved password',self.vault.reveal(id))
        for t,fn in [('Refresh',refresh),('Reveal selected',reveal),('Delete selected',delete),('Delete all',delete_all)]: self.button(controls,t,fn).pack(side='left',padx=4)
        search.bind('<KeyRelease>',refresh); refresh()
    def generator(self,f):
        self.title(f,'Password Generator'); ttk.Label(f,text='Length').pack(anchor='w'); length=tk.IntVar(value=16); ttk.Spinbox(f,from_=4,to=128,textvariable=length,width=8).pack(anchor='w'); flags=[tk.BooleanVar(value=True) for _ in GROUPS]; bar=ttk.Frame(f); bar.pack(anchor='w',pady=12)
        for name,v in zip(['Uppercase','Lowercase','Digits','Symbols'],flags): ttk.Checkbutton(bar,text=name,variable=v).pack(side='left')
        output=tk.StringVar(); status=tk.StringVar(); ttk.Entry(f,textvariable=output,width=55).pack(anchor='w',pady=10); ttk.Label(f,textvariable=status).pack(anchor='w')
        def run():
            try: p=generate(length.get(),[g for g,v in zip(GROUPS,flags) if v.get()]); output.set(p); status.set('Strength: '+strength(p))
            except (ValueError,tk.TclError) as e: messagebox.showerror('Generator',str(e))
        def copy(): self.root.clipboard_clear(); self.root.clipboard_append(output.get())
        self.button(f,'Generate Password',run).pack(anchor='w',pady=8); self.button(f,'Copy',copy).pack(anchor='w')
    def analyzer(self,f):
        self.title(f,'Password Analyzer'); entry=ttk.Entry(f,width=55,show='*'); entry.pack(anchor='w'); result=tk.StringVar(); ttk.Label(f,textvariable=result,wraplength=850).pack(anchor='w',pady=15)
        def run():
            p=entry.get(); result.set('Strength: '+strength(p)+'\nEstimated crack time: '+estimate(p)+'\nIllustrative brute-force model only; real passwords may be much easier to guess.')
        self.button(f,'Analyze',run).pack(anchor='w')
    def footprint(self,f):
        self.title(f,'Digital Footprint Checker'); ttk.Label(f,text='Check your own public username. Opens profile links for manual verification; no automated identity claims.').pack(anchor='w'); e=ttk.Entry(f,width=40); e.pack(anchor='w',pady=10)
        sites={'GitHub':'https://github.com/','Reddit':'https://www.reddit.com/user/','GitLab':'https://gitlab.com/','LeetCode':'https://leetcode.com/u/','Instagram':'https://www.instagram.com/','LinkedIn':'https://www.linkedin.com/in/'}
        tree=ttk.Treeview(f,columns=('Platform','Status'),show='headings'); tree.heading('Platform',text='Platform'); tree.heading('Status',text='Status'); tree.pack(fill='both',expand=True,pady=10)
        def check():
            if not re.fullmatch(r'[A-Za-z0-9_.-]{1,64}',e.get()): messagebox.showerror('Username','Enter a valid username.'); return
            tree.delete(*tree.get_children()); self.links={}
            for site,url in sites.items():
                item=tree.insert('','end',values=(site,'Manual check required')); self.links[item]=url+quote(e.get(),safe='')
        def open_link():
            if tree.selection() and hasattr(self,'links'): webbrowser.open(self.links[tree.selection()[0]])
        self.button(f,'Check',check).pack(anchor='w'); self.button(f,'Open selected profile',open_link).pack(anchor='w')
    def dashboard(self,f):
        self.title(f,'Security Dashboard'); chart=ttk.Frame(f); chart.pack(fill='both',expand=True); status=tk.StringVar(); ttk.Label(f,textvariable=status).pack(anchor='w')
        def load():
            for w in chart.winfo_children(): w.destroy()
            rows=self.vault.rows(); labels=['Weak','Medium','Strong']; counts=[sum(r[3]==s for r in rows) for s in labels]; fig=Figure(figsize=(7,3),dpi=100); ax=fig.add_subplot(111); ax.bar(labels,counts,color=['#ef5350','#f5c451','#00b9e8']); ax.set_title('Saved Password Strength'); ax.set_ylabel('Count'); fig.tight_layout(); canvas=FigureCanvasTkAgg(fig,master=chart); canvas.draw(); canvas.get_tk_widget().pack(fill='both',expand=True); status.set(f'Saved credentials: {len(rows)} | Strong-password share: {100*counts[2]/len(rows):.0f}%' if rows else 'No saved credentials yet.')
        self.button(f,'Load Statistics',load).pack(anchor='w'); load()

def main():
    root=tk.Tk(); root.withdraw(); path=Path.home()/'.cyber_privacy_toolkit'; path.mkdir(exist_ok=True)
    while True:
        master=simpledialog.askstring('Unlock vault','Enter master password (12+ characters). First launch creates a vault.',show='*',parent=root)
        if master is None: root.destroy(); return
        try: vault=Vault(path/'vault.sqlite3',master); break
        except ValueError as e: messagebox.showerror('Vault',str(e),parent=root)
    root.deiconify(); App(root,vault); root.mainloop(); vault.db.close()
if __name__=='__main__': main()
