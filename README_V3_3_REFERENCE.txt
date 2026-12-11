JLer Toolbox v3.3 – Smart PDF Converter

PDF: nhận diện dòng đáp án có mũi tên, màu chữ (kể cả ký hiệu), in đậm, highlight annotation/nền màu và gạch chân annotation, câu qua nhiều trang, ảnh nhúng, mã nguồn đánh số. Đáp án chỉ suy từ định dạng được đánh dấu cần đối chiếu; lọc “Đáp án từ định dạng”, mở chỉnh sửa và xác nhận sau khi so với tài liệu. Không tự giải đáp án. Không cam kết mọi bố cục: PDF scan cần OCR, bảng/cột phức tạp và ảnh vector cần kiểm tra.

JLer Toolbox v3.1 — 17 module
================================
Giữ nguyên 16 module của v3.0; thêm AI Interview 1:1 (danh mục Nghề nghiệp).

CHẠY TRÊN WINDOWS
1. Giải nén vào thư mục riêng; có thể dùng Python 3.12 (khuyến nghị).
2. Chạy RUN.cmd. Lần đầu cài các thư viện; module mới không cần thư viện bên ngoài.
3. Chọn AI Interview 1:1. BUILD_EXE.cmd dùng để đóng gói trên Windows.

OFFLINE (mặc định)
- Chọn Java Backend, Full Stack React / Spring Boot, IT Intern / Vibe Coding hoặc SQL / Database.
- Chọn số lượt 5, 8, 10 hoặc 15. Có 10 câu chính và 10 câu hỏi sâu mẫu mỗi nhóm.
- Nhập câu trả lời, bấm gửi để xem gợi ý tự đối chiếu và câu tiếp theo.
- Offline là bộ câu hỏi cố định, không phải AI chấm nội dung; lựa chọn mức độ chỉ ảnh hưởng online.

AI ONLINE (tùy chọn)
- Chọn OpenAI, Groq hoặc OpenRouter. Nhập model ID đang được tài khoản của bạn hỗ trợ và API key của bạn.
- Đồng ý gửi câu hỏi/câu trả lời tới nhà cung cấp. API có thể tính phí, cần mạng.
- Không nhập mật khẩu, token, thông tin cá nhân hoặc dữ liệu dự án mật vào nội dung phỏng vấn.
- Key chỉ dùng trong bộ nhớ, không lưu vào settings, báo cáo hay prompt. Nhà cung cấp nhận câu hỏi, câu trả lời và tối đa 6 lượt gần nhất để hỏi sâu. Không chuyển hướng HTTP tự động.
- AI nhận xét từng lượt, đặt câu hỏi tiếp theo và được yêu cầu tổng kết khi trả lời lượt cuối. Kết quả chỉ để ôn tập, có thể sai.
- Nếu API lỗi, thử lại hoặc chuyển offline. Bỏ qua câu hỏi dùng bộ câu hỏi mẫu. Kết thúc sớm vẫn xuất được các lượt đã ghi.
- Xuất báo cáo TXT + JSON theo yêu cầu. Không tự lưu nội dung, thoát module sẽ mất phiên chưa xuất. Chưa hỗ trợ mic hoặc giọng nói.

KIỂM THỬ
Xem TEST_RESULTS_V3_1.txt. Kiểm tra offline, mock API, GUI Linux và chạy lại bộ kiểm thử v3.0 đã đạt. Chưa gọi API thực, chưa kiểm tra Windows, Python 3.8 runtime hoặc đóng gói EXE. Cần model ID/API key hợp lệ cho AI online.
Các hướng dẫn 16 module cũ xem README_V3_REFERENCE.txt.

=== JLer Toolbox v3.2 — Voice Studio ===
Giữ nguyên 17 module của v3.1. Dashboard mới với sidebar, tìm kiếm, thẻ công cụ; theme chung cho tất cả màn hình và Quiz Converter. Phòng Interview mới có tiến độ, chat, điều khiển giọng nói.
1. Giải nén ZIP mới, chạy RUN.cmd (khuyến nghị Python 3.12, tối thiểu 3.8 theo kiểm tra cú pháp).
2. Đóng Toolbox, chạy INSTALL_VOICE.cmd để cài sounddevice cho microphone. Mở RUN.cmd lại.
3. Chọn AI Interview 1:1. Chế độ Offline chỉ dùng câu hỏi mẫu. AI online: chọn Cấu hình AI online, nhà cung cấp, model ID, API key và xác nhận gửi nội dung luyện tập.
4. Chọn Cấu hình microphone, nhập Groq API key, ngôn ngữ vi (hoặc en/auto), model whisper-large-v3-turbo hoặc whisper-large-v3. Có thể dùng cùng key Groq với AI chat nếu đã nhập. Dịch vụ có thể tính phí; cần tài khoản được phép sử dụng.
5. Bật Tự đọc câu hỏi, tùy chọn Đọc cả nhận xét. Windows đọc bằng System.Speech/PowerShell và giọng SAPI cài trên máy; ưu tiên giọng vi nếu có. Nếu không có tiếng Việt tương thích SAPI, giọng mặc định có thể phát âm tiếng Việt không tốt. Linux cần espeak/espeak-ng; môi trường khác chưa kiểm thử. Không cần API để đọc câu hỏi.
6. Bắt đầu phỏng vấn, bấm Ghi âm, nói tối đa 60 giây, bấm Dừng đọc / ghi âm, xác nhận gửi âm thanh tới Groq. Chọn Không để hủy. Sửa văn bản nhận dạng rồi gửi. Không ghi âm liên tục hoặc tự gửi câu trả lời. Tùy chọn Đọc câu hỏi để nghe lại.
7. Xuất báo cáo TXT/JSON, không chứa audio/key. Audio giữ trong bộ nhớ trong lúc xử lý; không lưu file ghi âm. Nội dung nhận dạng và chat được dịch vụ xử lý theo chính sách riêng; không nói thông tin cá nhân, thông tin bí mật. Chỉ dùng dịch vụ được phép sử dụng.
8. BUILD_EXE.cmd cài cả sounddevice và đóng gói EXE trên Windows. Chưa kiểm thử đóng gói trên Windows. Giữ thư mục dist đầy đủ.

Kiểm thử: self_test_voice.py (mô phỏng microphone, HTTP và TTS), self_test_voice_ui.py (GUI mô phỏng luồng giọng nói), self_test_interview.py và self_test_interview_ui.py, self_test_v3.py. Xem TEST_RESULTS_V3_2.txt. Không có kiểm thử microphone vật lý, API thật hay giọng Windows. Không phải voice streaming thời gian thực.
Groq Speech-to-Text: https://console.groq.com/docs/speech-to-text
