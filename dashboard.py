import tkinter as tk
from tkinter import ttk
import theme

ICONS={'quiz':'01','exam':'02','pdf':'03','word':'04','excel':'05','ocr':'06','source':'07','database':'08','docs':'09','api':'10','cleaner':'11','dev':'12','video':'13','image':'14','duplicates':'15','disk':'16','interview':'17','download':'18','split':'19'}

def show(t):
    t.clear();s=t.shell;r=t.root
    outer=ttk.Frame(s);outer.pack(fill='both',expand=True)
    nav=tk.Frame(outer,bg=theme.NAV,width=216);nav.pack(side='left',fill='y');nav.pack_propagate(False)
    tk.Label(nav,text='JLer.',bg=theme.NAV,fg='#ffffff',font=('Segoe UI',30,'bold')).pack(anchor='w',padx=20,pady=(24,0))
    tk.Label(nav,text='TOOLBOX  /  STUDIO 5.0',bg=theme.NAV,fg='#a8b5d1',font=('Segoe UI',9,'bold')).pack(anchor='w',padx=22,pady=(0,25))
    tk.Label(nav,text='WORKSPACE',bg=theme.NAV,fg='#8798b4',font=('Segoe UI',9,'bold')).pack(anchor='w',padx=22,pady=(0,8))
    group=tk.StringVar(value='Tất cả');query=tk.StringVar();favorite=set(t.settings.get('favorites',[])) if isinstance(t.settings.get('favorites',[]),list) else set();buttons={}
    groups=['Tất cả','Yêu thích','Học tập','Tài liệu','Lập trình','Media','Windows','Nghề nghiệp']
    for g in groups:
        b=tk.Button(nav,text=g,anchor='w',bg=theme.NAV,fg='#cbd5e1',activebackground='#293b58',activeforeground='white',bd=0,padx=14,pady=9,font=('Segoe UI',11),cursor='hand2',command=lambda v=g:group.set(v));b.pack(fill='x',padx=10,pady=2);buttons[g]=b
    tk.Label(nav,text='LOCAL WORKSPACE\nKhông sửa file gốc',bg=theme.NAV,fg='#9aacc8',justify='left',font=('Segoe UI',9)).pack(side='bottom',anchor='w',padx=22,pady=20)
    main=ttk.Frame(outer,padding=(22,4,4,0));main.pack(side='left',fill='both',expand=True)
    top=ttk.Frame(main);top.pack(fill='x',pady=(0,14));brand=ttk.Frame(top);brand.pack(side='left');ttk.Label(brand,text='Không gian làm việc',style='Hero.TLabel').pack(anchor='w');ttk.Label(brand,text='19 công cụ · 6 danh mục · v5.0',style='Muted.TLabel').pack(anchor='w')
    ttk.Button(top,text='Cài đặt',command=t.settings_dialog).pack(side='right');ttk.Button(top,text='Lịch sử',command=t.activity_dialog).pack(side='right',padx=8)
    hero=tk.Frame(main,bg='#253b80');hero.pack(fill='x',pady=(0,16));hl=tk.Frame(hero,bg='#253b80');hl.pack(side='left',fill='both',expand=True,padx=20,pady=15)
    tk.Label(hl,text='MEDIA STUDIO  /  NEW',bg='#253b80',fg='#a5b4fc',font=('Segoe UI',9,'bold')).pack(anchor='w');tk.Label(hl,text='Video dài. Nhiều clip ngắn.',bg='#253b80',fg='white',font=('Segoe UI',21,'bold')).pack(anchor='w',pady=4);tk.Label(hl,text='Tải nội dung được phép · Chia clip · Xuất MP4',bg='#253b80',fg='#e0e7ff',font=('Segoe UI',10)).pack(anchor='w')
    hr=tk.Frame(hero,bg='#253b80');hr.pack(side='right',padx=18);ttk.Button(hr,text='Video Splitter  →',style='Accent.TButton',command=lambda:t.open('split')).pack(fill='x',pady=4);ttk.Button(hr,text='AI Interview',command=lambda:t.open('interview')).pack(fill='x',pady=4)
    bar=ttk.Frame(main);bar.pack(fill='x');heading=ttk.Label(bar,text='Tất cả công cụ',style='Heading.TLabel');heading.pack(side='left');result=tk.StringVar();ttk.Label(bar,textvariable=result,style='Muted.TLabel').pack(side='right',padx=8);ttk.Entry(bar,textvariable=query,width=29).pack(side='right');ttk.Label(bar,text='Tìm kiếm',style='Muted.TLabel').pack(side='right',padx=8)
    frame=ttk.Frame(main);frame.pack(fill='both',expand=True,pady=(12,0));canvas=tk.Canvas(frame,bg=theme.BG,highlightthickness=0);scroll=ttk.Scrollbar(frame,command=canvas.yview);scroll.pack(side='right',fill='y');canvas.pack(side='left',fill='both',expand=True);canvas.configure(yscrollcommand=scroll.set);grid=ttk.Frame(canvas);win=canvas.create_window((0,0),window=grid,anchor='nw');grid.bind('<Configure>',lambda e:canvas.configure(scrollregion=canvas.bbox('all')))
    colors={'Học tập':'#7c3aed','Tài liệu':'#0e7490','Lập trình':'#2563eb','Media':'#be185d','Windows':'#475569','Nghề nghiệp':'#047857'};state={'job':None,'cols':3}
    def wheel(e):canvas.yview_scroll(-1 if e.delta>0 else 1,'units');return 'break'
    def toggle(k):
        if k in favorite:favorite.remove(k)
        else:favorite.add(k)
        t.settings['favorites']=sorted(favorite)
        try:
            from app import save_settings
            save_settings(t.settings)
        except OSError:pass
        render()
    def render():
        state['job']=None
        if not grid.winfo_exists():return
        for child in grid.winfo_children():child.destroy()
        for c in range(4):grid.columnconfigure(c,weight=0,uniform='')
        cols=state['cols'];g=group.get();q=query.get().strip().casefold();items=[i for i in t.items if (g=='Tất cả' or g==i[1] or (g=='Yêu thích' and i[3] in favorite)) and q in ' '.join(i[:3]).casefold()]
        heading.configure(text='Tất cả công cụ' if g=='Tất cả' else g);result.set('%d / %d'%(len(items),len(t.items)))
        for name,b in buttons.items():
            b.configure(bg='#3b4f9a' if name==g else theme.NAV,fg='white' if name==g else '#cbd5e1',text=name+'   '+str(len(t.items) if name=='Tất cả' else len(favorite) if name=='Yêu thích' else sum(i[1]==name for i in t.items)))
        for c in range(cols):grid.columnconfigure(c,weight=1,uniform='card')
        for i,(name,cat,desc,k) in enumerate(items):
            card=tk.Frame(grid,bg='white',highlightthickness=1,highlightbackground='#e0e5ef',padx=14,pady=12);card.grid(row=i//cols,column=i%cols,sticky='nsew',padx=5,pady=5)
            top=tk.Frame(card,bg='white');top.pack(fill='x');tk.Label(top,text=ICONS[k],bg='#edf0ff',fg=colors[cat],font=('Segoe UI',12,'bold'),width=3,pady=5).pack(side='left');tk.Label(top,text=cat.upper(),bg='white',fg=colors[cat],font=('Segoe UI',8,'bold')).pack(side='left',padx=7);ttk.Button(top,text='★' if k in favorite else '☆',command=lambda v=k:toggle(v),width=3).pack(side='right')
            tk.Label(card,text=name,bg='white',fg=theme.INK,font=('Segoe UI',13,'bold'),anchor='w',justify='left',wraplength=235).pack(fill='x',pady=(9,3));tk.Label(card,text=desc,bg='white',fg=theme.MUTED,font=('Segoe UI',10),anchor='w',justify='left',wraplength=225).pack(fill='x',expand=True);ttk.Button(card,text='Mở  →',command=lambda v=k:t.open(v)).pack(anchor='w',pady=(10,0))
            def bind(w):
                w.bind('<MouseWheel>',wheel)
                for ch in w.winfo_children():bind(ch)
            bind(card)
        if not items:ttk.Label(grid,text='Không tìm thấy công cụ.',style='Muted.TLabel').grid(row=0,column=0,pady=20)
    def schedule(*args):
        if state['job'] is not None:
            try: grid.after_cancel(state['job'])
            except tk.TclError:pass
        state['job']=grid.after(90,render)
    def resize(e):
        canvas.itemconfigure(win,width=e.width);cols=3 if e.width>=780 else 2
        if state['cols']!=cols:state['cols']=cols;schedule()
    canvas.bind('<Configure>',resize);canvas.bind('<MouseWheel>',wheel);query.trace_add('write',schedule);group.trace_add('write',schedule);render()
