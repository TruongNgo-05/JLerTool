"""Conservative direct-run formatting recognition for DOCX study documents."""
from collections import Counter
from docx import Document
from docx.text.paragraph import Paragraph
from docx.text.run import Run
from docx.oxml.ns import qn
from smart_pdf import QUESTION, OPTION, ANSWER, SECTION, KEYHEAD, chromatic
from converter import IMG
import re

def extract(engine,path):
    doc=Document(path);lines=[];groups=[];current=None
    def paragraph(el):
        nonlocal current
        p=Paragraph(el,doc);parts=[];fmts=[]
        for run in (Run(node,p) for node in el.iter(qn('w:r'))):
            rgb=run.font.color.rgb; color=int(str(rgb),16) if rgb is not None else 0
            fmt=(color,bool(run.bold),run.font.highlight_color is not None,bool(run.underline))
            for n in run._element.iter():
                t=''
                if n.tag==qn('w:t'):t=n.text or ''
                elif n.tag in (qn('w:br'),qn('w:cr')):t='\n'
                elif n.tag==qn('w:tab'):t=' '
                elif n.tag==qn('a:blip'):
                    rid=n.get(qn('r:embed'))
                    if rid and rid in doc.part.related_parts:
                        part=doc.part.related_parts[rid];t=engine.image(part.blob,str(part.partname).rsplit('.',1)[-1])
                if t:parts.append(t);fmts.extend([fmt]*len(t))
        offset=0
        for line in ''.join(parts).split('\n'):
            s=line.strip();fs=fmts[offset:offset+len(line)];offset+=len(line)+1
            if not s:continue
            text=IMG.sub('',s).strip();q=QUESTION.match(text);o=OPTION.match(text);a=ANSWER.match(text)
            if KEYHEAD.match(text) or SECTION.match(text):
                current=None;lines.append(s if KEYHEAD.match(text) else '[[JLER_SECTION]]');continue
            if q:
                current={};groups.append(current);s='Câu '+(q[1] or q[2])+': '+q[3]+' '+' '.join('[[IMG:'+h+']]' for h in IMG.findall(s))
            elif a:s='Đáp án: '+a[1].upper()
            elif o and current is not None:
                if len(re.findall(r'(?<!\S)[A-H][.)]\s+',text))<=1:
                    vals=[f for ch,f in zip(line,fs) if not ch.isspace()]
                    if vals:current[o[2].upper()]=(Counter(f[0] for f in vals).most_common(1)[0][0],)+tuple(sum(bool(f[k]) for f in vals)/len(vals)>=.6 for k in (1,2,3))+(vals[0][0],)
                if o[1].strip():s='*'+o[2].upper()+'. '+o[3]
            lines.append(s)
    for child in doc.element.body:
        if child.tag==qn('w:p'):paragraph(child)
        elif child.tag==qn('w:tbl'):
            for row in child.findall(qn('w:tr')):
                for cell in row.findall(qn('w:tc')):
                    for p in cell.iter(qn('w:p')):paragraph(p)
    before=len(engine.questions);engine.parse_lines(lines,path.name);parsed=engine.questions[before:]
    if len(parsed)!=len(groups):engine.warnings.append(path.name+': không đối chiếu được định dạng Word; chỉ dùng đáp án văn bản.');return
    for q,styles in zip(parsed,groups):
        if len(styles)<3:continue
        candidates=[]
        for i,label in enumerate(('màu chữ','in đậm','highlight','gạch chân','màu ký hiệu')):
            vals={k:v[i] for k,v in styles.items()};common,n=Counter(vals.values()).most_common(1)[0]
            if n!=len(vals)-1 or n<2:continue
            for k,v in vals.items():
                if v!=common and (chromatic(v) if i in (0,4) else bool(v)):candidates.append((label,k))
        letters={v for k,v in candidates}
        if len(letters)>1 or (letters and q.answer and q.answer not in letters):q.notes.append('Tín hiệu định dạng Word mâu thuẫn; cần đối chiếu')
        elif letters and not q.answer:q.answer=next(iter(letters));q.notes.append('Đáp án suy từ định dạng Word ('+', '.join(k for k,v in candidates)+'); cần đối chiếu')
