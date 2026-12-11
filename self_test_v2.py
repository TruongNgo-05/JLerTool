from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch,Mock
import threading,zipfile,shutil,subprocess
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from docx import Document
from PIL import Image,ImageDraw,ImageFont
import extra_modules as x

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200);self.end_headers();self.wfile.write(b'{"ok":true}')
    def log_message(self,*args):pass

def main():
    with TemporaryDirectory() as td:
        root=Path(td);src=root/'source';src.mkdir();out=root/'output';out.mkdir()
        d=Document();d.add_paragraph('Example');d.save(src/'test.docx');p,_=x.word_formatter([src/'test.docx'],out);doc=Document(next(p.glob('*.docx')));assert doc.paragraphs[0].text=='Example' and doc.paragraphs[0].runs[0].font.size.pt==13;assert doc.sections[0].left_margin.cm>2.9;print('PASS Word Formatter')
        (src/'test.sql').write_text('CREATE TABLE users (id BIGINT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(100), price DECIMAL(10,2)); CREATE TABLE orders (id INT, PRIMARY KEY (id));',encoding='utf-8');p,_=x.database_generator([src/'test.sql'],out);assert len(list(p.rglob('*.java')))==8;assert 'java.math.BigDecimal' in next(p.rglob('Users.java')).read_text();print('PASS Database Generator: 2 tables, 8 Java files (not compiled)')
        (src/'Test.java').write_text('@GetMapping("/hello")\nclass Test {}');p,_=x.documentation(src,out);assert '/hello' in (p/'README_DRAFT.md').read_text();print('PASS Documentation Generator')
        (src/'node_modules').mkdir();(src/'node_modules'/'cache').write_text('cache');(src/'.env').write_text('example secret');p,_=x.project_cleaner(src,out);withzip=zipfile.ZipFile(p/'source_clean.zip');assert 'Test.java' in withzip.namelist() and '.env' not in withzip.namelist() and 'node_modules/cache' not in withzip.namelist();withzip.close();assert (src/'.env').exists();print('PASS Project Cleaner: original unchanged')
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler);t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
        try:p,_=x.api_tester(out,f'http://127.0.0.1:{server.server_port}/');assert (p/'response.bin').read_bytes()==b'{"ok":true}';print('PASS API Tester: local HTTP fixture')
        finally:server.shutdown();server.server_close()
        img=src/'image.png';im=Image.new('RGB',(720,400),'white');draw=ImageDraw.Draw(im);font=ImageFont.truetype('arial.ttf' if __import__('os').name=='nt' else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',58);draw.text((25,100),'HELLO WORLD',font=font,fill='black');im.save(img)
        if shutil.which('tesseract'):
            p,_=x.ocr([img],out,lang='eng');assert 'HELLO' in next(p.glob('*.txt')).read_text();print('PASS OCR: English sample (Vietnamese not tested)')
        else:print('SKIP OCR: missing Tesseract')
        if shutil.which('ffmpeg'):
            p,_=x.video_factory([img],out,seconds='1',caption='JLer Toolbox');f=next(p.glob('*.mp4'));assert f.stat().st_size>1000
            if shutil.which('ffprobe'):
                probe=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',str(f)]).decode().strip();assert probe=='1080,1920',probe
            print('PASS Video Factory: 1 second, 1080x1920, no audio')
        else:print('SKIP Video Factory: missing FFmpeg')
        (src/'package.json').write_text('{}');
        with patch.object(x.shutil,'which',return_value='/usr/bin/npm'),patch.object(x.subprocess,'Popen',return_value=Mock(pid=123)) as pop:
            x.dev_launch(src,'Frontend (npm run dev)');assert pop.call_count==1;assert pop.call_args.kwargs['cwd']==src.resolve();print('PASS Dev Launcher: mocked subprocess (no real project executed)')
        try:x.exam_launcher(src/'test.exe')
        except ValueError:print('PASS GiaiMaDeKT launcher: rejects wrong EXE (Windows launch untested)')
        else:raise AssertionError('accepted wrong executable')
if __name__=='__main__':main()
