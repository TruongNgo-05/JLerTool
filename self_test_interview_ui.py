from unittest.mock import patch
import tkinter as tk
from tkinter import ttk
from app import Toolbox
with patch.object(tk.Misc,'mainloop',return_value=None):
    t=Toolbox()
    assert len(t.items)==17
    t.open('interview');t.root.update()
    def descendants(w):
        for child in w.winfo_children():
            yield child
            yield from descendants(child)
    def button(text):return next(w for w in descendants(t.shell) if isinstance(w,ttk.Button) and w.cget('text')==text)
    button('BẮT ĐẦU PHỎNG VẤN').invoke();t.root.update()
    texts=[w for w in descendants(t.shell) if isinstance(w,tk.Text)];assert len(texts)==2
    assert 'Câu 1/8' in texts[0].get('1.0','end')
    texts[1].insert('1.0','Em dùng Spring Boot để xây dựng API.');button('GỬI CÂU TRẢ LỜI').invoke();t.root.update()
    assert 'Câu 2/8' in texts[0].get('1.0','end')
    for _ in range(7):button('Bỏ qua').invoke();t.root.update()
    assert 'Kết thúc phiên' in texts[0].get('1.0','end')
    t.home();t.root.update();t.root.destroy()
print('PASS Linux GUI: launch 17 module home, open Interview, start, answer, skip, finish and return home')
