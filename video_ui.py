import os, queue, threading, subprocess, webbrowser
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import video_tools as v
import workspace


def open_video(toolbox,key):
    toolbox.clear(); s=toolbox.shell; root=toolbox.root; download=key=='download'
    header=ttk.Frame(s);header.pack(fill='x',pady=(0,14));ttk.Button(header,text='← Workspace',command=toolbox.home).pack(side='left')
    ttk.Label(header,text='Video Downloader' if download else 'Video Splitter',style='Hero.TLabel').pack(side='left',padx=16)
    ttk.Label(s,text='Tải video có quyền tải • MP4' if download else 'Chia video dài thành các clip MP4 • không sửa video gốc',style='Muted.TLabel').pack(anchor='w',pady=(0,14))
    card=ttk.Frame(s,style='Card.TFrame',padding=20);card.pack(fill='x'); source=tk.StringVar(); out=tk.StringVar(value=toolbox.output_dir());quality=tk.StringVar(value='720'); auth=tk.BooleanVar(value=False); exe=tk.StringVar();seconds=tk.StringVar(value='60');overlap=tk.StringVar(value='0');layout=tk.StringVar(value='Original');start=tk.StringVar(value='0');end=tk.StringVar(); status=tk.StringVar(value='Sẵn sàng'); progress=tk.DoubleVar();events=queue.Queue();cancel=threading.Event();last=[None]
    def field(label,var,values=None,choose=None):
        line=ttk.Frame(card,style='Card.TFrame');line.pack(fill='x',pady=4)
        ttk.Label(line,text=label,style='Card.TLabel',width=34).pack(side='left',anchor='w');row=ttk.Frame(line,style='Card.TFrame');row.pack(side='left',fill='x',expand=True)
        entry=ttk.Combobox(row,textvariable=var,values=values,state='readonly') if values else ttk.Entry(row,textvariable=var)
        entry.pack(side='left',fill='x',expand=True)
        if choose:ttk.Button(row,text='Chọn',command=choose).pack(side='right',padx=(8,0))
        return entry
    def pick(var,folder=False,types=None):
        p=filedialog.askdirectory() if folder else filedialog.askopenfilename(filetypes=types or [('Tất cả','*')]);
        if p:var.set(p)
    if download:
        field('Link YouTube (một video)',source);field('Chất lượng tối đa',quality,['360','480','720','1080']);field('yt-dlp.exe (để trống nếu có trong PATH)',exe,choose=lambda:pick(exe,types=[('yt-dlp','yt-dlp.exe'),('All','*')]))
        ttk.Checkbutton(card,text='Tôi có quyền tải video này và nền tảng cho phép tải.',variable=auth).pack(anchor='w',pady=8)
        ttk.Button(card,text='YouTube Studio — tải video của kênh mình',command=lambda:webbrowser.open('https://studio.youtube.com/')).pack(anchor='w')
    else:
        entry=field('Video nguồn',source,choose=lambda:pick(source,types=[('Video','*.mp4 *.mov *.mkv *.webm *.avi'),('All','*')]))
        if toolbox.dnd:
            entry.drop_target_register(toolbox.dnd_type);entry.dnd_bind('<<Drop>>',lambda e:source.set(root.tk.splitlist(e.data)[0]))
        field('Độ dài mỗi clip (giây)',seconds);field('Phần lặp giữa hai clip (giây)',overlap);field('Khung hình',layout,['Original','Vertical pad','Vertical crop']);field('Độ phân giải dọc',quality,['720','1080']);field('Bắt đầu (giây)',start);field('Kết thúc (giây, trống = hết video)',end)
    field('Thư mục lưu',out,choose=lambda:pick(out,folder=True))
    controls=ttk.Frame(s);controls.pack(fill='x',pady=12);bar=ttk.Progressbar(s,variable=progress,maximum=100);bar.pack(fill='x');ttk.Label(s,textvariable=status,wraplength=840).pack(anchor='w',pady=8)
    def notify(text,pct):events.put(('progress',(text,pct)))
    def run():
        if toolbox.running:return
        try:
            if not out.get().strip():raise ValueError('Chọn thư mục lưu.')
            if download:
                if not auth.get():raise ValueError('Cần xác nhận quyền tải trước.')
                v.youtube_id(source.get());args=(source.get(),out.get(),int(quality.get()),exe.get(),True,notify,cancel);fn=v.download_youtube
            else:
                args=(source.get(),out.get(),float(seconds.get()),float(overlap.get()),layout.get(),int(quality.get()),float(start.get()),float(end.get()) if end.get().strip() else None,notify,cancel);fn=v.split_video
        except (ValueError,TypeError) as e:messagebox.showerror('Thông tin chưa hợp lệ',str(e));return
        cancel.clear();last[0]=None;toolbox.running=True;go.configure(state='disabled');stop.configure(state='normal');progress.set(0);status.set('Đang xử lý…')
        if download:bar.configure(mode='indeterminate');bar.start(14)
        def worker():
            try:events.put(('done',fn(*args)))
            except Exception as e:events.put(('error',str(e)))
        threading.Thread(target=worker,daemon=True).start();root.after(100,poll)
    def poll():
        try:
            while True:
                kind,data=events.get_nowait()
                if kind=='progress':
                    status.set(data[0]);
                    if data[1] is not None and not download:progress.set(data[1])
                else:
                    toolbox.running=False;bar.stop();bar.configure(mode='determinate');go.configure(state='normal');stop.configure(state='disabled')
                    if kind=='done':last[0]=data;progress.set(100);status.set('Hoàn thành: '+str(data));workspace.record(key,'Hoàn thành')
                    else:status.set('Lỗi / đã hủy: '+data);workspace.record(key,'Lỗi / hủy')
                    return
        except queue.Empty:root.after(100,poll)
    def show():
        if last[0]:
            if os.name=='nt':os.startfile(str(last[0]))
            else:subprocess.Popen(['xdg-open',str(last[0])])
    go=ttk.Button(controls,text='Tải MP4' if download else 'Xuất clip',style='Accent.TButton',command=run);go.pack(side='left');stop=ttk.Button(controls,text='Hủy',state='disabled',command=cancel.set);stop.pack(side='left',padx=8);ttk.Button(controls,text='Mở thư mục kết quả',command=show).pack(side='left')
