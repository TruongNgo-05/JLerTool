from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json, csv
import fitz
from docx import Document
from docx.shared import RGBColor
from docx.enum.text import WD_COLOR_INDEX
from openpyxl import Workbook,load_workbook
from PIL import Image
from converter import Converter
from interview_engine import Interview
import modules as m,extra_modules as x,workspace

with TemporaryDirectory() as td:
    r=Path(td);o=r/'out';s=r/'src';s.mkdir()
    for kind in ('color','bold','highlight','underline','label','conflict','plain'):
        doc=Document();doc.add_paragraph('Câu 1 (Đề gốc Câu 3): Test?')
        for letter in 'ABCD':
            p=doc.add_paragraph();label=p.add_run(letter+'. ');text=p.add_run('Example '+letter)
            if letter=='C':
                if kind in ('color','conflict'):label.font.color.rgb=text.font.color.rgb=RGBColor(0,128,0)
                if kind=='label':label.font.color.rgb=RGBColor(255,0,0)
                if kind=='bold':label.bold=text.bold=True
                if kind=='highlight':text.font.highlight_color=WD_COLOR_INDEX.YELLOW;label.font.highlight_color=WD_COLOR_INDEX.YELLOW
                if kind=='underline':text.underline=label.underline=True
        if kind=='conflict':doc.add_paragraph('➔ ĐÁP ÁN ĐÚNG: B. Example B')
        p=s/(kind+'.docx');doc.save(p);c=Converter();assert c.load(p)==1
        q=c.questions[0];assert q.answer=={'plain':None,'conflict':'B'}.get(kind,'C'),(kind,q.answer,q.notes)
        if kind not in ('plain','conflict'):assert any('suy từ định dạng' in n for n in q.notes)
        if kind=='conflict':assert any('mâu thuẫn' in n for n in q.notes)
    print('PASS Word quiz styles: color, bold, highlight, underline, label, conflict, plain')
    with fitz.open() as d:p=d.new_page();p.insert_text((30,40),'Hello');d.save(s/'sample.pdf')
    for mode,pattern in [('PDF sang TXT','text.txt'),('Thông tin PDF','pages.csv')]:
        d,_=m.pdf_tools([s/'sample.pdf'],o,mode);assert list(d.rglob(pattern))
    print('PASS PDF TXT and page metadata')
    w=Workbook();w.active.append(['A']);w.active.append(['A']);w.save(s/'a.xlsx')
    for dedup,n in [(True,1),(False,2)]:
        d,_=m.excel([s/'a.xlsx'],o,dedup);a=load_workbook(next(d.glob('*.xlsx')));assert len(list(a.active.values))==n;a.close()
    print('PASS Excel keep/remove duplicates')
    Image.new('RGBA',(100,50),(0,255,0,100)).save(s/'a.png');d,_=m.images([s/'a.png'],o,'BMP',30);assert Image.open(next(d.glob('*.bmp'))).size==(30,15);print('PASS BMP')
    d,_=x.word_formatter([s/'plain.docx'],o,paper='A4');assert abs(Document(next(d.glob('*.docx'))).sections[0].page_width.cm-21)<.01;print('PASS A4 formatting')
    (s/'A.java').write_text('@GetMapping("/hello")\nclass A{}');(s/'pom.xml').write_text('<project/>');(s/'a.sql').write_text('CREATE TABLE test(id INT PRIMARY KEY);')
    d,_=m.source(s,o);assert (d/'manifests.csv').exists() and (d/'marker_counts.csv').exists()
    d,_=m.disk(s,o);assert json.loads((d/'summary.json').read_text())['file_count']>0
    d,_=m.duplicate_files(s,o);assert (d/'README.txt').exists()
    d,_=x.database_generator([s/'a.sql'],o);assert '/api/test/{id}' in (d/'endpoints.csv').read_text()
    d,_=x.documentation(s,o);assert 'GET' in (d/'route_counts.csv').read_text()
    d,_=x.project_cleaner(s,o);assert 'A.java' in (d/'included.csv').read_text()
    print('PASS Source, Disk, Duplicate, Database, Documentation and Cleaner reports')
    i=Interview('Java Backend','Intern',5);i.accept('Example',*i.offline_result('Example'),'Offline');d=i.export(o);assert (d/'review.md').exists();print('PASS interview review export')
    with patch.object(workspace,'HOME',r/'history'):
        workspace.record('quiz','Đã mở');assert workspace.history()[0]['tool']=='quiz';workspace.clear();assert not workspace.history()
    print('PASS workspace activity and clear')
