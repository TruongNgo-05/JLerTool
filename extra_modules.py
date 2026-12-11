"""Additional local modules. Never overwrite input files or execute submitted exams."""
from pathlib import Path
from collections import Counter
import os, re, json, shutil, subprocess, zipfile, tempfile, urllib.request, urllib.error, urllib.parse, unicodedata
from modules import new_output, walk, csv_write, source

SKIP={'.git','node_modules','target','dist','build','.venv','venv','__pycache__','.gradle','.idea','.pytest_cache','coverage'}
SECRET_NAMES={'id_rsa','id_ed25519','credentials.json','secrets.json','.npmrc','.pypirc'}
def excluded(p):
    return p.name.lower() in SECRET_NAMES or p.name.lower().startswith('.env') or p.suffix.lower() in {'.pem','.key','.p12','.pfx','.jks','.keystore'}
def write(p,s): p.write_text(s,encoding='utf-8')
def word_formatter(files,parent,font='Times New Roman',size='13',spacing='1.5',left='3',other='2',paper='Giữ nguyên'):
    from docx import Document
    from docx.shared import Pt,Cm
    from docx.oxml.ns import qn
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    n=int(size)
    if not 8<=n<=30: raise ValueError('Cỡ chữ 8–30')
    sp,l,o=float(spacing),float(left),float(other)
    if not 1<=sp<=3 or not 1<=l<=5 or not 1<=o<=5: raise ValueError('Giãn dòng 1–3; lề 1–5 cm')
    out=new_output(parent,'word_formatter')
    for i,p in enumerate(files,1):
        doc=Document(p)
        for s in doc.sections:
            if paper=='A4':
                if s.page_width>s.page_height:s.page_width=Cm(29.7);s.page_height=Cm(21)
                else:s.page_width=Cm(21);s.page_height=Cm(29.7)
            s.top_margin=Cm(o);s.bottom_margin=Cm(o);s.left_margin=Cm(l);s.right_margin=Cm(o)
        normal=doc.styles['Normal'];normal.font.name=font;normal.font.size=Pt(n)
        def style(p, body=True):
            if body and p.style.name in ('Normal','Body Text'):
                p.paragraph_format.line_spacing=sp;p.paragraph_format.space_after=Pt(6);p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
            for r in p.runs:
                r.font.name=font;r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),font)
                if body and p.style.name in ('Normal','Body Text'):r.font.size=Pt(n)
        for p0 in doc.paragraphs: style(p0)
        for t in doc.tables:
            for row in t.rows:
                for cell in row.cells:
                    for p0 in cell.paragraphs:style(p0,False)
        doc.save(out/f'{i:03}_{Path(p).stem}_formatted.docx')
    return out,f'{len(files)} DOCX; giữ nội dung, ảnh, bảng; lề {l:g}/{o:g}/{o:g}/{o:g} cm, giãn dòng {sp:g} cho thân bài.'

# Conservative MySQL subset. Unsupported tables are reported, never guessed.
def split_columns(s):
    parts=[]; start=0; depth=0; quote=None; i=0
    while i<len(s):
        c=s[i]
        if quote:
            if c=='\\':i+=2;continue
            if c==quote:
                if i+1<len(s) and s[i+1]==quote:i+=2;continue
                quote=None
        elif c in "'\"`":quote=c
        elif c=='(':depth+=1
        elif c==')':depth-=1
        elif c==',' and depth==0:parts.append(s[start:i].strip());start=i+1
        i+=1
    parts.append(s[start:].strip());return parts

def java_name(s,upper=False):
    words=re.findall(r'[A-Za-z0-9]+',s)
    if not words:raise ValueError('Tên SQL không thể chuyển thành tên Java')
    v=''.join(w[:1].upper()+w[1:].lower() for w in words)
    if not upper:v=v[:1].lower()+v[1:]
    if v[0].isdigit() or v in {'class','public','private','static','int','long','double','float','boolean','new','return','record','enum','package','default','switch','this','null','true','false','final','void','interface','var','abstract','import','if','else','for','while','try','catch','throw','throws','extends','implements','super','case','break','continue','char','byte','short','synchronized','volatile','transient','native','strictfp','assert','instanceof','do','const','goto','yield','sealed','permits'}:v='field'+v[:1].upper()+v[1:]
    return v

def database_generator(files,parent,package='com.jler.demo'):
    if not re.fullmatch(r'[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)*',package):raise ValueError('Package Java không hợp lệ')
    out=new_output(parent,'database_generator');src=out/'src/main/java'/Path(*package.split('.'));src.mkdir(parents=True)
    report=[];count=0;used=set(); schema=[]
    types={'bigint':'Long','int':'Integer','integer':'Integer','smallint':'Integer','tinyint':'Integer','varchar':'String','char':'String','text':'String','longtext':'String','mediumtext':'String','decimal':'java.math.BigDecimal','numeric':'java.math.BigDecimal','double':'Double','float':'Float','boolean':'Boolean','bool':'Boolean','date':'java.time.LocalDate','datetime':'java.time.LocalDateTime','timestamp':'java.time.LocalDateTime','time':'java.time.LocalTime'}
    for file in files:
        sql=Path(file).read_text(encoding='utf-8-sig',errors='replace')
        # Requires typical CREATE TABLE (...) statement ending in semicolon; nested parentheses supported.
        for match in re.finditer(r'\bCREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?`?([A-Za-z_][A-Za-z0-9_]*)`?\s*\((.*?)\)\s*(?:ENGINE\b[^;]*)?;',sql,re.I|re.S):
            table,body=match.groups(); cols=[];pk=[];unsupported=[]
            for part in split_columns(body):
                pkm=re.match(r'PRIMARY\s+KEY\s*\(([^)]+)\)',part,re.I)
                if pkm:pk.extend(x.strip().strip('`') for x in pkm[1].split(','));continue
                if re.match(r'(?:CONSTRAINT|FOREIGN|UNIQUE|KEY|INDEX|CHECK)\b',part,re.I):continue
                col=re.match(r'`?([A-Za-z_][A-Za-z0-9_]*)`?\s+([a-z]+)\b(.*)',part,re.I|re.S)
                if not col or col[2].lower() not in types:unsupported.append(part[:100]);continue
                name,typ,rest=col.groups();cols.append((name,types[typ.lower()],rest));
                if re.search(r'\bPRIMARY\s+KEY\b',rest,re.I):pk.append(name)
            if unsupported or len(set(pk))!=1 or not any(c[0]==pk[0] for c in cols):report.append(f'SKIP {table}: kiểu/cú pháp không hỗ trợ hoặc PK không đơn. {unsupported}');continue
            cls=java_name(table,True);fields=[java_name(c[0]) for c in cols]
            if cls in used or len(set(fields))!=len(fields):report.append(f'SKIP {table}: trùng tên Java');continue
            used.add(cls);idcol=pk[0];idtype=next(c[1] for c in cols if c[0]==idcol);idfield=java_name(idcol);cap=idfield[0].upper()+idfield[1:]
            entity=[f'package {package};','import jakarta.persistence.*;','@Entity',f'@Table(name="{table}")',f'public class {cls} {{']
            for (name,typ,rest),field in zip(cols,fields):
                if name==idcol:
                    entity.append('    @Id')
                    if 'AUTO_INCREMENT' in rest.upper():entity.append('    @GeneratedValue(strategy = GenerationType.IDENTITY)')
                nullable='false' if name==idcol or re.search(r'\bNOT\s+NULL\b',rest,re.I) else 'true'
                entity += [f'    @Column(name="{name}", nullable={nullable})',f'    private {typ} {field};']
                schema.append((table,name,typ,nullable,name==idcol))
                c=field[0].upper()+field[1:];entity += [f'    public {typ} get{c}() {{ return {field}; }}',f'    public void set{c}({typ} value) {{ this.{field} = value; }}']
            entity.append('}');write(src/f'{cls}.java','\n'.join(entity)+'\n')
            write(src/f'{cls}Repository.java',f'package {package};\nimport org.springframework.data.jpa.repository.JpaRepository;\npublic interface {cls}Repository extends JpaRepository<{cls}, {idtype}> {{}}\n')
            write(src/f'{cls}Service.java',f'''package {package};
import org.springframework.stereotype.Service;
import java.util.List;
import java.util.Optional;
@Service public class {cls}Service {{
 private final {cls}Repository repo;
 public {cls}Service({cls}Repository repo) {{ this.repo = repo; }}
 public List<{cls}> findAll() {{ return repo.findAll(); }}
 public Optional<{cls}> find({idtype} id) {{ return repo.findById(id); }}
 public {cls} save({cls} value) {{ return repo.save(value); }}
 public void delete({idtype} id) {{ repo.deleteById(id); }}
}}
''')
            write(src/f'{cls}Controller.java',f'''package {package};
import org.springframework.web.bind.annotation.*;
import org.springframework.http.ResponseEntity;
import java.util.List;
@RestController @RequestMapping("/api/{table.lower()}")
public class {cls}Controller {{
 private final {cls}Service service;
 public {cls}Controller({cls}Service service) {{ this.service = service; }}
 @GetMapping public List<{cls}> list() {{ return service.findAll(); }}
 @GetMapping("/{{id}}") public ResponseEntity<{cls}> get(@PathVariable("id") {idtype} id) {{ return ResponseEntity.of(service.find(id)); }}
 @PostMapping public {cls} create(@RequestBody {cls} value) {{ return service.save(value); }}
 @PutMapping("/{{id}}") public ResponseEntity<{cls}> update(@PathVariable("id") {idtype} id,@RequestBody {cls} value) {{
  if(service.find(id).isEmpty()) return ResponseEntity.notFound().build(); value.set{cap}(id); return ResponseEntity.ok(service.save(value));
 }}
 @DeleteMapping("/{{id}}") public ResponseEntity<Void> delete(@PathVariable("id") {idtype} id) {{ service.delete(id); return ResponseEntity.noContent().build(); }}
}}
''');count+=1;report.append(f'OK {table} -> {cls}')
    write(out/'README.md','# Spring Boot CRUD scaffold\nSpring Boot 3 / Java 17 / Spring Web / Spring Data JPA. Copy source into existing project. Review types, validation, authentication, authorization, DTOs, pagination and transaction semantics before use. Foreign keys remain scalar fields; constraints/relations are not generated. Never expose this scaffold publicly as-is. No SQL is executed.\n\n'+'\n'.join(report))
    csv_write(out/'schema.csv',['Bảng','Cột','Java type','Nullable','PK'],schema)
    csv_write(out/'endpoints.csv',['Method','Route'],[(method,'/api/'+table.lower()+suffix) for table in sorted({row[0] for row in schema}) for method,suffix in [('GET',''),('POST',''),('GET','/{id}'),('PUT','/{id}'),('DELETE','/{id}')]])
    return out,f'{count} bảng, {count*4} file Java mẫu. Kiểm tra README và mapping trước khi dùng.'

def documentation(root,parent):
    root=Path(root);out,_=source(root,parent)
    data=json.loads((out/'report.json').read_text()); rows=[]; tree=[]
    for p in walk(root,SKIP):
        if excluded(p):continue
        rel=p.relative_to(root).as_posix()
        if len(tree)<500:tree.append(rel)
        if p.suffix=='.java' and p.stat().st_size<1_000_000:
            s=p.read_text(encoding='utf-8',errors='replace')
            for m in re.finditer(r'@(Get|Post|Put|Delete|Patch)Mapping\s*\(\s*(?:value\s*=\s*)?"([^"\n]*)"',s):rows.append((m[1].upper(),m[2],rel))
    def md(s):return str(s).replace('|','\\|').replace('\n',' ')
    write(out/'README_DRAFT.md',f'# {root.name}\n\n## Tổng quan\n{data["files"]} file mã nguồn, {data["lines"]} dòng (ước lượng).\n\n## Manifest\n'+'\n'.join('- '+x for x in data['dependency_manifests'])+'\n\n## API nhận diện tĩnh (đường dẫn tương đối, chưa ghép prefix)\n| Method | Path | Source |\n|---|---|---|\n'+'\n'.join('| '+' | '.join(map(md,r))+' |' for r in rows)+'\n\n## Cấu trúc (tối đa 500 file)\n```text\n'+'\n'.join(tree)+'\n```\n\n## Cần bổ sung thủ công\n- Mục tiêu, yêu cầu nghiệp vụ, cài đặt và biến môi trường.\n- Kiểm chứng API, phân quyền, sơ đồ ERD và Use Case.\n')
    csv_write(out/'api_routes.csv',['Method','Path tương đối','Source'],rows)
    write(out/'tree.txt','\n'.join(tree));csv_write(out/'route_counts.csv',['Method','Count'],Counter(row[0] for row in rows).most_common())
    return out,f'README nháp + báo cáo source; {len(rows)} mapping API nhận diện.'

def project_cleaner(root,parent):
    root=Path(root).resolve(); dest=Path(parent).resolve()
    if dest==root or root in dest.parents:raise ValueError('Chọn thư mục xuất nằm ngoài project.')
    out=new_output(dest,'project_cleaner');count=0;total=0;skipped=[];included=[]
    with zipfile.ZipFile(out/'source_clean.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in walk(root,SKIP):
            rel=p.relative_to(root)
            if any(x in SKIP for x in rel.parts) or excluded(p):
                skipped.append(rel.as_posix());continue
            z.write(p,rel.as_posix());count+=1;size=p.stat().st_size;total+=size;included.append((rel.as_posix(),size))
    csv_write(out/'included.csv',['File','Bytes'],included)
    csv_write(out/'summary.csv',['Files','Source bytes','ZIP bytes'],[(count,total,(out/'source_clean.zip').stat().st_size)])
    write(out/'excluded.txt','Không xóa file gốc. Thư mục cache bị bỏ qua ngay khi duyệt; danh sách sau chỉ ghi file bị lọc. Danh sách bỏ qua (tối đa 10000):\n'+'\n'.join(skipped[:10000]));return out,f'{count} file, {total/1024**2:.2f} MiB nguồn. ZIP đã bỏ cache và một số mẫu tên bí mật; kiểm tra trước khi chia sẻ.'

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None

def api_tester(parent,url,method='GET',headers='{}',body='',timeout='15'):
    u=urllib.parse.urlsplit(url)
    if u.scheme not in ('http','https') or not u.hostname or u.username or u.password:raise ValueError('URL HTTP(S) hợp lệ, không chứa thông tin đăng nhập.')
    if method not in ('GET','HEAD','POST','PUT','PATCH','DELETE'):raise ValueError('Method không hợp lệ')
    h=json.loads(headers or '{}')
    if not isinstance(h,dict) or any(not isinstance(k,str) or not isinstance(v,str) for k,v in h.items()):raise ValueError('Headers phải là object JSON chứa chuỗi')
    req=urllib.request.Request(url,data=body.encode('utf-8') if body and method not in ('GET','HEAD') else None,headers=h,method=method)
    import time
    timeout=int(timeout)
    if not 1<=timeout<=60:raise ValueError('Timeout 1–60 giây')
    opener=urllib.request.build_opener(NoRedirect());out=new_output(parent,'api_test'); started=time.monotonic()
    try:resp=opener.open(req,timeout=timeout)
    except urllib.error.HTTPError as e:resp=e
    with resp:
        content_type=resp.headers.get('Content-Type',''); raw=resp.read(1024*1024+1);code=resp.code;trunc=len(raw)>1024*1024
    elapsed=round((time.monotonic()-started)*1000)
    if 'json' in content_type.lower() and not trunc:
        try: write(out/'response.json',json.dumps(json.loads(raw),ensure_ascii=False,indent=2))
        except (ValueError,UnicodeError): pass
    write(out/'metrics.json',json.dumps({'status':code,'elapsed_ms':elapsed,'bytes_saved':min(len(raw),1024*1024),'truncated':trunc},indent=2))
    (out/'response.bin').write_bytes(raw[:1024*1024]);write(out/'status.txt',f'HTTP {code}\nResponse truncated: {trunc}\nKhông lưu request headers/token. Response có thể chứa dữ liệu riêng tư.\n');return out,f'HTTP {code}; lưu tối đa 1 MiB response. Không tự theo redirect.'

def binary(name,custom=''):
    if custom:
        p=Path(custom)
        if p.is_file() and p.name.lower() in (name,name+'.exe'):return str(p.resolve())
        raise ValueError(f'Chọn đường dẫn {name} hợp lệ')
    p=shutil.which(name)
    if not p and os.name=='nt':
        candidates=[Path(os.environ.get('ProgramFiles','C:/Program Files'))/'Tesseract-OCR'/'tesseract.exe'] if name=='tesseract' else []
        p=next((str(c) for c in candidates if c.is_file()),None)
    if not p:raise RuntimeError(f'Chưa cài {name} hoặc chưa thêm vào PATH.')
    return p

def ocr(files,parent,lang='vie+eng',exe='',dpi='200'):
    if not re.fullmatch(r'[a-zA-Z0-9_]+(?:\+[a-zA-Z0-9_]+)*',lang):raise ValueError('Mã ngôn ngữ OCR không hợp lệ')
    dpi=int(dpi)
    if not 100<=dpi<=400: raise ValueError('DPI 100–400')
    t=binary('tesseract',exe);available=subprocess.run([t,'--list-langs'],capture_output=True,check=True,timeout=20).stdout.decode('utf-8',errors='replace').splitlines();missing=set(lang.split('+'))-set(x.strip() for x in available)
    if missing:raise ValueError('Tesseract thiếu ngôn ngữ: '+', '.join(sorted(missing)))
    out=new_output(parent,'ocr');count=0
    import fitz
    for i,p in enumerate(files,1):
        p=Path(p); chunks=[]
        with tempfile.TemporaryDirectory() as tmp:
            if p.suffix.lower()=='.pdf':
                with fitz.open(p) as pdf:
                    for j,page in enumerate(pdf):
                        f=Path(tmp)/'page.png';page.get_pixmap(dpi=dpi).save(f);r=subprocess.run([t,str(f),'stdout','-l',lang],capture_output=True,timeout=180,check=True);chunks.append(f'--- Trang {j+1} ---\n'+r.stdout.decode('utf-8',errors='replace'));count+=1
            else:r=subprocess.run([t,str(p.resolve()),'stdout','-l',lang],capture_output=True,timeout=180,check=True);chunks.append(r.stdout.decode('utf-8',errors='replace'));count+=1
        write(out/f'{i:03}_{p.stem}.txt','\n\n'.join(chunks))
    return out,f'OCR {count} trang/ảnh. Kiểm tra lỗi nhận dạng; cần Tesseract và gói ngôn ngữ.'

def video_factory(files,parent,seconds='15',caption='',audio='',exe='',resolution='1080x1920',volume='70'):
    from PIL import Image,ImageOps,ImageDraw,ImageFont
    duration=float(seconds);volume=float(volume)
    if not 0<=volume<=100:raise ValueError('Âm lượng 0–100%')
    if not 1<=duration<=120:raise ValueError('Thời lượng 1–120 giây')
    if resolution not in ('1080x1920','720x1280'): raise ValueError('Độ phân giải không hợp lệ')
    ff=binary('ffmpeg',exe);out=new_output(parent,'video_factory')
    font_candidates=[Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/arial.ttf',Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')]
    fontpath=next((p for p in font_candidates if p.is_file()),None)
    if caption and not fontpath:raise ValueError('Không tìm thấy font Arial/DejaVu Sans')
    if audio and not Path(audio).is_file():raise ValueError('File nhạc không tồn tại')
    for i,p in enumerate(files,1):
        with tempfile.TemporaryDirectory() as tmp:
            still=Path(tmp)/'still.png'
            with Image.open(p) as im:im=ImageOps.fit(ImageOps.exif_transpose(im).convert('RGB'),(1080,1920))
            if caption:
                draw=ImageDraw.Draw(im,'RGBA');font=ImageFont.truetype(str(fontpath),52);lines=[];line=''
                for word in caption.split():
                    test=(line+' '+word).strip()
                    if draw.textlength(test,font=font)>950 and line:lines.append(line);line=word
                    else:line=test
                if line:lines.append(line)
                if len(lines)>12 or any(draw.textlength(l,font=font)>950 for l in lines):raise ValueError('Caption quá dài')
                h=len(lines)*70+80;y=960-h//2;draw.rounded_rectangle((35,y,1045,y+h),radius=20,fill=(0,0,0,160))
                for j,l in enumerate(lines):draw.text((540,y+40+j*70),l,font=font,anchor='mt',fill='white')
            im.save(still);cmd=[ff,'-nostdin','-loglevel','error','-y','-loop','1','-framerate','30','-i',str(still)]
            if audio:cmd+=['-stream_loop','-1','-i',str(Path(audio).resolve()),'-c:a','aac','-b:a','128k','-af','volume='+str(volume/100)]
            cmd+=['-t',str(duration),'-vf','scale='+resolution.replace('x',':'),'-c:v','libx264','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',str(out/f'{i:03}_{Path(p).stem}.mp4')];subprocess.run(cmd,capture_output=True,check=True,timeout=600)
    return out,f'{len(files)} video MP4 dọc {resolution}, {duration:g}s/video.'

def exam_launcher(exe):
    p=Path(exe).resolve()
    if p.name.lower()!='jler_giaimadekt.exe' or not p.is_file():raise ValueError('Chọn đúng JLer_GiaiMaDeKT.exe đã biên dịch và kiểm tra tin cậy, không chọn EXE đề.')
    if os.name!='nt':raise RuntimeError('Module này cần Windows.')
    proc=subprocess.Popen([str(p)],cwd=str(p.parent));return p.parent,f'Đã gửi lệnh mở công cụ riêng (PID {proc.pid}); chuyển đổi trong cửa sổ đó. Không chạy file đề.'

def dev_launch(root,mode):
    root=Path(root).resolve();cmd=[]
    if mode=='Frontend (npm run dev)':
        if not (root/'package.json').is_file():raise ValueError('Thiếu package.json')
        cmd=['npm','run','dev']
    elif mode=='Backend (Maven spring-boot:run)':
        if not (root/'pom.xml').is_file():raise ValueError('Thiếu pom.xml')
        cmd=['mvn','spring-boot:run']
    elif mode=='Docker Compose up':
        if not any((root/x).exists() for x in ('compose.yml','compose.yaml','docker-compose.yml','docker-compose.yaml')):raise ValueError('Thiếu compose file')
        cmd=['docker','compose','up']
    else:raise ValueError('Chế độ không hợp lệ')
    # Explicit user-confirmed project execution only, no arbitrary shell input.
    if cmd[0]=='mvn' and (root/('mvnw.cmd' if os.name=='nt' else 'mvnw')).is_file():
        cmd[0]=str(root/('mvnw.cmd' if os.name=='nt' else 'mvnw'))
    if not shutil.which(cmd[0]) and not Path(cmd[0]).is_file():raise RuntimeError(f'Không tìm thấy {cmd[0]} trong PATH')
    if os.name=='nt':p=subprocess.Popen(['cmd.exe','/d','/c',*cmd],cwd=root,creationflags=subprocess.CREATE_NEW_CONSOLE)
    else:p=subprocess.Popen(cmd,cwd=root)
    return root,f'Đã khởi chạy {" ".join(cmd)} (PID {p.pid}). Xem terminal để kiểm tra; Ctrl+C để dừng.'
