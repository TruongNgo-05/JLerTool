"""Local utilities. Source files are read only; results use new folders."""
from pathlib import Path
from collections import defaultdict, Counter
import os, hashlib, json, csv, re, subprocess, shutil, zipfile, tempfile, stat
from datetime import datetime

def new_output(parent, label):
    base=Path(parent); base.mkdir(parents=True,exist_ok=True)
    name=f'{label}_{datetime.now():%Y%m%d_%H%M%S}'
    for i in range(10000):
        p=base/(name if i==0 else f'{name}_{i}')
        try: p.mkdir(); return p
        except FileExistsError: pass
    raise RuntimeError('Không thể tạo thư mục kết quả mới.')

def walk(root, skip=()):
    for d, dirs, files in os.walk(root, followlinks=False):
        dirs[:]=[n for n in dirs if n not in skip and not Path(d,n).is_symlink()]
        for n in files:
            p=Path(d,n)
            if not p.is_symlink(): yield p

def csv_write(path,header,rows):
    def safe(x):
        s=str(x); return "'"+s if s.startswith(('=','+','-','@','\t','\r')) else s
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(header); w.writerows([safe(x) for x in row] for row in rows)

def pdf_tools(files,parent,mode):
    import fitz
    out=new_output(parent,'pdf'); count=0
    if mode=='Gộp PDF':
        with fitz.open() as dst:
            for p in files:
                with fitz.open(p) as src: dst.insert_pdf(src)
            dst.save(out/'merged.pdf'); count=dst.page_count
    else:
        for i,p in enumerate(files,1):
            with fitz.open(p) as src:
                sub=out/f'{i:03}_{Path(p).stem}'; sub.mkdir()
                if mode=='PDF sang TXT':
                    (sub/'text.txt').write_text('\n\n'.join('--- Trang %d ---\n%s'%(j+1,page.get_text(sort=True)) for j,page in enumerate(src)),encoding='utf-8');count+=src.page_count
                elif mode=='Thông tin PDF':
                    rows=[(j+1,round(page.rect.width,2),round(page.rect.height,2),len(page.get_text()),len(page.get_images())) for j,page in enumerate(src)]
                    csv_write(sub/'pages.csv',['Trang','Rộng pt','Cao pt','Số ký tự','Ảnh tham chiếu'],rows);count+=src.page_count
                elif mode=='Nén PDF':
                    src.save(sub/'compressed.pdf',garbage=4,deflate=True); count+=src.page_count
                elif mode=='PDF sang PNG':
                    for n,page in enumerate(src,1):
                        if page.rect.width*page.rect.height>20_000_000: raise ValueError('Trang quá lớn để render')
                        page.get_pixmap(dpi=120).save(sub/f'page_{n:04}.png'); count+=1
                elif mode=='Tách từng trang':
                    for n in range(src.page_count):
                        with fitz.open() as dst:
                            dst.insert_pdf(src,from_page=n,to_page=n); dst.save(sub/f'page_{n+1:04}.pdf'); count+=1
                elif mode=='Trích ảnh nhúng':
                    seen=set()
                    for page in src:
                        for img in page.get_images(full=True):
                            xref=img[0]
                            if xref in seen: continue
                            seen.add(xref); data=src.extract_image(xref)
                            if data:
                                ext=re.sub('[^a-zA-Z0-9]','',data['ext']); (sub/f'img_{xref}.{ext}').write_bytes(data['image']); count+=1
                else: raise ValueError('Chế độ PDF không hợp lệ')
    return out,f'Hoàn thành: {count} trang hoặc ảnh.'

def images(files,parent,fmt,max_px,quality=88):
    from PIL import Image,ImageOps
    if not 1<=max_px<=12000: raise ValueError('Kích thước phải từ 1–12000 px')
    if not 1<=quality<=100: raise ValueError('Chất lượng 1–100')
    out=new_output(parent,'images'); failures=[]; n=0; details=[]
    for i,p in enumerate(files,1):
        try:
            with Image.open(p) as img:
                im=ImageOps.exif_transpose(img); im.thumbnail((max_px,max_px))
                if fmt in ('JPEG','BMP'):
                    rgba=im.convert('RGBA'); bg=Image.new('RGB',rgba.size,'white'); bg.paste(rgba,mask=rgba.getchannel('A')); im=bg
                elif fmt=='PNG' or fmt=='WEBP': im=im.convert('RGBA')
                target=out/f'{i:04}_{Path(p).stem}.{ "jpg" if fmt=="JPEG" else fmt.lower()}'
                im.save(target,format=fmt,**({'quality':quality} if fmt in ('JPEG','WEBP') else {})); n+=1
                details.append((Path(p).name,target.name,im.width,im.height,Path(p).stat().st_size,target.stat().st_size))
        except Exception as e: failures.append(f'{Path(p).name}: {e}')
    (out/'report.txt').write_text(f'Thành công: {n}\n'+'\n'.join(failures),encoding='utf-8')
    csv_write(out/'images.csv',['Nguồn','Đích','Rộng','Cao','Bytes gốc','Bytes mới'],details)
    return out,f'{n}/{len(files)} ảnh thành công. Lỗi: {len(failures)}.'

def duplicate_files(root,parent):
    bysize=defaultdict(list); errors=[]
    for p in walk(root):
        try: bysize[p.stat().st_size].append(p)
        except OSError as e: errors.append(str(e))
    hashes=defaultdict(list)
    for size,ps in bysize.items():
        if len(ps)<2: continue
        for p in ps:
            try:
                h=hashlib.sha256()
                with p.open('rb') as f:
                    for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
                hashes[(size,h.hexdigest())].append(p)
            except OSError as e: errors.append(str(e))
    out=new_output(parent,'duplicates'); groups=[(k,v) for k,v in hashes.items() if len(v)>1]
    csv_write(out/'duplicates.csv',['Nhóm','Bytes','SHA256','File'],[(i,size,h,p) for i,((size,h),ps) in enumerate(groups,1) for p in ps]); (out/'errors.txt').write_text('\n'.join(errors),encoding='utf-8')
    (out/'README.txt').write_text('Dung lượng theo kích thước logic, có thể khác dung lượng thực thu hồi (hard link, nén, sparse). Không xóa file.',encoding='utf-8')
    csv_write(out/'groups.csv',['Nhóm','Số bản','Bytes có thể tiết kiệm','Một bản tham chiếu'],[(i,len(ps),size*(len(ps)-1),ps[0]) for i,((size,h),ps) in enumerate(groups,1)])
    (out/'summary.json').write_text(json.dumps({'duplicate_groups':len(groups),'extra_copies':sum(len(ps)-1 for _,ps in groups),'logical_extra_bytes':sum(size*(len(ps)-1) for (size,h),ps in groups),'errors':len(errors)},indent=2),encoding='utf-8')
    return out,f'{len(groups)} nhóm trùng chính xác, {sum(len(v)-1 for k,v in groups)} bản sao dư. Không xóa file.'

def disk(root,parent):
    totals=Counter(); types=Counter(); files=[]; root=Path(root); errors=[]
    for p in walk(root):
        try:
            size=p.stat().st_size; rel=p.relative_to(root); key=rel.parts[0] if len(rel.parts)>1 else '(file ở thư mục gốc)'; totals[key]+=size; types[p.suffix.lower() or '(không đuôi)']+=size; files.append((size,str(rel)))
        except OSError as e: errors.append(str(e))
    out=new_output(parent,'disk'); csv_write(out/'folders.csv',['Tên','Bytes'],totals.most_common()); csv_write(out/'largest_files.csv',['Bytes','File'],sorted(files,reverse=True)[:100]); (out/'errors.txt').write_text('\n'.join(errors),encoding='utf-8')
    csv_write(out/'extensions.csv',['Định dạng','Bytes'],types.most_common());(out/'summary.json').write_text(json.dumps({'file_count':len(files),'logical_bytes':sum(totals.values()),'errors':len(errors),'note':'Logical sizes, not allocated disk space'},indent=2),encoding='utf-8')
    return out,f'{len(files)} file, {sum(totals.values())/1024**2:.2f} MiB dung lượng logic. Không xóa file.'

def source(root,parent):
    root=Path(root)
    if root.is_file() and root.suffix.lower()=='.zip':
        with tempfile.TemporaryDirectory(prefix='jler_source_') as tmp:
            dest=Path(tmp).resolve()
            with zipfile.ZipFile(root) as archive:
                entries=archive.infolist()
                if len(entries)>20000 or sum(i.file_size for i in entries)>500*1024**2:
                    raise ValueError('ZIP vượt giới hạn 20.000 mục hoặc 500 MiB giải nén')
                for info in entries:
                    name=info.filename.replace('\\','/')
                    parts=name.split('/')
                    if name.startswith('/') or ':' in name or '..' in parts or stat.S_ISLNK(info.external_attr>>16):
                        raise ValueError('ZIP chứa đường dẫn hoặc liên kết không an toàn')
                    target=(dest/name).resolve()
                    if dest not in target.parents and target!=dest:raise ValueError('Đường dẫn ZIP không hợp lệ')
                    if info.is_dir():continue
                    if any(x in {'.git','node_modules','target','dist','build','.venv','venv','__pycache__'} for x in parts):continue
                    target.parent.mkdir(parents=True,exist_ok=True)
                    with archive.open(info) as src, target.open('xb') as dst:shutil.copyfileobj(src,dst)
            out,msg=source(dest,parent)
            (out/'input.txt').write_text('ZIP: '+root.name,encoding='utf-8')
            return out,msg
    if not root.is_dir(): raise ValueError('Chọn thư mục source hoặc ZIP')
    root=Path(root); skip={'.git','node_modules','target','dist','build','.venv','venv','__pycache__','.idea','.gradle'}; extensions={'.java','.kt','.js','.jsx','.ts','.tsx','.py','.cs','.php','.sql','.html','.css','.json','.xml','.yml','.yaml','.md'}; counts=Counter(); lines=Counter(); matches=[]; hashes=defaultdict(list); dependencies=[]; skipped=0; inventory=[]
    for p in walk(root,skip):
        if p.name.startswith('.env') or p.suffix.lower() not in extensions: continue
        try:
            if p.stat().st_size>2*1024*1024: skipped+=1; continue
            raw=p.read_bytes(); s=raw.decode('utf-8-sig',errors='replace'); rel=str(p.relative_to(root)); ext=p.suffix.lower(); counts[ext]+=1; lines[ext]+=len(s.splitlines()); hashes[hashlib.sha256(raw).hexdigest()].append(rel); inventory.append((rel,ext,len(s.splitlines()),len(raw)))
            if p.name in ('pom.xml','package.json','requirements.txt','build.gradle'): dependencies.append(rel)
            for i,line in enumerate(s.splitlines(),1):
                for tag,pattern in [('Spring mapping',r'@(?:Request|Get|Post|Put|Delete|Patch)Mapping\b'),('JPA entity',r'@Entity\b'),('SQL table',r'\bCREATE\s+TABLE\b'),('TODO/FIXME',r'\b(?:TODO|FIXME)\b')]:
                    if re.search(pattern,line,re.I): matches.append((rel,i,tag))
        except OSError: skipped+=1
    out=new_output(parent,'source'); csv_write(out/'languages.csv',['Đuôi','Số file','Số dòng'],[(k,v,lines[k]) for k,v in counts.most_common()]); csv_write(out/'markers.csv',['File','Dòng','Dấu hiệu'],matches); csv_write(out/'duplicate_sources.csv',['SHA256','File'],[(h,p) for h,ps in hashes.items() if len(ps)>1 for p in ps]); (out/'report.json').write_text(json.dumps({'files':sum(counts.values()),'lines':sum(lines.values()),'dependency_manifests':dependencies,'skipped_large_or_unreadable':skipped,'note':'Heuristic markers, not full AST or security audit; no code execution.'},ensure_ascii=False,indent=2),encoding='utf-8')
    csv_write(out/'inventory.csv',['File','Đuôi','Dòng','Bytes'],inventory);csv_write(out/'manifests.csv',['Dependency manifest'],[(v,) for v in dependencies]);csv_write(out/'marker_counts.csv',['Dấu hiệu','Số lần'],Counter(row[2] for row in matches).most_common())
    return out,f'{sum(counts.values())} file source, {sum(lines.values())} dòng, {len(matches)} dấu hiệu cấu trúc.'

def excel(files,parent,remove_duplicates=True):
    from openpyxl import load_workbook,Workbook
    out=new_output(parent,'excel'); total=0; dup=0; warnings=[]; stats=[]
    # Clean each sheet separately to avoid accidental column mapping.
    for i,p in enumerate(files,1):
        src=load_workbook(p,read_only=True,data_only=True); dst=Workbook(write_only=True)
        try:
            for sh in src:
                target=dst.create_sheet(sh.title); seen=set(); header=False; kept=blank=duplicate=0
                for row in sh.iter_rows(values_only=True):
                    if not any(v is not None and str(v).strip() for v in row): blank+=1; continue
                    row=tuple(v.strip() if isinstance(v,str) else v for v in row)
                    key=tuple((type(v).__name__,repr(v)) for v in row)
                    if header and key in seen and remove_duplicates: dup+=1; duplicate+=1; continue
                    header=True; seen.add(key); total+=1; kept+=1
                    # Force string cells to remain literal (including formula-like text).
                    from openpyxl.cell import WriteOnlyCell
                    cells=[]
                    for v in row:
                        c=WriteOnlyCell(target,value=v)
                        if isinstance(v,str): c.data_type='s'
                        cells.append(c)
                    target.append(cells)
                stats.append((Path(p).name,sh.title,kept,blank,duplicate))
                # Export a compact per-sheet summary, not the original formula-bearing cells.
            dst.save(out/f'{i:03}_{Path(p).stem}_clean.xlsx')
        finally: src.close()
    (out/'report.txt').write_text(f'Dòng giữ lại: {total}\nDòng trùng bỏ: {dup}\nChỉ giữ giá trị đã tính, không giữ công thức, ảnh, định dạng, macro.\n',encoding='utf-8')
    csv_write(out/'sheet_stats.csv',['File','Sheet','Giữ','Trống','Trùng'],stats)
    return out,f'{total} dòng giữ lại; bỏ {dup} dòng trùng. Bản gốc không đổi.'
