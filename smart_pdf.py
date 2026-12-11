"""Layout-aware parser for authorized practice PDFs. No OCR or AI guessing."""
import re
from collections import Counter, defaultdict

QUESTION = re.compile(r'^\s*(?:(?:câu(?:\s+hỏi)?|question)\s*(\d+)(?:\s*\(\s*đề\s*gốc\s*câu\s*\d+\s*\))?\s*[:.)\-]?\s*|(\d+)\s*[.)]\s+)(.*)$', re.I)
OPTION = re.compile(r'^\s*([*✓✔☑✅]?\s*)([A-H])\s*[.)\-:]\s*(.*)$',re.I)
ANSWER = re.compile(r'^\s*[➔→➡⇒➜►✓✔*\-\s]*\s*(?:đáp\s*án(?:\s*đúng)?|answer|correct(?:\s*answer)?)\s*[:=\-]?\s*([A-H])(?=$|[\s.)\-:])',re.I)
SECTION = re.compile(r'^\s*(?:phần|chương|nhóm|section|chapter)\s+\d+\b|^\s*[—–_=\-]{3,}\s*$|^\s*\d+\s*câu\s*\)\s*$|^\s*câu\s*\)\s*$',re.I)
KEYHEAD = re.compile(r'^\s*(?:bảng\s+đáp\s+án|đáp\s+án\s*(?:tham khảo|tổng hợp)?|answer\s*key)\s*[:.]?\s*$',re.I)
KEY = re.compile(r'(?:Câu\s*)?(\d+)\s*[:.)\-]\s*([A-H])\b',re.I)
INLINE = re.compile(r'(?<!\S)([A-H])[.)]\s+',re.I)
CODE = re.compile(r'^\s*(?:[#{}]|(?:for|while|if|else|return|int|float|double|void|printf|scanf|MPI_\w+|pthread_\w+)\b)|[;{}]\s*$')

def chromatic(c):
    r,g,b=(c>>16)&255,(c>>8)&255,c&255
    return max(r,g,b)-min(r,g,b)>=45

def extract(converter,path):
    import fitz
    from converter import Question, IMG
    source=path.name; parsed=[]; current=None; active=None; key_mode=False; keys={}; styles={}; explicit=[]; marked=[]; answer_lines=[]
    def finish():
        nonlocal current,active,styles,explicit,marked,answer_lines
        if current is not None:
            candidates=[]
            def unique(label,vals):
                vals=set(vals)
                if len(vals)==1: candidates.append((label,next(iter(vals))))
                elif len(vals)>1: current.notes.append('Nhiều đáp án theo '+label)
            unique('dòng đáp án',explicit); unique('ký hiệu đánh dấu',marked)
            # Compare each option against peers, not absolute color/bold.
            # Only infer when one option differs from at least two matching peers.
            if len(styles)>=3:
                for feature,label in [(0,'màu chữ'),(1,'in đậm'),(2,'highlight'),(3,'gạch chân'),(4,'màu ký hiệu')]:
                    vals={k:v[feature] for k,v in styles.items()}
                    freq=Counter(vals.values()); common,n=freq.most_common(1)[0]
                    if n==len(vals)-1 and n>=2:
                        unusual=[k for k,v in vals.items() if v!=common and (chromatic(v) if feature in (0,4) else bool(v))]
                        unique(label,unusual)
            if candidates:
                current.answer=candidates[0][1]
                if len({v for _,v in candidates})>1:
                    current.notes.append('Tín hiệu đáp án mâu thuẫn: '+', '.join(k+'='+v for k,v in candidates))
                # Styling only is a heuristic: retain provenance for user verification.
                if not explicit and not marked:
                    current.notes.append('Đáp án suy từ định dạng ('+', '.join(k for k,_ in candidates)+'); cần đối chiếu')
            parsed.append(current)
        current=None; active=None; styles={}; explicit=[]; marked=[]; answer_lines=[]
    def consume(s,style=(0,False,False,False,0)):
        nonlocal current,active,key_mode
        s=s.strip()
        if not s: return
        if KEYHEAD.match(s): finish(); key_mode=True; return
        if key_mode:
            pairs=KEY.findall(s)
            if pairs:
                for n,a in pairs: keys[n]=a.upper() if keys.get(n,a.upper())==a.upper() else '?'
                return
            if QUESTION.match(s): key_mode=False
            else: return
        if SECTION.match(s): finish(); return
        a=ANSWER.match(s)
        if a and current:
            explicit.append(a[1].upper()); active=None; return
        m=QUESTION.match(s); o=OPTION.match(s)
        if m and not (m[2] and current and active=='q' and (CODE.search(m[3]) or CODE.search(current.q.split('\n')[-1]))):
            finish(); current=Question(q=m[3].strip(),source=source,number=m[1] or m[2]); active='q'; return
        if o and current:
            letter=o[2].upper(); val=o[3].strip()
            if letter in current.choices: current.notes.append('Lặp nhãn '+letter)
            if o[1].strip() or val.startswith('*') or val.endswith('*'): marked.append(letter); val=val.strip('* ')
            current.choices[letter]=val; styles[letter]=style; active=letter; return
        if current and active=='q': current.q+= ('\n' if (m and m[2]) or CODE.search(s) or CODE.search(current.q.split('\n')[-1]) else ' ')+s
        elif current and active in current.choices:
            old=current.choices[active]; current.choices[active]=old+ ('\n' if CODE.search(s) or CODE.search(old.split('\n')[-1]) else ' ')+s
        elif current and active is None: pass # wrapped answer description
    with fitz.open(path) as doc:
        for page in doc:
            events=[]; highlights=[]; underlines=[]
            for ann in page.annots() or []:
                if ann.type[1] in ('Highlight','Underline'):
                    target=highlights if ann.type[1]=='Highlight' else underlines
                    vs=ann.vertices or []
                    for i in range(0,len(vs),4):
                        if len(vs[i:i+4])==4:
                            pts=vs[i:i+4]; target.append(fitz.Rect(min(x[0] for x in pts),min(x[1] for x in pts),max(x[0] for x in pts),max(x[1] for x in pts)))
                    if not vs: target.append(ann.rect)
            # Background rectangles (e.g. flattened yellow highlight).
            for draw in page.get_drawings():
                fill=draw.get('fill'); r=draw['rect']
                if fill and len(fill)>=3 and max(fill[:3])-min(fill[:3])>.18 and 3<=r.height<=45 and r.width>=8:
                    highlights.append(r)
            def hit(r,areas):
                return any((r & a).get_area() >= .25*r.get_area() for a in areas) if r.get_area()>0 else False
            for block in page.get_text('dict')['blocks']:
                if block['type']==1:
                    events.append((block['bbox'][1],block['bbox'][0],'image',block)); continue
                if block['type']!=0: continue
                for line in block['lines']:
                    spans=line['spans']; text=''.join(s['text'] for s in spans); r=fitz.Rect(line['bbox'])
                    if not text.strip(): continue
                    if (r.y0<30 or r.y1>page.rect.height-30) and re.fullmatch(r'(?:trang\s*)?\d+(?:\s*/\s*\d+)?',text.strip(),re.I): continue
                    events.append((r.y0,r.x0,'text',(text,spans)))
            if not any(e[2]=='text' for e in events):
                converter.warnings.append(f'{source} trang {page.number+1}: PDF scan, cần OCR trước khi nhập.'); continue
            for _,__,kind,data in sorted(events,key=lambda e:(round(e[0],1),e[1])):
                if kind=='image':
                    token=converter.image(data.get('image'),data.get('ext','png')); ids=IMG.findall(token)
                    if current:
                        current.images.extend(h for h in ids if h not in current.images)
                        if active in current.choices: current.notes.append('Ảnh gần phương án: kiểm tra vị trí ảnh')
                    else: converter.warnings.append(f'{source} trang {page.number+1}: ảnh ngoài câu hỏi')
                    continue
                text,spans=data
                # Split inline options only for ordered consecutive labels; do not split explicit answers.
                matches=list(INLINE.finditer(text)); ranges=[(0,len(text))]
                if not ANSWER.match(text) and len(matches)>=2 and [m[1].upper() for m in matches]==[chr(ord(matches[0][1].upper())+i) for i in range(len(matches))]:
                    ranges=([(0,matches[0].start())] if matches[0].start()>0 else [])+[(m.start(),matches[i+1].start() if i+1<len(matches) else len(text)) for i,m in enumerate(matches)]
                for start,end in ranges:
                    colors=Counter(); bold=total=0; hi=ul=False; offset=0; first_color=None
                    for span in spans:
                        t=span['text']; n=len(t); lo=max(start,offset); h=min(end,offset+n); r=fitz.Rect(span['bbox'])
                        if h>lo and n:
                            length=len(t[lo-offset:h-offset].strip()); colors[span.get('color',0)]+=length; total+=length
                            if length and first_color is None: first_color=span.get('color',0)
                            if span.get('flags',0)&16: bold+=length
                            # Limit bbox to segment when span contains several inline options.
                            rr=fitz.Rect(r.x0+r.width*(lo-offset)/n,r.y0,r.x0+r.width*(h-offset)/n,r.y1)
                            hi |= hit(rr,highlights); ul |= hit(rr,underlines)
                        offset+=n
                    consume(text[start:end],(colors.most_common(1)[0][0] if colors else 0, bool(total and bold/total>=.6),hi,ul,first_color or 0))
    finish()
    counts=Counter(q.number for q in parsed)
    for q in parsed:
        if q.number not in keys: continue
        k=keys[q.number]
        if k=='?' or counts[q.number]>1: q.notes.append('Bảng đáp án không xác định duy nhất')
        elif q.answer and q.answer!=k: q.notes.append('Mâu thuẫn với bảng đáp án')
        else:
            q.answer=k
            q.notes=[n for n in q.notes if not n.startswith('Đáp án suy từ định dạng')]
    converter.questions.extend(parsed)
