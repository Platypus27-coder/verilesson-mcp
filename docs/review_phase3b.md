# Phase 3B · Thư viện kiến thức VeriLesson

## Phạm vi sử dụng

Bản này có **57 chủ đề thuộc 6 môn**, gồm 10 chủ đề tạo được bài dạy và 47 mục tham khảo. Bài dạy có ví dụ minh họa, ba mức luyện tập, ba câu chẩn đoán, công cụ khám phá, nguồn chương trình và PowerPoint chỉnh sửa được. Mục tham khảo có giải thích ngắn và một câu tự kiểm tra. Giáo viên mở **Knowledge library** để lọc theo môn và tìm chủ đề, rồi chọn **Set up lesson** ở chủ đề có bài.

| Môn | Chủ đề có giáo án, quiz và xuất tài liệu |
|---|---|
| Toán | Phương trình bậc hai, đường thẳng, dãy số, hàm mũ và logarithm, phương trình đường tròn, lượng giác và diện tích tam giác, hoán vị và tổ hợp, xác suất, độ phân tán |
| Vật lý | Tốc độ và gia tốc |
| Hóa học, Sinh học, Tin học, Khoa học Trái Đất và Không gian | Mục tra cứu và câu tự kiểm tra |

Giao diện giữ tiếng Anh. Chín bài mới dùng bài mẫu, có thể chọn 40–60 phút và ba trình độ. Trình độ điều chỉnh cách hướng dẫn. Bộ câu hỏi của một chủ đề được dùng chung, còn phương trình bậc hai có ngân hàng mẫu và chế độ Live AI/Replay từ các phiên trước.

Các nguồn EDB cho chín chủ đề được đối chiếu theo trang và phiên bản. Tệp nguồn được kiểm tra SHA-256, repo lưu metadata và diễn giải ngắn. [Tài liệu Toán của EDB](https://www.edb.gov.hk/attachment/en/curriculum-development/kla/ma/curr/EN_CP_e_202611.pdf) · [Tài liệu Vật lý, PDF trang 31](https://www.edb.gov.hk/attachment/en/curriculum-development/kla/science-edu/CS_C_and_A_Guide_updated_Eng_22082018.pdf#page=31)

## Cách mở rộng

1. Thêm mục tra cứu vào [library.json](../topics/library.json) với tên môn, nhóm kiến thức, mô tả, một câu tự kiểm tra và lời giải.
2. Với chủ đề tạo được bài, đăng ký môn/chương trình trong [sources.json](../topics/sources.json), rồi thêm metadata nguồn và provenance nếu dùng tài liệu mới. Mỗi bản ghi cần phiên bản, trang in, trang PDF, URL và mã băm của tài liệu.
3. Khai báo chủ đề, ba mục tiêu, mã nguồn, bộ tham số bài tập và minh họa trong [lessons.json](../topics/lessons.json). Các mục tiêu phải có câu đánh giá tương ứng. Với bài tính toán, tái sử dụng dạng bài hoặc thêm hàm tính chính xác và mẫu đề ở [numeric.py](../topics/numeric.py). Bộ chấm so đề với mẫu từ tham số trước khi đối chiếu đáp án. Dạng bài tự luận hoặc thí nghiệm cần bộ xác minh riêng nếu muốn tự chấm.
4. Thêm dữ liệu so sánh và câu gợi ý ở [visuals.py](../topics/visuals.py). Studio và PowerPoint dùng chung dữ liệu minh họa. Các loại đồ thị có sẵn gồm đường, điểm và cột.
5. Thêm đáp án kỳ vọng được tính độc lập trong [test_topics.py](../tests/test_topics.py), rồi chạy bộ kiểm thử toàn phần và xem thử bài trong Studio.

Bộ lập kế hoạch, bài tập, nguồn và PowerPoint vẫn đi qua bốn máy chủ MCP. Luồng phát hành kiểm tra mã nguồn theo chủ đề, liên kết mục tiêu, tính lại đáp án và đối chiếu tệp khi mở lại. Tên tệp nội bộ `example_parabola.png` duy trì tương thích với báo cáo cũ. Tên tải từ giao diện là `VeriLesson-subject-visual.png`.

## Review

- **Kết quả kiểm thử.** Pytest đạt 123/123 trong Conda. Cả 10 chủ đề qua kiểm thử từ form đến bộ tệp và đáp án cuối. Phần phương trình bậc hai qua cả 12 cấu hình hồi quy và 288 lượt kiểm tra lựa chọn. Bản ghi thật `phase1-01` và `316780508a…` phát lại với 0 yêu cầu AI. Khi thêm dạng bài mới, schema prompt của bài phương trình bậc hai đã thay đổi và bản ghi cũ bị từ chối. Bản sửa giữ lại hợp đồng schema gốc của prompt này. Bản ghi Phase 1 vẫn hiện cảnh báo thiếu câu đánh giá LO 1.4.
- **Kỹ sư.** Kiểm tra nguồn chéo môn, dạng bài sai miền, đề hiển thị lệch tham số, đáp án gần đúng và việc mở bài phương trình bậc hai đã lưu. Kiểm tra đủ 10 luồng từ bản tóm tắt của giáo viên đến tệp PowerPoint và bộ chấm. Trình duyệt đã chạy bài Vật lý, chấm đáp án 48 m và tải đủ năm tệp.
- **Giáo viên.** Các bài mới trình bày thao tác với số cụ thể, có minh họa so sánh và bài cuối giờ. Các bài mẫu hiện dùng một ngân hàng nhỏ. Chấm bài ngắn xác minh kết quả cuối, còn lập luận và tính phù hợp với lớp cần giáo viên xem. Chương trình có phần mở rộng được ghi chú trên trang thiết lập.
- **Giám khảo.** Bài Vật lý chứng minh có thể chọn chương trình cấp môn, dùng bộ câu hỏi và minh họa khác, rồi xuất qua cùng quy trình. Chưa có benchmark độc lập, phiên bản sách giáo khoa hay phủ nhiều chương trình. Tệp vẫn mang nhãn chờ duyệt. Thư viện giúp giới thiệu phạm vi kiến thức nhưng các mục tham khảo chưa có bài dạy hoàn chỉnh.

## Chạy lại trong Conda

```powershell
conda activate verilesson
python -m pytest -q
python -m docs.review_phase3b
node --check studio/studio.js
python -m streamlit run app.py
```

Ma trận Phase 3B sinh một bài cho mỗi chủ đề chạy được, luân phiên ba trình độ và bốn thời lượng. Các tệp của mỗi lượt nằm trong `artifacts/studio`.
