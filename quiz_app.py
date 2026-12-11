import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import threading, queue, os, json, io
from converter import Converter, slug
import workspace

try:
    from tkinterdnd2 import TkinterDnD, DND_FILES
    root=TkinterDnD.Tk(); dnd=True
except (ImportError,tk.TclError):
    root=tk.Tk(); dnd=False
root.title('JLer Quiz Converter v4.0'); root.geometry('1160x760'); root.minsize(850,580)
from theme import apply
apply(root)
engine=Converter(); events=queue.Queue(); busy=False; last_output=None
main=ttk.Frame(root,padding=18); main.pack(fill='both',expand=True)
ttk.Label(main,text='JLer Quiz Converter',style='Title.TLabel').pack(anchor='w'); ttk.Label(main,text='DOCX / PDF / Excel / TXT / CSV / JSON  •  PDF / DOCX nhận diện màu, highlight và đáp án  •  Offline').pack(anchor='w',pady=(0,12))
bar=ttk.Frame(main); bar.pack(fill='x');
files_label=ttk.Label(bar,text='Kéo thả tài liệu vào đây' if dnd else 'Chọn tài liệu để nhập',padding=12); files_label.pack(side='left',fill='x',expand=True)
meta=ttk.LabelFrame(main,text='Thông tin bộ đề',padding=8); meta.pack(fill='x',pady=8)
title=tk.StringVar(value='Bộ đề ôn luyện'); exam_id=tk.StringVar(value='bo_de_on_luyen'); major=tk.StringVar(value=''); desc=tk.StringVar(); prefix=tk.StringVar(value='/image/');
for i,(label,var) in enumerate([('Tên bộ đề',title),('ID bộ đề',exam_id),('majorId (trống nếu môn chung)',major),('Mô tả',desc),('Tiền tố đường dẫn ảnh',prefix)]):
    ttk.Label(meta,text=label).grid(row=i//3*2,column=i%3,sticky='w',padx=5); ttk.Entry(meta,textvariable=var).grid(row=i//3*2+1,column=i%3,sticky='ew',padx=5,pady=(0,5)); meta.columnconfigure(i%3,weight=1)
summary=tk.StringVar(value='Chưa có dữ liệu'); ttk.Label(main,textvariable=summary).pack(anchor='w',pady=5)
filters=ttk.Frame(main); filters.pack(fill='x'); filtervar=tk.StringVar(value='Tất cả'); search=tk.StringVar(); ttk.Label(filters,text='Lọc:').pack(side='left'); ttk.Combobox(filters,textvariable=filtervar,values=['Tất cả','Hợp lệ','Cần kiểm tra','Trùng lặp','Đáp án từ định dạng'],state='readonly',width=18).pack(side='left',padx=6); ttk.Label(filters,text='Tìm:').pack(side='left'); ttk.Entry(filters,textvariable=search,width=35).pack(side='left',padx=6)
frame=ttk.Frame(main); frame.pack(fill='both',expand=True,pady=8)
tree=ttk.Treeview(frame,columns=('n','q','answer','img','status'),show='headings',selectmode='browse'); scroll=ttk.Scrollbar(frame,orient='vertical',command=tree.yview); tree.configure(yscrollcommand=scroll.set); scroll.pack(side='right',fill='y'); tree.pack(side='left',fill='both',expand=True)
for c,t,w in [('n','STT',55),('q','Câu hỏi',510),('answer','Đáp án',75),('img','Ảnh',55),('status','Trạng thái',300)]: tree.heading(c,text=t); tree.column(c,width=w,stretch=c in ('q','status'))
tree.tag_configure('bad',foreground='#b45309'); tree.tag_configure('ok',foreground='#166534')
actions=ttk.Frame(main); actions.pack(fill='x'); status=tk.StringVar(value='Sẵn sàng'); ttk.Label(main,textvariable=status).pack(anchor='w',pady=(7,0)); formats={k:tk.BooleanVar(value=True) for k in ['json','js','txt']}

def refresh(*_):
    if busy: return
    engine.check_duplicates(); tree.delete(*tree.get_children()); good=sum(not q.issues() for q in engine.questions); dup=sum(q.duplicate for q in engine.questions)
    summary.set(f'{len(engine.questions)} câu  |  {good} hợp lệ về cấu trúc  |  {len(engine.questions)-good} cần kiểm tra  |  {dup} trùng  |  {len(engine.assets)} ảnh')
    for i,q in enumerate(engine.questions):
        issues=q.issues(); f=filtervar.get()
        if (f=='Hợp lệ' and issues) or (f=='Cần kiểm tra' and not issues) or (f=='Trùng lặp' and not q.duplicate) or (f=='Đáp án từ định dạng' and not any(n.startswith('Đáp án suy từ định dạng') for n in q.notes)): continue
        if search.get().casefold() not in (q.q+' '+q.source).casefold(): continue
        tree.insert('', 'end',iid=str(i),values=(i+1,q.q,q.answer or '—',len(q.images),'; '.join(issues) or 'Hợp lệ'),tags=('bad' if issues else 'ok',))

def load(paths):
    global busy
    if busy or not paths: return
    busy=True; status.set('Đang đọc tài liệu...');
    def work():
        failures=[]
        for p in paths:
            try: engine.load(p)
            except Exception as e: failures.append(f'{Path(p).name}: {e}')
        events.put(failures)
    threading.Thread(target=work,daemon=True).start()
def poll():
    global busy
    try: failures=events.get_nowait()
    except queue.Empty: pass
    else:
        busy=False; refresh(); status.set('Đã nhập tài liệu. Kiểm tra các câu có cảnh báo.')
        if failures: messagebox.showwarning('Lỗi nhập', '\n'.join(failures))
    root.after(100,poll)
def choose(): load(filedialog.askopenfilenames(filetypes=[('Tài liệu','*.docx *.pdf *.xlsx *.xlsm *.txt *.csv *.json'),('Tất cả','*.*')]))
def clear():
    global engine
    if not busy and messagebox.askyesno('Xóa dữ liệu','Xóa toàn bộ danh sách hiện tại?'): engine=Converter(); refresh(); status.set('Đã xóa danh sách')
def edit(_=None):
    if busy or not tree.selection(): return
    q=engine.questions[int(tree.selection()[0])]; win=tk.Toplevel(root); win.title('Chỉnh sửa câu hỏi'); win.geometry('760x670'); win.transient(root); win.grab_set(); body=ttk.Frame(win,padding=15); body.pack(fill='both',expand=True)
    ttk.Label(body,text=f'Nguồn: {q.source} | Câu {q.number}').pack(anchor='w'); ttk.Label(body,text='; '.join(q.issues()) or 'Hợp lệ',wraplength=690).pack(anchor='w',pady=5); qt=tk.Text(body,height=5,wrap='word',font=('Segoe UI',11)); qt.pack(fill='x'); qt.insert('1.0',q.q)
    vals={}
    for c in 'ABCD':
        row=ttk.Frame(body); row.pack(fill='x',pady=3); ttk.Label(row,text=c,width=4).pack(side='left'); vals[c]=tk.StringVar(value=q.choices.get(c,'')); ttk.Entry(row,textvariable=vals[c]).pack(side='left',fill='x',expand=True)
    ans=tk.StringVar(value=q.answer if q.answer in 'ABCD' else '') if q.answer else tk.StringVar(); ttk.Label(body,text='Đáp án đúng (xác minh từ nguồn)').pack(anchor='w'); ttk.Combobox(body,textvariable=ans,values=['','A','B','C','D'],state='readonly').pack(anchor='w')
    imglist=tk.Listbox(body,height=4); imglist.pack(fill='x',pady=5); selected=list(q.images)
    def image_refresh():
        imglist.delete(0,'end');
        for h in selected: imglist.insert('end',h+'.'+engine.assets.get(h,(b'','?'))[1])
    def add_img():
        p=filedialog.askopenfilename(parent=win,filetypes=[('Ảnh','*.png *.jpg *.jpeg *.webp *.gif *.bmp')]);
        if p:
            from converter import IMG
            try:
                h=IMG.findall(engine.image(Path(p).read_bytes(),Path(p).suffix.lstrip('.')))[0]
                if h not in selected: selected.append(h)
                image_refresh()
            except Exception as e: messagebox.showerror('Lỗi ảnh',str(e),parent=win)
    def remove_img():
        if imglist.curselection(): selected.pop(imglist.curselection()[0]); image_refresh()
    def preview():
        if not imglist.curselection(): return
        try:
            from PIL import Image,ImageTk
            data,_=engine.assets[selected[imglist.curselection()[0]]]; pic=Image.open(io.BytesIO(data)); pic.thumbnail((700,500)); p=tk.Toplevel(win); p.title('Xem ảnh'); ph=ImageTk.PhotoImage(pic); label=tk.Label(p,image=ph); label.image=ph; label.pack()
        except Exception as e: messagebox.showwarning('Ảnh',str(e),parent=win)
    image_refresh(); row=ttk.Frame(body); row.pack(fill='x');
    for t,fn in [('Xem ảnh',preview),('Thêm ảnh',add_img),('Bỏ ảnh khỏi câu',remove_img)]: ttk.Button(row,text=t,command=fn).pack(side='left',padx=3)
    ack=tk.BooleanVar(value=False); ttk.Checkbutton(body,text='Tôi đã đối chiếu và xử lý các cảnh báo từ tài liệu gốc',variable=ack).pack(anchor='w',pady=8)
    def save():
        q.q=qt.get('1.0','end-1c').strip(); q.choices={c:v.get().strip() for c,v in vals.items() if v.get().strip()}; q.answer=ans.get() or None; q.images=selected
        if ack.get(): q.notes=[]
        win.destroy(); refresh()
    ttk.Button(body,text='Lưu chỉnh sửa',style='Accent.TButton',command=save).pack(anchor='e',pady=8)
def remove_duplicates():
    if busy: return
    engine.check_duplicates()
    n=sum(q.duplicate and not q.stem_conflict and not q.notes for q in engine.questions)
    if n and messagebox.askyesno('Câu trùng',f'Bỏ {n} câu trùng hoàn toàn không có cảnh báo?'):
        engine.questions[:]=[q for q in engine.questions if not (q.duplicate and not q.stem_conflict and not q.notes)]; refresh()
    elif not n: messagebox.showinfo('Câu trùng','Không có câu trùng an toàn để bỏ tự động.')
def delete():
    if not busy and tree.selection() and messagebox.askyesno('Xóa','Xóa câu đã chọn khỏi bộ đề?'): engine.questions.pop(int(tree.selection()[0])); refresh()
def warnings():
    if busy: return
    win=tk.Toplevel(root); win.title('Nhật ký nhập'); t=tk.Text(win,wrap='word',width=100,height=28); t.pack(fill='both',expand=True); t.insert('1.0','\n'.join(engine.warnings) or 'Không có cảnh báo nhập.'); t.configure(state='disabled')
def export():
    global last_output
    if busy: return
    if not engine.questions: messagebox.showwarning('Chưa có dữ liệu','Nhập tài liệu trước.'); return
    if not title.get().strip(): messagebox.showwarning('Thiếu tên','Nhập tên bộ đề.'); return
    fs=[k for k,v in formats.items() if v.get()]
    if not fs: messagebox.showwarning('Định dạng','Chọn ít nhất một định dạng xuất.'); return
    out=filedialog.askdirectory();
    if not out: return
    try:
        last_output,n,m=engine.export(out,title.get().strip(),exam_id.get(),major.get().strip(),desc.get(),prefix.get(),fs); status.set(str(last_output)); workspace.record('quiz','Đã xuất'); messagebox.showinfo('Hoàn thành',f'{n} câu xuất vào bộ đề; {m} câu lưu riêng để kiểm tra.\n{last_output}')
    except Exception as e: messagebox.showerror('Lỗi xuất',str(e))

ttk.Button(bar,text='Chọn tài liệu',style='Accent.TButton',command=choose).pack(side='right'); ttk.Button(bar,text='Xóa danh sách',command=clear).pack(side='right',padx=6)
if dnd:
    files_label.drop_target_register(DND_FILES); files_label.dnd_bind('<<Drop>>',lambda e: load(root.tk.splitlist(e.data)))
for t,fn in [('Chỉnh sửa',edit),('Xóa câu',delete),('Bỏ trùng',remove_duplicates),('Nhật ký',warnings)]: ttk.Button(actions,text=t,command=fn).pack(side='left',padx=3)
for k,v in formats.items(): ttk.Checkbutton(actions,text=k.upper(),variable=v).pack(side='left',padx=3)
ttk.Button(actions,text='XUẤT BỘ ĐỀ',style='Accent.TButton',command=export).pack(side='right')
filtervar.trace_add('write',refresh); search.trace_add('write',refresh); tree.bind('<Double-1>',edit); root.after(100,poll); root.mainloop()
