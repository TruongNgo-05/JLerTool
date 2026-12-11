from pathlib import Path
from tempfile import TemporaryDirectory
import json,shutil
from converter import Converter
import modules as m
from docx import Document
from openpyxl import Workbook,load_workbook
from PIL import Image
import fitz

def main():
    with TemporaryDirectory() as tmp:
        root=Path(tmp); inp=root/'input';inp.mkdir();out=root/'output';out.mkdir()
        img=inp/'sample.png';Image.new('RGB',(100,50),'white').save(img)
        text='Câu 1: What is 2 + 2?\nA. 1\nB. 4\nC. 5\nD. 7\nĐáp án: B\n'
        doc=Document()
        for line in text.splitlines():doc.add_paragraph(line)
        doc.add_paragraph('Câu 2: Identify the sample image');doc.add_picture(str(img))
        for line in ['A. White','B. Blue','C. Green','D. Black','Đáp án: A']:doc.add_paragraph(line)
        doc.save(inp/'sample.docx')
        (inp/'duplicate.txt').write_text(text+'Câu 3: Missing option\nA. One\nB. Two\n',encoding='utf-8')
        wb=Workbook();ws=wb.active;ws.append(['Question','A','B','C','D','Answer']);ws.append(['What is 3+3?', '1','6','4','2','B']);ws.append(['What is 3+3?', '1','6','4','2','B']);wb.save(inp/'sample.xlsx')
        with fitz.open() as p:
            page=p.new_page();page.insert_text((40,40),'Question 1: Choose the letter A\nA. Alpha\nB. Beta\nC. Charlie\nD. Delta\nAnswer: A',fontsize=11);p.new_page().insert_image(fitz.Rect(20,20,120,70),filename=str(img));p.save(inp/'sample.pdf')
        engine=Converter();
        for name in ['sample.docx','duplicate.txt','sample.xlsx','sample.pdf']:engine.load(inp/name)
        result,good,bad=engine.export(out,'Sample','sample','cntt'); data=json.loads((result/'sample.json').read_text()); assert good==4 and bad==3,(good,bad,[(q.q,q.issues()) for q in engine.questions]);assert data['questions'][0]['a']==1;assert any('image' in q for q in data['questions']);assert list((result/'image'/'sample').iterdir());print('PASS quiz: DOCX, PDF, XLSX, TXT; duplicate, missing answer, image, export JSON/JS/TXT',good,bad)
        for mode,expected in [('Gộp PDF',1),('Tách từng trang',2),('Trích ảnh nhúng',1)]:
            p,_=m.pdf_tools([inp/'sample.pdf'],out,mode);assert len([f for f in p.rglob('*') if f.is_file()])==expected;print('PASS PDF',mode)
        p,_=m.images([img],out,'JPEG',40);im=Image.open(next(p.glob('*.jpg')));assert im.size==(40,20);print('PASS Image Studio')
        shutil.copyfile(img,inp/'copy.png');p,_=m.duplicate_files(inp,out);assert 'copy.png' in (p/'duplicates.csv').read_text(encoding='utf-8-sig');print('PASS Duplicate Finder')
        p,_=m.disk(inp,out);assert (p/'largest_files.csv').exists();print('PASS Disk Analyzer')
        (inp/'Example.java').write_text('@Entity\n@GetMapping("/hello")\nclass Example {}');p,_=m.source(inp,out);assert 'Spring mapping' in (p/'markers.csv').read_text(encoding='utf-8-sig');print('PASS Source Analyzer')
        p,_=m.excel([inp/'sample.xlsx'],out); w=load_workbook(next(p.glob('*.xlsx')));assert len(list(w.active.values))==2;w.close();print('PASS Excel Cleaner')
if __name__=='__main__':main()
