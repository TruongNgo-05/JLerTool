from unittest.mock import patch,Mock
from tempfile import TemporaryDirectory
from pathlib import Path
import tkinter as tk,time
from tkinter import ttk
import app,workspace
from app import Toolbox

def descendants(w):
    for c in w.winfo_children():
        yield c
        yield from descendants(c)
with TemporaryDirectory() as tmp,patch.object(app,'CONFIG_PATH',Path(tmp)/'settings.json'),patch.object(workspace,'HOME',Path(tmp)),patch.object(tk.Misc,'mainloop',return_value=None):
    t=Toolbox();t.root.update();assert len(t.items)==19
    star=next(w for w in descendants(t.shell) if isinstance(w,ttk.Button) and w.cget('text')=='☆');star.invoke();t.root.update();assert len(t.settings['favorites'])==1
    fav=next(w for w in descendants(t.shell) if isinstance(w,tk.Button) and w.cget('text').startswith('Yêu thích'));fav.invoke();time.sleep(.12);t.root.update();assert sum(isinstance(w,ttk.Button) and w.cget('text')=='Mở  →' for w in descendants(t.shell))==1
    for _,_,_,key in t.items:
        if key=='quiz':
            with patch.object(app.subprocess,'Popen',return_value=Mock()) as pop:t.open(key);assert pop.called
        else:t.open(key);t.root.update()
        t.home();t.root.update()
    assert len(workspace.history())==19;t.root.destroy()
print('PASS 19 modules registered, 18 embedded screens open, Quiz launch mocked, favorites/filter')
