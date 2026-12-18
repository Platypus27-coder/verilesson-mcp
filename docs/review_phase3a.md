# VeriLesson MCP · Báo cáo Phase 3A

Ngày 18/12/2026 · Windows · Conda `verilesson` · Hong Kong AI Agents Challenge, Scenario 13

**Kết luận.** Có thể trình diễn quy trình soạn và kiểm tra một bài phương trình bậc hai bằng tiếng Anh. Bài xuất ra vẫn là **DRAFT_WITH_WARNINGS**. Cần giáo viên duyệt nội dung, liên kết chương trình và toàn bộ bài kèm đồ thị trước khi chuyển sang **READY**. Báo cáo này là tự đánh giá nội bộ. Chưa có kết quả thử nghiệm với giáo viên hoặc nhận xét chính thức của giám khảo.

## 1. Giáo viên sẽ dùng gì?

Mở [Lesson Studio](http://127.0.0.1:8501). Bài mặc định dài 45 phút, gồm ba mục tiêu, một ví dụ, ba bài tập phân tầng và ba câu kiểm tra. Thử theo thứ tự sau.

1. Trong **Lesson plan**, mở hoạt động đầu giờ và chọn **Open question**. Với `x² + x − 6 = 0`, chọn `−3, 2`. Đổi sang đáp án khác để kiểm tra việc đặt lại điểm.
2. Trong **Graph explorer**, so sánh ba trường hợp. Với `y = x² − 2x − 3`, hai giao điểm là −1 và 3. Chuyển sang nghiệm kép rồi sang trường hợp không có nghiệm thực. Hỏi học sinh giải thích dấu của Δ.
3. Trong **Curriculum map**, mở `EX-ADV-01`. Điều kiện `Δ > 0` dùng LO 1.5, còn bước giải bất phương trình liên quan LO 8.3. Liên kết dẫn đến trang PDF 6 và 22. Giáo viên cần xác nhận lớp đã học phần mở rộng.
4. Trong **New lesson → Replay**, chọn **Foundation · 40 min · 316780508a** trên máy có bản ghi. Xem **AI verification** để thấy hai lần loại phương án tương đương. Nếu chưa có bản ghi, dùng **Sample lesson** và chọn chèn lỗi để thử trường hợp mô phỏng, có nhãn riêng.
5. Tải PowerPoint trong **Export materials**. Khi chiếu, dùng chế độ trình chiếu. Ghi chú, JSON và báo cáo có thể tiết lộ đáp án.

### Đánh giá sư phạm

| Vấn đề quan sát được | Cách xử lý và giới hạn |
|---|---|
| Bài LIVE đầu tiên lặp phương trình và bỏ sót câu dùng công thức nghiệm | Sửa yêu cầu sinh bài, kiểm tra lặp bộ hệ số và liên kết mục tiêu. Ba bài LIVE sau đó có câu dùng công thức nghiệm ở giữa giờ và tầng Intermediate. Hệ thống chưa chứng minh được mọi câu văn đều phù hợp với mã LO. |
| Lớp Foundation phải tìm một phiếu bài tập không có trong bộ tài liệu | Với hoạt động luyện tập có nhắc worksheet và phần kiểm tra giữa giờ riêng, dùng đồ thị có sẵn để hướng dẫn thế a, b, c, tính Δ = 16 và tự đối chiếu hai nghiệm. Lưu chỉ dẫn cũ trong báo cáo. |
| Các trình độ nhận chỉ dẫn quá giống nhau | Foundation có hướng dẫn thay số và kiểm tra dấu. Mixed dùng kết quả giữa giờ để ghép cặp và chọn bài. Extended yêu cầu giải thích trường hợp biên. Bài mẫu Foundation giảm độ khó của bài tham số. Các mẫu dùng chung phần lớn ngân hàng câu hỏi. |
| Yêu cầu “show substitution” có thể được trả lời bằng chọn nghiệm | Giáo viên cần yêu cầu học sinh trình bày phép thế trước khi bấm kiểm tra. Bộ chấm xác nhận đáp án cuối. Chưa chấm lập luận của học sinh. |
| Bài mẫu chỉ trình bày LO 1.4 qua ví dụ nghiệm kép | Khi cần đo riêng khả năng áp dụng công thức nghiệm, dùng câu giữa giờ trong bài LIVE mới. Với bài mẫu, nên yêu cầu học sinh viết phép thế độc lập. |

## 2. Kiểm tra kỹ thuật

| Phạm vi | Bằng chứng |
|---|---|
| Kiểm thử tự động | Lần chạy cuối đạt 107/107 test trong 48,80 giây, gồm kiểm tra toán, điều kiện READY, API giả lập, quota, replay, MCP stdio, tài liệu và các ca hồi quy trong [test_phase3a.py](../tests/test_phase3a.py). Kiểm tra G0 độc lập cũng đã chạy qua bốn máy chủ và từ chối xuất khi thiếu ảnh. |
| Ma trận ngoại tuyến | Foundation, Mixed, Extended × 40, 45, 50, 60 phút. Cả 12 bài khớp thời lượng, có 7 kết quả tính đúng và chỉ còn hai cảnh báo chờ duyệt. Đã thử 288 lựa chọn trắc nghiệm, mỗi câu có đúng một lựa chọn được chấp nhận. |
| Trình duyệt | Đã thử tạo mẫu Foundation 40 phút, chấm rồi đổi đáp án, kiểm tra đồ thị, mở dòng chương trình, xem lịch sử, phát lại Extended 60 phút và kiểm tra nhãn sửa. Ma trận 12 bài dùng cùng dịch vụ phía máy chủ với giao diện. |
| Tải xuống | Kiểm tra HTTP trên cả 5 liên kết của bài mặc định. Mỗi phản hồi trả 200 với tên tệp đính kèm và nội dung trùng từng byte bản lưu cục bộ. Đã cố định CSV thành `text/csv` trên Windows. Bốn tệp nội dung có SHA-256 trong [run.json](../artifacts/run.json). Mã băm giúp phát hiện tệp bị thay đổi, không xác thực danh tính người duyệt. |
| PowerPoint | [Bài mẫu](../artifacts/example_slides.pptx) gồm 12 slide, 154 hộp chữ, một hình có thể thay. Đã sửa chữ, thay hình, lưu và mở lại bằng python-pptx. Kiểm tra bố cục tự động báo 0 lỗi. Chưa thử trình chiếu bằng Microsoft PowerPoint trên máy của giám khảo. |
| Kiểm tra công thức và chấm bài | Giữ chính xác các chữ số thập phân. Hỗ trợ dấu trừ Unicode và dạng `k = ±6`. Từ chối chú thích thừa và đáp án quá dài. Phát hiện mâu thuẫn giữa đề hiển thị, hệ số, loại câu hỏi, điều kiện nghiệm hoặc yêu cầu hệ số đầu bằng 1 trong các mẫu tiếng Anh được hỗ trợ. |
| Kiểm soát phát hành | Kiểm tra trình tự hoạt động, thời gian, độ phủ mục tiêu, nhãn và nguồn. Khi mở lại, tính lại kết quả và đối chiếu tệp, bảng liên kết, cảnh báo và phê duyệt. Tệp thiếu mã băm phải tạo lại. Bản ghi phản hồi cũ vẫn có thể phát lại với phiên bản hướng dẫn gốc. |

### Bốn lượt sinh thật

Lượt đầu dùng giao diện. Ba lượt sau gọi cùng dịch vụ `studio.service.generate` với hồ sơ lớp giả lập. Mỗi lượt có hai yêu cầu HTTP 200 đến `nvidia/nemotron-3-ultra-550b-a55b:free`. Tổng cộng **39.585 token**. Chi phí ghi nhận từ nhà cung cấp là **0 USD** cho tám yêu cầu. Giá và hạn mức tương lai có thể thay đổi.

| Mã rút gọn | Hồ sơ | Token | Quan sát |
|---|---|---:|---|
| bf351b7c4c | Foundation 40 | 9.029 | Lượt trước sửa, thiếu đánh giá LO 1.4 và có phương trình lặp. |
| 316780508a | Foundation 40 | 10.023 | Loại lựa chọn tương đương ở pre-test và mid-test. Nghiệm giữa giờ là 3 và −1/2. |
| b6ef8b9ac5 | Mixed 50 | 10.009 | Đủ ba mốc kiểm tra, đáp án qua kiểm tra toán. |
| fa764e0188 | Extended 60 | 10.524 | Ví dụ minh họa bị gắn nhãn Advanced. Khi phát lại, bỏ nhãn thừa trước khi xác minh và ghi thay đổi vào báo cáo. |

Mỗi bài sau sửa có 12 slide và 7/7 đáp án qua kiểm tra. Bản ghi cục bộ giữ nguyên phản hồi gốc. Replay áp dụng quy tắc hiện hành nên tài liệu có thể khác bản LIVE đã lưu. Bản Phase 1 `phase1-01` vẫn phát lại được và hiện cảnh báo thiếu bài đánh giá LO 1.4. Không đưa các bài đã dùng để sửa lỗi vào tập đánh giá độc lập.

## 3. Góc nhìn giám khảo

Đối chiếu *Participant Handbook*, Scenario 13 trang 10–11 và tiêu chí trang 17–18. Trong phạm vi một chủ đề, có thể minh họa sáu nhóm chức năng bằng giáo án kèm quiz và đồ thị, bảng liên kết nguồn, ba tầng bài tập, ba mốc chẩn đoán, PowerPoint chỉnh sửa được và bốn công cụ MCP gọi độc lập. Các trọng số sau là của cuộc thi. Chưa tự chấm điểm.

| Tiêu chí | Điểm tối đa | Bằng chứng nên trình diễn | Khoảng trống cần xử lý |
|---|---:|---|---|
| Đổi mới và an toàn | 30 | Sửa phương án trùng trong bài thật, truy vết phép tính, giữ bài ở trạng thái chờ duyệt | Đo lỗi lọt qua và lỗi từ chối nhầm trên bộ đề riêng. Kiểm tra quy trình xử lý dữ liệu trước khi triển khai rộng. |
| Tính năng và trải nghiệm | 25 | Chọn lớp, tạo bài, trả lời, đọc phản hồi, tra cứu nguồn và sửa slide | Hỏi giáo viên có tự thực hiện được từng bước không. Thử chiếu và chỉnh sửa bằng Office trên thiết bị demo. |
| Khả năng áp dụng | 25 | Bài toán trung học phổ thông Hong Kong, ba trình độ và nhiều thời lượng | Mới hỗ trợ một đơn vị kiến thức. Chưa có chọn sách, chương tùy ý, nhiều môn, PEP hay Unified Edition. Có kiểm tra MCP độc lập, chưa triển khai A2A. Cần xác nhận phạm vi tối thiểu với ban tổ chức. |
| Giá trị kinh doanh và tác động xã hội | 20 | Soạn bài, đối chiếu nguồn và xem lại lỗi trong cùng luồng | Chưa đo thời gian giáo viên tiết kiệm hay kết quả học tập. Chi phí API bằng 0 trong pilot chưa đủ để kết luận chi phí vận hành dài hạn. |

**Ưu tiên Phase 3B.** Mời giáo viên soạn cùng một bài theo hai cách, đo thời gian đến khi chấp nhận tài liệu, số chỉnh sửa và lỗi còn sót. Chạy đối chứng A/B/C trên các đề chưa dùng để sửa mã. Xác nhận yêu cầu phạm vi môn học trước khi mở rộng dữ liệu.

## Chạy lại ngoại tuyến

```powershell
conda activate verilesson
python -m pytest -q
python -m docs.review_g0
python -m docs.review_phase3a
node --check studio/studio.js
```

Các lượt ma trận tạo thư mục mới trong `artifacts/studio`. Phản hồi LIVE và sổ quota chỉ lưu cục bộ. Sau khi thay đổi mã máy chủ, khởi động lại Streamlit để tránh dùng lẫn giao diện mới với phiên bản Python cũ.
