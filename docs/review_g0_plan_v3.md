# Review VeriLesson MCP và kế hoạch V3

> Báo cáo lịch sử trước khi sửa. Xem [V3.1](../plan_v3_zero_budget.md) và [workflow hiện tại](../README.md) để biết trạng thái mới. Script chẩn đoán đã được cập nhật để chạy lại những ca này sau khi sửa.

**17/12/2026 · Scenario 13 · Windows, Python 3.11.18, MCP 2.3.0, SymPy 1.14.0**

**Kết luận** — Giữ kiến trúc V3. Đã có nền tảng G0 và giao tiếp MCP thật. Chưa nên dùng chữ `READY` trong demo hiện tại. Một đáp án sai có thể được chấm đúng và xuất hiện trong bảng đã duyệt. Việc có tác động lớn nhất là buộc đề bài, đáp án, kết quả kiểm tra và bản xuất cùng tham chiếu một phiên bản câu hỏi.

## 1. Phạm vi và bằng chứng

Đã xem [V1](../plan.md), [V3](../plan_v3_zero_budget.md), README, cấu hình, dependency, 4 server, provider, schema, verifier, curriculum, courseware, test, fixture, PNG, PPTX và các trang liên quan của Participant Handbook trong thư mục gốc. Không thấy `plan_v3.md` hoặc `plan_v2.md`. Thư mục này không có lịch sử Git để xác định thay đổi giữa các commit. Không đọc nội dung `.env`, không gọi LLM, không kiểm tra tài khoản, không gửi hồ sơ. Các kết luận về LIVE dựa trên mã và phản hồi mô phỏng.

| Phép kiểm | Kết quả và giới hạn |
|---|---|
| Môi trường Conda `verilesson` | 56/56 phiên bản khớp `requirements.lock`. `pip check` đạt. Chưa dựng môi trường sạch trên máy khác. |
| Bộ test gốc | **21/21 đạt** trong 9,59 giây khi chạy ngoài sandbox. Trong sandbox có trở ngại với thư mục tạm và tiến trình MCP. Test gốc gọi 1 tool/server qua stdio. |
| [Script review](review_g0.py) | **12/12 tool** từng trả thành công ít nhất một lần qua 4 tiến trình stdio. Một số đầu vào khác vẫn lỗi. Script tự điều phối, bổ sung ví dụ từ fixture và ghép bundle. Đây là khả năng tích hợp offline, chưa phải ứng dụng tự chạy. |
| Bài mẫu | 45 phút, 3 mục tiêu, 5 hoạt động. 1 ví dụ, 3 bài tập và 3 chẩn đoán đều qua solver. Đã đối chiếu tay đáp án của 7 câu. Các lỗi có chủ đích dưới đây được tạo trên bản sao. |
| Nguồn EDB | Tải [bản chính thức](https://www.edb.gov.hk/attachment/en/curriculum-development/kla/ma/curr/EN_CP_e_202611.pdf) vào bộ nhớ. 765.145 byte, SHA-256 khớp [provenance.json](../curriculum/edb_202611/provenance.json). 7 LO 1.1–1.7 và 1 ghi chú trong kho. Cả 8 còn `PENDING_HUMAN_REVIEW`. |
| PowerPoint | Kiểm tra ảnh render cả 6 slide, sửa tiêu đề trên bản sao, lưu và mở lại. Đổi ảnh trong gói PPTX bằng chương trình, lưu và mở lại bằng PowerPoint thấy ảnh mới và placeholder loại 18. Chưa thử lệnh Change Picture bằng tay. |

Chạy lại từ thư mục gốc trong môi trường `verilesson`. Script in các quan sát, có thể thấy traceback ở stderr khi server nhận truy vấn LO và danh sách mục tiêu. Mã thoát 0 cho biết đã chạy hết, không chứng minh hành vi đúng.

```powershell
python -B -m pytest -q -p no:cacheprovider
python -B -m docs.review_g0
```

## 2. Lỗi cần sửa trước khi tin vào kết quả

### 2.1. Quiz, mapping và solver có thể đưa ra ba kết luận khác nhau

**Đã tái hiện qua MCP.** Với `DIAG-MID-01`, đề là `2x² − 3x − 2 = 0`, Δ = 9 + 16 = 25. Sau khi xác minh câu gốc, đổi `proposed_answer` thành `-7`, giữ proof cũ và cho học sinh trả lời `-7`.

| Công đoạn | Kết quả thực tế |
|---|---|
| `verify_stem_item` khi tính lại | `COMPUTATION_FAIL`, đúng |
| `grade_interactive_response` | `is_correct=true`, còn khen học sinh với giải thích 9 + 16 |
| `build_curriculum_mapping` | `missing_count=0`, `PROVENANCE_VALID`, `COMPUTATION_PASS`, `READY` |

[Assessment dòng 45–59](../mcp_servers/assessment/server.py#L45) dùng chuỗi đáp án được gửi vào. [Curriculum dòng 49–80](../mcp_servers/curriculum/server.py#L49) tin trạng thái cũ và chỉ xét ID hợp lệ. [LessonBundle dòng 62–74](../schemas/lesson.py#L62) nhận trạng thái từ bên ngoài. [Builder dòng 100–103, 143–149](../courseware/builder.py#L100) in trạng thái đó và luôn đặt tiêu đề “Verified via SymPy Typed DSL”. Với dữ liệu mẫu nguyên bản, cả 7 dòng mapping đều thành READY khi alignment còn chờ duyệt.

**Sửa trước.** Tách schema đầu vào khỏi kết quả do hệ thống tính. Mỗi lần sửa phải làm mất hiệu lực proof và review liên quan. P0 có thể tính lại ở bước chấm và trước xuất vì chỉ có 7 câu. Chấm theo `item_id` và phiên bản đã lưu, dùng ID lựa chọn cho MCQ, so tập nghiệm cho trả lời tự do. Hiện `x = 3, 2` bị chấm sai so với `x = 2, 3` ngay cả khi bỏ options. Chưa xác minh được thì từ chối chấm, hiển thị lý do.

Chỉ một bước cuối được đặt READY cho cả bài. Bước này phải kiểm đủ nội dung, đối chiếu brief, ID, nguồn, review theo từng liên kết, kết quả tính hiện hành, trạng thái slide. Một objective cần trạng thái toán “không áp dụng”. Không ép nó có proof toán để được duyệt. Xuất DRAFT phải hiện cảnh báo, kể cả khi đã có vài câu PASS.

### 2.2. Solver nhận nhầm đáp án và từ chối cách viết hợp lệ

Các ca sau là ví dụ chẩn đoán được chọn để tìm sai khác. Không dùng tỷ lệ trên bảng làm KPI.

| Đầu vào | Thực tế | Mong đợi |
|---|---|---|
| `x² − 5x + 6 = 0`, “Two distinct non-real roots” | PASS | Sai vì có hai nghiệm thực 2 và 3 |
| `x² + 1 = 0`, “Two nonreal roots” | FAIL | Chấp nhận theo EDB |
| Cùng phương trình, “Two complex roots” | PASS | Yêu cầu diễn đạt cụ thể hơn theo EDB |
| `x² − 2 = 0`, `-sqrt(2), sqrt(2)` | FAIL, từ chối ký hiệu sqrt | Chấp nhận hai nghiệm vô tỉ |
| Loại discriminant với a = 0, b = 2, c = 1 | PASS cho 4 | Từ chối dữ liệu ngoài miền bậc hai |
| Nghiệm 2, 3, quy định hệ số đầu bằng 2, nộp `x²−5x+6=0` | PASS | Không thỏa hệ số đã yêu cầu |
| Hai đáp án `2x²−10x+12=0` và `2(x−2)(x−3)=0` trong một MCQ | PASS | Trùng đáp án đúng |
| Giữ tham số của `x²−5x+6`, đổi đề hiển thị thành `x²−1=0` và lời giải thành `x=99` | PASS cho nghiệm 2, 3 | Chỉ có tham số được kiểm. Không được tuyên bố đề và lời giải đã đúng |

- [quadratic.py 19–27](../verifier/quadratic.py#L19) tìm chuỗi con. Dùng ba giá trị phân loại chuẩn, sinh chữ từ chúng và kiểm tra riêng wording theo [EDB trang in 2–3](https://www.edb.gov.hk/attachment/en/curriculum-development/kla/ma/curr/EN_CP_e_202611.pdf#page=7). Tách điều kiện tính toán khỏi quy tắc sư phạm.
- [dsl.py 26–32, 113–127](../verifier/dsl.py#L26) chèn phép nhân cả trước ngoặc của hàm. `strip("{}[]() ")` còn có thể xóa dấu đóng của căn cuối. Sửa cả hai, thêm test căn ở đầu, giữa, cuối và phân số có ngoặc.
- [quadratic.py 129–149, 192–239, 242–279](../verifier/quadratic.py#L129) cần thống nhất kiểm tra a khác 0, miền xác định, tham số và hệ số cố định. `parameter_domain` chưa được đọc. Trước mắt chỉ nhận miền thực, hệ số đa thức đã giới hạn bậc, loại bỏ điều kiện mâu thuẫn. Phân biệt “hệ số tùy ý” với “hệ số được chỉ định”.
- [answer_checks.py 18–39, 56–76](../verifier/answer_checks.py#L18) thiếu so sánh dạng lập phương trình, nuốt lỗi parse và xem như hai lựa chọn khác nhau. Chuẩn hóa toàn bộ lựa chọn một lần, bắt buộc đúng một đáp án đúng. Không hiểu một lựa chọn thì chuyển review.
- [assessment.py 37–55](../schemas/assessment.py#L37) vẫn dùng `dict[str, Any]`. Đề nghị schema riêng theo item type, cấm trường thừa từ LLM, không nhận proof từ model. Sinh công thức trong đề, đáp án và các bước số học bằng cùng dữ liệu đã kiểm. Phần diễn giải tự do vẫn cần giáo viên.
- Đã có giới hạn độ dài, node AST và số mũ. Chưa có giới hạn bậc tổng thể, thời gian chạy riêng của solver và số lượng lựa chọn như định hướng V3 dòng 284. Đặt ngân sách tính toán và trả REVIEW_REQUIRED khi quá hạn.

### 2.3. Tìm kiếm nguồn và giao tiếp giữa các server

[store.py 50–65](../curriculum/store.py#L50) đưa `1.5` hoặc `LO 1.5` vào MATCH gây `fts5: syntax error near "."`. `discriminant` trả LO 1.5 và ghi chú đúng. `photosynthesis` trả cả 8 bản ghi. Cần tra nhãn bằng so sánh chính xác trước, xử lý từ khóa theo cú pháp FTS, trả danh sách trống kèm trạng thái khi không khớp. Nếu cần chức năng duyệt toàn kho, tách rõ khỏi tìm kiếm.

[LessonObjective](../schemas/lesson.py#L29) dùng `objective_id` và `statement`. [Mapping](../mcp_servers/curriculum/server.py#L69) yêu cầu `item_id` và `item_kind`. Gửi thẳng `blueprint.objectives` qua MCP gây lỗi. Test PPTX hiện tự ghép mapping và [gán READY cố định](../tests/test_pptx.py#L30). Phụ lục slide 6 có 7 dòng thay vì 10 nếu tính 3 mục tiêu. Cần một hàm chuyển đổi chính thức và phép đối chiếu tập ID yêu cầu với tập ID đã map. Đếm riêng ID mất, ID trùng, ID sai. Không thể phát hiện mục bị bỏ hẳn chỉ bằng cách duyệt danh sách đã nhận.

### 2.4. Đường chạy LIVE và REPLAY chưa thể thay MOCK

| Điều quan sát được | Hậu quả và sửa đề nghị |
|---|---|
| [Assessment 20–34](../mcp_servers/assessment/server.py#L20) gọi hai lần `assessment_items` với cả hai prompt rỗng. Không nhận brief, blueprint hoặc evidence. Không tool nào trả worked examples. | Gọi một lần có cấu trúc cho cả ba nhóm, truyền nội dung bài và ID được phép. Các tool riêng đọc cùng kết quả theo run ID. |
| [Planner 19–35](../mcp_servers/planner/server.py#L19) đưa tên schema vào prompt, thiếu cấu trúc thực, phiên bản, bằng chứng và yêu cầu phân hóa cụ thể. [Audit 40–54](../mcp_servers/planner/server.py#L40) so tổng với thời lượng do chính blueprint khai báo. | Cung cấp schema và ID, so thời lượng với brief gốc, kiểm cả liên kết ngược và diagnostics. Một fixture 45 phút chỉ minh họa luồng cố định. |
| [Router 24–41](../providers/router.py#L24) nạp cả hai fixture ngay khi tạo. [Replay](../tests/fixtures/replay_smoke_run.json) chỉ có `smoke_test_quadratic`. Cả `lesson_blueprint` và `assessment_items` đều gây KeyError. | Nạp fixture theo chế độ. Thu một lượt đủ hai tác vụ, chuẩn hóa schema trả về, khớp brief, mode, model, phiên bản. Nếu chưa có, báo rõ replay không khả dụng. |
| Mỗi tool tạo router và [guard](../providers/quota_guard.py#L95) mới. Đã xác nhận hai lần gọi tạo hai bộ đếm khác nhau. | Trần 6 áp dụng cho từng instance. Đưa bộ đếm vào orchestrator hoặc kho dùng chung theo lesson ID, cộng cả lỗi và repair. Kiểm thử lượt 7 bị chặn xuyên server. |
| [OpenRouter 130–169](../providers/openrouter_adapter.py#L130) chặn 402/403/429 khi mô phỏng. Lỗi 500 không có trong history. HTTP 200 trả model khác và thiếu cost vẫn được ghi 0 USD. | Phân biệt chi phí chưa biết với 0 đã xác nhận. Xác minh model trả về có tính đến alias hợp lệ, ngừng benchmark nếu sai. Ghi lỗi timeout/HTTP/parse. Chưa có bằng chứng phát sinh phí. |

`allow_paid=false` và hậu tố `:free` đang được kiểm. `max_concurrent_requests`, retry, privacy, giới hạn token toàn bài và `STOP_OR_REPLAY` chưa tạo thành quy trình tự động. Dùng dữ liệu lớp giả lập. Giữ mặc định chạy thử offline và chỉ bật LIVE khi người chạy chọn rõ.

## 3. PowerPoint và trải nghiệm giáo viên

[Deck mẫu](../artifacts/example_slides.pptx) mở được, sửa được và audit nội bộ báo 6 slide, 12 vùng chữ, 1 vùng hình, 0 lỗi. Bản render PowerPoint cho thấy một số vấn đề mà phép đo hình học chưa phát hiện.

![Slide 3 do PowerPoint xuất. Mép trái làm mất chữ số trên trục tung.](review_slide_3.png)

- **Slide 1–2** ghi READY và để nhiều khoảng trống bên phải. Slide 2 có dấu đầu dòng kép. [Builder 91–117](../courseware/builder.py#L91) đổi kích thước trang nhưng dùng bố cục mặc định. Cần master 16:9, bỏ dấu chấm gõ tay, đưa ID dài xuống notes.
- **Slide 3** cắt khoảng 6,2% mỗi bên khi đưa ảnh vào placeholder. Các số 10, 15, 20, 25 bị mất chữ số. Xuất đồ thị đúng tỷ lệ khung, thêm lề hoặc dùng chế độ fit. [Đồ thị gốc](../artifacts/example_parabola.png) đủ nhãn. `render_parabola_png(…, 0, 2, 1)` còn sinh cảnh báo chia cho 0. Chặn a = 0 ở cả UI và server.
- **Slide 4–5** hứa có ví dụ nhưng [builder 137–165](../courseware/builder.py#L137) không đọc `worked_examples`. Câu hỏi đi cùng đáp án ngay trên slide, thiếu lựa chọn. Đưa ví dụ và từng bước lên một slide riêng. Tách bản chiếu của học sinh khỏi đáp án và phản hồi trong notes của giáo viên.
- **Slide 6** liệt kê WE-01 dù không có đề ví dụ trong bài. Thiếu 3 mục tiêu, URL nguồn và liên kết từ nội dung đến mã. [Dòng 174](../courseware/builder.py#L174) giới hạn 10 dòng, sẽ mất dữ liệu khi thêm câu. Phân trang theo số dòng và kiểm số ID trước/sau.
- **Kiểm tra âm tính** — Gọi compile với PNG không tồn tại, file xuất không có bất kỳ `ppt/media/*` nào nhưng [audit 41–66](../courseware/layout_audit.py#L41) vẫn trả `picture_shapes=1, passed=true` vì đếm cả khung rỗng. Bắt buộc có ảnh thật và xác nhận quan hệ ảnh. Kiểm trực quan bản render trước khi công bố KPI layout.

## 4. Review V3 và khả năng dự thi

### Nên giữ và nên sửa

V3 tốt hơn V1 ở ba quyết định. Dùng trình giải do đội kiểm soát thay cho mã Python do LLM sinh. Đổi mã minh họa sai `HKDSE-MATH-1.2` thành LO 1.5 có nguồn thật. Thu hẹp phạm vi và tách chi phí nguyên mẫu khỏi chi phí thương mại. Khuyến nghị đánh dấu V1 là lịch sử để không lấy nhầm nội dung cho proposal.

Đối chiếu Participant Handbook trang 10–11, 17–20 và [thông báo của đồng tổ chức NetDragon](https://ir.nd.com.cn/en/32505.html). Deadline đăng ký **03/01/2027**, mã hồ sơ trong 5 ngày làm việc theo Handbook. Nếu chưa đăng ký, ưu tiên ngay 17–18/12. Giữ hạn gửi nội bộ 02/01, không suy đoán giờ đóng cổng. Nội dung email và 4 phần proposal ở V3 dòng 46 khớp sổ tay. Vòng đầu yêu cầu proposal PPT tiếng Anh hoặc Trung và video demo, chấp nhận link. Tài liệu kỹ thuật bổ trợ, repo và disclosure là tùy chọn ở vòng này. Bán kết yêu cầu thêm prototype chạy được, pitch deck và technical proposal. Mốc “early December” trang 19 bất nhất, nên hỏi BTC cùng với phạm vi tối thiểu và A2A.

Các nhóm dưới đây diễn giải ngưỡng bán kết. Một chủ đề HK Math chưa chứng minh độ phủ nhiều môn và PEP/Unified/HK. Không có căn cứ kết luận tự động bị loại hay đã được miễn. Bốn công cụ MCP độc lập là yêu cầu rõ ràng. Bốn tiến trình là lựa chọn kiến trúc. Thời lượng 40–60 phút, 14 slide, video 3:30, 36 run và các ngưỡng KPI là mục tiêu nội bộ.

| Nhóm theo trang 11 | Mức đã chứng minh | Bằng chứng còn thiếu |
|---|---|---|
| Cấu trúc, tương tác, công cụ môn học | Một phần | Giáo viên thao tác quiz, nhận phản hồi đúng, thay a/b/c trên UI |
| Điều khoản và mapping | Chưa đạt | 3 mục tiêu, 1 ví dụ, 3 bài, 3 chẩn đoán đều có đường dẫn và trạng thái đúng |
| Ba tầng bài tập | Có fixture | Chặn trường hợp thiếu tầng, trùng tầng, sai hướng phân hóa |
| Ba mốc chẩn đoán | Có fixture | Liên kết từng mốc với mục tiêu, chạy chấm thật và điều chỉnh hoạt động |
| Text và image placeholder sửa được | Có bằng chứng trên bản sao | Thử Change Picture như giáo viên, kiểm crop và nội dung sau lưu |
| 4 năng lực MCP | Đã chứng minh giao thức offline | Một lượt có brief thật nối các server, xử lý lỗi và log đầy đủ |

**Tác động tới rubric.** 30 điểm đổi mới và an toàn gắn với kiểm chứng đáng tin. 25 điểm chức năng và UX cần hành trình giáo viên hoàn chỉnh. 25 điểm thích ứng cần chứng minh hai lớp học khác nhau nhận hoạt động khác nhau. 20 điểm giá trị kinh doanh và xã hội nên có phép đo thời gian tới lúc giáo viên chấp nhận và số lần sửa. Nếu chỉ thử nội bộ, ghi rõ người thử và điều kiện đo.

### Những thay đổi cụ thể nên đưa vào kế hoạch

1. **Dòng 64–68, 282.** Chốt bộ LO cho demo. Đầu vào mặc định và fixture dùng 1.1, 1.4, 1.5. V3 nêu 1.4, 1.5, 1.6. Gắn 1.3 khi học sinh đọc giao điểm, thêm tình huống thực tế nếu tuyên bố 1.6. Công thức Δ và đáp án `k < −2 hoặc k > 6` trong kế hoạch đúng. Bước giải bất phương trình bậc hai bằng đại số còn dùng [LO 8.3, trang in 17](https://www.edb.gov.hk/attachment/en/curriculum-development/kla/ma/curr/EN_CP_e_202611.pdf#page=22). Gắn như kiến thức cần có hoặc đánh dấu mở rộng. Nếu muốn chỉ dùng Unit 1, chọn `x² + kx + 4 = 0` có nghiệm kép, k = ±4, để tránh lặp câu post-test. Bổ sung yêu cầu giải thích vì sao dấu Δ liên quan đến số nghiệm.
2. **Dòng 193–218, 244–280.** Đồng bộ contract bằng JSON xuất từ model mẫu. Đã thử parse hai ví dụ V3. Evidence thiếu `pdf_page`, `quote_excerpt`, `source_sha256`. Item thiếu `item_kind`, `question_text`, `step_by_step_solution`. Tách ví dụ minh họa khỏi payload chạy được. Thêm textbook version/chapter khi thực sự có nguồn sách, tách biệt với curriculum version. Chuẩn hóa hai chuỗi phiên bản EDB hiện có.
3. **Dòng 291–296, 384–397.** Gắn điều kiện duyệt với từng liên kết item–LO. Tách review của nhóm khỏi sự đồng ý dùng trên lớp của giáo viên. Định nghĩa bài mẫu 10 đối tượng cần map. Bắt buộc test làm hỏng một điều kiện rồi kiểm DRAFT. Chưa có orchestrator, Streamlit, repair, thư mục eval hoặc proposal/video trong thư mục. Đây là phần việc G2–G5.
4. **Dòng 326–353.** A so với B đo cả cách chia tác vụ và cách dùng bằng chứng nếu thay cả hai. B so với C đo tổng tác động của solver, repair và gate. Để đo riêng verifier, lưu cùng một batch trước sửa, chấm mù bằng gold độc lập, chạy verifier offline trên đúng batch đó rồi báo thêm kết quả sau sửa, số câu bị loại và tỷ lệ hoàn thành. Xáo thứ tự chạy theo brief, giữ model, settings và ngân sách rõ ràng. Không bỏ timeout hoặc bài chưa xuất. Khi không có READY hoặc không có gold sai, KPI tương ứng là N/A.
5. **Cỡ mẫu.** 12 brief × 3 nhánh = 36 lượt có ghép cặp. 36 ca kiểm tra riêng không đương nhiên là 36 đáp án sai. Nếu đủ 36 ca sai và lọt 1 thì tỷ lệ quan sát là 2,78%, lọt 2 là 5,56%. Ngay cả 0/36, cận trên nhị thức một phía 95% xấp xỉ 7,98% theo `1 − 0,05^(1/36)` với giả định thử độc lập. Để cận trên nhỏ hơn 5% theo cách tính này cần ít nhất 59 ca sai độc lập và không lọt ca nào. Đây là minh họa độ bất định, không phải yêu cầu BTC. Các ca phát hiện trong review thuộc tập phát triển, không đưa vào held-out.
6. **Dòng 178–185, 371–382.** [OpenRouter](https://openrouter.ai/pricing) công bố mức cơ bản 50 lượt/ngày cho free, tính cả lượt thất bại. Ba ngày 27–29/12 có tối đa 150 lượt nếu được đủ quota. Phép tính 108–216 đúng với giả định mọi nhánh tốn 3–6 lượt. Nếu A dùng 1, B dùng 2, C dùng 2–6 thì 12 bộ tốn **60–108** trước lỗi ngoài dự kiến. Đo thực tế từ 1 bộ chạy thử. Nếu dự báo vượt quota, giảm số bộ ghép cặp và công bố n/N, giữ nguyên model. Chưa xác minh quota tài khoản.
7. **Dòng 371–375, 479–501.** Tách nhánh demo offline khi không có API. Không gọi G2 live đạt nếu chỉ có MOCK. Nếu baseline không sinh lỗi, slide 4 dùng ca có nhãn “injected test”, không kể như lỗi tự nhiên. Chuẩn bị video sớm để không phụ thuộc benchmark. Không dùng demo replay cho tới khi có bản ghi đủ luồng.

## 5. Thứ tự triển khai đề xuất cho hai người

| Thời gian | Thành viên A | Thành viên B | Bằng chứng để chốt |
|---|---|---|---|
| 17–18/12 | Sửa quiz, proof cũ, nhãn nghiệm, sqrt | Đăng ký nếu cần, chốt LO và lời giải chuẩn, sửa slide 3 | Ca −7 không được chấm đúng hoặc READY. Nhãn đồ thị đủ |
| 19–21/12 | Sửa FTS, hợp đồng 4 MCP, chặn thiếu ID và sai thời lượng | Hoàn thiện mẫu 10 đối tượng, notes giáo viên, quiz | 1 lệnh offline tạo bài qua stdio. Đủ 10 ID và có ca từ chối |
| 22–24/12 | Điều phối, prompt, quota chung, giới hạn repair, ghi replay | UI và demo so sánh lớp Foundation và Extended | Một ca chạy thật nếu có quota, một ca DRAFT và một bản ghi rõ mode |
| 25–26/12 | Chốt phiên bản, prompt, gold và bộ thử | Thử với giáo viên hoặc review chéo, quay bản dự phòng | Freeze trước khi lấy số liệu, không dùng lại dữ liệu phát triển làm held-out |
| 27/12–02/01 | Benchmark, failures, README, kiểm dựng lại | Proposal, video, kiểm link và hồ sơ | Nộp sớm, có bằng chứng gửi. Không phụ thuộc mở rộng P1 |

**Điều kiện quyết định quay bản chính.** Giáo viên nhìn thấy một bài có đủ nguồn, nhận biết một lỗi được gắn nhãn, sửa hoặc bị chặn hợp lý, thử quiz, xem đồ thị và tải được bản PowerPoint không lộ đáp án. Nếu không đủ thời gian, giữ luồng này, giảm số phép so sánh và công khai giới hạn.

**Ghi chú tái lập.** README hiện hướng dẫn tạo môi trường và chạy test. Khi đã có ứng dụng, thêm lệnh khởi động, input mẫu, output kỳ vọng, cách chọn mode và cách chạy từng server. Chỉ sao chép `.env.example` khi chưa có `.env`. Lock hiện khớp máy Windows, có `pywin32` và mã hóa UTF-16. Nếu muốn chấm trên hệ khác, thử trên môi trường sạch và tách dependency theo nền tảng. Lưu phiên bản dự án trước khi benchmark.
