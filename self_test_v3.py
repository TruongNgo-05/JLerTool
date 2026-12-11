from pathlib import Path
from tempfile import TemporaryDirectory
import csv,json,zipfile,shutil,subprocess,ast,threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from unittest.mock import patch,Mock
import fitz
from PIL import Image
from docx import Document
from openpyxl import Workbook
from converter import Converter
import modules as m,extra_modules as x

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(b'{"ok":true}')
    def log_message(self,*args):pass

def main():
    with TemporaryDirectory() as td:
        r=Path(td);s=r/'src';s.mkdir();o=r/'out';o.mkdir()
        (s/'q.csv').write_text('question,A,B,C,D,answer\nExample,1,2,3,4,A\n',encoding='utf-8')
        (s/'q.json').write_text(json.dumps({'questions':[{'q':'Another','o':['a','b','c','d'],'a':2}]}))
        c=Converter();assert c.load(s/'q.csv')==1 and c.load(s/'q.json')==1
        for i in range(2):
            d,n,rev=c.export(o,'Test','test');assert n==2 and rev==0 and (d/'images.zip').is_file()
        print('PASS Quiz: CSV/JSON import, repeat export, images ZIP')
        with fitz.open() as pdf:pdf.new_page();pdf.save(s/'t.pdf')
        for mode,ext in [('Nén PDF','*.pdf'),('PDF sang PNG','*.png')]:
            d,_=m.pdf_tools([s/'t.pdf'],o,mode);assert list(d.rglob(ext))
        print('PASS PDF: compression and render')
        w=Workbook();w.active.append(['A']);w.active.append(['A']);w.active.append([None]);w.save(s/'t.xlsx');d,_=m.excel([s/'t.xlsx'],o);assert (d/'sheet_stats.csv').is_file();print('PASS Excel sheet statistics')
        Image.new('RGB',(100,100),'red').save(s/'img.png');d,_=m.images([s/'img.png'],o,'JPEG',50,60);assert Image.open(next(d.glob('*.jpg'))).size==(50,50) and (d/'images.csv').is_file();print('PASS Image quality and report')
        (s/'a.txt').write_text('duplicate');(s/'b.txt').write_text('duplicate');d,_=m.duplicate_files(s,o);assert '9' in (d/'groups.csv').read_text();print('PASS Duplicate group size')
        d,_=m.disk(s,o);assert (d/'extensions.csv').is_file();print('PASS Disk extension report')
        (s/'App.java').write_text('@GetMapping("/hello")\nclass App {}');z=r/'project.zip'
        with zipfile.ZipFile(z,'w') as f:f.write(s/'App.java','src/App.java')
        d,_=m.source(z,o);assert 'App.java' in (d/'inventory.csv').read_text();print('PASS Source ZIP & inventory')
        with zipfile.ZipFile(z,'w') as f:f.writestr('../escape.txt','bad')
        try:m.source(z,o)
        except ValueError:pass
        else:raise AssertionError('unsafe archive accepted')
        print('PASS Source ZIP traversal rejection')
        doc=Document();doc.add_paragraph('Hello');doc.save(s/'t.docx');d,_=x.word_formatter([s/'t.docx'],o,spacing='2',left='4');doc=Document(next(d.glob('*.docx')));assert abs(doc.sections[0].left_margin.cm-4)<.01 and doc.paragraphs[0].paragraph_format.line_spacing==2;print('PASS Word custom formatting')
        (s/'t.sql').write_text('CREATE TABLE users(id INT PRIMARY KEY, name VARCHAR(20) NOT NULL);');d,_=x.database_generator([s/'t.sql'],o);assert 'nullable=false' in next(d.rglob('Users.java')).read_text() and (d/'schema.csv').is_file();print('PASS Database nullable/schema report')
        d,_=x.documentation(s,o);assert (d/'tree.txt').is_file() and '/hello' in (d/'api_routes.csv').read_text();print('PASS Docs tree and routes')
        d,_=x.project_cleaner(s,o);assert (d/'summary.csv').is_file();print('PASS Cleaner summary')
        srv=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=srv.serve_forever,daemon=True).start()
        try:
            d,_=x.api_tester(o,f'http://127.0.0.1:{srv.server_port}/');assert json.loads((d/'response.json').read_text())['ok'] and json.loads((d/'metrics.json').read_text())['status']==200
        finally:srv.shutdown();srv.server_close()
        print('PASS API pretty JSON & metrics')
        if shutil.which('ffmpeg') and shutil.which('ffprobe'):
            d,_=x.video_factory([s/'img.png'],o,seconds='1',resolution='720x1280');f=next(d.glob('*.mp4'));probe=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',str(f)]).decode().strip();assert probe=='720,1280',probe;print('PASS Video 720x1280')
        else:print('SKIP Video 720x1280')
        if shutil.which('tesseract'):
            d,_=x.ocr([s/'t.pdf'],o,lang='eng',dpi='120');assert list(d.glob('*.txt'));print('PASS OCR custom PDF DPI')
        else:print('SKIP OCR')
        (s/'pom.xml').write_text('<project/>');wrapper=s/'mvnw';wrapper.write_text('#!/bin/sh\n');wrapper.chmod(0o755)
        with patch.object(x.subprocess,'Popen',return_value=Mock(pid=1)) as pop:
            x.dev_launch(s,'Backend (Maven spring-boot:run)');assert pop.call_args.args[0][0]==str(wrapper)
        print('PASS Dev Maven wrapper (mock)')
        # Windows EXE execution is deliberately not attempted here.
        for file in Path(__file__).parent.glob('*.py'):ast.parse(file.read_text(),feature_version=(3,8))
        print('PASS Python 3.8 grammar; actual runtime not tested')
if __name__=='__main__':main()
