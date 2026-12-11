from unittest.mock import patch
import time, tkinter as tk
from tkinter import ttk
from app import Toolbox

def descendants(w):
    for c in w.winfo_children():yield c;yield from descendants(c)
with patch.object(tk.Misc,'mainloop',return_value=None),patch('interview_ui.Recorder.start'),patch('interview_ui.Recorder.stop',return_value=b'a'*4000),patch('interview_ui.transcribe',return_value='Em sử dụng Spring Boot.'),patch('interview_ui.Speaker.speak') as speak,patch('interview_ui.messagebox.askyesno',return_value=True):
    t=Toolbox();t.open('interview');t.root.update()
    def button(text,parent=None):return next(w for w in descendants(parent or t.shell) if isinstance(w,ttk.Button) and w.cget('text')==text)
    button('Cấu hình microphone').invoke();t.root.update();win=next(w for w in t.root.winfo_children() if isinstance(w,tk.Toplevel));entry=next(w for w in descendants(win) if isinstance(w,ttk.Entry) and not isinstance(w,ttk.Combobox));entry.insert(0,'mock-key');button('Xong',win).invoke();t.root.update()
    button('BẮT ĐẦU PHỎNG VẤN').invoke();button('Đọc câu hỏi').invoke()
    def poll():
        for i in range(80):
            t.root.update()
            if not t.running:return
            time.sleep(.02)
        raise AssertionError('worker did not complete')
    poll();assert speak.called
    button('Ghi âm').invoke();assert t.running;button('Dừng đọc / ghi âm').invoke();poll()
    texts=[w for w in descendants(t.shell) if isinstance(w,tk.Text)];assert 'Em sử dụng Spring Boot.' in texts[1].get('1.0','end');button('GỬI CÂU TRẢ LỜI').invoke();assert 'Câu 2/8' in texts[0].get('1.0','end');t.root.destroy()
print('PASS GUI: configure mic, start, play question, record, confirm, mock STT, edit/send and next question')
