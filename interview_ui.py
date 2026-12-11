import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import queue, threading, time, os
from interview_engine import BANK, PROVIDERS, Interview, ai_reply
from voice_engine import Recorder, Speaker, transcribe, MAX_SECONDS
import theme
import workspace


def open_interview(toolbox):
    toolbox.clear();shell=toolbox.shell;root=toolbox.root
    header=ttk.Frame(shell);header.pack(fill='x',pady=(0,10))
    ttk.Button(header,text='← Tất cả công cụ',command=toolbox.home).pack(side='left')
    ttk.Label(header,text='AI Interview 1:1',style='Hero.TLabel').pack(side='left',padx=12)
    ttk.Label(header,text='VOICE STUDIO  /  v5.0',style='Muted.TLabel').pack(side='right')
    body=ttk.Frame(shell);body.pack(fill='both',expand=True)
    left=ttk.Frame(body,style='Card.TFrame',padding=14,width=285);left.pack(side='left',fill='y',padx=(0,12));left.pack_propagate(False)
    right=ttk.Frame(body);right.pack(side='left',fill='both',expand=True)
    role=tk.StringVar(value='Java Backend');level=tk.StringVar(value='Intern');count=tk.StringVar(value='8');mode=tk.StringVar(value='Offline');provider=tk.StringVar(value='Groq');model=tk.StringVar(value=os.environ.get('GROQ_MODEL',''));key=tk.StringVar(value=os.environ.get('GROQ_API_KEY',''));consent=tk.BooleanVar(value=False)
    status=tk.StringVar(value='Chọn cấu hình và bắt đầu.');progress=tk.StringVar(value='Chưa bắt đầu');auto_read=tk.BooleanVar(value=False);auto_feedback=tk.BooleanVar(value=False)
    voice_key=tk.StringVar(value=os.environ.get('GROQ_API_KEY',''));language=tk.StringVar(value='vi');voice_model=tk.StringVar(value='whisper-large-v3-turbo')
    state={'session':None,'busy':'','record_start':0.0,'audio':None};events=queue.Queue();recorder=Recorder();speaker=Speaker()
    def card_label(parent,text,**kw):return ttk.Label(parent,text=text,style='Card.TLabel',**kw)
    card_label(left,'THIẾT LẬP PHIÊN',font=('Segoe UI',12,'bold')).pack(anchor='w',pady=(0,6))
    def field(parent,title,var,values=None,show=None):
        card_label(parent,title).pack(anchor='w',pady=(5,1))
        w=ttk.Combobox(parent,textvariable=var,values=values,state='readonly') if values is not None else ttk.Entry(parent,textvariable=var,show=show or '')
        w.pack(fill='x');return w
    setup=[field(left,'Vị trí',role,list(BANK))]
    pair=ttk.Frame(left,style='Card.TFrame');pair.pack(fill='x');a=ttk.Frame(pair,style='Card.TFrame');a.pack(side='left',fill='x',expand=True,padx=(0,5));b=ttk.Frame(pair,style='Card.TFrame');b.pack(side='left',fill='x',expand=True)
    # narrow comboboxes fit the sidebar
    setup.extend([field(a,'Cấp độ',level,['Intern','Fresher','Junior']),field(b,'Số câu',count,['5','8','10','15'])]);setup[1].configure(width=10);setup[2].configure(width=5)
    setup.append(field(left,'Chế độ',mode,['Offline','AI online']))
    api_summary=ttk.Label(left,text='Chế độ offline • câu hỏi mẫu',style='CardMuted.TLabel',wraplength=245);api_summary.pack(anchor='w',pady=(5,5))
    def ai_config():
        win=tk.Toplevel(root);win.title('Cấu hình AI online');win.geometry('420x380');win.transient(root);win.grab_set();f=ttk.Frame(win,style='Card.TFrame',padding=18);f.pack(fill='both',expand=True)
        field(f,'Nhà cung cấp',provider,list(PROVIDERS));field(f,'Model ID',model);field(f,'API key (không lưu)',key,show='*')
        ttk.Checkbutton(f,text='Đồng ý gửi nội dung luyện tập tới AI',variable=consent).pack(anchor='w',pady=8)
        card_label(f,'Có thể tính phí. Không nhập bí mật, thông tin cá nhân hoặc dữ liệu không được phép chia sẻ.',wraplength=370).pack(anchor='w',pady=5)
        ttk.Button(f,text='Xong',style='Accent.TButton',command=win.destroy).pack(anchor='e',pady=10)
    ai_settings=ttk.Button(left,text='Cấu hình AI online',command=ai_config);ai_settings.pack(fill='x',pady=(0,8))
    ttk.Separator(left).pack(fill='x',pady=6)
    card_label(left,'GIỌNG NÓI',font=('Segoe UI',12,'bold')).pack(anchor='w',pady=(0,5))
    def voice_config():
        win=tk.Toplevel(root);win.title('Cấu hình giọng nói');win.geometry('470x400');win.transient(root);win.grab_set();f=ttk.Frame(win,style='Card.TFrame',padding=18);f.pack(fill='both',expand=True)
        card_label(f,'Nhận dạng: Groq Whisper • Tối đa 60 giây/lượt',wraplength=410).pack(anchor='w')
        field(f,'Ngôn ngữ nhận dạng',language,['vi','en','auto']);field(f,'Model nhận dạng',voice_model,['whisper-large-v3-turbo','whisper-large-v3']);field(f,'Groq API key (không lưu)',voice_key,show='*')
        def reuse():
            if provider.get()=='Groq' and key.get().strip():voice_key.set(key.get())
            else:messagebox.showwarning('Groq','Chưa có key Groq trong cấu hình AI.',parent=win)
        ttk.Button(f,text='Dùng key Groq của phiên AI',command=reuse).pack(anchor='w',pady=5)
        card_label(f,'Âm thanh chỉ nằm trong bộ nhớ và chỉ gửi sau khi bạn xác nhận. Giọng đọc dùng giọng Windows đã cài; ưu tiên tiếng Việt nếu có.',wraplength=410).pack(anchor='w',pady=8)
        ttk.Button(f,text='Xong',style='Accent.TButton',command=win.destroy).pack(anchor='e')
    voice_settings=ttk.Button(left,text='Cấu hình microphone',command=voice_config);voice_settings.pack(fill='x',pady=3)
    read_check=ttk.Checkbutton(left,text='Tự đọc câu hỏi',variable=auto_read);read_check.pack(anchor='w',pady=3)
    feedback_check=ttk.Checkbutton(left,text='Đọc cả nhận xét',variable=auto_feedback);feedback_check.pack(anchor='w',pady=3)
    ttk.Label(left,text='Mic gửi âm thanh đến Groq khi bạn đồng ý. Giọng đọc dùng hệ điều hành.',style='CardMuted.TLabel',wraplength=245).pack(anchor='w',pady=3)
    start=ttk.Button(left,text='BẮT ĐẦU PHỎNG VẤN',style='Accent.TButton');start.pack(fill='x',pady=(6,4));export=ttk.Button(left,text='Xuất báo cáo TXT / JSON');export.pack(fill='x',pady=3)
    top=ttk.Frame(right,style='Card.TFrame',padding=12);top.pack(fill='x',pady=(0,10));card_label(top,'PHÒNG PHỎNG VẤN',font=('Segoe UI',12,'bold')).pack(anchor='w');card_label(top,text='',textvariable=progress).pack(anchor='w',pady=(5,2));bar=ttk.Progressbar(top,mode='determinate',maximum=100);bar.pack(fill='x')
    transcript_frame=ttk.Frame(right,style='Card.TFrame',padding=2);transcript_frame.pack(fill='both',expand=True)
    transcript=tk.Text(transcript_frame,wrap='word',font=('Segoe UI',11),bg=theme.WHITE,fg=theme.INK,height=8,state='disabled',padx=15,pady=12,bd=0,spacing1=3,spacing3=6);sb=ttk.Scrollbar(transcript_frame,command=transcript.yview);sb.pack(side='right',fill='y');transcript.pack(side='left',fill='both',expand=True);transcript.configure(yscrollcommand=sb.set)
    transcript.tag_configure('question',foreground='#1d4ed8',font=('Segoe UI',11,'bold'),background='#eff6ff',lmargin1=8,lmargin2=8,rmargin=8);transcript.tag_configure('candidate',foreground=theme.INK,lmargin1=18,lmargin2=18);transcript.tag_configure('feedback',foreground='#166534',background='#f0fdf4',lmargin1=8,lmargin2=8,rmargin=8)
    voicebar=ttk.Frame(right);voicebar.pack(fill='x',pady=(9,4))
    read=ttk.Button(voicebar,text='Đọc câu hỏi');read.pack(side='left');mic=ttk.Button(voicebar,text='Ghi âm',style='Record.TButton');mic.pack(side='left',padx=5);cancel=ttk.Button(voicebar,text='Dừng đọc / ghi âm');cancel.pack(side='left');timer=tk.StringVar(value='');ttk.Label(voicebar,textvariable=timer,style='Muted.TLabel').pack(side='right')
    ttk.Label(right,text='Câu trả lời • có thể sửa nội dung nhận dạng trước khi gửi',style='Muted.TLabel').pack(anchor='w')
    answer=tk.Text(right,height=3,wrap='word',font=('Segoe UI',11),padx=10,pady=7,bd=0);answer.pack(fill='x',pady=(4,6))
    actions=ttk.Frame(right);actions.pack(fill='x');send=ttk.Button(actions,text='GỬI CÂU TRẢ LỜI',style='Accent.TButton');send.pack(side='left');skip=ttk.Button(actions,text='Bỏ qua');skip.pack(side='left',padx=4);end=ttk.Button(actions,text='Kết thúc');end.pack(side='left',padx=4);offline=ttk.Button(actions,text='Chuyển offline');offline.pack(side='left',padx=4)
    ttk.Label(right,textvariable=status,style='Muted.TLabel',wraplength=650).pack(anchor='w',pady=(6,0))
    def write(text,tag=None):
        transcript.configure(state='normal');transcript.insert('end',text+'\n\n',tag or ());transcript.see('end');transcript.configure(state='disabled')
    def update_buttons(*_):
        s=state['session'];busy=state['busy'];live=bool(s and not s.finished);free=not busy
        for w in (send,skip,end,read,mic):w.configure(state='normal' if live and free else 'disabled')
        offline.configure(state='normal' if live and free and mode.get()=='AI online' else 'disabled')
        cancel.configure(state='normal' if busy in ('record','speak') else 'disabled');start.configure(state='normal' if free and not live else 'disabled');export.configure(state='normal' if free and s and s.turns else 'disabled')
        for w in setup:w.configure(state='disabled' if live or busy else 'readonly')
        ai_settings.configure(state='normal' if free and not live and mode.get()=='AI online' else 'disabled');voice_settings.configure(state='normal' if free else 'disabled')
        api_summary.configure(text='Online • '+provider.get() if mode.get()=='AI online' else 'Offline • câu hỏi mẫu')
        mic.configure(text='Đang ghi…' if busy=='record' else 'Ghi âm');answer.configure(state='disabled' if busy else 'normal')
    def busy_set(value):state['busy']=value;toolbox.running=bool(value);update_buttons()
    def background(kind,fn):
        busy_set(kind)
        def work():
            try:events.put((kind,True,fn()))
            except Exception as e:events.put((kind,False,str(e)))
        threading.Thread(target=work,daemon=True).start();root.after(100,poll)
    def speak(text):
        if state['busy'] or not text:return
        status.set('Đang đọc câu hỏi…');background('speak',lambda:speaker.speak(text))
    def ask(feedback=''):
        s=state['session'];bar.configure(value=100*len(s.turns)/s.total);progress.set('Đã trả lời %d/%d câu'%(len(s.turns),s.total))
        if s.finished:
            workspace.record('interview','Kết thúc phiên')
            write('Kết thúc phiên. Đã ghi %d/%d lượt. Xem lại nhận xét để luyện tập.'%(len(s.turns),s.total),'question');status.set('Có thể xuất báo cáo hoặc bắt đầu phiên mới.');update_buttons()
            if auto_read.get() and auto_feedback.get() and feedback:speak(feedback)
        else:
            write('AI INTERVIEWER · Câu %d/%d\n%s'%(len(s.turns)+1,s.total,s.question),'question');status.set('Nhập văn bản hoặc ghi âm câu trả lời.');answer.focus_set();update_buttons()
            if auto_read.get():speak((feedback+'\n' if feedback and auto_feedback.get() else '')+s.question)
    def begin():
        if mode.get()=='AI online' and (not consent.get() or not model.get().strip() or not key.get().strip()):messagebox.showwarning('Cấu hình AI','Mở Cấu hình AI online và nhập model, key, đồng ý gửi dữ liệu.');return
        if state['session'] and state['session'].turns and not messagebox.askyesno('Phiên mới','Phiên trước sẽ bị thay thế. Bạn đã xuất báo cáo nếu cần chưa?'):return
        state['session']=Interview(role.get(),level.get(),int(count.get()));transcript.configure(state='normal');transcript.delete('1.0','end');transcript.configure(state='disabled');answer.delete('1.0','end');write('Bắt đầu phiên: '+role.get()+' · '+level.get()+' · '+mode.get());ask()
    def complete(text,feedback,nxt,used):
        state['session'].accept(text,feedback,nxt,used);write('BẠN\n'+text,'candidate');write(('AI NHẬN XÉT' if used=='AI online' else 'GỢI Ý THAM KHẢO')+'\n'+feedback,'feedback');answer.delete('1.0','end');ask(feedback)
    def submit():
        s=state['session'];text=answer.get('1.0','end-1c').strip()
        if not s or s.finished or state['busy']:return
        if not text or len(text)>6000:messagebox.showwarning('Câu trả lời','Nhập từ 1 đến 6000 ký tự.');return
        if mode.get()=='Offline':complete(text,*s.offline_result(text),'Offline');return
        params=(provider.get(),model.get(),key.get(),s.role,s.level,list(s.turns),s.question,text,s.total-len(s.turns)-1)
        status.set('AI đang phân tích…');background('ai',lambda:(text,ai_reply(*params)))
    def record():
        if not voice_key.get().strip():messagebox.showwarning('Microphone','Mở Cấu hình microphone và nhập API key Groq.');return
        try:recorder.start()
        except Exception as e:messagebox.showerror('Microphone','Không mở được microphone. Chạy INSTALL_VOICE.cmd, kiểm tra quyền microphone và thiết bị.\n'+str(e));return
        state['record_start']=time.monotonic();busy_set('record');status.set('Đang ghi âm. Bấm Dừng đọc / ghi âm để hoàn tất.');tick()
    def tick():
        if state['busy']!='record':return
        elapsed=int(time.monotonic()-state['record_start']);timer.set('%02d / %d giây'%(elapsed,MAX_SECONDS))
        if elapsed>=MAX_SECONDS:finish_record();return
        root.after(150,tick)
    def finish_record():
        if state['busy']!='record':return
        try:audio=recorder.stop()
        except Exception as e:busy_set('');timer.set('');messagebox.showerror('Microphone',str(e));return
        timer.set('')
        # Keep the screen locked while the explicit upload dialog is displayed.
        if len(audio)<1000:busy_set('');status.set('Chưa ghi đủ âm thanh.');return
        if not messagebox.askyesno('Gửi âm thanh?', 'Gửi đoạn ghi âm vừa tạo tới Groq để nhận dạng văn bản? Có thể tính phí. Chọn Không để bỏ ghi âm. Không gửi thông tin riêng tư.'):
            busy_set('');status.set('Đã bỏ đoạn ghi âm.');return
        params=(audio,voice_key.get(),language.get(),voice_model.get());status.set('Đang nhận dạng giọng nói…');background('stt',lambda:transcribe(*params))
    def stop_audio():
        if state['busy']=='record':finish_record()
        elif state['busy']=='speak':speaker.stop()
    def poll():
        try:kind,ok,result=events.get_nowait()
        except queue.Empty:root.after(100,poll);return
        busy_set('')
        if not ok:status.set(result);messagebox.showwarning('Không hoàn tất',result);return
        if kind=='ai':text,(feedback,nxt)=result;complete(text,feedback,nxt,'AI online')
        elif kind=='stt':
            old=answer.get('1.0','end-1c').strip();answer.insert('end',('\n' if old else '')+result);answer.focus_set();status.set('Đã nhận dạng. Kiểm tra và sửa văn bản trước khi gửi.')
        elif kind=='speak':status.set('Đã đọc xong. Bạn có thể ghi âm hoặc nhập câu trả lời.')
    def skip_now():complete('[Bỏ qua]',*state['session'].skip_result(),'Offline')
    def offline_now():mode.set('Offline');consent.set(False);key.set('');status.set('Đã chuyển offline.');update_buttons()
    def stop():
        if messagebox.askyesno('Kết thúc','Kết thúc phiên và giữ các lượt đã trả lời?'):state['session'].end();ask()
    def save():
        folder=filedialog.askdirectory(initialdir=toolbox.output_dir() if os.path.isdir(toolbox.output_dir()) else None)
        if folder:
            try:messagebox.showinfo('Đã xuất',str(state['session'].export(folder)))
            except OSError as e:messagebox.showerror('Xuất lỗi',str(e))
    for button,fn in [(start,begin),(export,save),(send,submit),(skip,skip_now),(end,stop),(offline,offline_now),(read,lambda:speak(state['session'].question)),(mic,record),(cancel,stop_audio)]:button.configure(command=fn)
    def provider_changed(*args):
        key.set(os.environ.get('GROQ_API_KEY','') if provider.get()=='Groq' else '')
        model.set(os.environ.get('GROQ_MODEL','') if provider.get()=='Groq' else '')
        consent.set(False)
        update_buttons()
    answer.bind('<Control-Return>',lambda e:(submit(),'break')[1]);mode.trace_add('write',update_buttons);provider.trace_add('write',provider_changed);update_buttons();write('Chào mừng đến phòng luyện phỏng vấn. Chọn vị trí, chế độ và bắt đầu. Bạn có thể trả lời bằng văn bản hoặc microphone.','question')
