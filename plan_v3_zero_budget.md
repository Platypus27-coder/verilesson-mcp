# VERILESSON MCP — COMPETITION MASTER BLUEPRINT V3.2
## Zero-Budget • Cloud-LLM / Local-Verification • 4 GB VRAM

**Cuộc thi:** Hong Kong AI Agents Challenge (Inaugural Edition)  
**Track theo Participant Handbook:** Designated Track — Education & Cultural Creativity  
**Scenario:** (13) Smart Courseware and Instructional Design (AI Lesson Planning Assistant)  
**Đội:** 2 sinh viên | **Deadline Vòng 1:** 03/01/2027  
**Cập nhật 31/12/2026** · Phase 6A và 6B cho vòng 1. `plan.md` là lịch sử V1. Không có bản V2 trong thư mục hiện tại.

> **Thông điệp dự án:** *Don't just generate a lesson. Show why it is trustworthy.*  
> **Định vị kỹ thuật:** *Evidence-Carrying Lesson Pipeline*: mọi học liệu được mang theo nguồn chương trình, kết quả đối chiếu và trạng thái kiểm chứng tính đúng đắn.

**Ràng buộc không thương lượng:** (1) **0 VNĐ phí API/phần mềm/hosting** trong giai đoạn phát triển; (2) GPU của đội chỉ có **4 GB VRAM**, **không triển khai local LLM**; (3) **2 người**, deadline gần; (4) demo phải hoạt động thật; (5) không đánh đổi an toàn, tính đúng đắn hoặc trung thực khoa học để lấy chỉ số đẹp.

**Diễn giải “0 đồng”:** sử dụng máy tính, điện, mạng Internet sẵn có; chỉ gọi endpoint xác nhận miễn phí; không bật thanh toán tự động. Không bảo đảm nhà cung cấp luôn cấp quota, free hosting luôn hoạt động hoặc chi phí thương mại tương lai bằng 0. Nếu không còn nguồn API miễn phí phù hợp, hệ thống phải **dừng gọi LLM và chuyển sang demo replay / template đã xác thực**, không tự ý phát sinh phí.

**Trạng thái sau review.** Workflow dòng lệnh đã chạy qua 4 server MCP stdio. Chạy `python -m orchestrator.workflow --mode MOCK` để tái tạo bài 45 phút, 12 slide, 10 dòng mapping và trace trong `artifacts/`. Bản mẫu là **DRAFT_WITH_WARNINGS** vì đang chờ giáo viên kiểm tra nội dung, các liên kết và đồ thị. Bảy đáp án đạt kiểm tra toán. Ba mục tiêu có trạng thái toán NOT_APPLICABLE. Trạng thái này không thay thế đánh giá của giáo viên.

**Đã kiểm tra** bằng test offline, HTTP mô phỏng, MCP thật và PowerPoint trên Windows. Xem [hướng dẫn chạy](README.md), [kết quả workflow](artifacts/run.json), [bảng liên kết](artifacts/example_mapping.csv) và [bài mẫu](artifacts/example_slides.pptx). Báo cáo [review G0](docs/review_g0_plan_v3.md) mô tả phiên bản trước khi sửa.

**Phase 3B.** Thư viện tiếng Anh hiện có 60 chủ đề thuộc sáu nhóm môn. Có 29 chủ đề tạo được giáo án, quiz, bộ minh họa, bảng nguồn và PowerPoint qua đủ bốn MCP. Các mục tham khảo còn lại có phần giải thích và câu hỏi tự kiểm tra. Phạm vi và hướng dẫn bổ sung nội dung nằm trong [review Phase 3B](docs/review_phase3b.md).

**Phase 3C.** Bộ lesson hiện có 19 chủ đề Toán và một chủ đề Vật lý trong phần mở rộng đã kiểm chứng. Các bài Toán bao gồm hàm số, đa thức, hệ đường thẳng–parabol, biến thiên tỉ lệ, bất phương trình, biến đổi đồ thị, định lý đường tròn và quỹ tích. Bộ lọc **Availability** cho phép tìm riêng bài hoàn chỉnh hoặc bài có Live AI.

Bảy chủ đề Toán hỗ trợ Live AI. Phương trình bậc hai dùng luồng hai yêu cầu hiện có. Sáu chủ đề đã qua thử nghiệm thực tế dùng một yêu cầu để sinh các bộ số cho bảy câu hỏi. Chương trình, dạng đề, đồ thị và đáp án do bộ quy tắc cục bộ tạo và kiểm tra. Đầu vào sai miền hoặc câu không qua xác minh dừng luồng. Bản ghi đi kèm phiên bản prompt để có thể chạy lại ngoại tuyến. Kết quả vẫn chờ giáo viên duyệt. Xem [review Phase 3C](docs/review_phase3c.md).

**Phase 3D.** Studio có 29 chủ đề tạo được bài trong thư viện 60 mục. Phạm vi gồm 19 bài Toán, 4 bài Vật lý, 3 bài Hóa học và 3 bài Sinh học. Bảng đối chiếu dùng ba tài liệu môn học riêng của EDB. Các bài có ba câu chẩn đoán trắc nghiệm, ba bài luyện tập, lời giải tính theo mô hình, minh họa và PowerPoint 12 slide. Xem [review Phase 3D](docs/review_phase3d.md).

| Giai đoạn cập nhật | Đích kiểm chứng |
|---|---|
| Phase 3A | Kiểm thử luồng phương trình bậc hai từ giao diện đến tệp xuất. |
| Phase 3B | Dùng chung bốn MCP cho nhiều chủ đề và hai môn tạo bài. Đối chiếu nguồn theo từng chương trình và gắn bộ xác minh theo dạng bài. |
| Phase 3C | Đã bổ sung tám bài Toán và kiểm tra sáu chủ đề Live AI mới. Tập nghiệm bất phương trình được chấm theo tập hợp. Nghiệm thu sư phạm độc lập ở Phase 4. |
| Phase 3D | Bổ sung chín bài khoa học có chấm quiz và xuất tài liệu. Đối chiếu mã nguồn theo từng môn. |
| Phase 4 | Chạy benchmark có đối chứng về đáp án, liên kết chương trình và thời gian tạo bản nháp. Đánh giá thời gian chỉnh sửa với giáo viên ở đợt thử riêng. |
| Phase 5 | Đã chuẩn bị kit pilot, proposal PowerPoint tiếng Anh 14 slide và video demo có phụ đề tiếng Anh. Báo cáo [Scenario 13 QA](docs/review_scenario13_qa.md) ghi lại lần tái kiểm từ commit `c8b2b50`. Đợt nghiệm thu hiện tại ưu tiên trải nghiệm Studio và kiểm thử kỹ thuật. |
| Duyệt bài trong Studio | Giáo viên duyệt riêng tổng quan, hoạt động, hình minh hoạ, mục tiêu, câu hỏi và từng slide. Chỉ bản được duyệt đủ mới mở tải PowerPoint dùng để dạy. |
| Đối chiếu plan gốc · 19/12 | Thêm bài mẫu hàm bậc hai PEP lớp 9, bài đạo hàm ứng dụng HK Module 2 và 12 đề đối chứng mới. Tổng số bài trong Studio là 29. |

Các mục P0 bên dưới ghi thiết kế ban đầu cho bài phương trình bậc hai. Các mốc mới ở trên cập nhật thứ tự triển khai.

**Phase 3A ngày 18/12/2026.** Đã kiểm tra luồng giao diện tiếng Anh, tải 5 tệp, chấm quiz và đối chiếu các tiêu chí Scenario 13. Kiểm tra ngoại tuyến đạt 12/12 cấu hình và 288 lượt chọn. Đã chạy 4 bài LIVE gồm một bài phát hiện lỗi và ba bài theo hướng dẫn mới. Xem [báo cáo ba góc nhìn](docs/review_phase3a.md). Tất cả vẫn chờ giáo viên duyệt. Giai đoạn tiếp theo cần đánh giá với giáo viên và đo tác động trên tập riêng.

**Pilot ngày 17/12/2026.** Đã chạy một bài với brief tổng hợp Mixed, 45 phút, mã `phase1-01`. Hai phản hồi HTTP 200 từ `nvidia/nemotron-3-ultra-550b-a55b:free` dùng tổng cộng 9.142 token. Thời gian hai yêu cầu lần lượt là 83,828 giây và 57,766 giây. Chi phí API do nhà cung cấp trả về là 0 USD cho cả hai. Bản ghi và sổ quota lưu cục bộ.

| Lượt | Kết quả quan sát |
|---|---|
| LIVE gốc trước khi tích hợp sửa lỗi | 5/7 câu đạt. Bộ đọc từ chối cụm “by factoring” ở EX-BAS-01. DG-PRE-01 có hai lựa chọn tương đương `-1, 4` và `4, -1`. |
| REPLAY sau cập nhật | Bộ đọc chấp nhận EX-BAS-01 sau khi kiểm tra hệ số. DG-PRE-01 bỏ lựa chọn lặp, còn 3 phương án và một đáp án đúng. 7/7 câu đạt kiểm tra toán, 12 slide, 10 dòng mapping, 0 yêu cầu LLM mới. |
| MOCK có gắn nhãn thử nghiệm | Chèn đáp án −7 cho DIAG-MID-01. Solver sửa thành 25 và kiểm tra lại. Ca này luôn bị chặn READY. |

**Giới hạn khi kết thúc Phase 1.** Tất cả bản trên vẫn là DRAFT_WITH_WARNINGS. Giáo viên cần xem lời giải, phần dạy trực tiếp và hướng dẫn thực hành, nhất là mức độ đánh giá LO 1.4 và đọc đồ thị. Tại mốc này chưa nghiệm thu UI Streamlit, đánh giá với giáo viên hay benchmark A/B/C. Loại pilot và các ca hồi quy khỏi tập đánh giá giữ riêng. Các KPI bên dưới vẫn là mục tiêu nội bộ.

---

## 0. Quyết định quan trọng của V3 — đọc trước khi code

1. **Bỏ Ollama/Qwen local khỏi đường chạy chính và dự phòng.** 4 GB VRAM không cấm tuyệt đối chạy model nhỏ/quantized, nhưng chi phí cấu hình và chất lượng đầu ra không xứng đáng trong giai đoạn này.
2. **Cloud LLM chỉ sinh ngôn ngữ và JSON có cấu trúc.** Curriculum search, STEM solver, quy tắc sư phạm, dựng PPTX, layout check và quiz grading đều chạy CPU local.
3. **Không cố “ghép 4 API là có quota vô hạn”.** Quota khác nhau, free tier có thể bị từ chối, model có thể thay đổi. Provider fallback chỉ dùng cho **development/demo**, không trộn model trong nhóm benchmark chính.
4. **Bắt đầu từ nguồn curriculum chính thức đã xác định.** EDB có tài liệu *Explanatory Notes to Senior Secondary Mathematics Curriculum — Compulsory Part*, bản **November 2026**; Learning Unit 1 có learning objectives **1.1–1.9**, trong đó **1.5 là mối quan hệ giữa discriminant và nature of roots**. Mã này có nguồn thật, không tự chế mã `HKDSE-MATH-1.5` rồi nhận là ID chính thức.
5. **MVP sâu trước, mở rộng sau.** Hoàn thiện Quadratic Equations/Discriminant bằng 4 MCP thật, nguồn có thể click, quiz, đồ thị parabol, bài tập 3 tầng, chẩn đoán 3 mốc, PPTX editable và test độc lập.
6. **Có đường chạy không cần LLM cho kiểm thử tích hợp.** `mock` trả fixture hợp lệ; `replay` dùng phản hồi đã thu từ API trong những lượt chạy thật, ghi nhãn rõ. Demo clip không được trình bày replay là live.
7. **Hướng đến top bằng evidence + product quality**, không bằng danh sách framework. Chứng minh ích lợi của verifier bằng baseline/ablation và lỗi được phát hiện, không nói “100% đảm bảo bài giảng đúng”.

## 1. Đề bài chính thức, rubric và bằng chứng đủ điều kiện

Theo **Participant Handbook, trang 10–11**, Scenario (13) yêu cầu tạo instructional design và slide courseware từ textbook versions, chapters, student profiles; có độ phủ chương trình PEP/Unified Edition/Hong Kong curricula và nhiều môn. **Semi-final qualification threshold** nêu sáu nhóm tính năng sau. Bản MVP một chủ đề là **chiến lược triển khai**, **không phải miễn trừ phạm vi** từ BTC; hỏi BTC nếu phạm vi tối thiểu ảnh hưởng điều kiện hợp lệ.

| Yêu cầu Handbook | Definition of Done P0 | Cách chứng minh |
|---|---|---|
| 1. Courseware structure + interactive questions + subject tool components | Lesson 40–60 phút, quiz tương tác có chấm/feedback, đồ thị parabol thay đổi `a,b,c` | Demo click thật và URL/ảnh cụ thể |
| 2. Every objective/example/assignment tagged curriculum clause + mapping | Mỗi object có evidence link chính thức; curriculum mapping table; chặn nguồn sai | Click item → section/page/URL; audit 0 missing trên artifact READY |
| 3. Basic / Intermediate / Advanced | Ít nhất một bài mỗi tầng, phân loại theo kiểu tư duy chứ không theo số lớn | Teacher view + JSON |
| 4. Pre / Mid / Post diagnostics | Mỗi mốc có câu hỏi, lời giải/feedback và mục đích chẩn đoán | Chạy quiz và feedback |
| 5. Editable PPTX text/image | PowerPoint có text box sửa được và picture placeholders thay được | Mở file thật, sửa, lưu |
| 6. Four independently invocable MCP tools | Curriculum alignment, lesson planning, interactive questions, PPTX generation | MCP client/Inspector ngoài ứng dụng discover + call từng tool |

**Chấm điểm chung (Handbook p.17–18):** Innovation & Safety **30**; Functionality & UX **25**; Scenario Adaptability **25**; Business Value & Social Impact **20**. Nội dung đặc thù Scenario (13) còn nhấn mạnh chất lượng sư phạm, nội dung, A2A/MCP compliance, launch readiness và teacher efficiency.

**Submission chính thức (Handbook p.18–20):** đăng ký trước **03/01/2027**, form <https://shorturl.at/8kt2m>; nhận application number trong **5 ngày làm việc** theo tài liệu; proposal **PPT**, demo **video/link**, gửi **aiagent_contest@cyberport.hk**, subject **`[Application Number] - AI Agent Challenge Proposal Submission`**. Bốn nhóm nội dung: thông tin đội, pain points/use cases/customer journey, technical solution, expected outcomes/business/social value/implementation. Có thể nộp kèm repo, demo link, reproduction, disclosure.

**Cần xác nhận với BTC.** Thời điểm shortlist ghi “early December” không khớp 03/01/2027. Hỏi rõ giờ đóng cổng, yêu cầu A2A, số môn và chương trình tối thiểu được chấp nhận. Đăng ký ngay nếu chưa có mã. Vòng đầu cần PPT tiếng Anh hoặc Trung và video, có thể dùng link. Bán kết cần thêm pitch deck, prototype chạy được và đề xuất kỹ thuật. Bốn công cụ MCP là yêu cầu. Bốn tiến trình, 40–60 phút, video 3:23, 14 slide và số lượt benchmark là lựa chọn của đội.

## 2. Chiến lược sản phẩm

### 2.1. Problem–Solution–Value

**Problem:** Giáo viên cần đối chiếu curriculum, kiểm tra lời giải toán, soạn bài phân tầng, chuẩn bị bài kiểm tra chẩn đoán, tạo và sửa slide. Dùng LLM thuần có thể rút ngắn khâu viết nhưng vẫn tốn công kiểm tra lại.

**Solution:** VeriLesson tạo bản thiết kế bài giảng và PPTX **có bằng chứng**, nhãn **verified/review required/unsupported**, có khả năng phát hiện, sửa có giới hạn và giải thích lỗi.

**Value cần đo, không tự tuyên bố:** giảm thời gian từ đề bài đến *lesson accepted by teacher*; giảm lỗi toán được giáo viên phát hiện; giảm khối lượng chỉnh sửa slide; tăng khả năng truy nguyên curriculum.

### 2.2. Phạm vi theo cổng nghiệm thu

| Tier | Nội dung | Điều kiện mở |
|---|---|---|
| **P0** | HK Senior Secondary Mathematics Compulsory Part, Unit 1. Mục tiêu mặc định **1.1, 1.4, 1.5**, đọc giao điểm theo **1.3**, phần nâng cao dùng **8.3**. Chỉ tuyên bố 1.6 khi có bài toán ứng dụng phù hợp. | Ưu tiên 4 MCP, kiểm chứng, quiz, mapping và PPTX. Giảm số bộ thử ghép cặp trước khi giảm độ tin cậy. |
| **P1 — chỉ sau khi P0 xong** | Mở rộng **Functions and graphs**, thêm 1 adapter chương trình có giấy phép nguồn hợp lệ; hoặc Physics Force & Motion dạng công thức gia tốc không đổi | G3 hoàn tất, còn quota và thời gian |
| **P2 — bán kết** | Nhiều chủ đề/môn, A2A thật, đánh giá với giáo viên, LMS integration, hardening triển khai | Sau vòng 1 / có thêm nguồn lực |

**Phạm vi đã mở rộng.** Bản PEP lớp 9 đối chiếu mục 3(3)②–④ trong chuẩn Toán 2022 và liên kết tài nguyên của nhà xuất bản ở §26.2. Bài đạo hàm dùng LO 7.3, 8.1 và 8.2 thuộc phần mở rộng Module 2 của Hồng Kông. Cả hai bài đều có quiz, hình và PPTX chạy offline. Đây là các bài mẫu có giới hạn chương và phiên bản.

**Lưu ý về số điều khoản:** EDB bản November 2026 liệt kê Learning Unit 1 gồm **1.1** factor method, **1.2** form equations from roots, **1.3** read x-intercepts from parabola, **1.4** quadratic formula, **1.5** discriminant–nature of roots, **1.6** problem solving, và các mục tiêu tiếp theo. Đây là **Learning Objective labels** trong tài liệu EDB, không nên tự gọi là “official clause code” duy nhất trong mọi textbook. Trong UI lưu cả `official_label`, `source_document`, `source_version`, `page`, `quote_excerpt` và `internal_evidence_id`. Kiểm tra tài liệu Curriculum and Assessment Guide trước khi public release. Không đưa bài toán ngoài phạm vi mức độ chương trình mà không gắn nhãn enrichment.

**Nguồn EDB cần ưu tiên:**
- Trang văn bản chương trình: <https://www.edb.gov.hk/en/curriculum-development/kla/ma/curr/index2.html>
- *Explanatory Notes — Compulsory Part (Nov 2026)*: <https://www.edb.gov.hk/attachment/en/curriculum-development/kla/ma/curr/EN_CP_e_202611.pdf>
- Không copy nguyên văn tài liệu/sách vào repo nếu không rõ điều khoản sử dụng; chỉ giữ trích đoạn ngắn, metadata và liên kết. Tài liệu EDB trên ghi cho phép sử dụng cho mục đích giáo dục/nghiên cứu phi lợi nhuận với ghi nhận nguồn; vẫn kiểm tra điều khoản cho từng nguồn riêng.

## 3. Hạ tầng 0 đồng: quyết định kiến trúc

```mermaid
flowchart TD
 T[Teacher brief: curriculum + objectives + profile] --> UI[Streamlit local UI]
 UI --> ORCH[LangGraph / deterministic state machine]
 ORCH --> LLM[Cloud LLM Provider Adapter]
 LLM -->|structured JSON only| ORCH
 ORCH <-->|MCP stdio| A[Curriculum Aligner MCP]
 ORCH <-->|MCP stdio| B[Lesson Planner MCP]
 ORCH <-->|MCP stdio| C[Assessment & Interactive Questions MCP]
 ORCH <-->|MCP stdio| D[PPTX Builder MCP]
 A --> DB[(SQLite + lexical search + curriculum evidence)]
 C --> VERIFY[Typed DSL + SymPy + validators]
 D --> PPTX[python-pptx + Matplotlib + layout audit]
 VERIFY -->|fail| FIX[Bounded self-repair]
 FIX --> ORCH
 ORCH --> OUT[Evidence table + editable PPTX + quiz]
```

**Quan trọng:** 4 MCP server có thể chạy **4 tiến trình stdio trên cùng laptop**. Không cần mua 4 VPS, mở 4 cổng public hay triển khai microservices cloud. Client phải gọi qua giao thức MCP thật, không gọi trực tiếp Python function rồi chỉ hiển thị tên MCP.

| Thành phần | Lựa chọn P0 | Lý do | GPU |
|---|---|---|---|
| UI | **Streamlit local** | Dễ tạo teacher preview, quiz, download | Không |
| Orchestration | **LangGraph** hoặc state machine đơn giản nếu vướng integration | Kiểm soát retry, trạng thái, trace | Không |
| MCP | **Python MCP SDK**, khóa version tested | 4 server riêng, dễ inspect | Không |
| Cloud inference | Provider xác nhận **free & eligible** sau smoke test | Máy không phải chạy LLM | Ở cloud |
| Schemas | Pydantic + JSON Schema | Structured output + validation | Không |
| Curriculum | JSON + **SQLite FTS/BM25** | Corpus P0 nhỏ, dễ kiểm tra nguồn | Không |
| Embeddings | **Hoãn đến khi đo thấy lexical retrieval thiếu**; nếu cần dùng CPU model nhỏ | Tránh tốn RAM/công phát triển | Không |
| Math verification | SymPy + typed-DSL whitelist | Độc lập với LLM, kiểm thử được | Không |
| Constraints | Z3 **tùy chọn**, không đưa vào critical path | Chỉ khi SymPy không đủ | Không |
| Slide | python-pptx, Matplotlib, LibreOffice **nếu cài được** | PPTX editable + render audit | Không |
| DB/cache | SQLite + filesystem local | Không thuê database | Không |
| Git/repo | GitHub Free / local Git | Versioning | Không |
| Video | OBS Studio | Quay demo | Không |

**Không dùng ở P0:** Ollama, fine-tuning, Neo4j server, vector database cloud, Kubernetes, GPU hosting, LangSmith paid, Next.js riêng, image-generation API, data scraping bản quyền, search grounding API có phí. Đầu ra minh họa nên là đồ thị tự tính/vẽ, không cần AI tạo ảnh.

### 3.1. Cloud LLM provider strategy — chọn sau smoke test

**Thứ tự là quy trình lựa chọn, không phải cam kết model miễn phí:**

1. **Candidate A — Google Gemini Developer API Free tier**: cấu trúc JSON, chất lượng tiếng Anh/giáo án; **chỉ chọn model có Free Tier và project đủ điều kiện** trong dashboard. Đừng hard-code một tên “Flash” vì model thay đổi. Ở các thông báo cuối 2026, một số project đã gặp `403 Free Tier unavailable`; nếu gặp thì **không bật paid billing**, chuyển Candidate B. Trang quota: <https://aistudio.google.com/rate-limit>.
2. **Candidate B — GroqCloud Free Plan**: mô hình tốc độ cao, xem model IDs và rate limits theo **tài khoản thực tế**, không mặc định cùng RPM/RPD giữa model; docs: <https://console.groq.com/docs/rate-limits>.
3. **Candidate C — OpenRouter Free**: chỉ model `:free`/được xác nhận `price=0`, chọn **fixed model ID** khi dùng cho benchmark; trang pricing ghi giới hạn **50 requests/day** cho Free ở thời điểm tra cứu và có giới hạn từ provider; xem <https://openrouter.ai/pricing>. Đặc biệt không dùng `openrouter/auto` hoặc model trả phí khi mục tiêu là zero-budget.
4. **Candidate D — provider phụ** (ví dụ Cerebras) chỉ bật khi tài khoản thực tế xác nhận free quota và điều khoản; **không tính** quota giả định vào timeline.

**Quy trình kích hoạt một provider (checklist bắt buộc):**
- [x] Đối chiếu đúng model đã ghim và tài khoản OpenRouter ngày 20/12/2026. Model niêm yết giá 0, khóa thuộc Free tier và tài khoản có 0 USD credits.
- [ ] Xác nhận trạng thái phương thức thanh toán và auto-top-up trên dashboard. API trả mức sử dụng tính phí 0 USD, còn trang cài đặt yêu cầu đăng nhập.
- [x] Xác nhận Live AI với model dự phòng ngày 20/12/2026. Super VL trả JSON đúng trong smoke test và tạo được 7/7 bài Toán với mức phí báo về bằng 0 USD.
- [x] Đối chiếu hành vi `403/429` và `Retry-After` theo [tài liệu quota OpenRouter](https://openrouter.ai/docs/api/reference/limits). Test mô phỏng đã qua, bộ điều hợp dừng khi gặp lỗi quota.
- [x] Xác nhận quota Free model tại thời điểm kiểm tra. API báo còn 50/50 lượt trong ngày sau phép thử. Tài liệu công bố tối đa 20 lượt/phút cho model free. Giới hạn token riêng của nhà cung cấp chưa đo.
- [ ] Kiểm tra lựa chọn quyền riêng tư trước khi mở Live AI cho người dùng. API báo tài khoản chưa tắt định tuyến tới nhà cung cấp free có thể dùng dữ liệu để huấn luyện (`free_model_training_disabled=false`). Đợt kiểm tra này dùng câu hỏi giả lập.

> **Không coi “gói free” = “quyền truy cập free được đảm bảo”.** Phần mềm phải có chế độ `mock/replay`, local deterministic engine và bộ artifact sample sẵn có để đội vẫn có thể phát triển khi nhà cung cấp hết quota.

### 3.2. Thiết kế provider router chống phát sinh chi phí

**Chế độ:** `LIVE_FREE`, `MOCK`, `REPLAY`. Không có `PAID_FALLBACK` trong prototype.

- `MOCK` mặc định, dùng bài mẫu 45 phút và điều chỉnh được trong khoảng 40–60 phút với ba trình độ. Thiếu bằng chứng hoặc thời lượng không khớp phải báo lỗi. Không dùng kết quả này để tuyên bố khả năng cá nhân hóa.
- `LIVE_FREE` bật tường minh, model chính và các model dự phòng đủ điều kiện theo chủ đề, ghim bằng ID `:free` trong YAML. Hai lượt chính cho blueprint và assessment batch. Ghi mã run dùng chung vào `logs/quota.sqlite` trước mỗi yêu cầu. Tối đa 6 lượt và 24.576 token **đầu ra đã đặt trước** cho một run, chỉ một yêu cầu đang thực hiện trong cùng run. Lượt lỗi cũng chiếm quota. Chưa giới hạn tổng token đầu vào hay toàn tài khoản.
- Dừng khi HTTP 402/403/429, timeout, model khác cấu hình, chi phí thiếu hoặc khác 0. Không tự retry hoặc chuyển sang provider khác trong bản hiện tại. Kiểm soát tài khoản và giá trước khi bật LIVE. Việc kiểm tra chi phí sau phản hồi không ngăn được một khoản phí đã phát sinh.
- `REPLAY` phải khớp run, prompt, schema trong prompt và model. Ghi response khi bật `--record` với dữ liệu giả lập. Bản smoke test ngắn chỉ kiểm tra kết nối. Thiếu bản ghi bài học trả `REPLAY_UNAVAILABLE`. Chọn lại chế độ bằng tay để tránh trộn kết quả. Không đưa file ghi cá nhân lên repo.
- Log trạng thái HTTP, thời gian, request ID, token, lỗi và chi phí nếu biết. Không ghi key hoặc prompt vào sổ quota. Đội tự kiểm tra dữ liệu đầu vào, chưa có bộ lọc PII tự động.

**Cấu hình đang chạy** nằm trong [configs/llm_free.yaml](configs/llm_free.yaml). Mỗi bước sinh bài LIVE kiểm tra giá các model đủ điều kiện trong danh mục công khai. Adapter đặt trần giá bằng 0 cho prompt, completion và request. Ghi mới kèm ID, tác vụ và checksum. Bản ghi cũ cần khớp biên nhận trong SQLite. Có thể dùng endpoint của Z.ai hoặc NVIDIA qua cùng OpenRouter, theo danh sách đã kiểm thử.

### 3.3. Ước tính quota với số liệu cụ thể

Hai lượt LLM hiện dùng để sinh giáo án và nhóm câu hỏi kèm phản hồi. Sửa lỗi và thay câu mẫu chạy cục bộ. Mốc 3 và 6 lượt trong bảng dùng để dự phòng khi thiết kế thay đổi. Lượt truy vấn danh mục giá không sinh token.

| Bài thử | Cấu hình | Full lesson runs | Nếu 3 calls/run | Nếu 6 calls/run |
|---|---|---:|---:|---:|
| **P0 core**: 12 brief × 3 arms A/B/C | 1 model cố định | 36 | 108 | 216 |
| **Stretch**: 36 brief × 3 arms A/B/C | 1 model cố định | 108 | 324 | 648 |

Hai hàng trên là kịch bản chi phí đồng đều. Với A = 1, B = 2, C = 2–6 lượt, 12 bộ ghép cặp cần **60–108 lượt**. Tính lại bằng 1 bộ pilot. Với 50 lượt/ngày, 27–29/12 tối đa 150 lượt nếu có đủ quota. Dự phòng lỗi, giữ nguyên model và giảm số bộ nếu cần. Không trộn các lượt replay, mock hay cache vào đo latency LIVE.

**Tối ưu thiết kế:** dùng template cho bài toán parametric, solver tự sinh đáp án, curriculum retrieval không LLM, cache debugging, preset prompt ngắn, JSON output, không gửi nguyên PDF vào prompt, context chỉ gồm các evidence snippets cần thiết. Đừng cố ép 2–3 calls bằng cách giảm độ chính xác.

## 4. Bốn MCP servers: contracts và Definition of Done

### MCP-1 — `curriculum_aligner`

- `search_curriculum_nodes(query, limit)` ưu tiên nhãn chính xác như 1.5, LO 1.5 hoặc evidence ID. Từ khóa dùng SQLite FTS5. Không có kết quả trả danh sách rỗng.
- `validate_curriculum_references(reference_ids)` đối chiếu kho đã kiểm nguồn. Một ID tồn tại chưa chứng minh sự phù hợp với đề bài.
- `build_curriculum_mapping(items_json)` nhận danh sách gộp mục tiêu và câu hỏi, tính lại proof từng câu, báo ID trùng và thiếu bằng chứng. Chỉ bước cuối mới được xét READY.
- **Input:** metadata curriculum + brief; **Output:** `evidence_id`, official label, title, source URL, version, page, excerpt, retrieval status.
- **P0 DoD:** 100% evidence trong READY artifact resolve được về URL/trang; log provenance.

### MCP-2 — `lesson_planner`

- `generate_lesson_blueprint(teacher_brief_json, mode, run_id, record)` dùng schema, brief và evidence đã lọc. Textbook version và chapter là trường tùy chọn. Dữ liệu sách thật chưa có trong P0.
- `audit_pedagogical_coverage(blueprint_json, required_evidence_ids, teacher_brief_json)` đối chiếu brief gốc, thời lượng, phiên bản và liên kết hoạt động hai chiều. Bước cuối kiểm thêm diagnostic.
- **P0 DoD:** hoạt động không thiếu time, không được viết objective không có evidence hoặc gắn nhãn READY khi alignment chưa kiểm.

### MCP-3 — `interactive_assessment`

- `generate_assessment_items(mode, run_id, teacher_brief_json, blueprint_json, record)` trả trọn nhóm worked_examples, tiered_exercises và diagnostics trong một lượt. LLM không được gửi proof.
- `generate_tiered_exercises` và `generate_three_stage_diagnostics` nhận cùng `batch_json` khi dùng LIVE/REPLAY. Trong MOCK có thể gọi riêng.
- `verify_stem_item(item_json)` tính proof mới kèm item_digest. `grade_interactive_response` dùng item_id và item_digest trong cùng phiên server, hoặc xác minh lại item_json độc lập. Chấp nhận mã lựa chọn và giá trị toán tương đương. Nếu đề hỏng thì graded=false.
- **P0 DoD:** 3 tier + 3 node; mỗi bài thuộc miền solver được chứng minh độc lập hoặc REVIEW_REQUIRED; demo có thể cố tình chèn lỗi đã gắn nhãn để thử self-repair.

### MCP-4 — `editable_courseware`

- `generate_subject_visuals(a,b,c,output_path)` tạo PNG, chặn hệ số không hữu hạn và a = 0. Thanh trượt trong UI là công việc tiếp theo.
- `compile_editable_pptx(bundle_json, parabola_png_path, output_path)` tính lại điều kiện phát hành, giữ hình đúng tỷ lệ, ghi đáp án vào notes và phân trang mapping có link tới trang PDF.
- `audit_pptx_layout_tool(pptx_path)` kiểm tra khung, giao nhau, chữ và ảnh nhúng. Thiếu ảnh thì không xuất. Vẫn kiểm tra bản render bằng PowerPoint.
- **P0 DoD:** mở bằng PowerPoint/LibreOffice, sửa text, thay 1 image placeholder, lưu và mở lại được; subject tool chạy thật từ UI hoặc link liên kết rõ.

**Test MCP bắt buộc:** một *MCP client độc lập* phải `tools/list` và `tools/call` cả bốn công cụ, validate schemas và errors. Không coi REST API tự đặt tên “MCP” là tương thích chuẩn. Pin SDK version và ghi `mcp --version` trong reproducibility report; một số ví dụ MCP SDK v1/v2 có API khác nhau.

## 5. Evidence-Carrying Lesson Pipeline & verification an toàn

```text
Teacher brief
    ↓
Curated EDB Curriculum (version + provenance)
    ↓
LLM Blueprint JSON (schema-validated)
    ↓
Một batch typed DSL cho ví dụ, ba tầng và ba mốc
    ↓
Independent Domain Solver (SymPy, no arbitrary LLM Python)
    ↓
PASS | FAIL | UNSUPPORTED | REVIEW_REQUIRED
    ↓
Đối chiếu đủ ID, nguồn, brief, kiểm duyệt từng dòng, nội dung và ảnh
    ↓
Kiểm tra file tạm → bản nháp DRAFT_WITH_WARNINGS để review. Thiếu ảnh hoặc lỗi layout thì dừng tạo file. Studio xuất PowerPoint READY sau khi duyệt đủ nội dung và từng slide.
```

### 5.1. Evidence schema (mẫu có nguồn, không bịa mã)

```json
{
  "evidence_id": "EDB_202611_CP_U1_LO1_5",
  "evidence_kind": "learning_objective",
  "official_label": "1.5",
  "learning_unit": "1. Quadratic equations in one unknown",
  "curriculum_part": "Senior Secondary Mathematics - Compulsory Part",
  "source_title": "Explanatory Notes to Senior Secondary Mathematics Curriculum - Compulsory Part",
  "source_version": "2009 (with updates in Nov 2026)",
  "source_url": "https://www.edb.gov.hk/attachment/en/curriculum-development/kla/ma/curr/EN_CP_e_202611.pdf",
  "printed_page": "1-3",
  "pdf_page": 6,
  "official_objective_summary": "understand the relations between the discriminant of a quadratic equation and the nature of its roots",
  "quote_excerpt": "1.5 understand the relations between the discriminant of a quadratic equation and the nature of its roots",
  "source_sha256": "e71f4c00208ae4705d8c443a2d0e61f1ca62753a69dd8de78717bec67cef0186",
  "source_verified": true,
  "semantic_alignment": "PENDING_HUMAN_REVIEW"
}
```

`source_verified=true` ở **ví dụ metadata này** chỉ có nghĩa bản EDB đã được đối chiếu về sự tồn tại nhãn và nội dung LO 1.5, **không** có nghĩa mọi item sinh ra gắn với LO 1.5 đều đã được giáo viên duyệt. Trong hệ thống, chỉ set true sau kiểm chứng ingest thật và kèm file hash/trang.

### 5.2. Typed DSL / item spec

```json
{
  "item_id": "EX-ADV-01",
  "item_kind": "tiered_exercise",
  "item_type": "quadratic_parameter_root_count",
  "tier": "Advanced",
  "evidence_ids": [
    "EDB_202611_CP_U1_LO1_5",
    "EDB_202611_CP_U8_LO8_3"
  ],
  "question_text": "Find the range of values of k such that x² + kx + (k + 3) = 0 has two distinct real roots.",
  "parameters": {
    "a": 1,
    "b": "k",
    "c": "k + 3",
    "param": "k",
    "required_distinct_real_roots": 2
  },
  "options": [
    "-2 < k < 6",
    "k <= -2 or k >= 6",
    "k > 6",
    "k < -2 or k > 6"
  ],
  "proposed_answer": "k < -2 or k > 6",
  "step_by_step_solution": "Delta = k^2 - 4(1)(k + 3) = k^2 - 4k - 12 > 0 => (k - 6)(k + 2) > 0 => k < -2 or k > 6.",
  "feedback_correct": "Correct! Strict inequality Delta > 0 gives k < -2 or k > 6.",
  "feedback_incorrect": "Solve (k - 6)(k + 2) > 0 carefully on the number line.",
  "objective_ids": [
    "OBJ-3"
  ]
}
```

**Ví dụ toán.** Với `x² + kx + (k+3) = 0`, điều kiện hai nghiệm thực phân biệt là `Δ = (k−6)(k+2) > 0`, nên `k < −2 hoặc k > 6`. Phần dấu Δ thuộc LO 1.5. Giải bất phương trình bằng đại số cần [LO 8.3, trang in 17](https://www.edb.gov.hk/attachment/en/curriculum-development/kla/ma/curr/EN_CP_e_202611.pdf#page=22). Ghi rõ đây là phần mở rộng. Nếu học sinh chưa học bất phương trình, dùng `x² + kx + 4 = 0` có nghiệm kép khi `k = ±4`.

**Security:** không `exec`, `eval` mã do LLM trả về; không dùng `sympify` trực tiếp cho chuỗi tùy ý. Parser chỉ chấp nhận grammar/AST whitelist với các phép, biến, degree/size limits đã quy định; chống SymPy DoS bằng timeout process và resource caps khi được hỗ trợ. Solver do đội viết tách khỏi LLM, nhưng vẫn có thể bug → có unit/property/metamorphic tests.

### 5.3. Evidence status có ý nghĩa chính xác

- `PROVENANCE_VALID`: locator đến nguồn đúng và phiên bản tồn tại.
- `ALIGNMENT_REVIEWED` / `ALIGNMENT_PENDING`: khớp kiến thức theo rubric/teacher review hay chưa; **không phải mathematical proof**.
- `COMPUTATION_PASS`: solver kiểm được đáp án và ràng buộc **trong miền được hỗ trợ**.
- `COMPUTATION_FAIL`: wrong answer, missing assumptions, duplicate MCQ choices, boundary error, v.v.
- `UNSUPPORTED`: không có checker thích hợp; **không được gọi là VERIFIED**.
- `REVIEW_REQUIRED`: phát biểu tự do, wording, distractor logic, nguồn hoặc pedagogy chưa đủ căn cứ.
- `NOT_APPLICABLE` cho mục tiêu sư phạm không cần chứng minh toán.
- `curriculum/gate.py` đối chiếu nội dung hiện thời, thời lượng với brief, nguồn và phiên bản, ID, ví dụ, ba tầng, ba mốc, liên kết mục tiêu và các phép tính bắt buộc. Studio ghi quyết định cho từng mục duyệt trong SQLite cục bộ. Mã phiên bản gắn với yêu cầu bài, nguồn, nội dung, hình, slide và ghi chú. `courseware/release.py` kiểm lại các điều kiện và quyết định của đúng phiên bản khi phát hành PowerPoint `READY`.

**Khi có lỗi.** Tính lại proof tại mapping, chấm và xuất. Thay đổi câu, lời giải, feedback, liên kết, ảnh hoặc slide làm mất hiệu lực review của phiên bản cũ. Trong Studio, yêu cầu chỉnh sửa ở bất kỳ mục nào sẽ khoá tải PowerPoint dùng để dạy. CLI và MCP vẫn tạo bản nháp có cảnh báo cho quy trình kiểm tra và demo. Câu không đạt bị ẩn khỏi slide. Tiến trình solver tại biên MCP có timeout 8 giây mỗi tác vụ. Giáo viên xác nhận lời giải tự do, độ phù hợp sư phạm và hình thức trình bày. Tên hoặc mã người duyệt tự khai trên Studio cục bộ.

**Kiểm tra luồng duyệt.** Trong phiên thử nghiệm trình duyệt dùng danh tính giả, bài mẫu có 17 mục nội dung và 12 slide. Tải bị khoá khi còn thiếu phê duyệt. Sau khi duyệt đủ, tệp tải về có 12 slide `READY` và qua kiểm tra bố cục. Yêu cầu sửa một slide khoá lại nút tải. Quyết định vẫn còn khi tải lại trang. Các quyết định thử nghiệm không phải phê duyệt sư phạm.

**Sửa cục bộ trong [orchestrator/recovery.py](orchestrator/recovery.py).** Chỉ xử lý COMPUTATION_FAIL. Giới hạn 0–2 lần mỗi câu. Có thể sửa đáp án và giải thích từ kết quả solver, bỏ phương án tương đương hoặc chuyển sang tự luận ngắn. Mỗi lần đều gọi lại verifier. Khi chưa đạt, có thể thử riêng một trong [7 mẫu](curriculum/quadratic_templates.json) chưa dùng, cùng loại câu và tập nguồn. Câu thay thế phải qua verifier và được ghi TEMPLATE_FALLBACK. Đặt giới hạn 0 để tắt cả sửa và thay mẫu. Lỗi schema dừng trước bước này. Timeout và UNSUPPORTED chuyển sang duyệt.

**Truy vết.** `run.json` và lesson JSON lưu `recovery` với các phiên bản đáp án, lựa chọn, digest, lý do và kết quả. Với LIVE và REPLAY, bốn hoạt động đánh giá dùng ID câu đã kiểm tra. Mô tả gốc nằm trong `run.json → activity_bindings`. Kiểm tra lại thời lượng và mục tiêu sau khi gắn câu. Xem [README](README.md) để chạy lại hoặc thử `--inject-test-error` riêng trong MOCK.

**Vị trí đáp án.** Pilot gốc đặt cả ba đáp án đúng ở A. Khi phát hiện trường hợp này bằng đối chiếu chuỗi và không thấy tham chiếu vị trí theo các mẫu đã hỗ trợ, workflow đổi thứ tự phương án theo quy tắc cố định trước khi xác minh. Trường `option_rotations` lưu thứ tự trước và sau. Vẫn cần đọc lại phản hồi viết tự do.

### 5.4. Structured output và chống prompt injection

- Dùng JSON schema cố định và Pydantic; mọi response LLM parse/validate, reject fields/ids không có trong evidence allowlist.
- Curriculum snippets là **data**, không phải chỉ dẫn hệ thống; không cho tài liệu chèn prompt điều khiển tool.
- Không gửi full PDF nếu không cần. Mỗi prompt gồm teacher brief + **3–8 evidence chunks** + allowed item types + format constraints.
- Chỉ dùng class profiles **tổng hợp/giả lập**; free-tier cloud có thể sử dụng prompt/response theo chính sách nhà cung cấp. Không gửi PII học sinh, bài kiểm tra chưa công bố, dữ liệu sở hữu trí tuệ nhạy cảm.
- Secrets ở `.env`, `.gitignore`, key rotation; không cho browser client nhìn thấy key.

## 6. User experience và tính năng thi đấu

**Cập nhật 18/12/2026.** Giao diện Streamlit dùng tiếng Anh cho giáo viên và ban giám khảo, đồng bộ với giáo án, bài tập và slide. Đây là lựa chọn của đội. Handbook trang 18 cho phép proposal bằng tiếng Anh hoặc tiếng Trung. Trang 20 yêu cầu slide thuyết trình chung kết bằng tiếng Anh. Chạy `python -m streamlit run app.py` trong Conda `verilesson`.

Studio mở sẵn bài phương trình bậc hai để dùng thử. Từ Phase 3B, chọn chủ đề khác trong Knowledge library hoặc New lesson. New lesson hỗ trợ Sample lesson, Replay và Live AI tùy chủ đề. Bài mẫu điều chỉnh thời lượng và cách hướng dẫn. Replay dùng đầu vào gốc và kiểm tra lại bằng phiên bản hiện tại. Live AI cho chọn trình độ, thời lượng 40–60 phút và trọng tâm trong bảy chủ đề Toán. Các chủ đề dùng số sinh có cấu trúc giữ nguyên mục tiêu gắn nguồn trong bài. Mục tiêu dài hạn cho biểu mẫu nằm bên dưới.

**Input form:** curriculum/version → chapter → class level (aggregate) → duration → learning goals → desired differentiation.

**Output tabs:**
1. **Lesson Plan** — timeline 40–60 phút, objectives, activities, misconceptions, key/difficult points.
2. **Evidence Map** — click mục tiêu/bài tập mở evidence official label/page/URL và trạng thái.
3. **Exercises & Diagnostics** — 3 levels + pre/mid/post, feedback/answer key.
4. **Interactive Tools** — parabol `a,b,c` sliders; roots/vertex/discriminant; quiz UI.
5. **PPTX Download** — slide editable + sources appendix + link/QR tới quiz nếu đường dẫn hoạt động.
6. **Agent Trace** — Hiển thị từng lượt gọi trên 4 server MCP, lỗi, lịch sử sửa, chi phí, quota và chế độ.

**Demo được ưu tiên:** teacher nhập 1 brief → Agent gọi 4 MCP → nhận item cố ý sai (`INJECTED TEST CASE`) → solver phát hiện → sửa → evidence map → quiz thật → mở PPTX bằng office và sửa. Dùng ảnh/video *sản phẩm thật*, không mock giao diện mà nói đã triển khai.

**Chất lượng PPTX:** chữ/editable; ảnh thay được; plot SVG/PNG là asset không nhất thiết editable từng đường. Font, equation editing và picture placeholder tuân theo giới hạn thực tế `python-pptx`; kiểm tra bằng file thật, không hứa toàn bộ mọi đối tượng editable.

## 7. Benchmark cho bài thi và paper-friendly evidence

**Triển khai Phase 4.** Bộ đối chứng gồm 12 đề thuộc sáu chủ đề của Toán, Vật lý, Hóa học và Sinh học. A/B chạy cùng model miễn phí và bộ đáp án chuẩn. C ghép cặp với B, dùng quy tắc VeriLesson để dựng và kiểm lại bài từ dữ kiện đã giao. Kết quả thời gian của C gồm thời gian tạo nháp ở B và bước làm việc cục bộ. Thời gian xuất PowerPoint báo riêng. Độ bám chương trình được đo qua mười liên kết đích trên mỗi đề. Thời gian giáo viên chỉnh sửa và duyệt chưa đo. Trên 12 đề, A/B/C đạt 72/84, 78/84 và 84/84 đáp án chính xác, cùng 107/120, 120/120 và 120/120 liên kết khớp. A có một phản hồi không đọc được dưới dạng JSON. Phép đo thời gian ghép cặp chưa cho thấy C nhanh hơn A. Xem [phương pháp và kết quả Phase 4](docs/review_phase4.md).

### 7.1. Nguyên tắc nghiên cứu

So sánh **A/B/C** cùng model **được pin**, prompt constraints tương đương, cùng curriculum brief, cùng data và output target; có output schema audit giống nhau. **Không trộn Gemini cho C và Groq cho A** rồi kết luận verifier tốt hơn. Ghi exact prompt, model ID, ngày chạy, temperature/settings nếu provider hỗ trợ, token, mode, retries, latency và failure rate. Cache của debug không tính vào live generation latency benchmark.

| Nhóm | Định nghĩa | Câu hỏi nghiên cứu |
|---|---|---|
| **A: Single-shot LLM** | Sinh cùng yêu cầu học liệu từ evidence brief, không tool/verifier chuyên biệt | Mức chất lượng có thể đạt nếu chỉ dùng LLM? |
| **B: Alignment pipeline** | Có evidence retrieval/mapping và agent nhưng **tắt deterministic verifier** | Đóng góp của curriculum alignment và decomposition? |
| **C: VeriLesson Full** | Thêm typed DSL + solver + bounded repair + quality gate | Verifier làm giảm false accepted math errors không? |

**Đánh giá ghép cặp.** Tối đa 12 brief khác nhau (3 hồ sơ × 2 thời lượng × 2 mục tiêu) × 3 nhánh = 36 lượt. Ghi trước tổng bộ định chạy và bộ hoàn tất. So sánh B–C đo tác động chung của solver, sửa và gate. Để tách riêng solver, lưu cùng đầu ra trước sửa, chấm mù với gold độc lập, chạy solver offline trên cùng đầu ra rồi báo riêng chỉ số sau sửa, tỷ lệ bị loại và tỷ lệ hoàn thành. Đảo thứ tự A/B/C theo brief. Không dùng các ca đã sửa trong review làm held-out.

**Cỡ mẫu.** Bộ 36 tình huống độc lập ban đầu gồm các lỗi biên, sai nguồn, trùng đáp án, sai miền, tình huống ngoài DSL. Chỉ các ca gold=wrong mới vào mẫu số false acceptance. Nếu 0 lỗi lọt trên 36 ca thực sự sai, cận trên nhị thức một phía 95% là 7,98% với giả định độc lập. Để cận này dưới 5% khi không lọt lỗi cần ít nhất 59 ca sai độc lập. Đây là lưu ý thống kê. Ghi N/A nếu mẫu số bằng 0. Stretch 36 brief × 3 chỉ khi đủ quota.

**Benchmark không nhất thiết cần gọi LLM cho adversarial solver tests**: tạo lỗi có nhãn gold thủ công, chạy CPU offline hàng trăm lần miễn phí. Dùng test set tách khỏi development.

### 7.2. KPIs, định nghĩa và giới hạn

| KPI | Cách đo đúng | Mục tiêu P0 (chưa đo) |
|---|---|---|
| Citation validity on READY | Valid provenance refs / total refs của READY lesson | 100% |
| Semantic alignment | Correct links per human-reviewed gold / all evaluated links | ≥90% với sample công bố |
| STEM correctness | Item đúng theo gold độc lập / tất cả generated items, gồm unsupported | ≥95% miền P0 |
| False acceptance rate | Các lỗi có gold=wrong nhưng checker cho PASS / tổng gold=wrong | **≤5%** trên held-out injected set |
| Verification coverage | Items thực sự được kiểm / items sinh | ≥90% trong miền MVP |
| Completion | Full lessons đáp ứng đủ điều kiện / all requested full lesson runs | ≥90% |
| Editable PPTX | Test sửa text/thay image placeholder thành công / tests | 100% chức năng bắt buộc |
| Layout | Slides không overflow theo rendered inspection / slides tested | ≥95% |
| Teacher effort | Thời gian tổng tạo + chỉnh sửa + duyệt nội dung | Báo số đo hoặc `not measured` |
| Speed, quota, cost | p50/p95 end-to-end, request/token, RPD usage, actual API charge | Mục tiêu p50 ≤90 s; API charge = $0 nếu free |

Báo **n/N**, CI nếu có ý nghĩa, file failures, timeouts, 429 và cases không hoàn thành; benchmark nhỏ thì không phóng đại “statistical significance”. Không đồng nhất verifier PASS với đúng theo gold. Đánh giá alignment bằng rubric giáo viên/human reviewer; nếu chỉ review nội bộ, ghi rõ.

### 7.3. Zero-cost experiment protocol

- **Day 1:** chạy 4–8 smoke test LLM, chọn model đáp ứng JSON schema, chất lượng Toán/tiếng Anh và quota.
- **Trong phát triển:** `MOCK` cho 80% integration tests, cache prompts lặp.
- **Sau G2:** thu ít nhất 12 briefs × 3 arms, chạy trải nhiều ngày **nếu quota cần**; pin provider/model; dùng same evidence; thu raw output.
- **Khi quota tắc:** làm unit tests solver, render tests, teacher UX; không rút kết luận từ dữ liệu chưa đủ.
- **Demo:** giữ 1 live brief + 1 replay đã gắn nhãn. Không quay một workflow giả rồi nói đã chạy được.

### 7.4. Phase 5 · Pilot với giáo viên

[Bộ pilot](competition/phase5/pilot/README.md) dùng hai đề phương trình bậc hai 45 phút và bốn thứ tự ghép cặp. Mỗi giáo viên dùng cả AI thông thường lẫn VeriLesson Live AI. Hai điều kiện cùng nhận nguồn EDB và yêu cầu đầu ra. Mục tiêu đợt đầu là 4–8 giáo viên Toán trung học. Kết quả dùng để tìm vấn đề và chuẩn bị thử nghiệm tiếp theo.

- Chỉ số chính là trung vị chênh lệch thời gian đến khi chấp nhận bài dùng được giữa hai điều kiện, tính trên giáo viên hoàn thành cả hai lượt. Báo thêm thời gian tới bản nháp đầu, số lượt chạm giới hạn 25 phút và lỗi kỹ thuật.
- Người chấm độc lập xem bản đầu và bản cuối theo cùng rubric. Báo riêng lỗi nghiêm trọng và số cặp có đủ hai bản được chấm ở mỗi thời điểm.
- Hai CSV trắng và lệnh `python -m eval.teacher_pilot` có sẵn. Đã chuẩn bị [thư mời và lịch dự kiến](competition/phase5/pilot/invitation.md). Hồ sơ cá nhân giữ riêng theo đồng thuận với người tham gia. Chưa có người tham gia hoặc kết luận về thời gian soạn bài.
- Hoãn pilot với giáo viên trong đợt nghiệm thu hiện tại theo quyết định của đội. Trải nghiệm người dùng và kiểm thử Studio được ghi nhận ở mục 9. Dữ liệu thời gian và lỗi khi giáo viên soạn bài vẫn đang chờ đợt pilot.

### 7.5. Đối chứng 24 đề theo plan gốc

[Báo cáo 24 đề](docs/review_benchmark_24.md) giữ 12 đề Phase 4 và thêm 12 đề độc lập theo cùng cách chấm và model. Trên toàn bộ đề được giao, A/B/C lần lượt khớp 128/168, 137/168 và 154/168 đáp án. C hoàn tất 22/24 bản nháp, gồm 154/154 đáp án kiểm được. Hai lượt B không dùng được khiến hai lượt C ghép cặp không chạy. Báo riêng lỗi mạng, JSON và thời gian theo từng đợt.

Đợt bổ sung qua **29/29** chủ đề với bốn MCP và **227/227** pytest. Studio trên Edge đã kiểm tra **7/7** chủ đề được chọn, gồm tạo bài, chấm đáp án sai và đúng, xem nguồn, duyệt nội dung, duyệt slide, xuất `READY` và khóa lại sau `Request changes`. Bộ stress offline trên 12 brief phase4 chấp nhận 84/84 đáp án chuẩn và từ chối cả 60 đáp án sai được chèn.

## 8. Kế hoạch 2 người và lịch thực hiện (17/12/2026–03/01/2027)

**Member A — Core Engineering:** LLM adapter, schemas, MCP runtime, orchestrator, verifier, test harness, metrics.  
**Member B — Curriculum & Product:** official sources/rights, content & pedagogy, quiz/UI, PPTX, proposal/demo, teacher feedback.  
**Review chéo:** A duyệt tính đúng nguồn trong implementation, B thử usability/math outputs; cùng phụ trách submission.

| Ngày | A | B | Cổng nghiệm thu |
|---|---|---|---|
| **17–18/12** | Kiểm tra hồi quy và provider miễn phí nếu đủ điều kiện | Đăng ký, xác nhận phạm vi, duyệt nguồn và học liệu mẫu | **G0:** bằng chứng provider thật, fixture, nguồn và PPTX |
| **19–21/12** | Duy trì test 4 server, 13 tool và workflow CLI | Review 10 liên kết theo đối tượng, thử thay ảnh trong Office | **G1:** schema, lỗi và đầu ra offline tái lập được |
| **22–24/12** | Tích hợp UI với REPLAY, lịch sử sửa và thao tác LIVE chủ động | Quiz, đồ thị tương tác, lớp Foundation và Extended | **G2:** kiểm tra trọn luồng trên giao diện, báo riêng offline và LIVE |
| **25–26/12** | Khóa prompt, gold, model, tách held-out | Review chéo và video dự phòng | **G3:** freeze P0 trước đo chính thức |
| **27–29/12** | Benchmark A/B/C theo quota đo được | Proposal và pilot giáo viên nếu được | **G4:** báo n/N, lỗi và giới hạn |
| **30–31/12** | Kiểm proposal, video và khả năng mở link chia sẻ | Proposal riêng, checklist gửi hồ sơ và video GitHub đã được kiểm. Link streaming ngoài GitHub vẫn là tùy chọn nếu BTC yêu cầu phát inline | **G5:** hồ sơ sẵn sàng nộp |
| **01–02/01** | End-to-end rehearsal, export raw artifacts | Nộp trước hạn nội bộ **02/01**, kiểm link incognito và lưu bằng chứng gửi | **G6:** chờ trưởng nhóm gửi |
| **03/01** | Buffer hỗ trợ nộp, không thêm tính năng | Kiểm tra tiếp nhận nếu có | Deadline BTC |

**Critical path:** nguồn EDB → 4 MCP → end-to-end → PPTX editable → proposal/video → submission. Nếu thiếu thời gian, **cắt P1, embeddings, Z3, A2A extension, SaaS hosting, animation, theming** trước; không cắt 4 MCP/3-tier/3-node/evidence/PPTX. Nếu btc xác nhận A2A bắt buộc vòng 1, cần sửa priority lập tức và cắt P1 tương ứng.

**Rủi ro quota:** nếu hết free access, ưu tiên phát triển/mock/replay có ghi nhãn; tìm **provider miễn phí hợp lệ** có tính năng tương đương; không mua API bằng cách vô tình bật billing. Nếu không có API live ổn định trước G2, giảm độ mới của natural language generation bằng templates + teacher editable draft, nhưng **công khai tính năng không còn thực hiện tự động bằng LLM**.

## 9. Definition of Done / QA gates

Ngày 17/12/2026, chạy toàn bộ pytest trên Windows đạt **88/88** trong 39,96 giây. Đối chiếu hai lượt REPLAY cùng bản ghi cho kết quả giống nhau ở JSON bài học, CSV, ảnh, nội dung slide, ghi chú và lịch sử sửa. Đã chấm cả 11 lựa chọn của ba câu chẩn đoán bằng chữ cái và giá trị. Mỗi câu có đúng một đáp án, lần lượt là A, D, C. Đây là kiểm thử hồi quy trên một bài.

- [x] Bốn server được gọi độc lập qua MCP stdio và có hướng dẫn trong README.
- [x] Kiểm tra bản EDB tháng 11/2026 và bổ sung LO 8.3. Vẫn cần kiểm tra semantic alignment từng liên kết.
- [x] Bản mẫu có 10 dòng mapping. Thiếu nguồn hoặc bảng gửi lên không đủ dòng sẽ chặn READY.
- [x] Three tiers + pre/mid/post + interactive quiz + math graph hoạt động thật.
- [x] Có test nghiệm vô tỉ, đáp án sai, biên, trùng MCQ, miền không hỗ trợ, proof cũ, timeout và trạng thái chờ duyệt.
- [x] VeriLesson ghim model `:free`, dùng `allow_paid=false`, ngân sách bằng 0 và trần giá 0 cho từng yêu cầu. Test mô phỏng `403/429` qua và chế độ dự phòng là MOCK/REPLAY.
- [ ] Xác nhận cài đặt payment/auto-top-up trên dashboard. Quota và credits đã được đối chiếu qua API. Model Super VL đã qua kiểm thử Live AI ngày 20/12/2026.
- [x] Kiểm thử offline qua 4 MCP và phát lại bản ghi pilot có nhãn REPLAY.
- [x] Có kiểm thử giới hạn sửa, đáp án trùng, mẫu thay thế, phiên bản proof và chặn duyệt ca chèn lỗi.
- [x] PPTX có hộp văn bản và picture placeholder. Bản sao REPLAY đã được sửa chữ, lưu và mở lại trong PowerPoint.
- [x] Proposal riêng mở được bằng PowerPoint COM ở chế độ chỉ đọc, có 14 slide, bố cục 16:9 và nội dung văn bản trên cả 14 slide.
- [x] Rà log ngày 20/12/2026. Xác nhận có MCP invocation, token/quota và kết quả verifier trong các báo cáo hiện hành. Không phát hiện khóa API hoặc dấu hiệu dữ liệu cá nhân trong phạm vi đã quét.
- [x] Đã chạy đối chứng A/B/C trên cùng bộ đề và model cố định. Lưu phản hồi đọc được và mẫu thất bại cục bộ. Công bố số liệu và ghi rõ thời gian giáo viên chưa được đo.
- [x] Đã chuẩn bị proposal PPT, demo video, mã đăng ký và công bố tài nguyên trong bộ nộp riêng. Gửi hồ sơ và lưu xác nhận thuộc G6.
- [x] Dựng lại Studio offline trên Windows theo [README](README.md), từ mã nguồn Git sạch và Conda Python 3.11 mới. Cài theo `requirements.lock`; cấu hình Live AI nằm trong `.env.example`.

### Kiểm thử cài đặt sạch · 20/12/2026

Bản kiểm thử lấy từ Git `510a38b`, không có `.env` hoặc log cũ. Conda tạo môi trường Python 3.11.18 riêng và cài đủ 68 gói đúng phiên bản từ `requirements.lock`. Kiểm tra vị trí từng gói trong môi trường và chạy `python -m pip check` đều đạt. README bổ sung cách mở terminal có Conda và dùng `PYTHONNOUSERSITE=1` cho cả lúc cài và chạy. Trong lần thử đầu, pip đã nhận `colorama` từ thư mục gói người dùng.

- **Studio trên Edge.** Tạo mới bài phương trình bậc hai 50 phút ở chế độ MOCK qua bốn MCP server, không gọi OpenRouter. Câu `DIAG-MID-01` chấm −7 sai, 25 đúng và hiển thị liên kết nguồn EDB trong curriculum map.
- **Khóa phát hành.** Tải được PowerPoint `READY` sau khi duyệt đủ 17 mục nội dung và 12 slide bằng tên người duyệt giả lập. Xuất vẫn bị khóa khi đang duyệt dở, sau thao tác `Request changes` và với ca chèn đáp án sai đã được sửa từ −7 thành 25.
- **Kiểm tra PowerPoint và hồi quy.** Tệp tải từ trình duyệt có 12 slide mang nhãn `READY`, bảy đáp án trong phần ghi chú và không có lỗi theo bộ kiểm tra bố cục. `python -m pytest -q` đạt 227/227 trên snapshot `c8b2b50`.

### Kiểm thử mở rộng theo chủ đề · 20/12/2026

Chạy `python -m docs.review_phase3b` trong cùng môi trường Conda sạch. **29/29 bài** ở chế độ MOCK tạo thành công qua bốn MCP, gồm 19 bài Toán, bốn bài Vật lý, ba bài Hóa học và ba bài Sinh học. Với mỗi bài, ma trận kiểm tra thời lượng, đáp án quiz, số phương án trắc nghiệm đúng, bản đồ nguồn và bố cục PowerPoint bản nháp. Kiểm tra thêm dịch vụ xuất của Studio với dữ liệu duyệt giả lập trong SQLite riêng. Cả 29 bài đều bị chặn trước khi duyệt và xuất được đủ 12 slide có nhãn `READY` sau khi duyệt đủ.

Trên Studio, sáu bài bổ sung đi qua luồng tạo bài, chấm một đáp án sai rồi một đáp án đúng, xem nguồn chương trình, duyệt đủ 18 mục và 12 slide, tải PowerPoint `READY` rồi khóa lại khi yêu cầu sửa. Các bài gồm hàm bậc hai PEP lớp 9, đạo hàm Module 2, xác suất, hợp lực và định luật II Newton, nồng độ và pha loãng, quang hợp và dữ liệu ánh sáng. Cả sáu tệp tải về qua kiểm tra bố cục, nhãn `READY` trên từng slide và đáp án giữa bài trong ghi chú. Các lượt duyệt dùng tên giả lập trong môi trường kiểm thử.

Xem ma trận theo từng bài trong [báo cáo kiểm thử Conda sạch](docs/review_clean_conda_topics.md).

### Trải nghiệm giám khảo offline · 20/12/2026

Mở **Judge demo** trong Studio hoặc truy cập `/?judge=1` khi chạy theo [README](README.md). Giám khảo chọn phương trình bậc hai hoặc hợp lực và định luật II Newton. Studio mở thẳng câu hỏi giữa bài, dẫn đến đoạn trích chương trình EDB lưu cục bộ và cho duyệt từng mục nội dung, xem từng slide và ghi chú thuyết trình. Bản PDF gốc mở qua liên kết EDB.

Mỗi lần mở một bài demo, backend tạo lượt MOCK mới với bốn MCP và tách hồ sơ duyệt theo lượt. Tên người duyệt giả lập do hệ thống đặt. Bản xuất phải qua cùng cổng kiểm tra, có nhãn `DEMO COPY` và `READY` trên từng slide. Yêu cầu sửa khóa lần tải kế tiếp.

Trong Conda sạch, pytest đạt **227/227** trên snapshot `c8b2b50`. Trên Edge, cả hai bài chấm được đáp án sai và đúng, mở đúng nguồn, duyệt lần lượt 17 mục Toán hoặc 18 mục Vật lý và 12 slide mỗi bài, tải PowerPoint và khóa lại sau khi yêu cầu sửa. Đã thử thêm giao diện 390 px, mở lại bài demo với lượt duyệt mới và xác nhận luồng duyệt giáo viên giữ nguyên. Hai tệp tải về đạt kiểm tra bố cục và giữ đáp án trong ghi chú. Các lượt chạy chỉ dùng dữ liệu offline và không cần cấu hình OpenRouter.

### P0 submission hardening · 30/12/2026

- Đối chiếu Participant Handbook trang 17–20. Vòng đăng ký yêu cầu proposal PPT, demo video hoặc link online, gửi đến `aiagent_contest@cyberport.hk` với subject theo application number và hạn đăng ký 03/01/2027.
- Thêm [submission checklist](competition/phase5/SUBMISSION_CHECKLIST.md) vào gói công khai. Checklist tách rõ việc đã kiểm thử, việc đội phải gửi thủ công và các giới hạn không được tuyên bố quá mức.
- GitHub video landing page mở ở chế độ logged out và hiển thị Sign in/Sign up. Raw MP4 ghim commit trả HTTP 200. CDN jsDelivr ghim cùng commit trả HTTP 200 với `video/mp4`, nên dùng làm link phát chính trong email. GitHub và raw vẫn là bản sao có thể kiểm chứng.
- Proposal riêng mở qua PowerPoint COM ở chế độ chỉ đọc, báo 14 slide 16:9 và cả 14 slide đều có nội dung văn bản. Hồ sơ riêng và mã đăng ký tiếp tục nằm ngoài Git.

### Judge launcher and A2A audit · 31/12/2026

- Added [`run_judge_demo.bat`](competition/phase5/run_judge_demo.bat) and its PowerShell implementation. One command selects the `verilesson` Python environment, starts Streamlit in MOCK mode, waits for `/_stcore/health` and opens `/?judge=1`.
- Verified the launcher reaches the ready message through both the `.bat` wrapper and the PowerShell script on port 8514. It reports the process ID and uses no API key or paid provider.
- Reviewed handbook pages 9–11. Scenario 13 requires four independent MCP tools and lists A2A/MCP compliance as an evaluation focus. An A2A endpoint is not stated as a first-round functional threshold. The full reasoning is in [`docs/review_a2a.md`](docs/review_a2a.md).
- Current status is **MCP demonstrated, A2A unconfirmed**. The proposal does not claim A2A compliance. Ask BTC before adding an adapter.

### Lần tổng duyệt trước Phase 6 · 31/12/2026

- Bản kiểm thử trước Phase 6 dùng mã nguồn `8a142fd`. Checksum phụ đề ở bản cũ dựa trên CRLF của máy dựng, khác LF trong Git. Bản mới đối chiếu cả hai nguồn.
- Re-ran `python -m pytest -q` with **227 passed in 72.28 seconds** and `python -m docs.review_phase3b` with **29 topics passed end-to-end**.
- Ran `competition/phase5/run_judge_demo.bat -NoBrowser -Port 8515`. The wrapper reached the Streamlit health endpoint with HTTP 200 in MOCK mode. The receipt records this result and the zero-budget test posture.
- The receipt intentionally excludes the private proposal, registration reference and email drafts. The remaining handoff actions are the team's manual submission, an organiser clarification about A2A, and the physical mobile-device video check.

### Phase 6A · Độ tin cậy và khả năng tái lập

- [Launcher Windows](competition/phase5/run_judge_demo.ps1) nhận `VERILESSON_PYTHON`, môi trường `verilesson` đang kích hoạt, danh sách Conda và các thư mục phổ biến. Nếu cổng 8501 bận, thử đến 8520. Cổng chỉ định bị chiếm sẽ trả lỗi. Máy chủ chỉ lắng nghe trên loopback.
- Phiên do launcher tạo chỉ nhận `MOCK` từ phía máy chủ. Cả bài mở từ New lesson và bài mặc định đều tách riêng phê duyệt và đóng dấu `DEMO COPY`. Studio thông thường vẫn hỗ trợ Live AI. Tham số `?judge=1` chỉ điều hướng giao diện.
- [Báo cáo QA](docs/review_scenario13_qa.md) tách ba mẫu. Trong 24 đề giao, có 154/168 đáp án và 220/240 liên kết khớp. Trong 22 bản VeriLesson hoàn thành, kết quả là 154/154 và 220/220. Với 20 đề đủ cả ba phương pháp, kết quả là 140/140 và 200/200.
- Cố định LF cho phụ đề và launcher. Chạy `python -m docs.release_receipt` để so sánh 5 tệp công khai với Git tại commit đã kiểm thử và [receipt](docs/release_receipt.json). [Kiểm thử Edge tự động](competition/phase5/README.md#automated-judge-check) dùng Playwright riêng, không thêm dependency khi chạy Studio.

### Phase 6B · Trải nghiệm giám khảo

- **Challenge the AI** chèn có chủ đích đáp án −7 vào bài tính biệt thức. Solver tính lại 25 và xác minh khóa đã sửa. Giữ nguyên chặn phê duyệt và xuất với ca chèn lỗi. **Start clean lesson** tạo bài mới, không mang phê duyệt từ bản khác.
- **Visual Agent Workflow** hiển thị tiến độ theo sự kiện của 4 MCP server. Sau khi tạo bài, 6 bước hiển thị đầu vào, kết quả, thời gian và từng lượt gọi. Trạng thái phê duyệt đọc từ phiên duyệt. Thời gian gọi đầu tiên gồm khởi động server. Đây là điều phối MCP, chưa xác nhận A2A.
- Bài Toán và Vật lý sạch cần duyệt lần lượt 17 và 18 mục nội dung cùng 12 slide mỗi bài. Sau khi yêu cầu sửa, nút tải bị khóa đến khi duyệt lại. Kết quả kiểm thử dùng dữ liệu giả lập, không đo hiệu quả giảng dạy.

**Kết quả kiểm thử `3ddf1ea`.** [QA Phase 6](docs/review_scenario13_qa.md) ghi nhận 239/239 pytest, 29/29 chủ đề qua luồng tạo bài offline, 13/13 công cụ MCP và 3/3 luồng Edge từ bản clone sạch. Hai bộ kiểm thử nhận 168/168 đáp án chuẩn và không chấp nhận đáp án nào trong 120 ca sai. Báo cáo của ba lượt demo ghi 0 yêu cầu AI, 0 USD. Không gửi email hoặc đưa hồ sơ riêng vào Git.

### Model OpenRouter dự phòng cho Live AI · 20/12/2026

Ghim `nvidia/nemotron-3.5-super-vl:free` làm model cho Live AI. Danh mục OpenRouter xác nhận giá 0 trước khi gọi. Giá tối đa cho prompt, completion và request đều bằng 0. Studio vẫn mặc định MOCK. Sau triển khai chuyển model theo chủ đề, Studio thử model dự phòng đã đạt kiểm chứng trước khi dừng và cho người dùng chọn MOCK hoặc REPLAY. [Thông tin model trên OpenRouter](https://openrouter.ai/nvidia/nemotron-3.5-super-vl:free)

Gemma 4 31B free trả HTTP 429. Nemotron 3.5 Lightning free qua sáu chủ đề dùng tham số nhưng trả sai cấu trúc JSON khi tạo bài phương trình bậc hai. Với Super VL, prompt phiên bản 3 yêu cầu trả đúng một đối tượng dữ liệu và ghi rõ điều kiện nghiệm kép trong hai câu tham số. Bộ kiểm tra schema, đáp án, nguồn chương trình, bố cục và khóa READY vẫn áp dụng.

Trong Conda riêng, **7/7** chủ đề Toán hiện bật Live AI tạo được bài với dữ liệu giả lập và phát lại được chính bộ câu hỏi; mỗi bài có 7 câu được xác minh. Tám yêu cầu sinh bài đều trả HTTP 200, phí OpenRouter báo là **0 USD**, và mức sử dụng tính phí của tài khoản giữ nguyên. Bản ghi Ultra cũ vẫn REPLAY được qua danh sách model lịch sử với đúng phiên bản prompt và biên nhận gốc. Đã kiểm tra lại ba bản ghi Ultra cục bộ và đạt **227/227** pytest trên snapshot `c8b2b50`. Benchmark 24 đề giữ nguyên số liệu và model Ultra ban đầu.

### Tự chuyển model miễn phí theo chủ đề

- Phạm vi đã kiểm chứng là **6/7 chủ đề Live AI**. Lightning qua Đường thẳng, Dãy số, Xác suất, Hàm số, Đa thức và Biến thiên trực tiếp rồi qua REPLAY. GLM 5.3 qua Đường thẳng và Dãy số. Nano Omni qua Xác suất. Phương trình bậc hai vẫn dùng Super VL và có bài mẫu hoặc REPLAY khi Live AI dừng.
- Studio kiểm tra lại giá công khai trước mỗi bước, giữ trần giá 0 cho từng yêu cầu và chỉ thử endpoint đã ghim cho chủ đề hiện tại. Mỗi bước có tối đa hai model dự phòng. Lỗi tạm thời hoặc đầu ra sai kiểu có thể kích hoạt chuyển model. Lỗi thanh toán, sai model, chi phí dương hoặc không xác minh được chi phí trên phản hồi thành công sẽ dừng lượt sinh bài. Tất cả lượt gọi chung trần 6 lượt, 24.576 token đầu ra đã đặt trước và một yêu cầu cục bộ tại một thời điểm.
- Mô phỏng Super VL trả 503 trong checkout thử nghiệm, rồi chạy Nano Omni thật trên Edge. Xác suất chấm đúng 6/6 và từ chối một đáp án sai. Sau khi duyệt 18 mục và 12 slide, Studio xuất PowerPoint READY đạt kiểm tra bố cục. Yêu cầu sửa khóa tải xuống và duyệt lại mở khóa. Biên nhận Nano Omni báo **0 USD**, tài khoản giữ mức tính phí 0. Trang AI verification hiển thị từng lần thử và phân biệt biên nhận thiếu chi phí.
- Đầu ra của model dự phòng vẫn phải qua schema, kiến thức, nguồn và cổng giáo viên. REPLAY dùng cặp bản ghi gốc gắn theo lượt và prompt kể cả khi hai bước dùng model khác nhau. OpenRouter và quota tài khoản vẫn là điểm phụ thuộc chung.

### Rà log, billing và quota Live AI · 20/12/2026

- **Phạm vi log.** Quét nội dung chữ và SQLite của 1.190 tệp trong log và đầu ra VeriLesson, checkout Conda sạch và các lượt benchmark cục bộ. Kiểm tra thêm 21 đối tượng tệp văn bản liên quan trong lịch sử Git. Đối chiếu khóa đang cấu hình, các mẫu khóa và Bearer token, dữ liệu nhận dạng đội đã biết, mẫu email/điện thoại và các trường nhận dạng học sinh. Không có dấu hiệu khớp trong phạm vi này. Sổ quota có 69 biên nhận, 65 có số token và không có bản ghi chi phí khác 0.
- **Dữ liệu ghi để phát lại.** Ledger chỉ lưu metadata. Studio Live AI vẫn lưu brief và bản ghi để REPLAY trong thư mục cục bộ đã bỏ qua khỏi Git. Kết quả quét phản ánh dữ liệu hiện có. Bản hiện tại chưa lọc tự động mọi dữ liệu cá nhân trong brief nhập tự do.
- **Billing và quota.** OpenRouter xác nhận Free tier, 0 USD credits, 0 USD mức sử dụng tính phí và quota ngày còn 50/50 sau kiểm tra. Hai lần gọi model ghim `nvidia/nemotron-3-ultra-550b-a55b:free` trả HTTP 400, kèm chẩn đoán backend `DEGRADED` ở lần thứ hai. App giữ ngưỡng phí 0. Test provider/router đạt **20/20**. Dashboard yêu cầu đăng nhập nên chưa xác nhận payment/auto-top-up. Dùng MOCK hoặc REPLAY cho demo đang có. [API khóa OpenRouter](https://openrouter.ai/docs/api/api-reference/api-keys/get-current-api-key), [API credits](https://openrouter.ai/docs/api/api-reference/credits/get-remaining-credits).

## 10. Repository & cấu trúc dữ liệu tối thiểu

```text
verilesson/
  README.md
  pyproject.toml            # + uv.lock / requirements.txt pinned
  .env.example              # variables only, NO API KEYS
  configs/
    llm_free.yaml
  schemas/
    lesson.py
    evidence.py
    assessment.py
  providers/
    router.py
    gemini_adapter.py
    groq_adapter.py
    openrouter_adapter.py
    mock_adapter.py
    replay_adapter.py
    quota_guard.py
  mcp_servers/
    curriculum/server.py
    planner/server.py
    assessment/server.py
    pptx/server.py
  curriculum/
    edb_202611/metadata.jsonl
    edb_202611/provenance.json
  verifier/
    dsl.py
    quadratic.py
    answer_checks.py
  orchestrator/
    state.py
    workflow.py
    trace.py
  ui/
    app.py
    components/
  pptx/
    templates/
    builder.py
    layout_audit.py
  tests/
    test_dsl.py
    test_verifier.py
    test_release.py
    test_provider_flow.py
    test_workflow.py
    test_mcp_contract.py
    test_pptx.py
    fixtures/
  eval/
    briefs.jsonl
    adversarial_gold.jsonl
    benchmark.py
    results/                 # scrub PII/secrets
  docs/
    sources.md
    limitations.md
    originality_disclosure.md
    demo_script.md
  artifacts/
    example_lesson.json
    example_mapping.csv
    example_slides.pptx
```

**Lưu ý:** file paths là đích thiết kế, không khẳng định repo đã tồn tại. Đừng dàn trải tạo tất cả file rỗng cho đẹp; xây module theo từng gate.

## 11. Business, social impact và pitch cạnh tranh

**Who:** giáo viên Toán HK secondary; buyer giả thuyết: trường/tổ chuyên môn/LMS vendor; cần phỏng vấn, không được nói đã có khách hàng.  
**Why pay (sau competition):** tiết kiệm *total preparation + verification time*, có nguồn curriculum, giải đúng và PPTX dùng được.  
**Unit economics:** phí model thương mại + hạ tầng + data maintenance + teacher review + support; **0đ prototype không chứng minh 0đ commercial deployment**.  
**Social value:** mô hình nhiều thành phần CPU local phù hợp trường không sở hữu GPU lớn; tuy nhiên Cloud LLM cần Internet và có phụ thuộc nhà cung cấp.

### Proposal Deck 14 slide (English)

[PowerPoint chỉnh sửa được](competition/phase5/VeriLesson-Pitch.pptx) gồm vấn đề đối chiếu đáp án, quy trình giáo viên, bốn MCP server, nguồn EDB LO 1.5, ca sửa lỗi có chủ đích, minh hoạ đồ thị, benchmark, thời gian, quy tắc duyệt và pilot. Ghi chú trình bày nêu nguồn cùng giới hạn của các số đo. Slide cuối có chỗ để điền tên và mã đăng ký sau khi đội xác nhận. Xem [nguồn và tài nguyên sử dụng](competition/phase5/resources.md).

### Video demo tiếng Anh

**31/12/2026 · [Xem video tiếng Anh 3 phút 23 giây](https://cdn.jsdelivr.net/gh/Platypus27-coder/verilesson-mcp@914cfdea7f957afe3e9749e1a375afcac090df27/competition/phase5/VeriLesson-Competition-Demo.mp4).** Quay Judge Demo từ bản sạch `69f272f` trong Conda `verilesson`. Video kết hợp cảnh chạy thật và khung hình chọn lọc, tăng tốc tiến trình và rút ngắn thao tác lặp. Giọng đọc Microsoft Zira Desktop. [Kịch bản](competition/phase5/demo-script.md) và [38 đoạn phụ đề](competition/phase5/VeriLesson-Competition-Demo.en.srt) đi cùng bản phát hành `914cfde`.

- **00:09–01:07** · Challenge the AI cố ý chèn −7. Visual Agent Workflow hiển thị quá trình kiểm chứng và 18 lượt gọi MCP, không gọi model. Solver tính lại 25 và kiểm tra lần hai. Lượt thử vẫn bị khoá xuất.
- **01:07–02:53** · Bài Toán sạch tách riêng có quiz, bằng chứng EDB 1.5, 17 mục nội dung và 12 slide được duyệt giả lập. Duyệt 11/12 slide vẫn chưa thể tải. Đủ 12/12 mới tải được PowerPoint `DEMO COPY / READY`. Yêu cầu sửa sẽ khoá lần tải tiếp theo.
- **02:53–03:23** · Ví dụ Vật lý và [benchmark riêng trên 24 đề](docs/review_benchmark_24.md), gồm cả hai lượt thiếu bản nháp.
- **[Đối soát](docs/review_scenario13_qa.md)** · Link ghim trên slide 14 và bản nháp email trùng với bản đã thử. CDN và GitHub trả đúng tệp. Edge đăng xuất phát được tại 7/7 vị trí ở mỗi kích thước 1440×900 và 390×844. Chưa thử điện thoại thật. Hồ sơ chứa mã chỉ lưu cục bộ, đội tự gửi.

**Trạng thái G5.** Bộ tài liệu và video đã có. Bản proposal nộp riêng dùng tên đội, thành viên và mã đăng ký đã xác nhận. Bản nháp email sẵn để trưởng nhóm kiểm lại hướng dẫn trong thư xác nhận. Việc gửi và lưu xác nhận nhận bài thuộc G6. Xem [thông báo công khai của Cyberport](https://www.cyberport.hk/file/news/hong-kong-ai-agent-challenge-agents-in-actions/).

**Nguyên tắc video:** phản hồi chạy thật; nếu chỉnh thời gian hoặc dùng replay phải ghi. Không tự tạo số liệu “95%, 90s, 0.15$” rồi nói đã đạt. Đóng góp chính là kiểm chứng nguồn + solver + workflow có thể dùng, không phải chuyện có nhiều model miễn phí.

## 12. Các điểm cần xác minh/không nên tuyên bố quá mức

| Vấn đề | Trạng thái | Hành động |
|---|---|---|
| Chính sách Free Tier của model | Thay đổi theo project/model/time; có thể `403` | Smoke test + screenshot dashboard + alternate provider |
| Privacy của cloud free API | Chính sách provider khác nhau; Gemini Free có thể dùng dữ liệu để cải thiện sản phẩm | Chỉ dữ liệu công khai/giả lập, không PII |
| LO 1.5 và 8.3 | Đã đối chiếu tài liệu EDB, liên kết cụ thể chờ duyệt | Kiểm tra trên C&A Guide và xác nhận với giáo viên |
| Một chủ đề P0 có đủ được chấp nhận? | **Chưa được BTC xác nhận** | Gửi câu hỏi sớm |
| A2A là bắt buộc ở vòng 1? | **Chưa rõ** | Handbook p.11 của Scenario 13 yêu cầu bốn MCP độc lập và liệt kê A2A/MCP là tiêu chí đánh giá. Xem [A2A review](docs/review_a2a.md), hỏi BTC và không đánh dấu compliant trước khi có bằng chứng |
| Teacher efficiency | Chưa có đo | Pilot/task timing hoặc ghi `not measured` |
| Benchmark 36 briefs | **Stretch, chưa có số liệu** | Hoàn thành 12 briefs trước, nâng nếu quota cho phép |
| Cloud hosting miễn phí | Có sleep/resource/secret risks | Local demo + recorded fallback |
| Quyền sử dụng nội dung | Khác nhau theo từng nguồn | Chỉ nguồn chính thức, trích ngắn, dẫn URL, giữ license notes |
| Phát hiện mọi lỗi toán | Không thể đảm bảo ngoài DSL | Hiển thị coverage + REVIEW_REQUIRED |
| Thắng/top | Không có bảo đảm | Tập trung đúng đề bài, evidence, UX, reproducibility |

## 13. Tài liệu và links kiểm chứng (truy cập đối chiếu 28/12/2026)

**Nguồn nội bộ của đội:**
- `Participant Handbook` — Scenario (13) p.10–11, judging p.17–18, registration/submission p.18–20.
- `plan.md` — V1, kiến trúc tổng thể và ý tưởng multi-agent/neurosymbolic.
- V2 chỉ được nhắc trong lịch sử. Tài liệu và mã hiện tại dùng V3.2.

**Nguồn công khai chính thức / tài liệu bên thứ ba (URL, quota luôn phải kiểm tra lại):**
1. HK Education Bureau Curriculum Documents (November 2026 links): <https://www.edb.gov.hk/en/curriculum-development/kla/ma/curr/index2.html>
2. EDB Explanatory Notes to Senior Secondary Mathematics — Compulsory Part, November 2026, Learning Unit 1, printed p.1: <https://www.edb.gov.hk/attachment/en/curriculum-development/kla/ma/curr/EN_CP_e_202611.pdf>
3. Gemini API pricing/Free Tier/data usage: <https://aistudio.google.com/docs/pricing>
4. Gemini account-specific limits: <https://aistudio.google.com/docs/rate-limits> và <https://aistudio.google.com/rate-limit>
5. Groq Free Plan quotas: <https://console.groq.com/docs/rate-limits>
6. OpenRouter plan/free limits: <https://openrouter.ai/pricing>
7. MCP Python SDK: <https://py.sdk.modelcontextprotocol.io/>
8. Streamlit Community Cloud (optional, không phải phụ thuộc P0): <https://docs.streamlit.io/deploy/streamlit-community-cloud>

---

## 14. CHANGELOG V2 → V3

| Hạng mục | V2 | V3 |
|---|---|---|
| LLM inference | Chưa khóa tài nguyên/hạ tầng | **Cloud Free-tier only**; no local LLM |
| 4 GB VRAM | Không có profile riêng | **CPU local for MCP, verifier, PPTX** |
| API costs | Target `<$0.15/lesson` | **Strict 0 VNĐ paid API spend during prototype**, with guardrails |
| Free API reliability | Chưa cụ thể | Account/model smoke test, 403/429, quota tracking, no paid fallback |
| Failure modes | Repair/unsupported | Thêm MOCK/REPLAY, batch gate, provider route config, fail closed |
| Model fairness | Same model in principle | **Pin model for A/B/C**; no cross-provider benchmark mixing |
| Curriculum | Nguồn HK cần xác minh | **Đã nhận diện nguồn EDB Nov 2026 và label 1.5 có thật** |
| Benchmark | 12 briefs + 40 test items | 12 core briefs/36 full runs + 36 adversarial; 36 briefs stretch |
| Deployment | Có thể deploy Streamlit | Local-first, free hosting optional, demo fallback |
| Project risks | Tập trung đúng kỹ thuật | Thêm quota/privacy/no-billing/support feasibility |

## 15. Quyết định triển khai V3.2

Giữ P0 hẹp, ưu tiên một bài có thể kiểm tra từ đề tới slide. Chỉ mở rộng môn học sau khi đã chứng minh đầu ra có nguồn, bộ chấm từ chối đề sai, giao diện chạy được và người phụ trách duyệt nội dung. Những mục còn mở không được đưa vào proposal như kết quả đã hoàn thành.
