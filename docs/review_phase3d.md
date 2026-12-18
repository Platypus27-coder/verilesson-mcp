# Phase 3D · Bài Vật lý, Hóa học và Sinh học

Thư viện có **58 mục**, trong đó **27 mục tạo được bài dạy**. Có 17 bài Toán, bốn bài Vật lý, ba bài Hóa học và ba bài Sinh học. Chọn **Knowledge library → Has lesson**, lọc môn và chọn **Set up lesson**. Chín bài mới dùng **Sample lesson** ngoại tuyến, hỗ trợ 40–60 phút và ba trình độ.

| Môn | Bài mới | Quiz kiểm tra |
|---|---|---|
| Vật lý | Hợp lực và định luật II Newton | Dấu của hợp lực, F = ma, gia tốc một chiều |
| Vật lý | Tần số, bước sóng và tốc độ truyền sóng | v = fλ, chu kỳ, đổi ẩn trong công thức |
| Vật lý | Mạch điện một chiều | Dòng qua điện trở lý tưởng, điện trở nối tiếp và song song |
| Hóa học | Cấu tạo nguyên tử, đồng vị và ion | Số neutron, số electron theo điện tích, khối lượng trung bình theo độ phổ biến |
| Hóa học | Mol và phương trình hóa học | Đổi giữa khối lượng và mol, đọc tỉ lệ hệ số từ phương trình cho sẵn |
| Hóa học | Nồng độ và pha loãng | Chuyển đổi mmol và mL, tính lượng chất tan và nồng độ cuối |
| Sinh học | Di truyền Mendel ở đậu Hà Lan | Tỉ lệ dị hợp, kiểu hình trội và lặn trong mô hình một locus |
| Sinh học | Quang hợp và số liệu ánh sáng | Tốc độ O₂ thuần, chênh lệch và tỉ số từ số liệu mô phỏng |
| Sinh học | Truyền năng lượng trong chuỗi thức ăn | Tính hiệu suất và năng lượng qua một hoặc hai bậc dinh dưỡng |

## Nguồn và giới hạn mô hình

- **Vật lý.** Đối chiếu các mục chuyển động, định luật Newton, sóng và mạch điện với PDF trang 35, 36, 44, 51–52. Bài chuyển động đã được cập nhật từ nguồn Combined Science sang tài liệu Vật lý riêng. Tạo lại bài nếu đang dùng tệp chuyển động từ Phase 3B hoặc 3C. [Physics Curriculum and Assessment Guide](https://www.edb.gov.hk/attachment/en/curriculum-development/kla/science-edu/Phy_C_and_A_Guide_updated_e_20151126.pdf)
- **Hóa học.** Đối chiếu cấu tạo nguyên tử, khối lượng phản ứng và nồng độ với PDF trang 29, 36 và 41. Các bài là bài tính lý thuyết với giả định được ghi trong giáo án. [Chemistry Curriculum and Assessment Guide](https://www.edb.gov.hk/attachment/en/curriculum-development/kla/science-edu/Chem_C_and_A_Guide_updated_Eng_22082018.pdf)
- **Sinh học.** Đối chiếu quang hợp, di truyền cơ bản và hệ sinh thái với PDF trang 30, 35 và 44. Dữ liệu quang hợp là mô phỏng. Đo O₂ thuần cho một chỉ dấu gián tiếp. Tỉ lệ di truyền và hiệu suất truyền năng lượng chỉ áp dụng theo giả định của từng câu. [Biology Curriculum and Assessment Guide](https://www.edb.gov.hk/attachment/en/curriculum-development/kla/science-edu/Bio_C_and_A_Guide_updated_e_20151126.pdf)

Kho lưu mã băm của ba PDF, metadata trang và phần diễn giải ngắn. Các mục khoa học hiển thị tên mục trong tài liệu. Học liệu phát hành ở trạng thái **DRAFT_WITH_WARNINGS** để giáo viên xem ngữ cảnh lớp, giải thích và độ phù hợp của câu hỏi.

## Kiểm tra kỹ thuật và sư phạm

- Các bài mới có một ví dụ, ba câu chẩn đoán trắc nghiệm, ba bài phân tầng, diễn giải các lỗi thường gặp, công cụ khám phá và PowerPoint chỉnh sửa được. Bộ chấm tính lại đáp án từ dữ kiện, chặn số ngoài miền và đối chiếu mỗi lựa chọn trắc nghiệm để chỉ có một đáp án hợp lệ.
- Các câu định lượng chấm giá trị theo đơn vị ghi trong đề. Giáo viên xem lời giải và có thể yêu cầu học sinh giải thích bước làm. Minh họa Sinh học lưu rõ giả định của dữ liệu và mô hình.
- Luồng xuất dùng cùng bốn MCP. Bước kiểm tra bảng nguồn dùng ID theo chủ đề để tránh trùng tên mục giữa các môn. Live AI của Toán tiếp tục dùng cấu hình Phase 3C.

## Chạy lại

Pytest đạt **185/185** trong Conda. Ma trận qua đủ bốn MCP đạt **27/27** bài, gồm 81 lượt chấm lựa chọn trong chín bài mới. Hai bản ghi Toán cũ phát lại với 0 lượt gọi AI. Trên Studio, mình kiểm tra hợp lực −3 N, nồng độ cuối 0,5 mol/dm³ và tỉ lệ kiểu hình 3/4. Cả ba bài hiển thị đúng tài liệu và trang của môn. Năm tệp tải của bài Sinh học được đối chiếu với báo cáo, và PowerPoint mở lại được với 12 slide.

Trong Conda `verilesson`, chạy `python -m pytest -q` và `python -m docs.review_phase3b`. Script ma trận đọc danh mục hiện tại và kiểm tra bài, đáp án, bản đồ chương trình, hình và slide cho từng chủ đề. Dùng `node --check studio/studio.js` để kiểm tra cú pháp giao diện.
