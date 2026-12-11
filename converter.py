"""Offline document-to-quiz converter. Never executes input files."""
import re, json, hashlib, unicodedata, csv, zipfile
from pathlib import Path
from dataclasses import dataclass, field
from collections import defaultdict
from typing import Optional

Q = re.compile(r'^\s*(?:(?:câu(?:\s+hỏi)?|question)\s*(\d+)\s*[:.)\-]?\s*|(\d+)\s*[.)]\s+)(.*)$', re.I)
OPT = re.compile(r'^\s*(\*\s*)?([A-Ha-h])\s*[.)\-:]\s*(.*)$')
ANS = re.compile(r'^\s*(?:đáp\s*án(?:\s*đúng)?|answer|correct(?:\s*answer)?)\s*[:=\-]?\s*([A-Ha-h])(?:\s*[.)])?\s*(?:$|\s+.*)', re.I)
INLINE = re.compile(r'(?<!\S)(\*?\s*[A-H][.)]\s+)', re.M)
KEY = re.compile(r'(?:Câu\s*)?(\d+)\s*[:.)\-]\s*([A-H])\b', re.I)
IMG = re.compile(r'\[\[IMG:([a-f0-9]+)\]\]')
KEYHEAD = re.compile(r'^\s*(?:bảng\s+đáp\s+án|đáp\s+án\s*(?:tham khảo|tổng hợp)?|answer\s*key)\s*[:.]?\s*$', re.I)

def norm(s):
    return ' '.join(unicodedata.normalize('NFC',str(s or '')).casefold().split())
def slug(s):
    s=unicodedata.normalize('NFKD',str(s).replace('đ','d').replace('Đ','D')).encode('ascii','ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+','_',s).strip('_') or 'bo_de'
def tidy(s): return ' '.join(str(s or '').replace('\xa0',' ').split())
@dataclass
class Question:
    q: str=''
    choices: dict=field(default_factory=dict)
    answer: Optional[str] = None
    images: list=field(default_factory=list)
    source: str=''
    number: str=''
    notes: list=field(default_factory=list)
    duplicate: bool=False
    stem_conflict: bool=False
    def issues(self):
        out=list(self.notes)
        if not self.q.strip(): out.append('Thiếu nội dung câu hỏi')
        if list(sorted(self.choices)) != list('ABCD'): out.append('Cần đủ 4 phương án A–D')
        if any(not x.strip() for x in self.choices.values()): out.append('Có phương án trống')
        if len({norm(x) for x in self.choices.values()}) != len(self.choices): out.append('Phương án trùng nội dung')
        if self.answer not in self.choices or not self.answer: out.append('Thiếu hoặc sai ký hiệu đáp án')
        if len(self.images)>1: out.append('Nhiều ảnh: cần ghép hoặc chọn 1 ảnh cho JLer')
        if self.duplicate: out.append('Câu trùng hoàn toàn')
        if self.stem_conflict: out.append('Trùng nội dung câu hỏi nhưng khác lựa chọn, đáp án hoặc ảnh; cần đối chiếu')
        return list(dict.fromkeys(out))

class Converter:
    def __init__(self): self.questions=[]; self.assets={}; self.warnings=[]
    def image(self,data,ext):
        if not data: return ''
        h=hashlib.sha256(data).hexdigest()[:24]
        ext=re.sub('[^a-z0-9]','',ext.lower()) or 'bin'
        ext={'jpeg':'jpg','jpe':'jpg'}.get(ext,ext)
        self.assets[h]=(data,ext)
        return f'[[IMG:{h}]]'
    def parse_lines(self,lines,source):
        current=None; active=None; key_mode=False; keys={}; parsed=[]
        def finish():
            nonlocal current,active
            if current:
                current.q=tidy(current.q); current.choices={k:tidy(v) for k,v in current.choices.items()}
                parsed.append(current)
            current=None; active=None
        for raw in lines:
            raw=str(raw or '').strip()
            if not raw: continue
            if raw=='[[JLER_SECTION]]':finish();key_mode=False;continue
            if KEYHEAD.match(raw): finish(); key_mode=True; continue
            if key_mode:
                pairs=KEY.findall(raw)
                if pairs:
                    for n,a in pairs:
                        if n in keys and keys[n]!=a.upper(): keys[n]='?'
                        else: keys[n]=a.upper()
                    continue
                if Q.match(raw): key_mode=False
                else: self.warnings.append(f'{source}: dòng bảng đáp án chưa đọc được: {raw[:100]}'); continue
            # Split inline A. ... B. ... only when at least two markers exist.
            marks=list(INLINE.finditer(raw))
            if len(marks)>=2:
                chunks=[raw[:marks[0].start()]]+[raw[m.start():marks[i+1].start() if i+1<len(marks) else len(raw)] for i,m in enumerate(marks)]
            else: chunks=[raw]
            for chunk in chunks:
                chunk=chunk.strip()
                if not chunk: continue
                imgs=IMG.findall(chunk); s=IMG.sub('',chunk).strip()
                m=Q.match(s); o=OPT.match(s); a=ANS.match(s)
                if m:
                    finish(); current=Question(q=m[3],source=source,number=m[1] or m[2]); active='q'
                elif o:
                    if not current:
                        self.warnings.append(f'{source}: phương án không có câu hỏi: {s[:100]}'); continue
                    letter=o[2].upper(); val=o[3].strip(); marked=bool(o[1]) or val.startswith('*') or val.endswith('*')
                    val=val.strip('* ').strip() if marked else val
                    if letter in current.choices: current.notes.append(f'Lặp nhãn {letter}')
                    current.choices[letter]=val; active=letter
                    if marked:
                        if current.answer and current.answer!=letter: current.notes.append('Nhiều đáp án được đánh dấu')
                        current.answer=letter
                elif a and current:
                    letter=a[1].upper()
                    if current.answer and current.answer!=letter: current.notes.append('Đáp án mâu thuẫn')
                    current.answer=letter; active=None
                elif current and s:
                    if active in current.choices: current.choices[active]+=' '+s
                    elif active=='q': current.q+=' '+s
                    else: self.warnings.append(f'{source}: dòng chưa phân loại: {s[:100]}')
                elif s: self.warnings.append(f'{source}: dòng ngoài câu hỏi: {s[:100]}')
                if imgs:
                    if current:
                        current.images.extend(x for x in imgs if x not in current.images)
                        if o or active in current.choices: current.notes.append('Ảnh gần phương án: kiểm tra vị trí ảnh')
                    else: self.warnings.append(f'{source}: ảnh chưa gắn câu hỏi: {", ".join(imgs)}')
        finish()
        nums=defaultdict(int)
        for q in parsed: nums[q.number]+=1
        for q in parsed:
            if q.number in keys:
                a=keys[q.number]
                if a=='?' or nums[q.number]>1: q.notes.append('Bảng đáp án không xác định duy nhất')
                elif q.answer and q.answer!=a: q.notes.append('Đáp án mâu thuẫn với bảng đáp án')
                else: q.answer=a
        self.questions.extend(parsed)
    def load(self,path):
        path=Path(path); before=len(self.questions); ext=path.suffix.lower()
        if ext=='.docx': self.docx(path)
        elif ext=='.pdf': self.pdf(path)
        elif ext in ('.xlsx','.xlsm'): self.xlsx(path)
        elif ext=='.csv': self.csv_input(path)
        elif ext=='.json': self.json_input(path)
        elif ext=='.txt': self.parse_lines(path.read_text(encoding='utf-8-sig').splitlines(),path.name)
        else: raise ValueError('Hỗ trợ DOCX, PDF, XLSX, XLSM, TXT, CSV, JSON. DOC/XLS cũ cần Save As; không đọc EXE.')
        if len(self.questions)==before: self.warnings.append(f'{path.name}: không nhận diện được câu hỏi; kiểm tra định dạng hoặc PDF scan.')
        self.check_duplicates()
        return len(self.questions)-before
    def csv_input(self,path):
        with path.open(encoding='utf-8-sig',newline='') as f:
            reader=csv.DictReader(f)
            aliases={'q':('q','question','cau_hoi','noi_dung'), 'answer':('answer','dap_an','dap_an_dung')}
            for i,row in enumerate(reader,2):
                data={slug(k):tidy(v) for k,v in row.items() if k is not None}
                def get(*ks): return next((data[k] for k in ks if data.get(k)), '')
                stem=get(*aliases['q']); choices={c:get(c.lower(),'option_'+c.lower(),'phuong_an_'+c.lower()) for c in 'ABCD'}
                choices={k:v for k,v in choices.items() if v}
                if not stem and not choices: continue
                answer=get(*aliases['answer']).upper()
                q=Question(q=stem,choices=choices,answer=answer if answer in 'ABCD' and len(answer)==1 else None,source=path.name,number=str(i))
                self.questions.append(q)
    def json_input(self,path):
        data=json.loads(path.read_text(encoding='utf-8-sig'))
        rows=data.get('questions') if isinstance(data,dict) else data
        if not isinstance(rows,list): raise ValueError('JSON cần mảng questions hoặc mảng câu hỏi JLer')
        for i,row in enumerate(rows,1):
            if not isinstance(row,dict) or not isinstance(row.get('o'),list):
                self.warnings.append(f'{path.name}: dòng {i} không đúng cấu trúc q/o/a'); continue
            choices={chr(65+j):tidy(v) for j,v in enumerate(row['o'][:8])}
            a=row.get('a'); answer=chr(65+a) if type(a) is int and 0<=a<len(choices) else None
            q=Question(q=tidy(row.get('q')),choices=choices,answer=answer,source=path.name,number=str(i))
            if row.get('image'): q.notes.append('JSON có đường dẫn ảnh: cần gắn ảnh thủ công')
            self.questions.append(q)
    def docx(self,path):
        from smart_word import extract
        extract(self,path)
    def pdf(self,path):
        from smart_pdf import extract
        extract(self,path)
    def xlsx(self,path):
        from openpyxl import load_workbook
        wb=load_workbook(path,data_only=True)
        aliases={'q':{'cau_hoi','question','noi_dung','noi_dung_cau_hoi','q'},'answer':{'dap_an','dap_an_dung','answer','correct_answer','correctanswer'},**{c:{c.lower(),f'dap_an_{c.lower()}',f'phuong_an_{c.lower()}',f'option_{c.lower()}',f'option{c.lower()}'} for c in 'ABCD'}}
        try:
            for ws in wb:
                rows=list(ws.iter_rows(values_only=True)); images=defaultdict(list); src=f'{path.name} / {ws.title}'
                for pic in ws._images:
                    try:
                        token=self.image(pic._data(),pic.format); images[pic.anchor._from.row].extend(IMG.findall(token))
                    except Exception as ex: self.warnings.append(f'{src}: không đọc được ảnh: {ex}')
                header=None; mapping={}
                for idx,row in enumerate(rows[:20]):
                    m={k:i for i,v in enumerate(row) for k,vals in aliases.items() if v is not None and slug(v) in vals}
                    if 'q' in m and any(c in m for c in 'ABCD'): header=idx; mapping=m; break
                if header is None:
                    lines=[]
                    for idx,row in enumerate(rows):
                        lines.extend(str(x) for x in row if x is not None); lines.extend(f'[[IMG:{h}]]' for h in images[idx])
                    self.parse_lines(lines,src); continue
                for idx,row in enumerate(rows[header+1:],header+1):
                    def get(k):
                        i=mapping.get(k); return str(row[i]).strip() if i is not None and i<len(row) and row[i] is not None else ''
                    if not any(v is not None and str(v).strip() for v in row): continue
                    q=Question(q=get('q'),choices={c:get(c) for c in 'ABCD' if get(c)},source=src,number=str(idx+1),images=images[idx]); a=get('answer')
                    if a.upper() in list('ABCD'): q.answer=a.upper()
                    elif a:
                        matches=[c for c,v in q.choices.items() if norm(v)==norm(a)]
                        if len(matches)==1: q.answer=matches[0]
                        else: q.notes.append('Đáp án Excel không rõ; dùng A–D hoặc nội dung chính xác (không đoán chỉ số số học)')
                    self.questions.append(q)
        finally: wb.close()
    def check_duplicates(self):
        seen=set(); variants=defaultdict(set)
        for q in self.questions:
            # Different ordering, different answers or images are not discarded automatically.
            key=(norm(q.q),tuple((k,norm(v)) for k,v in sorted(q.choices.items())),q.answer,tuple(q.images))
            q.duplicate=key in seen; seen.add(key)
            variants[key[0]].add(key[1:])
        for q in self.questions: q.stem_conflict=bool(norm(q.q)) and len(variants[norm(q.q)])>1
    def export(self,folder,title,exam_id,major_id='',description='',image_prefix='/image/',formats=('json','js','txt'),draft=False):
        folder=Path(folder); folder.mkdir(parents=True,exist_ok=True); exam_id=slug(exam_id or title); base=folder/exam_id
        n=1
        while base.exists():
            n+=1; base=folder/f'{exam_id}_{n}'
        base.mkdir(exist_ok=False)
        pics=base/'image'/exam_id; pics.mkdir(parents=True)
        self.check_duplicates(); valid=[]; review=[]; written=set()
        def save_img(h):
            if h not in self.assets: return None
            data,ext=self.assets[h]; name=f'{exam_id}_{h[:12]}.{ext}'
            if h not in written: (pics/name).write_bytes(data); written.add(h)
            return image_prefix.rstrip('/')+'/'+exam_id+'/'+name
        for i,q in enumerate(self.questions,1):
            issues=q.issues(); paths=[p for h in q.images if (p:=save_img(h))]
            if len(paths)!=len(q.images): issues.append('Thiếu dữ liệu ảnh')
            if paths and any(Path(p).suffix.lower() not in ('.jpg','.jpeg','.png','.gif','.webp','.svg','.bmp','.avif') for p in paths): issues.append('Ảnh có định dạng chưa chắc hỗ trợ trên web')
            if issues:
                review.append({'index':i,'source':q.source,'number':q.number,'q':q.q,'choices':q.choices,'answer':q.answer,'images':paths,'issues':issues}); continue
            item={'q':q.q,'o':[q.choices[c] for c in 'ABCD'],'a':'ABCD'.index(q.answer)}
            if paths: item['image']=paths[0]
            valid.append(item)
        # Also preserve unmatched extracted images for manual review.
        for h in self.assets: save_img(h)
        data={'id':exam_id,'majorId':major_id,'title':title,'description':description,'questions':valid}
        js='const QUIZ_SET = '+json.dumps(data,ensure_ascii=False,indent=2)+';\n\nexport default QUIZ_SET;\n'
        if 'json' in formats: (base/f'{exam_id}.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        if 'js' in formats: (base/f'{exam_id}.js').write_text(js,encoding='utf-8')
        if 'txt' in formats: (base/f'{exam_id}.txt').write_text(js,encoding='utf-8')
        (base/'quizCatalog_entry.json').write_text(json.dumps({**{k:v for k,v in data.items() if k!='questions'},'questionCount':len(valid)},ensure_ascii=False,indent=2),encoding='utf-8')
        (base/'can_kiem_tra.json').write_text(json.dumps(review,ensure_ascii=False,indent=2),encoding='utf-8')
        with (base/'can_kiem_tra.csv').open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f); w.writerow(['STT','Nguồn','Câu hỏi','A','B','C','D','Đáp án','Ảnh','Lỗi'])
            def safe(v):
                s=str(v or ''); return "'"+s if s.startswith(('=','+','-','@','\t','\r')) else s
            for r in review: w.writerow([safe(v) for v in [r['index'],r['source'],r['q'],*[r['choices'].get(c,'') for c in 'ABCD'],r['answer'],'; '.join(r['images']),'; '.join(r['issues'])]])
        (base/'bao_cao.txt').write_text(f'Tổng nhận diện: {len(self.questions)}\nHợp lệ về cấu trúc: {len(valid)}\nCần kiểm tra: {len(review)}\nẢnh: {len(written)}\n\n'+'\n'.join(self.warnings),encoding='utf-8')
        with zipfile.ZipFile(base/'images.zip','w',zipfile.ZIP_DEFLATED) as z:
            for img in sorted(pics.iterdir()): z.write(img,img.relative_to(base).as_posix())
        return base,len(valid),len(review)
