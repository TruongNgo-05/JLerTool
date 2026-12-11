JLer Toolbox v3.0 — Full 16 modules
====================================
Windows 10/11, source Python/Tkinter. Dùng Python 3.12 (khuyến nghị). Cú pháp đã kiểm tra theo grammar 3.8; không cam kết tương thích runtime 3.8 hoặc hệ điều hành Windows khi chưa test thực tế.

CHẠY
1. Giải nén ZIP vào thư mục mới. Không chạy từ bên trong ZIP.
2. Nếu máy đã dùng v2.1, có thể sao chép thư mục .venv từ bản cũ vào bản mới để tái sử dụng thư viện; không cần nếu muốn môi trường sạch. Venv có thể không di chuyển được giữa các đường dẫn: nếu lỗi, đổi tên .venv thành .venv_old và chạy lại RUN.cmd.
3. Mở RUN.cmd. Lần đầu cần internet cài requirements. RUN.cmd kiểm tra import core thay vì chỉ dựa vào marker. Lỗi được hiển thị trong cửa sổ CMD.
4. CHECK_ENV.cmd kiểm tra Python và lệnh ngoài. Trong ứng dụng có Cài đặt / Môi trường và thư mục xuất mặc định.
5. BUILD_EXE.cmd tạo dist\JLer_Toolbox\JLer_Toolbox.exe bằng PyInstaller. Chưa build trên Windows. Di chuyển cả thư mục dist\JLer_Toolbox.

MODULE / THAY ĐỔI v3.0
01 Quiz Converter: nhập DOCX/PDF/XLSX/XLSM/TXT/CSV/JSON. CSV cột question,A,B,C,D,answer (A-D); JSON theo q/o/a (a = index 0-based). JSON có ảnh yêu cầu gắn lại thủ công; không tải URL. Bỏ trùng hoàn toàn có xác nhận, xuất JSON/JS/TXT và images.zip, lần xuất sau tạo thư mục mới. Không đoán đáp án; cảnh báo câu chưa hợp lệ, giữ riêng review. Không OCR tự động, không hỗ trợ DOC/XLS cũ. Chỉ nhập tài liệu có quyền sử dụng.
02 PDF Tools: thêm nén không mất dữ liệu bằng deflate/garbage, xuất PNG từng trang 120 DPI. Nén không đảm bảo file nhỏ hơn. Giữ gộp/tách/trích ảnh.
03 Excel Cleaner: thêm sheet_stats.csv; chỉ xuất giá trị đã tính, không giữ công thức/format/macro.
04 Source Analyzer: nhận thư mục hoặc ZIP, inventory.csv, thống kê marker và duplicate source. ZIP tối đa 20.000 mục và 500 MiB tổng dung lượng giải nén, từ chối path traversal/symlink; không chạy code. Không phải AST/security audit.
05 Image Studio: chỉnh quality JPEG/WEBP, resize, báo cáo images.csv. Không giữ animation.
06 Duplicate Finder: groups.csv gồm số bản và dung lượng dư logic. Không xóa file.
07 Disk Analyzer: báo cáo extensions.csv và top file. Không xóa file.
08 GiaiMaDeKT: nhớ đường dẫn JLer_GiaiMaDeKT.exe đã chọn, báo PID khi mở. Đây là launcher riêng, không phải engine mới. Cần bản đã biên dịch tin cậy; không chạy EXE đề thi. Chỉ xử lý đề được phép.
09 Word Formatter: tùy chỉnh font, size, lề, giãn dòng; chỉ DOCX, không tạo bìa/mục lục. Không sửa file gốc.
10 Database Generator: nullable theo NOT NULL/PK, schema.csv; scaffold 4 lớp Spring Boot 3 Java 17 từ tập con SQL MySQL, khóa chính đơn. Chưa sinh DTO, quan hệ, security, validation hoặc kiểm tra Java compile; không triển khai công khai nguyên trạng.
11 Documentation Generator: README nháp, tree.txt (tối đa 500 file), api_routes.csv (đường dẫn tương đối nhận diện heuristic). Không xác minh nghiệp vụ hoặc ERD đầy đủ.
12 API Tester: response.json nếu JSON hợp lệ, metrics.json (elapsed_ms, HTTP status, bytes), giới hạn 1 MiB, không tự theo redirect. Chỉ truy cập API được phép. Không lưu request header/token, nhưng response có thể chứa dữ liệu nhạy cảm.
13 Project Cleaner: bỏ qua thư mục cache ngay khi duyệt, summary.csv, ZIP sạch không xóa source. Chọn output bên ngoài project. Kiểm tra bí mật còn sót trước khi chia sẻ.
14 Video Factory: 1080x1920 hoặc 720x1280, caption và nhạc dùng chung, FFmpeg có libx264. Không có lịch đăng, không AI. Chỉ dùng media được phép.
15 OCR: tùy chọn DPI PDF 100–400, tìm Tesseract trong Program Files trên Windows hoặc PATH, cần language data vie/eng. Chất lượng phải đối chiếu.
16 Dev Launcher: hỗ trợ Maven Wrapper nếu có, giữ npm/Docker Compose. Chỉ chạy project tin cậy sau xác nhận; Ctrl+C trong terminal để dừng. Không tự cài dependencies.

KIỂM THỬ
Chạy python self_test.py, python self_test_v2.py, python self_test_v3.py trong môi trường đã cài thư viện. TEST_RESULTS_V3.txt chứa kết quả thật từ Python 3.13/Linux. 14 bộ xử lý có kiểm thử mẫu; Dev Launcher dùng mock; GiaiMaDeKT kiểm tra từ chối EXE không hợp lệ, chưa chạy Windows. GUI smoke test mở 15 màn hình + Quiz UI qua Linux Tk; kéo thả chưa kiểm thử (thiếu tkinterdnd2 trong môi trường thử). FFmpeg xuất cả hai độ phân giải, OCR tiếng Anh đã test. Python 3.8 chỉ parse grammar, chưa chạy runtime. Không có file EXE biên dịch sẵn.
