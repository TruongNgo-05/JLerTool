JLER TOOLBOX v1.0 — Windows / Python 3.10+
==================================================
1. Giải nén ZIP vào thư mục riêng. Cài Python 3.10+ từ python.org nếu chưa có.
2. Bấm RUN.cmd. Lần đầu cần Internet để tải thư viện vào .venv riêng.
3. Chọn module trên trang chủ. Chọn file/thư mục hoặc kéo thả nếu TkinterDnD hoạt động.
4. Chọn thư mục xuất, bấm XỬ LÝ. File gốc được giữ nguyên.
5. Muốn đóng gói ứng dụng: chạy BUILD_EXE.cmd sau khi RUN.cmd đã cài thư viện.
   Output: dist\JLer_Toolbox\JLer_Toolbox.exe. Giữ nguyên cả thư mục dist này.
   Bản ZIP này là source code; chưa có EXE đã biên dịch sẵn.
6. Kiểm thử: .venv\Scripts\python.exe self_test.py

MODULES
- Quiz Converter: DOCX/PDF có lớp chữ/XLSX/XLSM/TXT UTF-8. Nhập nhiều file, xem trước,
  chỉnh câu, đáp án A-D, xem và thêm ảnh, tìm câu trùng, xuất JSON/JS/TXT, ảnh, báo cáo.
  Excel khuyến nghị cột Question,A,B,C,D,Answer (hoặc Câu hỏi, A,B,C,D,Đáp án).
  TXT/Word khuyến nghị Câu 1: ... rồi A. ... B. ... C. ... D. ... và Đáp án: B.
  Đáp án được lấy từ nguồn có ký hiệu rõ hoặc do người dùng xác nhận, không tự suy đoán.
  Ảnh ghép theo vị trí gần câu; cần kiểm tra thứ tự, đặc biệt với PDF nhiều cột.
  Câu chưa hợp lệ, trùng, mâu thuẫn nằm trong can_kiem_tra.json/csv, không đưa vào bộ đề chính.
  Chỉ hỗ trợ 4 lựa chọn và tối đa 1 ảnh trong cấu trúc xuất JLer. Không OCR, không DOC/XLS cũ,
  không đọc EXE. Mẫu schema: id,majorId,title,description,questions:[{q,o,a,image?}]; a là chỉ số 0-3.
  quizCatalog_entry.json là metadata mẫu, cần đối chiếu source thực tế trước khi tích hợp.
  Chỉ nhập các tài liệu được quyền sử dụng. Không tự xác minh kiến thức/đáp án.
- PDF Tools: gộp, tách từng trang, trích ảnh raster nhúng (không phải mọi hình vector).
- Excel Cleaner: giữ giá trị đã tính, bỏ dòng trống/trùng, trim chuỗi; mỗi sheet độc lập.
  Không bảo toàn công thức, định dạng, macro, ảnh, ô gộp; kết quả là file mới.
- Source Analyzer: thống kê file/dòng theo đuôi, tìm file giống hệt, dấu hiệu Spring Mapping,
  JPA Entity, SQL CREATE TABLE, TODO/FIXME; bỏ qua thư mục build và cache thông thường.
  Chọn thư mục source đã giải nén. Phân tích regex, không thực thi source, không kiểm toán bảo mật.
- Image Studio: đổi PNG/JPEG/WEBP, giảm kích thước giữ tỷ lệ. Chỉ xử lý frame đầu của ảnh động.
- Duplicate Finder: dò SHA256, chỉ xuất báo cáo CSV, không xóa file.
- Disk Analyzer: báo cáo kích thước logic theo thư mục con và 100 file lớn, không xóa file.

CẤU TRÚC
app.py: Trang chủ và giao diện các module thông dụng
modules.py: Hàm xử lý 6 tiện ích
quiz_app.py: Giao diện Quiz Converter (cửa sổ riêng, cùng ứng dụng khi đóng gói)
converter.py: Bộ phân tích và xuất câu hỏi
self_test.py: Kiểm thử tạo dữ liệu mẫu trong thư mục tạm

GIỚI HẠN
Đã chạy kiểm thử chức năng bằng Python trên Linux. Chưa chạy GUI/BUILD_EXE.cmd trên Windows.
Phiên bản 1.0 chưa tích hợp GiaiMaDeKT EXE, Video Factory, Word Formatter, Database Generator,
API Tester, OCR và các module mở rộng khác. Không bao gồm binary của chương trình bên thứ ba.
