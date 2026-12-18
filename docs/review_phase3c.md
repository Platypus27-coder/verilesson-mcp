# Phase 3C · Bài Toán và Live AI

## Phạm vi

Studio có 18 chủ đề tạo bài, gồm 17 chủ đề Toán và một chủ đề Vật lý. Thư viện vẫn có 57 chủ đề vì tám mục Toán được nâng từ tra cứu sang bài dạy. Mỗi bài có giáo án 40–60 phút, một ví dụ, ba bài theo mức, ba câu chẩn đoán, công cụ khám phá và PowerPoint chỉnh sửa được.

| Bài Toán bổ sung | Nội dung đánh giá được | Mục chương trình Hong Kong |
|---|---|---|
| Hàm số và đồ thị bậc hai | Tính giá trị hàm, trục đối xứng và cực trị của parabol | LO 2.2–2.4 |
| Chia đa thức và định lý nhân tử | Tính số dư, xác định hệ số còn thiếu và đọc hệ số thương | LO 4.1–4.3 |
| Giao điểm đường thẳng–parabol | Đếm nghiệm từ biệt thức, tìm hoành độ rồi tính tung độ | LO 5.2 |
| Biến thiên trực tiếp, nghịch và đồng thời | Dùng tỉ số và tích không đổi, xét hai thay đổi đồng thời | LO 6.1, 6.3 |
| Bất phương trình tuyến tính và bậc hai | Chấm đúng tập nghiệm, xét điểm biên mở và đóng | LO 8.1, 8.3 |
| Biến đổi đồ thị hàm số | Tính kết quả khi dịch đứng, dịch ngang và nhân giá trị hàm | LO 9.4 |
| Định lý đường tròn | Góc nội tiếp, góc đối của tứ giác nội tiếp và độ dài dây | LO 11.1–11.3 |
| Quỹ tích và đường trung trực | Quỹ tích cách đều đường thẳng, trung trực và bán kính quỹ tích tròn | LO 12.2–12.3 |

Đối chiếu nhãn chương và mục tiêu ở các trang in 4, 10, 12, 14, 17, 19, 23 và 26 của [tài liệu Toán EDB](https://www.edb.gov.hk/attachment/en/curriculum-development/kla/ma/curr/EN_CP_e_202611.pdf). Các nhãn chỉ rõ phần của chương được đánh giá. Ví dụ bài giao điểm kiểm tra phương pháp đại số theo LO 5.2. Đồ thị minh họa hỗ trợ quan sát.

## Live AI

Trong **Knowledge library**, chọn **Availability → Has Live AI**. Phương trình bậc hai dùng luồng Live AI từ các phase trước. Sáu chủ đề mới bật chế độ Live dùng một yêu cầu OpenRouter để đề xuất bảy bộ số theo hồ sơ lớp. Từ các bộ số đó, VeriLesson dựng đề, lời giải và đáp án bằng quy tắc cục bộ.

| Chủ đề | Hồ sơ thử | Bản ghi | Token |
|---|---|---|---:|
| Đường thẳng | Foundation, 40 phút | cb63c268e5 | 942 |
| Dãy số | Mixed, 50 phút | 482b6d1438 | 1.014 |
| Xác suất | Extended, 60 phút | 37d826a7a0 | 1.109 |
| Hàm số | Foundation, 40 phút | f0cbdcf938 | 996 |
| Đa thức | Mixed, 50 phút | ad48d1a75b | 1.227 |
| Biến thiên tỉ lệ | Extended, 60 phút | e8cb1578c7 | 1.083 |

Sáu yêu cầu trả HTTP 200 với 6.371 token và 0 USD do nhà cung cấp báo về. Mỗi bài có 7/7 kết quả qua bộ xác minh và 12 slide. Replay giữ nguyên bộ câu hỏi và đáp án, với 0 lượt gọi AI. Kết quả đo trong các lượt thử này, theo hạn mức và model được cấu hình tại thời điểm chạy.

- **Kỹ thuật.** JSON được kiểm tra đúng bảy vị trí câu hỏi, đúng số lượng tham số và đúng miền. Đề trùng, giá trị ngoài cận hoặc câu không qua xác minh làm dừng luồng ở các chủ đề Live mới. Đáp án tập hợp được so sánh theo ngữ nghĩa. Sai một đầu mút hoặc đổi giao thành hợp sẽ bị chấm sai.
- **Sư phạm.** Các bài bổ sung có bài đầu giờ, giữa giờ và cuối giờ. Luồng Live mới cá nhân hóa bộ số theo hồ sơ lớp. Mục tiêu gắn nguồn và cấu trúc giờ học dùng mẫu của chủ đề. Giáo viên vẫn cần kiểm tra lập luận, độ khó và sự phù hợp của phần mở rộng.
- **Trải nghiệm.** Form nhóm chủ đề theo môn và nhóm kiến thức. Thư viện lọc riêng bài tạo được và bài có Live AI. Danh sách Replay hiện tên chủ đề, trình độ và thời lượng. Bài bất phương trình đã được chấm thử trên giao diện với một tập nghiệm đúng và một tập nghiệm sai điểm biên.
- **Phát hành.** Bài vẫn ở trạng thái chờ giáo viên duyệt. Các mục thư viện còn lại có phần đọc nhanh và tự kiểm tra. Các bài Toán khác vẫn có thể được bổ sung sau khi nguồn, dạng bài và công cụ chấm được kiểm chứng.

## Kết quả kiểm thử

Pytest đạt 153/153 test trong Conda. Ma trận ngoại tuyến đạt 18/18 chủ đề qua đủ bốn MCP. Hồi quy riêng cho phương trình bậc hai đạt 12/12 cấu hình và 288 lượt kiểm tra lựa chọn. Sáu bản ghi Live mới và hai bản ghi phương trình bậc hai từ các phase trước đã phát lại được. Bài đa thức phát lại trên Studio tải đủ năm tệp. Các tệp nội dung khớp SHA-256 trong báo cáo và PowerPoint mở lại được với 12 slide.

Chạy trong Conda `verilesson`.

```powershell
python -m pytest -q
python -m docs.review_phase3b
python -m docs.review_phase3a
node --check studio/studio.js
```

`docs.review_phase3b` dùng danh mục hiện hành nên kiểm tra cả 18 bài qua Studio, bốn MCP và bộ tệp xuất. `docs.review_phase3a` giữ ma trận hồi quy riêng cho phương trình bậc hai.

Chạy `python -m docs.review_phase3c_live` khi cần lặp lại sáu lượt thử có gọi API thật. Script dùng hồ sơ giả lập, model miễn phí đã cấu hình và tự kiểm tra Replay sau mỗi bài.
