JLer Toolbox v4.0 – Workspace Upgrade (17 modules)

WINDOWS: Giải nén vào thư mục mới, bấm RUN.cmd. Python 3.12 khuyến nghị;
Python 3.8 grammar đã kiểm tra nhưng runtime 3.8 chưa xác minh. Nếu có .venv
cũ, nên tạo môi trường mới khi đổi phiên bản Python. Không chạy nhiều RUN.cmd cùng lúc.
INSTALL_VOICE.cmd: thư viện microphone tùy chọn. BUILD_EXE.cmd: đóng gói EXE trên Windows.
CHECK_ENV.cmd: kiểm tra môi trường. Không có EXE biên dịch sẵn trong ZIP.

WORKSPACE: Đánh dấu ☆/★ để lưu công cụ yêu thích; lọc Yêu thích, tìm kiếm,
xem Lịch sử. Chỉ ghi tên module, trạng thái, thời điểm (tối đa 200 mục);
không ghi câu trả lời, file nhập, token hay URL. Xóa lịch sử trong giao diện.
Các module xử lý có thanh trạng thái chạy; không sửa file gốc.
Cấu hình và lịch sử ở %USERPROFILE%\.jler_toolbox. Quiz chạy cửa sổ riêng.

17 MODULE – THAY ĐỔI V4
1. Quiz Converter: giữ PDF thông minh; thêm nhận diện trực tiếp màu/in đậm/
   highlight/gạch chân/ký hiệu trong DOCX, nhận diện tiêu đề đề gốc và dòng
   đáp án có mũi tên. Đáp án suy từ định dạng vẫn cần người dùng xác nhận.
   PDF scan cần OCR trước; không đảm bảo mọi bố cục, ảnh vector, nhiều cột.
2. GiaiMaDeKT: xem trước đường dẫn converter tin cậy; vẫn mở EXE riêng,
   không chạy EXE đề thi. Chỉ dùng tài liệu được phép chuyển đổi.
3. PDF Tools: thêm PDF sang TXT và báo cáo thông tin từng trang.
4. Word Formatter: thêm tùy chọn khổ giấy A4, giữ hướng giấy.
5. Excel Cleaner: tùy chọn giữ hoặc loại dòng trùng; vẫn chỉ giữ giá trị.
6. OCR: kiểm tra gói ngôn ngữ Tesseract trước khi xử lý.
7. Source Analyzer: thêm manifests.csv và marker_counts.csv.
8. Database Generator: thêm endpoints.csv; scaffold CRUD MySQL/Spring Boot,
   chưa tạo quan hệ JPA, DTO, xác thực/phân quyền và chưa kiểm tra biên dịch.
9. Documentation Generator: thêm thống kê route theo HTTP method.
10. API Tester: timeout tùy chỉnh 1–60 giây; chỉ dùng API được phép.
11. Project Cleaner: danh mục file đã đưa vào ZIP; không xóa bản gốc.
12. Dev Launcher: xem trước project và chế độ chạy trước khi xác nhận.
13. Video Factory: tùy chỉnh âm lượng nhạc nền 0–100%.
14. Image Studio: thêm BMP, giữ tỷ lệ ảnh; nền trắng khi bỏ alpha.
15. Duplicate Finder: summary.json và chú thích dung lượng logic, không xóa.
16. Disk Analyzer: summary.json với tổng số file, bytes logic, số lỗi.
17. AI Interview: thêm review.md để ôn lại câu hỏi/nhận xét; Ctrl+Enter gửi.
   Giữ chế độ offline và online, microphone theo lượt và đọc câu hỏi.
   STT cần API Groq; TTS dùng hệ điều hành; chưa có hội thoại realtime.

PHỤ THUỘC TÙY CHỌN: FFmpeg (Video), Tesseract và vie/eng (OCR),
Node.js/Maven/Docker (Dev), JLer_GiaiMaDeKT.exe tin cậy (GiaiMaDeKT),
SoundDevice (microphone). Chỉ nhập API key được phép sử dụng; có thể phát
sinh phí. Không đưa thông tin nhạy cảm vào AI. Kiểm tra dữ liệu xuất trước
khi sử dụng; công cụ không xác minh tính đúng kiến thức của đáp án nguồn.

KIỂM THỬ: TEST_RESULTS_V4.txt mô tả phạm vi kiểm thử thực tế. Các file
TEST_RESULTS phiên bản cũ giữ để tham khảo lịch sử. Xem README_V3_3_REFERENCE.txt
và các README_REFERENCE để biết các chức năng đã có. Chưa chạy Windows thật.
