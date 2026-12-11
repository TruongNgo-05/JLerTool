"""Synthetic layout fixtures; optional user-owned PDF regression input."""
import tempfile, sys, re
from pathlib import Path
import fitz
from converter import Converter

def fixture(path, mode):
    doc=fitz.open(); p=doc.new_page(); p.insert_text((45,55),'Question 1: Choose the example',fontsize=12)
    for i,c in enumerate('ABCD'):
        y=80+i*22; txt=c+'. Example '+c
        if mode=='flattened' and c=='C': p.draw_rect(fitz.Rect(43,y-12,150,y+3),color=None,fill=(1,1,0))
        p.insert_text((45,y),txt,fontsize=12,color=(0,.5,0) if c=='C' and mode in ('color','conflict') else (0,0,0),fontname='hebo' if mode=='bold' and c=='C' else 'helv')
        if mode=='annotation' and c=='C': p.add_highlight_annot(p.search_for(txt)[0])
        if mode=='underline' and c=='C': p.add_underline_annot(p.search_for(txt)[0])
    if mode=='conflict': p.insert_text((45,180),'Answer: B')
    if mode=='explicit': p.insert_text((45,180),'Answer: C')
    doc.save(path); doc.close()

with tempfile.TemporaryDirectory() as tmp:
    for mode in ('color','bold','flattened','annotation','underline','missing','explicit','conflict'):
        path=Path(tmp)/(mode+'.pdf'); fixture(path,mode); c=Converter(); assert c.load(path)==1
        q=c.questions[0]; assert q.answer==({'missing':None,'conflict':'B'}.get(mode,'C')), (mode,q.answer,q.notes)
        if mode in ('color','bold','flattened','annotation','underline'): assert any('suy từ định dạng' in n for n in q.notes),mode
        if mode=='conflict': assert any('mâu thuẫn' in n for n in q.notes)
        if mode=='explicit': assert not q.notes
        print('PASS',mode)
    # Same-line options in distinct spans.
    pth=Path(tmp)/'inline.pdf'; doc=fitz.open(); p=doc.new_page();p.insert_text((45,55),'1. Example question')
    for i,a in enumerate('ABCD'): p.insert_text((45+i*100,85),a+'. Item '+a,color=(1,0,0) if a=='B' else (0,0,0))
    doc.save(pth);doc.close(); c=Converter();assert c.load(pth)==1;assert c.questions[0].answer=='B';print('PASS inline options')
if len(sys.argv)>1:
    p=Path(sys.argv[1]); c=Converter(); assert c.load(p)==225
    with fitz.open(p) as d: keys=re.findall(r'ĐÁP ÁN ĐÚNG:\s*([A-D])\.', '\n'.join(pg.get_text() for pg in d))
    assert len(keys)==225 and all(a==q.answer for a,q in zip(keys,c.questions))
    assert all(str(i)==q.number and set(q.choices)==set('ABCD') for i,q in enumerate(c.questions,1))
    assert sum(bool(q.images) for q in c.questions)==68 and len(c.assets)==22
    assert c.questions[-1].q.count('\n')>=12
    print('PASS actual sample: 225/225 questions, labels and explicit answers; 68 image-linked questions, 22 assets; numbered code retained')
