import tkinter as tk
from tkinter import ttk
BG='#f4f6fa'; WHITE='#ffffff'; INK='#14233b'; MUTED='#52647c'; BLUE='#4f46e5'; NAV='#121c32'; LINE='#dce5f0'

def apply(root):
    root.configure(bg=BG); s=ttk.Style(root);s.theme_use('clam')
    root.option_add('*Text.background',WHITE);root.option_add('*Text.foreground',INK);root.option_add('*Text.highlightThickness',1);root.option_add('*Text.highlightBackground',LINE);root.option_add('*Text.highlightColor',BLUE)
    s.configure('.',font=('Segoe UI',10),foreground=INK,background=BG)
    s.configure('TFrame',background=BG);s.configure('Card.TFrame',background=WHITE)
    s.configure('TLabel',background=BG,foreground=INK);s.configure('Card.TLabel',background=WHITE,foreground=INK)
    s.configure('CardTitle.TLabel',background=WHITE,foreground=INK,font=('Segoe UI',14,'bold'))
    s.configure('Muted.TLabel',foreground=MUTED);s.configure('CardMuted.TLabel',background=WHITE,foreground=MUTED)
    s.configure('Hero.TLabel',font=('Segoe UI',25,'bold'),foreground=INK);s.configure('Heading.TLabel',font=('Segoe UI',16,'bold'),foreground=INK);s.configure('Title.TLabel',font=('Segoe UI',24,'bold'),foreground=INK)
    s.configure('TButton',background=WHITE,foreground=INK,bordercolor=LINE,lightcolor=WHITE,darkcolor=WHITE,padding=(11,7));s.map('TButton',background=[('active','#e7eef9'),('disabled','#e9edf4')],foreground=[('disabled','#8290a2')])
    s.configure('Accent.TButton',background=BLUE,foreground=WHITE,bordercolor=BLUE,lightcolor=BLUE,darkcolor=BLUE,font=('Segoe UI',10,'bold'),padding=(12,8));s.map('Accent.TButton',background=[('disabled','#9db8ef'),('active','#4338ca')],foreground=[('disabled','#ffffff')])
    s.configure('Record.TButton',background='#be123c',foreground=WHITE,bordercolor='#be123c',lightcolor='#be123c',darkcolor='#be123c',padding=(10,8));s.map('Record.TButton',background=[('disabled','#e4a4b5'),('active','#9f1239')],foreground=[('disabled',WHITE)])
    s.configure('TEntry',fieldbackground=WHITE,bordercolor=LINE,padding=6);s.configure('TCombobox',fieldbackground=WHITE,bordercolor=LINE,padding=5);s.map('TCombobox',fieldbackground=[('readonly',WHITE)],selectbackground=[('readonly',WHITE)],selectforeground=[('readonly',INK)])
    s.configure('TLabelframe',background=BG,bordercolor=LINE);s.configure('TLabelframe.Label',background=BG,foreground=INK,font=('Segoe UI',10,'bold'))
    s.configure('Treeview',background=WHITE,fieldbackground=WHITE,rowheight=32,bordercolor=LINE);s.configure('Treeview.Heading',background='#e7eef8',font=('Segoe UI',10,'bold'),padding=6)
    s.configure('Horizontal.TProgressbar',background=BLUE,troughcolor='#e1e9f5',bordercolor='#e1e9f5',lightcolor=BLUE,darkcolor=BLUE)
    return s
