from unittest.mock import patch,Mock
import tkinter as tk
from tkinter import ttk
from tempfile import TemporaryDirectory
from pathlib import Path
from app import Toolbox
import app,workspace

def descendants(w):
    for child in w.winfo_children():
        yield child
        yield from descendants(child)
with TemporaryDirectory() as tmp,patch.object(app,'CONFIG_PATH',Path(tmp)/'settings.json'),patch.object(workspace,'HOME',Path(tmp)),patch.object(tk.Misc,'mainloop',return_value=None):
    t=Toolbox();t.root.update();assert len(t.items)==17
    star=next(w for w in descendants(t.shell) if isinstance(w,ttk.Button) and w.cget('text')=='☆');star.invoke();t.root.update();assert len(t.settings['favorites'])==1
    fav=next(w for w in descendants(t.shell) if isinstance(w,tk.Button) and w.cget('text').startswith('Yêu thích'));fav.invoke();t.root.update();assert sum(isinstance(w,ttk.Button) and w.cget('text')=='Mở  →' for w in descendants(t.shell))==1
    for _,_,_,key in t.items:
        if key=='quiz':
            with patch.object(app.subprocess,'Popen',return_value=Mock()) as pop:t.open(key);assert pop.called
        else:t.open(key);t.root.update()
        t.home();t.root.update()
    assert len(workspace.history())==17;t.activity_dialog();t.root.update();t.root.destroy()
print('PASS v4 GUI: favorites, filter, 16 embedded module screens, Quiz launch command (mock), activity')
