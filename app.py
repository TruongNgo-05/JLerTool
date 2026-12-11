import sys, os, subprocess, threading, queue
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import modules as m
import extra_ui
import interview_ui
import theme
import workspace
import video_ui
import dashboard
import json, shutil, platform

CONFIG_PATH=Path.home()/'.jler_toolbox'/'settings.json'
def read_settings():
    try:
        v=json.loads(CONFIG_PATH.read_text(encoding='utf-8'))
        return v if isinstance(v,dict) else {}
    except (OSError,ValueError): return {}
def save_settings(data):
    CONFIG_PATH.parent.mkdir(parents=True,exist_ok=True)
    temp=CONFIG_PATH.with_suffix('.tmp');temp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');temp.replace(CONFIG_PATH)

if '--quiz' in sys.argv:
    import quiz_app
    sys.exit(0)

class Toolbox:
    def __init__(self):
        self.dnd=False; self.settings=read_settings(); self.running=False
        try:
            from tkinterdnd2 import TkinterDnD,DND_FILES
            self.root=TkinterDnD.Tk(); self.dnd=True; self.dnd_type=DND_FILES
        except (ImportError,tk.TclError): self.root=tk.Tk()
        r=self.root; r.title('JLer Toolbox v5.0 | Studio'); r.geometry('1280x800'); r.minsize(980,680);r.protocol('WM_DELETE_WINDOW',self.close)
        theme.apply(r)
        self.items=[('Quiz Converter','Học tập','DOCX, PDF, Excel, TXT → JSON / JS / TXT và ảnh','quiz'),('PDF Tools','Tài liệu','Gộp, tách trang và trích xuất ảnh nhúng','pdf'),('Excel Cleaner','Tài liệu','Bỏ dòng trống, chuẩn hóa và bỏ dòng trùng','excel'),('Source Analyzer','Lập trình','Phân tích thư mục hoặc ZIP; dấu hiệu API/Entity/SQL','source'),('Image Studio','Media','Đổi định dạng và kích thước ảnh hàng loạt','image'),('Duplicate Finder','Windows','Tìm bản sao chính xác bằng SHA-256','duplicates'),('Disk Analyzer','Windows','Thống kê dung lượng thư mục và file lớn','disk')]
        self.items += [('GiaiMaDeKT','Học tập','Mở converter EXE sang Word và ảnh đã có','exam'),('Word Formatter','Tài liệu','Chuẩn hóa font, lề, giãn dòng DOCX','word'),('Database Generator','Lập trình','MySQL SQL → scaffold CRUD Spring Boot','database'),('Documentation Generator','Lập trình','README nháp và dấu hiệu API','docs'),('API Tester','Lập trình','Kiểm thử HTTP có xác nhận','api'),('Project Cleaner','Lập trình','Đóng gói source ZIP sạch, không xóa','cleaner'),('Video Factory','Media','Ảnh + caption + nhạc → MP4 dọc','video'),('OCR','Tài liệu','Ảnh và PDF scan → TXT qua Tesseract','ocr'),('Dev Launcher','Lập trình','Khởi động npm, Maven hoặc Docker Compose','dev')]
        self.items.append(('AI Interview 1:1','Nghề nghiệp','Luyện phỏng vấn theo vị trí, hỏi tiếp và phản hồi AI','interview'))
        self.items += [('Video Downloader','Media','Tải MP4 từ link YouTube khi có quyền tải','download'),('Video Splitter','Media','Chia video dài thành clip ngắn; khung 9:16','split')]
        self.shell=ttk.Frame(r,padding=16); self.shell.pack(fill='both',expand=True)
        self.home(); r.mainloop()
    def close(self):
        if self.running:messagebox.showwarning('Đang xử lý','Hoàn tất tác vụ hiện tại trước khi đóng.');return
        self.root.destroy()
    def clear(self):
        for w in self.shell.winfo_children(): w.destroy()
    def output_dir(self):
        return str(self.settings.get('output') or Path.home()/'JLer_Output')
    def remember(self,key,value):
        self.settings[key]=str(value)
        try: save_settings(self.settings)
        except OSError: pass
    def settings_dialog(self):
        win=tk.Toplevel(self.root);win.title('Cài đặt & kiểm tra môi trường');win.geometry('720x460');win.transient(self.root)
        frame=ttk.Frame(win,padding=16);frame.pack(fill='both',expand=True)
        ttk.Label(frame,text='Thư mục xuất mặc định',style='Heading.TLabel').pack(anchor='w')
        val=tk.StringVar(value=self.output_dir());row=ttk.Frame(frame);row.pack(fill='x',pady=8);ttk.Entry(row,textvariable=val).pack(side='left',fill='x',expand=True)
        def choose():
            path=filedialog.askdirectory(parent=win)
            if path:val.set(path)
        ttk.Button(row,text='Chọn',command=choose).pack(side='left')
        def store():
            if val.get().strip():self.remember('output',val.get().strip());messagebox.showinfo('Cài đặt','Đã lưu thư mục mặc định.',parent=win)
        ttk.Button(frame,text='Lưu',command=store).pack(anchor='w');ttk.Label(frame,text='Môi trường',style='Heading.TLabel').pack(anchor='w',pady=8)
        text=tk.Text(frame,height=10,wrap='word');text.pack(fill='both',expand=True)
        import extra_modules as x
        lines=[f'Python {sys.version.split()[0]} | {platform.system()}',f'Kéo thả: {self.dnd}']
        for tool in ('ffmpeg','ffprobe','yt-dlp','tesseract','npm','mvn','docker'):
            try: found=x.binary(tool)
            except (RuntimeError,ValueError):found='Chưa tìm thấy (có thể chọn file trong module nếu hỗ trợ)'
            lines.append(tool+': '+found)
        text.insert('1.0','\n'.join(lines));text.configure(state='disabled')
    def activity_dialog(self):
        win=tk.Toplevel(self.root);win.title('Lịch sử sử dụng');win.geometry('750x480')
        f=ttk.Frame(win,padding=16);f.pack(fill='both',expand=True)
        ttk.Label(f,text='Lịch sử cục bộ',style='Heading.TLabel').pack(anchor='w')
        ttk.Label(f,text='Chỉ lưu tên công cụ, thời điểm và trạng thái; không lưu dữ liệu nhập.').pack(anchor='w',pady=8)
        tree=ttk.Treeview(f,columns=('time','tool','status'),show='headings');tree.pack(fill='both',expand=True)
        for k,label,w in [('time','Thời điểm',190),('tool','Công cụ',260),('status','Trạng thái',180)]:tree.heading(k,text=label);tree.column(k,width=w)
        names={i[3]:i[0] for i in self.items}
        for item in reversed(workspace.history()):tree.insert('', 'end',values=(item.get('time',''),names.get(item.get('tool'),item.get('tool','')),item.get('status','')))
        def wipe():
            if messagebox.askyesno('Xác nhận','Xóa lịch sử cục bộ?',parent=win):
                try:workspace.clear();tree.delete(*tree.get_children())
                except OSError as e:messagebox.showerror('Lỗi',str(e),parent=win)
        ttk.Button(f,text='Xóa lịch sử',command=wipe).pack(anchor='e',pady=10)
    def home(self):
        if self.running:messagebox.showwarning('Đang xử lý','Hãy hoàn thành hoặc hủy tác vụ trước khi chuyển công cụ.');return
        dashboard.show(self)
    def open(self,key):
        if self.running:messagebox.showwarning('Đang xử lý','Hoàn tất tác vụ trước khi chuyển công cụ.');return
        workspace.record(key,'Đã mở')
        if key in ('download','split'): return video_ui.open_video(self,key)
        if key=='interview': return interview_ui.open_interview(self)
        if key in extra_ui.CONFIG: return extra_ui.open_extra(self,key)
        if key=='quiz':
            try:
                cmd=[sys.executable,'--quiz'] if getattr(sys,'frozen',False) else [sys.executable,str(Path(__file__).resolve()),'--quiz']; subprocess.Popen(cmd)
            except OSError as e: messagebox.showerror('Không mở được Quiz Converter',str(e))
            return
        self.clear(); name,group,desc,_=next(i for i in self.items if i[3]==key); ttk.Button(self.shell,text='← Tất cả công cụ',command=self.home).pack(anchor='w'); ttk.Label(self.shell,text=name,style='Hero.TLabel').pack(anchor='w',pady=(10,0)); ttk.Label(self.shell,text=desc).pack(anchor='w',pady=(0,14)); files=[]; folder_mode=key in ('source','duplicates','disk'); pathvar=tk.StringVar(); output=tk.StringVar(value=self.output_dir()); status=tk.StringVar(value='Sẵn sàng'); opts=tk.StringVar(value='Gộp PDF' if key=='pdf' else 'PNG'); size=tk.StringVar(value='1920'); quality=tk.StringVar(value='88'); results=queue.Queue()
        ttk.Label(self.shell,text='Nguồn dữ liệu').pack(anchor='w'); row=ttk.Frame(self.shell); row.pack(fill='x',pady=5); entry=ttk.Entry(row,textvariable=pathvar,state='readonly'); entry.pack(side='left',fill='x',expand=True)
        def set_paths(ps):
            if not ps:return
            if folder_mode and (len(ps)!=1 or not (Path(ps[0]).is_dir() or (key=='source' and Path(ps[0]).is_file() and Path(ps[0]).suffix.lower()=='.zip'))): messagebox.showwarning('Nguồn','Chọn đúng một thư mục hoặc ZIP (Source Analyzer).'); return
            allowed={'pdf':{'.pdf'},'excel':{'.xlsx','.xlsm'},'image':{'.png','.jpg','.jpeg','.webp','.bmp','.gif','.tif','.tiff'}}.get(key,set())
            if not folder_mode and any(not Path(p).is_file() or Path(p).suffix.lower() not in allowed for p in ps): messagebox.showwarning('Nguồn','Có file không được hỗ trợ.');return
            files[:]=list(ps); pathvar.set(str(ps[0]) if len(ps)==1 else f'{len(ps)} file: '+', '.join(Path(p).name for p in ps))
        def select():
            if folder_mode:
                p=filedialog.askdirectory();set_paths([p] if p else [])
            else: set_paths(filedialog.askopenfilenames(filetypes={'pdf':[('PDF','*.pdf')],'excel':[('Excel','*.xlsx *.xlsm')],'image':[('Ảnh','*.png *.jpg *.jpeg *.webp *.bmp *.gif *.tif *.tiff')]}[key]))
        ttk.Button(row,text='Chọn thư mục' if folder_mode else 'Chọn file',command=select).pack(side='right',padx=5)
        if key=='source':ttk.Button(row,text='Chọn ZIP',command=lambda:set_paths([p] if (p:=filedialog.askopenfilename(filetypes=[('ZIP','*.zip')])) else [])).pack(side='right',padx=4)
        if self.dnd: entry.drop_target_register(self.dnd_type); entry.dnd_bind('<<Drop>>',lambda e:set_paths(self.root.tk.splitlist(e.data)))
        ttk.Label(self.shell,text='Thư mục lưu kết quả').pack(anchor='w',pady=(10,0)); row=ttk.Frame(self.shell);row.pack(fill='x',pady=5); ttk.Entry(row,textvariable=output).pack(side='left',fill='x',expand=True)
        def pick_out():
            p=filedialog.askdirectory();
            if p:output.set(p)
        ttk.Button(row,text='Chọn nơi lưu',command=pick_out).pack(side='right',padx=5)
        if key=='pdf': ttk.Combobox(self.shell,textvariable=opts,values=['Gộp PDF','Tách từng trang','Trích ảnh nhúng','Nén PDF','PDF sang PNG','PDF sang TXT','Thông tin PDF'],state='readonly').pack(anchor='w',pady=8)
        if key=='image':
            row=ttk.Frame(self.shell);row.pack(fill='x',pady=8); ttk.Label(row,text='Định dạng').pack(side='left');ttk.Combobox(row,textvariable=opts,values=['PNG','JPEG','WEBP','BMP'],state='readonly',width=12).pack(side='left',padx=8);ttk.Label(row,text='Cạnh dài tối đa (px)').pack(side='left');ttk.Entry(row,textvariable=size,width=8).pack(side='left',padx=8);ttk.Label(row,text='Chất lượng %').pack(side='left');ttk.Entry(row,textvariable=quality,width=5).pack(side='left')
        if key=='excel':
            opts.set('Bỏ dòng trùng');ttk.Combobox(self.shell,textvariable=opts,values=['Bỏ dòng trùng','Giữ dòng trùng'],state='readonly').pack(anchor='w',pady=5)
        if key=='excel':ttk.Label(self.shell,text='Chỉ giữ giá trị; không giữ công thức, macro, hình ảnh hoặc định dạng.',wraplength=700).pack(anchor='w',pady=8)
        if key=='source':ttk.Label(self.shell,text='Phân tích tĩnh theo mẫu; không chạy mã nguồn, không phải kiểm toán bảo mật.',wraplength=700).pack(anchor='w',pady=8)
        log=tk.Text(self.shell,height=8,wrap='word',font=('Consolas',10),bg='white',fg='#1e293b'); log.pack(fill='both',expand=True,pady=10);log.insert('1.0','Kết quả sẽ xuất hiện ở đây.'); log.configure(state='disabled'); row=ttk.Frame(self.shell);row.pack(fill='x'); last=[None]; running=[False]
        def show(s):log.configure(state='normal');log.delete('1.0','end');log.insert('1.0',s);log.configure(state='disabled')
        def run():
            if not files or not output.get().strip():messagebox.showwarning('Thiếu thông tin','Chọn nguồn và nơi lưu.');return
            ps=list(files); out=output.get(); mode=opts.get()
            try:px=int(size.get()) if key=='image' else 0; ql=int(quality.get()) if key=='image' else 88
            except ValueError:messagebox.showwarning('Kích thước','Nhập số nguyên.');return
            running[0]=True;self.running=True;go.configure(state='disabled');progress.start(12);status.set('Đang xử lý...');show('Đang xử lý dữ liệu cục bộ.'); last[0]=None
            def work():
                try:
                    fn={'pdf':lambda:m.pdf_tools(ps,out,mode),'image':lambda:m.images(ps,out,mode,px,ql),'excel':lambda:m.excel(ps,out,mode=='Bỏ dòng trùng'),'source':lambda:m.source(ps[0],out),'duplicates':lambda:m.duplicate_files(ps[0],out),'disk':lambda:m.disk(ps[0],out)}[key]; results.put((True,fn()))
                except Exception as e:results.put((False,str(e)))
            threading.Thread(target=work,daemon=True).start();self.root.after(100,poll)
        def poll():
            if not log.winfo_exists():return
            try:ok,res=results.get_nowait()
            except queue.Empty:self.root.after(100,poll);return
            running[0]=False;self.running=False;go.configure(state='normal');progress.stop();workspace.record(key,'Hoàn thành' if ok else 'Lỗi');status.set('Hoàn thành' if ok else 'Có lỗi');
            if ok:last[0]=res[0];show(f'{res[1]}\n\n{res[0]}')
            else:show(f'Lỗi: {res}\nCó thể đã tạo thư mục kết quả chưa hoàn chỉnh.')
        def open_out():
            if last[0]:
                if os.name=='nt':os.startfile(str(last[0]))
                else:subprocess.Popen(['xdg-open',str(last[0])])
        progress=ttk.Progressbar(self.shell,mode='indeterminate');progress.pack(fill='x',pady=(8,0));go=ttk.Button(row,text='XỬ LÝ',style='Accent.TButton',command=run);go.pack(side='left');ttk.Button(row,text='Mở kết quả',command=open_out).pack(side='left',padx=8);ttk.Label(row,textvariable=status).pack(side='right')

if __name__=='__main__': Toolbox()
