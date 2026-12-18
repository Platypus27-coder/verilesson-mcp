# Phase 4 · Benchmark VeriLesson

## Thiết kế

Bộ đối chứng gồm 12 đề tổng hợp. Có hai cấu hình cho mỗi chủ đề đường thẳng, dãy số, xác suất, định luật II Newton, nồng độ và pha loãng, di truyền Mendel ở đậu Hà Lan. Mỗi đề yêu cầu ba mục tiêu, sáu hoạt động theo thời lượng được giao, bảy câu đánh giá có lời giải và mười liên kết chương trình. Các đề, giá trị chuẩn và nguồn mục tiêu được khóa trước khi gọi API. Chúng dùng cùng dạng bài mà hệ thống hiện hỗ trợ, với hồ sơ và bộ dữ kiện riêng. Bộ này không đại diện đầy đủ cho Toán và STEM. [Bộ đề](../eval/briefs.json) · [Đáp án đối chứng](../eval/gold.json)

| Nhánh | Cách chạy |
|---|---|
| **A · AI một lượt** | Model nhận yêu cầu, nguyên văn bảy câu hỏi giống nhau và tập trích yếu nguồn. Một yêu cầu tạo khung giờ dạy, đáp án và mã nguồn, không dùng quy tắc xác minh bài tập của VeriLesson. |
| **B · AI có gợi ý đối chiếu** | Cùng model, đề, yêu cầu đầu ra và tập nguồn. Thêm nhóm câu theo mục tiêu và kết quả truy xuất nguồn theo mục tiêu. |
| **C · VeriLesson** | Ghép cặp với lượt B để giữ chi phí và model. Bộ nội dung cục bộ dựng lại giáo án và đề từ các dữ kiện cố định. Bộ xác minh và cổng phát hành kiểm tra đáp án và nguồn. Bước xuất slide được đo riêng sau khi tạo bản nháp. |

Nhánh C không có một lượt gọi AI độc lập. Thời gian bản nháp của C bằng thời gian B trên cùng đề cộng thời gian dựng và kiểm lại tại chỗ. Cách đo này cho thấy tác động của quy trình dạng bài có kiểm chứng. Nó không tách riêng tác động của bộ sửa lỗi khỏi tác động của mẫu đề và nguồn. Nhánh A/B đảo thứ tự sau mỗi đề. Cả hai dùng cùng cấu hình model, temperature 0 và giới hạn 3.072 token trả về. Bước tra model miễn phí và bước chấm đối chứng nằm ngoài thời gian tạo nháp. Không đưa Cache, MOCK hoặc REPLAY vào số đo thời gian API.

## Chỉ số

- **Độ chính xác.** Chấm 7 đáp án mỗi đề bằng số hữu tỉ trong bộ đáp án độc lập. Mỗi câu thiếu vẫn nằm trong mẫu số. Số thập phân và phân số tương đương được tính như nhau. Chỉ số này đo đáp án cuối của các câu giao sẵn.
- **Độ bám chương trình.** Chấm đúng mã mục tiêu cho ba mục tiêu và bảy câu, so với danh sách đã khóa. Đếm riêng mã tồn tại trong tập nguồn và mã khớp nội dung mục tiêu. Điểm này chưa đánh giá toàn bộ lời giải, hoạt động hay độ phù hợp với lớp.
- **Thời gian.** Báo trung vị và p95 của thời gian đến bản nháp đủ cấu trúc, kèm mẫu số. Các nhánh cùng dừng đồng hồ ở bản nháp. Thời gian xuất PPTX được ghi riêng cho C. Thời gian giáo viên chỉnh sửa và duyệt chưa được đo.
- **Thử lỗi riêng.** Dùng 84 đáp án chuẩn làm đối chứng và 60 đáp án sai có chủ đích để thử bộ xác minh ngoại tuyến. Phép thử này không đưa lỗi vào kết quả của AI và không dùng để ước tính tỷ lệ lỗi ngoài thực tế.

## Số liệu

Chạy ngày 18/12/2026 với `nvidia/nemotron-3-ultra-550b-a55b:free`. Sổ quota cục bộ có 24 phản hồi HTTP 200, tổng 48.050 token và 0 USD theo số liệu nhà cung cấp. Có 23 phản hồi đọc được ở định dạng yêu cầu. Nhánh A ở đề H09 trả nội dung không đọc được dưới dạng JSON, nên đề đó vẫn nằm trong mẫu số mà không có điểm đáp án hoặc liên kết cho A.

| Chỉ số trên toàn bộ 12 đề | A · AI một lượt | B · AI có gợi ý nguồn | C · VeriLesson |
|---|---:|---:|---:|
| Bản nháp đủ cấu trúc | 11/12 | 12/12 | 12/12 |
| Đáp án chính xác | 72/84 (85,7%) | 78/84 (92,9%) | 84/84 (100%) |
| Liên kết khớp mục tiêu | 107/120 (89,2%) | 120/120 (100%) | 120/120 (100%) |
| Mã có trong tập nguồn | 110/120 | 120/120 | 120/120 |
| Thời gian bản nháp p50, giây | 36,49 | 32,40 | 32,41 |
| Thời gian bản nháp p95, giây | 58,66 | 67,32 | 67,33 |

**Trên 11 đề cả ba nhánh hoàn thành**, số đáp án chính xác của A/B/C lần lượt là 72/77, 71/77 và 77/77. Số liên kết khớp là 107/110, 110/110 và 110/110. Kết quả B gợi ý rằng đối chiếu theo mục tiêu giúp tìm đúng nguồn trong bộ đề này. Kết quả không cho thấy B cải thiện độ đúng của ô đáp án so với A khi chỉ tính các lượt hoàn thành chung.

- **Sai đáp án.** Trong đề H04, A và B đều trình bày phép tính ra −27 nhưng ô đáp án giữ 36. Trong H01 và H08, phần giải có phân số đúng còn ô đáp án làm tròn. Kiểm tra độ nhạy sau khi xem kết quả cho phép sai số tuyệt đối 0,0001 và cộng thêm bốn ô ở A, bốn ô ở B. Kết quả chấm chính xác trong bảng vẫn giữ nguyên.
- **Thời gian ghép cặp.** Trung vị của chênh lệch C trừ A trên 11 cặp hoàn thành là **+8,67 giây**. Trung vị từng nhánh trong bảng có tập mẫu và phân bố khác nhau. Hai con số không chứng minh VeriLesson nhanh hơn AI một lượt. Bước dựng và xác minh tại chỗ thêm trung vị **0,012 giây** trong tiến trình phục vụ benchmark. C xuất 12 PowerPoint với trung vị **0,318 giây** cho bước dựng hình và xuất slide riêng. Phép đo này chưa bao gồm khởi động bốn tiến trình MCP hay thời gian giáo viên duyệt.
- **Thử lỗi riêng.** Bộ xác minh chấp nhận 84/84 đáp án chuẩn và từ chối 60/60 đáp án sai được đưa vào có chủ đích. Các biến thể dùng chung dạng bài nên không đại diện cho mọi lỗi hoặc cho cỡ mẫu thống kê độc lập.
- **Kiểm thử đường ống.** 190/190 test qua trong Conda. Mã đề, chỉ số từng lượt và dấu vân tay SHA-256 của bộ đề được công bố trong [bảng số liệu JSON](../eval/phase4_summary.json). Prompt đầy đủ, phản hồi đọc được, sổ quota và tệp xuất lưu cục bộ.

## Chạy lại

Trong Conda `verilesson`, chạy kiểm tra ngoại tuyến trước khi bật API.

```powershell
python -m pytest -q
python -m eval.stress
python -m eval.benchmark --live --id phase4-repeat
python -m eval.report eval/results/phase4-repeat/results.json
```

Lượt benchmark mới cần model miễn phí trong cấu hình và khóa API cục bộ. Runner dừng khi gặp giới hạn quota hoặc chi phí khác 0. Một phản hồi sai định dạng được ghi là lượt thất bại rồi runner tiếp tục. Kết quả từng nhánh, lỗi, prompt, phản hồi gốc đọc được và tệp xuất nằm trong `eval/results/` và được Git bỏ qua. Bản số liệu công khai chỉ có mã đề, kết quả chấm và số đo tổng hợp.

Đợt đánh giá với giáo viên có thể dùng một cặp bản nháp ẩn tên nhánh cho mỗi đề. Cần ghi thời gian chỉnh đến khi đồng ý dạy, số lỗi còn lại và lý do từ chối. Chưa có số liệu để kết luận mức tiết kiệm thời gian cho giáo viên.
