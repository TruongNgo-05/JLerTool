import tkinter as tk
from tkinter import ttk,filedialog,messagebox
from pathlib import Path
import threading,queue,os,subprocess
import extra_modules as x
import workspace

# key: (source type, extensions, extra controls)
CONFIG={
 'exam':('file',['.exe'],[]),
 'word':('files',['.docx'],[('font','Font','Times New Roman'),('size','Cỡ chữ','13'),('spacing','Giãn dòng','1.5'),('left','Lề trái (cm)','3'),('other','Các lề khác (cm)','2'),('paper','Khổ giấy',['Giữ nguyên','A4'])]),
 'database':('files',['.sql'],[('package','Java package','com.jler.demo')]),
 'docs':('folder',[],[]),
 'api':('none',[],[('url','URL','http://localhost:8080/api/'),('method','Method',['GET','HEAD','POST','PUT','PATCH','DELETE']),('headers','Headers JSON (không lưu)','{}'),('body','Request body',''),('timeout','Timeout (giây)','15')]),
 'cleaner':('folder',[],[]),
 'video':('files',['.png','.jpg','.jpeg','.webp','.bmp'],[('seconds','Số giây/video','15'),('caption','Caption',''),('audio','Nhạc nền (file tùy chọn)','file:'),('exe','FFmpeg (trống = PATH)','file:'),('resolution','Độ phân giải',['1080x1920','720x1280']),('volume','Âm lượng nhạc (%)','70')]),
 'ocr':('files',['.png','.jpg','.jpeg','.webp','.bmp','.tif','.tiff','.pdf'],[('lang','Ngôn ngữ','vie+eng'),('exe','Tesseract (trống = PATH)','file:'),('dpi','DPI render PDF','200')]),
 'dev':('folder',[],[('mode','Lệnh',['Frontend (npm run dev)','Backend (Maven spring-boot:run)','Docker Compose up'])]),
}
NOTES={
'exam':'Chọn JLer_GiaiMaDeKT.exe đã biên dịch và kiểm tra tin cậy từ bản v2 trước. Không chọn file EXE đề thi. Converter chạy ở cửa sổ riêng.',
'word':'Định dạng bản sao DOCX. Giữ ảnh/bảng; không tự tạo bìa, TOC hoặc sửa header/footer.',
'database':'Hỗ trợ tập con MySQL CREATE TABLE, PK đơn. Sinh scaffold Entity, Repository, Service, Controller; chưa có auth, DTO, mapping quan hệ hay kiểm tra biên dịch.',
'docs':'Tạo README nháp và báo cáo tĩnh; API tương đối, chưa ghép prefix hoặc xác minh nghiệp vụ.',
'api':'Chỉ thử API của bạn hoặc được phép. Không ghi request header/token ra file; response có thể chứa dữ liệu riêng tư. Không tự theo redirect.',
'cleaner':'Tạo ZIP bỏ cache/build và một số tên file nhạy cảm thường gặp; không xóa file gốc. Chọn nơi xuất ngoài project. Kiểm tra bí mật trước khi chia sẻ ZIP.',
'video':'Mỗi ảnh thành một video MP4 9:16; caption và nhạc chung. Cần FFmpeg có libx264; dùng ảnh, nhạc được phép sử dụng.',
'ocr':'Cần Tesseract và language data. OCR PDF theo từng trang; kết quả TXT cần đối chiếu.',
'dev':'Chạy lệnh npm/Maven/Docker trong project do bạn tin cậy. Không tự cài thư viện; terminal riêng trên Windows, Ctrl+C để dừng.'}

def open_extra(app,key):
    app.clear();r=app.shell; name,_,desc,_=next(i for i in app.items if i[3]==key);typ,ext,fields=CONFIG[key]
    ttk.Button(r,text='← Tất cả công cụ',command=app.home).pack(anchor='w');ttk.Label(r,text=name,style='Hero.TLabel').pack(anchor='w',pady=(8,0));ttk.Label(r,text=NOTES[key],wraplength=850).pack(anchor='w',pady=(0,12))
    paths=[]; pv=tk.StringVar();out=tk.StringVar(value=app.output_dir());vars={};results=queue.Queue();last=[None]
    def set_paths(ps):
        if not ps:return
        if typ in ('folder','file') and len(ps)!=1:messagebox.showwarning('Nguồn','Chọn một nguồn.');return
        if typ=='folder':valid=Path(ps[0]).is_dir()
        else:valid=all(Path(p).is_file() and Path(p).suffix.lower() in ext for p in ps)
        if not valid:messagebox.showwarning('Nguồn','Định dạng không hợp lệ.');return
        paths[:]=ps
        if key=='exam' and Path(ps[0]).name.lower()=='jler_giaimadekt.exe':app.remember('exam_path',ps[0])
        pv.set(ps[0] if len(ps)==1 else f'{len(ps)} file: '+', '.join(Path(p).name for p in ps))
    if typ!='none':
        ttk.Label(r,text='Nguồn').pack(anchor='w');row=ttk.Frame(r);row.pack(fill='x',pady=4);e=ttk.Entry(row,textvariable=pv,state='readonly');e.pack(side='left',fill='x',expand=True)
        def choose():
            ft=[('Định dạng hỗ trợ',' '.join('*'+s for s in ext))]
            if typ=='folder':v=filedialog.askdirectory();set_paths([v] if v else [])
            elif typ=='file':v=filedialog.askopenfilename(filetypes=ft);set_paths([v] if v else [])
            else:set_paths(list(filedialog.askopenfilenames(filetypes=ft)))
        ttk.Button(row,text='Chọn nguồn',command=choose).pack(side='left',padx=5)
        if app.dnd:e.drop_target_register(app.dnd_type);e.dnd_bind('<<Drop>>',lambda ev:set_paths(list(app.root.tk.splitlist(ev.data))))
        if key=='exam' and Path(app.settings.get('exam_path','')).is_file():set_paths([app.settings['exam_path']])
    if key not in ('dev','exam'):
        ttk.Label(r,text='Thư mục lưu kết quả').pack(anchor='w',pady=(5,0));row=ttk.Frame(r);row.pack(fill='x',pady=4);ttk.Entry(row,textvariable=out).pack(side='left',fill='x',expand=True)
        def pick():
            v=filedialog.askdirectory();
            if v:out.set(v)
        ttk.Button(row,text='Chọn nơi lưu',command=pick).pack(side='left',padx=5)
    for fid,label,default in fields:
        row=ttk.Frame(r);row.pack(fill='x',pady=3);ttk.Label(row,text=label,width=28).pack(side='left');v=tk.StringVar(value=default[0] if isinstance(default,list) else '' if default=='file:' else default);vars[fid]=v
        if isinstance(default,list):ttk.Combobox(row,values=default,textvariable=v,state='readonly').pack(side='left',fill='x',expand=True)
        else:
            ttk.Entry(row,textvariable=v,show='*' if fid=='headers' else '').pack(side='left',fill='x',expand=True)
            if default=='file:':
                def pick_file(var=v):
                    p=filedialog.askopenfilename();
                    if p:var.set(p)
                ttk.Button(row,text='Chọn file',command=pick_file).pack(side='left',padx=5)
    log=tk.Text(r,height=7,wrap='word',font=('Consolas',10));log.pack(fill='both',expand=True,pady=9);log.insert('1.0','Sẵn sàng.');log.configure(state='disabled');row=ttk.Frame(r);row.pack(fill='x')
    def show(s):
        log.configure(state='normal');log.delete('1.0','end');log.insert('1.0',s);log.configure(state='disabled')
    def preview():
        if not paths:messagebox.showwarning('Nguồn','Chọn nguồn trước.');return
        p=Path(paths[0]);show(('Converter bên ngoài: ' if key=='exam' else 'Project: ')+str(p)+'\n'+('Kiểm tra đúng bản converter tin cậy trước khi mở.' if key=='exam' else 'Lệnh đã chọn: '+vars['mode'].get()+'\nChỉ chạy project tin cậy.'))
    def run():
        if typ!='none' and not paths:messagebox.showwarning('Nguồn','Chọn nguồn.');return
        if key not in ('exam','dev') and not out.get().strip():messagebox.showwarning('Output','Chọn nơi lưu.');return
        if key in ('exam','dev','api') and not messagebox.askyesno('Xác nhận','Bạn tin cậy nguồn/lệnh và có quyền thực hiện thao tác này?'):return
        values={k:v.get() for k,v in vars.items()};ps=list(paths);dest=out.get();last[0]=None;app.running=True;go.configure(state='disabled');progress.start(12);show('Đang xử lý...')
        def work():
            try:
                f={'exam':lambda:x.exam_launcher(ps[0]),'word':lambda:x.word_formatter(ps,dest,**values),'database':lambda:x.database_generator(ps,dest,**values),'docs':lambda:x.documentation(ps[0],dest),'api':lambda:x.api_tester(dest,**values),'cleaner':lambda:x.project_cleaner(ps[0],dest),'video':lambda:x.video_factory(ps,dest,**values),'ocr':lambda:x.ocr(ps,dest,**values),'dev':lambda:x.dev_launch(ps[0],**values)}[key];results.put((True,f()))
            except Exception as e:
                stderr=getattr(e,'stderr',None);detail=stderr.decode('utf-8',errors='replace')[:2000] if isinstance(stderr,bytes) else '';results.put((False, str(e)+'\n'+detail))
        threading.Thread(target=work,daemon=True).start();app.root.after(100,poll)
    def poll():
        if not log.winfo_exists():return
        try:ok,val=results.get_nowait()
        except queue.Empty:app.root.after(100,poll);return
        app.running=False;go.configure(state='normal');progress.stop();workspace.record(key,'Hoàn thành' if ok else 'Lỗi');
        if ok:last[0]=val[0];show(f'{val[1]}\n\n{val[0]}')
        else:show('Lỗi: '+val+'\nCó thể có thư mục kết quả chưa hoàn chỉnh.')
    def open_out():
        if last[0]:
            try:
                if os.name=='nt':os.startfile(str(last[0]))
                else:subprocess.Popen(['xdg-open',str(last[0])])
            except OSError as e:messagebox.showerror('Lỗi',str(e))
    progress=ttk.Progressbar(r,mode='indeterminate');progress.pack(fill='x',pady=(8,0));go=ttk.Button(row,text='MỞ / XỬ LÝ',style='Accent.TButton',command=run);go.pack(side='left');
    if key in ('exam','dev'):ttk.Button(row,text='Xem trước',command=preview).pack(side='left',padx=5)
    ttk.Button(row,text='Mở thư mục',command=open_out).pack(side='left',padx=8)
