# BẢN KẾ HOẠCH TỔNG THỂ (MASTER BLUEPRINT)
## DỰ ÁN: VERILESSON MCP – HỆ THỐNG ĐA TÁC TỬ KIỂM CHỨNG SOẠN GIẢNG & HỌC LIỆU STEM
**Cuộc thi:** Hong Kong AI Agents Challenge (Inaugural Edition)  
**Nhánh thi:** Assigned Challenge – Education & Cultural Creativity  
**Bài toán:** Mục (13) – Smart Courseware and Instructional Design (AI Lesson Planning Assistant)  
**Quy mô đội thi:** 2 thành viên (Sinh viên Đại học – Khoa học Dữ liệu & Kỹ thuật AI)  
**Thời gian hoàn thiện Vòng 1:** 16/12/2026 – 03/01/2027 (18 ngày)

---

## PHẦN 1: TỔNG QUAN CUỘC THI, ĐỀ BÀI & YÊU CẦU TỪ BAN TỔ CHỨC

### 1.1. Bối cảnh & Hệ sinh thái Ban tổ chức
Cuộc thi **Hong Kong AI Agents Challenge** được đồng tổ chức bởi 4 đơn vị lớn:
1. **Cyberport**
2. **Hong Kong Institute of Science & Innovation, Chinese Academy of Sciences (HKISI, CAS)**
3. **NetDragon Websoft Holdings Limited** (doanh nghiệp hàng đầu về công nghệ giáo dục – EdTech)
4. **Shanghai Pudong Development Bank Hong Kong Branch (SPD Bank HK)**

Mục tiêu cốt lõi của cuộc thi là thúc đẩy AI chuyển dịch từ tạo nội dung thụ động sang **tự động thực thi tác vụ (autonomous task execution)**, tìm kiếm các giải pháp AI Agent có giá trị ứng dụng thực tiễn cao, sẵn sàng thương mại hóa (launch readiness) và có khả năng tích hợp trực tiếp vào hệ sinh thái của các đơn vị đồng tổ chức.

### 1.2. Phân tích nguyên văn Đề bài Mục (13)
* **Người dùng mục tiêu:** Giáo viên phổ thông (K12) và giảng viên đại học.
* **Đầu vào hệ thống:** Phiên bản sách giáo khoa / khung chương trình (`textbook versions`), chương/bài học (`chapters`) và hồ sơ học sinh (`student profiles`).
* **Đầu ra bắt buộc:**
  1. **Thiết kế dạy học (Instructional Design) hoàn chỉnh:** Mục tiêu dạy học (`teaching objectives`), trọng tâm và điểm khó (`key concepts and challenging areas`), hoạt động lớp học (`classroom activities`), bài tập phân tầng (`tiered assignments`) và câu hỏi chẩn đoán (`diagnostic questions`).
  2. **Slide trình chiếu bài giảng (Slide Presentation Courseware).**
* **Phạm vi môn học & khung chương trình:** Bao phủ các môn chính gồm Tiếng Trung, Toán, Tiếng Anh (Tiểu học/THCS), Vật lý/Hóa học (THCS), Toán/Vật lý (THPT); hỗ trợ khung chương trình **PEP**, **Unified Edition** và **khung chương trình địa phương Hồng Kông (Hong Kong curricula)**.

### 1.3. Giải mã "Ngưỡng bắt buộc qua vòng Bán kết" (Semi-final Qualification Threshold)
Mọi hạng mục dưới đây là **điều kiện cứng bắt buộc** phải có trong thiết kế hệ thống và prototype:

| STT | Hạng mục yêu cầu từ BTC | Yêu cầu kỹ thuật cụ thể cần đáp ứng | Mức độ |
| :---: | :--- | :--- | :---: |
| 1 | **Cấu trúc học liệu hoàn chỉnh** | Slide phải gồm: cấu trúc bài giảng (`courseware structure`), câu hỏi tương tác (`interactive questions`) và công cụ chuyên môn theo môn học (`subject tool components`). | Bắt buộc |
| 2 | **Gắn thẻ điều khoản & Bảng ánh xạ** | Mọi mục tiêu, bài toán ví dụ và bài tập đều phải gắn thẻ mã điều khoản chuẩn chương trình; xuất **Bảng ánh xạ truy xuất nguồn gốc (Traceable Curriculum Mapping Table)**. | Bắt buộc |
| 3 | **Bài tập phân tầng 3 cấp độ** | Đầy đủ 3 mức: Cơ bản (`Basic`), Trung bình (`Intermediate`), Nâng cao (`Advanced`). | Bắt buộc |
| 4 | **Chẩn đoán năng lực 3 mốc** | Đầy đủ 3 giai đoạn: Trước bài học (`Pre-test`), Giữa bài học (`Mid-test`), Sau bài học (`Post-test`). | Bắt buộc |
| 5 | **PPTX giữ nguyên khả năng chỉnh sửa** | Xuất file `.pptx` gốc, giữ nguyên tính năng chỉnh sửa của khung văn bản (`text boxes`) và khung ảnh (`image placeholders`), không xuất ảnh chụp phẳng. | Bắt buộc |
| 6 | **4 Công cụ MCP độc lập** | Đóng gói tách biệt 4 công cụ theo chuẩn MCP: (1) Căn chỉnh chương trình, (2) Soạn giáo án, (3) Câu hỏi tương tác, (4) Sinh file PPTX. | Bắt buộc |

### 1.4. Tiêu chí chấm điểm (Thang 100 điểm) & Chiến lược tối ưu

| Tiêu chí chấm điểm | Trọng số | Trọng tâm của Ban giám khảo | Chiến lược ăn điểm của VeriLesson MCP |
| :--- | :---: | :--- | :--- |
| **1. Đổi mới công nghệ & An toàn** | **30 điểm** | Đột phá kỹ thuật thực sự (không chỉ lắp ghép framework sẵn có), bảo mật, quyền riêng tư dữ liệu và đạo đức AI. | **Curriculum Knowledge Graph** + **Neurosymbolic STEM Verifier (SymPy/Z3)** có vòng tự sửa lỗi (self-repair) chạy trong Python Sandbox cô lập + **PPTX Layout Auditor**. |
| **2. Chức năng & Trải nghiệm (UX)** | **25 điểm** | Mức độ hoàn thiện, ổn định, phân rã tác vụ, gọi tool, hoàn thành đầu-cuối với ít can thiệp thủ công, tốc độ phản hồi và xử lý lỗi. | Giao diện Web trực quan (1-click end-to-end), hiển thị trực tiếp log gọi 4 MCP Server và trạng thái kiểm chứng SymPy/Z3; tải ngay `.pptx` chỉnh sửa được + bảng ánh xạ. |
| **3. Khả năng thích ứng kịch bản** | **25 điểm** | Đánh trúng điểm đau ngành giáo dục, rõ người dùng mục tiêu, chuỗi "Vấn đề - Giải pháp - Giá trị" chặt chẽ, dễ tái lập. | Tập trung sâu Toán & Vật lý THPT chuẩn **HKDSE** (tiếng Anh, sát bối cảnh Hồng Kông) + cấu trúc plug-in đa khung chuẩn (kèm 1 chương mẫu **PEP**). |
| **4. Giá trị kinh doanh & Xã hội** | **20 điểm** | Mô hình kinh doanh, khả năng mở rộng, tối ưu chi phí token, năng lực đội ngũ và tác động xã hội (ESG). | Kiến trúc MCP dễ cắm ghép vào LMS trường học và nền tảng NetDragon; định tuyến LLM tối ưu chi phí ($< \$0.15$ / bài giảng); thu hẹp khoảng cách chất lượng giáo dục. |

### 1.5. Lộ trình & Yêu cầu bàn giao qua 3 vòng
* **Vòng 1 – Đăng ký & Nộp đề xuất (Hạn chót: 03/01/2027):**
  * Điền form trực tuyến (`https://shorturl.at/8kt2m`) để nhận **Mã số hồ sơ (Application Number)** trong vòng 5 ngày làm việc.
  * Gửi bài qua email BTC với tiêu đề: `[Application Number] - AI Agent Challenge Proposal Submission`.
  * **Bắt buộc:** (1) Project Proposal định dạng **PPT** (4 phần: Thông tin cơ bản, Điểm đau & Kịch bản, Giải pháp kỹ thuật, Kết quả & Giá trị); (2) **Demo Video** (chấp nhận link trực tuyến).
  * **Bổ sung (nên nộp):** Link chạy thử Agent, kinh nghiệm dự án, bản công bố tính nguyên bản & tài nguyên, repo mã nguồn & tài liệu thực nghiệm.
* **Vòng 2 – Bán kết (01/2027 – 02/2027):** Đánh giá & thuyết trình demo trực tuyến. Nộp Pitch Deck, Prototype chạy thực tế + Demo Video, Đề xuất kỹ thuật hoàn chỉnh (PPT/PDF).
* **Vòng 3 – Chung kết (Dự kiến 03/2027):** Tổ chức trực tiếp tại SPD Bank Hong Kong Branch (roadshow, demo trực tiếp, Q&A). Slide **bắt buộc bằng tiếng Anh**; trình bày bằng tiếng Anh hoặc tiếng Trung.

---

## PHẦN 2: PHÂN TÍCH BÀI TOÁN, ĐIỂM ĐAU NGÀNH & ĐỊNH VỊ SẢN PHẨM

### 2.1. Điểm đau thực tế của giáo viên
1. **Gánh nặng đối chiếu chuẩn chương trình:** Mất nhiều giờ tra cứu khung chương trình hàng trăm trang để đảm bảo mục tiêu, ví dụ và bài tập khớp đúng chuẩn đầu ra.
2. **Khó khăn trong dạy học phân hóa:** Thiếu thời gian để tự biên soạn đồng thời bài tập 3 cấp độ (Cơ bản/Trung bình/Nâng cao) và câu hỏi chẩn đoán 3 mốc (Trước/Giữa/Sau tiết học) cho từng lớp có trình độ khác nhau.
3. **Thao tác dựng slide thủ công tốn công:** Mất thời gian định dạng bố cục, gõ công thức toán học, vẽ đồ thị hàm số/hình minh họa vật lý và chèn câu hỏi tương tác vào PowerPoint.
4. **Chênh lệch chất lượng học liệu:** Giáo viên mới hoặc cơ sở thiếu tài nguyên khó tiếp cận thiết kế bài giảng chuẩn sư phạm.

### 2.2. Tại sao các công cụ AI hiện tại (ChatGPT, Gamma, Copilot) chưa đạt yêu cầu?
* **Ảo giác chuẩn chương trình (Curriculum Hallucination):** LLM thường bịa mã điều khoản hoặc trộn lẫn kiến thức giữa các khối lớp.
* **Ảo giác toán học & vật lý (STEM Hallucination):** Khi sinh ví dụ, bài tập và phương án nhiễu (distractors), LLM dễ sai biến đổi đại số, sai dấu, nhầm đơn vị SI hoặc tạo câu hỏi vô nghiệm/nhiều đáp án đúng.
* **Đứt gãy giữa nội dung và học liệu chỉnh sửa được:** Chatbot chỉ xuất văn bản thô; các công cụ tạo slide AI thường khóa cứng bố cục, dễ tràn chữ và thiếu công cụ chuyên môn theo môn học.
* **Thiếu chuẩn tích hợp mở (MCP):** Không tách biệt các năng lực thành công cụ độc lập để tích hợp vào hệ thống LMS hiện hữu.

### 2.3. Định vị sản phẩm & Khóa phạm vi (Scope Locking)
* **Tên dự án:** **VeriLesson MCP** (*A Neurosymbolic, MCP-Native Multi-Agent System for Verifiable STEM Instructional Design and Editable Courseware Generation*).
* **Phạm vi chiều sâu (Deep Vertical):**
  * Tập trung 2 môn **Toán THPT (HKDSE Mathematics – Compulsory Part)** và **Vật lý THPT (HKDSE Physics)** theo bộ *Curriculum and Assessment Guides* chính thức (tiếng Anh) của Cục Giáo dục Hồng Kông.
  * Xây dựng sâu **4 chương tiêu biểu**:
    * Toán: *Quadratic Equations & Functions* (Phương trình & Hàm số bậc hai), *Differentiation & Applications* (Đạo hàm & Ứng dụng).
    * Vật lý: *Force and Motion* (Lực và Chuyển động), *Electricity and Magnetism* (Điện và Từ).
* **Phạm vi mở rộng (Horizontal Proof):**
  * Tích hợp sẵn **1 chương mẫu khung PEP/Unified Edition** (Toán – Hàm số bậc hai) dùng chung một lược đồ JSON để chứng minh kiến trúc **curriculum-agnostic** (mở rộng sang môn/khung chuẩn khác chỉ bằng cách nạp dữ liệu mới).

---

## PHẦN 3: KIẾN TRÚC HỆ THỐNG CHI TIẾT

### 3.1. Kiến trúc tổng thể (Orchestrator + 4 MCP Servers độc lập)
Hệ thống sử dụng **LangGraph** làm bộ điều phối trung tâm (Orchestrator) quản lý trạng thái (`LessonState`) và các vòng lặp tự sửa lỗi, giao tiếp với **4 MCP Server độc lập** xây dựng bằng Python MCP SDK (chạy qua HTTP/SSE hoặc stdio):

```text
+-------------------------------------------------------------------------+
|                        WEB UI (Next.js / Streamlit)                     |
|  Input: [Khung chuẩn] + [Môn/Chương] + [Hồ sơ học sinh] + [Thời lượng]  |
+------------------------------------+------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                    LANGGRAPH AGENTIC ORCHESTRATOR                       |
|   - Quản lý State & Dependency Graph giữa các bước                      |
|   - Theo dõi Trace Log (hiển thị realtime quá trình gọi MCP & Verify)   |
|   - Kiểm soát vòng lặp Self-Repair (tối đa k = 3 lần sửa lỗi/item)      |
+-----+--------------------+--------------------+--------------------+----+
      | MCP Protocol       | MCP Protocol       | MCP Protocol       | MCP Protocol
      v                    v                    v                    v
+------------+       +------------+       +------------+       +------------+
| MCP Tool 1 |       | MCP Tool 2 |       | MCP Tool 3 |       | MCP Tool 4 |
| Curriculum |       | Lesson     |       | Assessment |       | PPTX &     |
| Aligner    |       | Planner    |       | & Verifier |       | Subject    |
|            |       |            |       |            |       | Builder    |
+-----+------+       +-----+------+       +-----+------+       +-----+------+
      |                    |                    |                    |
      v                    v                    v                    v
[Curriculum KG       [Pedagogy Rules      [SymPy / Z3         [python-pptx
 + Hybrid RAG]        + Bloom Matrix]      Python Sandbox]     + Matplotlib
                                                               + Layout Audit]
```

### 3.2. Đặc tả chi tiết 4 Công cụ MCP độc lập

#### MCP Server 1: `mcp-curriculum-aligner` (Căn chỉnh chương trình)
* **Vai trò:** Truy xuất chính xác điều khoản chuẩn chương trình, xác định trọng tâm, điểm khó và lập bảng ánh xạ truy xuất nguồn gốc.
* **Công cụ (Tools) cung cấp:**
  * `search_curriculum_nodes(curriculum_id, subject, chapter, student_level)`: Truy vấn kết hợp **Knowledge Graph** (lọc cứng theo cây phân cấp `Curriculum -> Subject -> Chapter -> Clause`) và **Hybrid RAG** (BM25 + Dense Vector).
  * `validate_clause_ids(clause_ids)`: Xác thực 100% mã điều khoản tồn tại trong cơ sở dữ liệu chính thức (chặn đứng ảo giác mã).
  * `build_mapping_table(lesson_plan, assessments)`: Tổng hợp **Traceable Curriculum Mapping Table** đối chiếu `Clause ID -> Objective -> Example -> Exercise/Diagnostic`.

#### MCP Server 2: `mcp-lesson-planner` (Soạn giáo án sư phạm)
* **Vai trò:** Thiết kế giáo án hoàn chỉnh thích ứng theo hồ sơ học sinh (yếu, trung bình, khá giỏi).
* **Công cụ (Tools) cung cấp:**
  * `generate_lesson_blueprint(aligned_clauses, student_profile, duration_mins)`: Sinh mục tiêu dạy học (phân theo thang Bloom), trọng tâm/điểm khó, phân bổ thời gian và chuỗi hoạt động lớp học (khởi động, khám phá, thực hành, tổng kết).
  * `audit_pedagogical_coverage(blueprint, aligned_clauses)`: Kiểm tra độ phủ đảm bảo mọi điều khoản mục tiêu đều có hoạt động và ví dụ tương ứng.

#### MCP Server 3: `mcp-assessment-verifier` (Sinh câu hỏi tương tác & Kiểm chứng Neurosymbolic)
* **Vai trò:** Sinh bài tập phân tầng 3 cấp độ (`Basic`, `Intermediate`, `Advanced`), câu hỏi chẩn đoán 3 mốc (`Pre-test`, `Mid-test`, `Post-test`), bài toán ví dụ và **kiểm chứng hình thức bằng SymPy/Z3**.
* **Công cụ (Tools) cung cấp:**
  * `generate_tiered_exercises(aligned_clauses, student_profile)`: Sinh bài tập 3 cấp độ gắn thẻ `clause_id` và `bloom_level`.
  * `generate_3node_diagnostics(aligned_clauses, misconceptions)`: Sinh câu hỏi chẩn đoán Pre/Mid/Post tập trung vào các lỗi sai phổ biến của học sinh.
  * `verify_stem_item(item_json)`: **Mũi nhọn nghiên cứu cốt lõi** (xem mục 3.3).

#### MCP Server 4: `mcp-pptx-builder` (Biên dịch PPTX chỉnh sửa được & Công cụ môn học)
* **Vai trò:** Chuyển hóa giáo án, câu hỏi tương tác và công cụ chuyên môn thành file `.pptx` gốc chỉnh sửa được hoàn toàn.
* **Công cụ (Tools) cung cấp:**
  * `generate_subject_visuals(spec_json)`: Sinh đồ thị hàm số (parabol, tiếp tuyến, cực trị) hoặc sơ đồ vật lý (vector lực, mạch điện) chính xác theo tham số của bài toán bằng `Matplotlib` (xuất ảnh độ phân giải cao/SVG) và tạo liên kết/mã QR tới mô phỏng tương tác (GeoGebra / PhET).
  * `compile_editable_pptx(lesson_blueprint, verified_items, visuals, template_id)`: Dùng `python-pptx` đổ nội dung vào các `TextFrame` và `PicturePlaceholder` gốc (tuyệt đối giữ quyền chỉnh sửa của giáo viên).
  * `audit_pptx_layout(pptx_path)`: Kiểm tra tự động tình trạng tràn chữ (`text overflow`), chồng lấn khung (`bounding box overlap`) và tỷ lệ khoảng trắng; nếu phát hiện lỗi, tự động chia slide hoặc điều chỉnh cỡ chữ rồi biên dịch lại.

### 3.3. Cơ chế Kiểm chứng Neurosymbolic & Vòng tự sửa lỗi (Self-Repair Loop)
Đây là điểm nhấn kỹ thuật quan trọng nhất cho 30 điểm **Đổi mới công nghệ & An toàn**:

1. **Sinh mã kiểm chứng (Formalization):** Với mỗi bài toán ví dụ, bài tập 3 cấp độ hoặc câu hỏi trắc nghiệm Toán/Vật lý, LLM đồng thời sinh ra một đoạn mã kiểm chứng Python ngắn sử dụng thư viện `sympy` (giải phương trình, đạo hàm, tích phân, kiểm tra đơn vị với `sympy.physics.units`) hoặc `z3` (kiểm tra ràng buộc logic/bất đẳng thức).
2. **Thực thi trong Sandbox cô lập:** Mã kiểm chứng chạy trong môi trường cô lập (không truy cập mạng, không truy cập hệ thống tệp, giới hạn thời gian thực thi $\le 3\text{s}$ và giới hạn bộ nhớ).
3. **4 Tầng kiểm tra tự động:**
   * *Tính nhất quán đáp án:* Kết quả tính từ `SymPy/Z3` phải khớp chính xác với đáp án công bố (sai số số học $\epsilon < 10^{-6}$).
   * *Tính hợp lệ của phương án nhiễu (Distractors):* Với câu trắc nghiệm, đảm bảo các đáp án nhiễu không trùng giá trị với đáp án đúng và không vô lý về mặt vật lý.
   * *Kiểm tra thứ nguyên & đơn vị:* Đảm bảo phương trình vật lý đồng nhất thứ nguyên SI.
   * *Kiểm tra tính khả giải:* Đảm bảo bài toán có nghiệm thực trong miền xác định của cấp học (ví dụ: biệt thức $\Delta \ge 0$ nếu yêu cầu nghiệm thực).
4. **Vòng tự sửa lỗi (Self-Repair):** Nếu bất kỳ kiểm tra nào thất bại, thông báo lỗi chi tiết từ Sandbox được trả ngược về LLM để sửa đề/lời giải (tối đa $k = 3$ vòng). Chỉ các câu hỏi đạt trạng thái `VERIFIED` mới được đưa vào giáo án và slide PPTX.

---

## PHẦN 4: THIẾT KẾ DỮ LIỆU & LƯỢC ĐỒ JSON GIAO TIẾP

### 4.1. Lược đồ Cơ sở dữ liệu Khung chương trình (Curriculum Node Schema)
```json
{
  "curriculum_id": "HKDSE_MATH_COMP",
  "curriculum_name": "HKDSE Mathematics (Compulsory Part)",
  "subject": "Mathematics",
  "grade_level": "Senior Secondary (S4-S6)",
  "chapter_id": "CH01_QUAD",
  "chapter_title": "Quadratic Equations in One Unknown",
  "clause_id": "HKDSE-MATH-1.2",
  "clause_text": "Understand the relations between the discriminant of a quadratic equation and the nature of its roots.",
  "bloom_levels": ["Understand", "Apply", "Analyze"],
  "key_concepts": ["Discriminant (Delta = b^2 - 4ac)", "Nature of roots"],
  "common_misconceptions": [
    "Confusing Delta = 0 (one repeated real root) with no real roots",
    "Sign errors when substituting negative values of a, b, or c"
  ],
  "prerequisite_clauses": ["HKDSE-MATH-1.1"]
}
```

### 4.2. Lược đồ Bài tập & Câu hỏi đã kiểm chứng (Verified Item Schema)
```json
{
  "item_id": "EX_ADV_01",
  "item_type": "tiered_exercise",
  "tier": "Advanced",
  "diagnostic_node": null,
  "clause_ids": ["HKDSE-MATH-1.2"],
  "bloom_level": "Analyze",
  "question_text": "Find the range of values of k such that the quadratic equation x^2 + kx + (k + 3) = 0 has two distinct real roots.",
  "options": ["k < -2 or k > 6", "-2 < k < 6", "k <= -2 or k >= 6", "k > 6"],
  "correct_answer": "k < -2 or k > 6",
  "step_by_step_solution": "Discriminant Delta = k^2 - 4(1)(k + 3) = k^2 - 4k - 12 > 0 => (k - 6)(k + 2) > 0 => k < -2 or k > 6.",
  "verification": {
    "status": "VERIFIED",
    "engine": "SymPy",
    "repair_attempts": 0,
    "verified_expression": "solve_univariate_inequality(k**2 - 4*(k + 3) > 0, k)"
  }
}
```

### 4.3. Cấu trúc Bảng ánh xạ truy xuất nguồn gốc (Traceable Curriculum Mapping Table)
Mỗi giáo án xuất ra đều kèm một bảng ánh xạ chuẩn (hiển thị trên Web UI, xuất kèm file PDF/Markdown và đưa vào slide phụ lục của PPTX):

| Mã điều khoản (`Clause ID`) | Nội dung chuẩn chương trình | Mục tiêu bài học | Ví dụ minh họa | Bài tập 3 cấp độ | Chẩn đoán 3 mốc | Trạng thái kiểm chứng |
| :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| `HKDSE-MATH-1.2` | Quan hệ giữa biệt thức $\Delta$ và tính chất nghiệm | OBJ-02 | EX-02 | Basic-2, Inter-2, Adv-1 | Mid-Q1, Post-Q2 | `VERIFIED (SymPy)` |

---

## PHẦN 5: KẾ HOẠCH DỮ LIỆU, THỰC NGHIỆM ĐỊNH LƯỢNG & AN TOÀN AI

### 5.1. Bộ dữ liệu chuẩn & Kịch bản kiểm thử (Benchmark)
* **Kho tri thức chuẩn (Knowledge Base):** Trích xuất sạch từ tài liệu chính thức *HKDSE Mathematics / Physics Curriculum and Assessment Guides* (4 chương, khoảng 40–60 mã điều khoản chuẩn) + 1 chương mẫu Toán hệ **PEP** (~10 mã điều khoản).
* **Tập kịch bản kiểm thử (Test Suite):** Xây dựng **24 kịch bản soạn bài** (4 chương HKDSE + 1 chương PEP kết hợp các mức hồ sơ học sinh: yếu, trung bình, khá giỏi).

### 5.2. Phương pháp đánh giá định lượng (Baseline vs. VeriLesson MCP)
So sánh trực tiếp **Baseline** (Single-shot / Prompting LLM thuần không có KG, không có SymPy/Z3, không có Layout Auditor) với **VeriLesson MCP** trên 4 nhóm chỉ số:

1. **Curriculum Citation Accuracy (%):** Tỷ lệ mã điều khoản trích dẫn tồn tại và khớp đúng nội dung tài liệu gốc (Mục tiêu: $\ge 98\%$).
2. **STEM Verification Pass Rate (%):** Tỷ lệ ví dụ và bài tập 3 cấp độ có lời giải và đáp án đúng tuyệt đối; đo lường rõ tỷ lệ lỗi mà vòng SymPy/Z3 phát hiện và tự sửa thành công (Self-Repair Rate).
3. **Courseware Engineering Integrity (%):** Tỷ lệ slide không bị tràn chữ/đè khung và $100\%$ phần tử giữ nguyên khả năng chỉnh sửa trong PowerPoint.
4. **Efficiency & Cost:** Thời gian sinh trọn bộ học liệu (mục tiêu $< 90\text{s}$ / bài giảng) và chi phí token trung bình trên mỗi bài giảng.

### 5.3. AI có trách nhiệm & An toàn hệ thống (Responsible AI & Security)
* **Cô lập thực thi mã (Sandboxing):** Mọi mã Python/SymPy do LLM sinh ra đều chạy trong sandbox không quyền mạng, không quyền ghi file, giới hạn CPU/RAM để chống lỗ hổng thực thi mã từ xa (RCE).
* **Không lưu trữ dữ liệu cá nhân học sinh (Privacy-by-Design):** Hồ sơ học sinh đầu vào chỉ sử dụng dữ liệu tổng hợp cấp độ lớp (ví dụ: tỷ lệ trình độ, điểm yếu chung), không thu thập thông tin định danh cá nhân (PII).
* **Minh bạch nguồn gốc (Traceability):** Mọi kiến thức và bài tập đều gắn mã điều khoản gốc và dấu xác thực toán học, giúp giáo viên làm chủ quyết định cuối cùng (Human-in-the-loop).

---

## PHẦN 6: CÔNG NGHỆ, PHÂN CÔNG 2 NGƯỜI & LỘ TRÌNH 18 NGÀY (16/12 – 03/01)

### 6.1. Tech Stack đề xuất (Gọn, ổn định, dễ triển khai)
* **Ngôn ngữ chính:** Python 3.11+
* **Agent Orchestration & MCP:** `LangGraph`, `mcp` (Official Python MCP SDK), `FastAPI`, `Pydantic v2`
* **Knowledge Graph & RAG:** `NetworkX` (hoặc Neo4j/JSON Graph nhẹ) + `FAISS` / `ChromaDB` + `rank_bm25`
* **Neurosymbolic Verification:** `SymPy`, `z3-solver`, `RestrictedPython` / Docker Subprocess Sandbox
* **Courseware & Subject Tools:** `python-pptx`, `Matplotlib`, `LibreOffice` (convert sang PDF/ảnh để chạy Layout Auditor tự động)
* **Frontend Demo:** `Streamlit` (nhanh, sạch, dễ hiển thị bảng ánh xạ + trace log + nút tải PPTX) hoặc `Next.js` nếu thành viên 2 mạnh React.

### 6.2. Lịch trình 18 ngày & Phân công song song (16/12/2026 – 03/01/2027)

| Giai đoạn | Thành viên 1 (Core Agent, KG, Verification & Benchmark) | Thành viên 2 (Data, MCP PPTX Engine, UI & Proposal) | Sản phẩm bàn giao (Milestone) |
| :--- | :--- | :--- | :--- |
| **Ngày 1–3** *(16/12 – 18/12)* | Thiết kế Pydantic/JSON Schema chung; dựng `mcp-curriculum-aligner` (KG + Hybrid RAG) và khung LangGraph Orchestrator. | **Gửi Form đăng ký lấy Mã số hồ sơ ngay 16/12**; tải và chuẩn hóa dữ liệu 4 chương HKDSE (Toán, Lý) + 1 chương PEP sang JSON sạch. | Đã nộp form đăng ký; kho dữ liệu chuẩn hóa; MCP Tool 1 chạy ổn định. |
| **Ngày 4–8** *(19/12 – 23/12)* | Xây `mcp-lesson-planner` và `mcp-assessment-verifier` tích hợp **SymPy/Z3 Sandbox + Self-Repair Loop** cho 3-tier & 3-node. | Thiết kế bộ template slide chuyên nghiệp; xây `mcp-pptx-builder` (`python-pptx` giữ editable placeholders + `Matplotlib` vẽ đồ thị/sơ đồ + Layout Auditor). | Cả 4 MCP Server chạy độc lập và vượt qua unit test từng công cụ. |
| **Ngày 9–11** *(24/12 – 26/12)* | Tích hợp cả 4 MCP vào LangGraph Orchestrator; xử lý lỗi, tối ưu định tuyến model (giảm latency và chi phí token). | Xây giao diện Web Demo (chọn khung chuẩn, chương, hồ sơ lớp; xem live trace log gọi MCP; hiển thị bảng ánh xạ; làm thử quiz; tải `.pptx`). | Prototype hoàn chỉnh chạy end-to-end mượt mà chỉ bằng 1 cú nhấp. |
| **Ngày 12–14** *(27/12 – 29/12)* | Chạy thực nghiệm định lượng trên 24 kịch bản (so sánh Baseline vs. VeriLesson MCP); tổng hợp biểu đồ, bảng số liệu và phân tích lỗi. | Tinh chỉnh thẩm mỹ PPTX xuất ra và giao diện Web; dọn sạch mã nguồn, viết `README.md` và bản công bố tài nguyên để nộp kèm. | Bộ số liệu thực nghiệm thuyết phục + Repo sẵn sàng chia sẻ. |
| **Ngày 15–17** *(30/12 – 01/01)* | Hoàn thiện nội dung kỹ thuật, kiến trúc MCP, Neurosymbolic Verification và kết quả thực nghiệm trong **Slide Proposal (PPT)**. | Hoàn thiện phần Điểm đau, Kịch bản, Giá trị thương mại trong **Slide Proposal (PPT)**; quay và dựng **Video Demo (3–4 phút)** có phụ đề tiếng Anh. | Bản hoàn chỉnh Project Proposal (`.pptx`) + Link Video Demo sắc nét. |
| **Ngày 18** *(02/01 – 03/01)* | Rà soát kỹ tiêu đề email `[Application Number] - AI Agent Challenge Proposal Submission`, địa chỉ email nhận bài và toàn bộ link đính kèm. | Kiểm tra quyền truy cập công khai của Video Demo, link Prototype/Repo và gửi bài sớm trước hạn chót **03/01/2027**. | **Hoàn tất nộp hồ sơ Vòng 1.** |

---

## PHẦN 7: DÀN Ý SLIDE PROJECT PROPOSAL (PPT) & KỊCH BẢN VIDEO DEMO VÒNG 1

### 7.1. Dàn ý 14 Slide Project Proposal (Tiếng Anh – Chuẩn 4 phần của BTC)
1. **Slide 1 – Title:** Tên dự án (*VeriLesson MCP*), tên đội, Mục (13) – Assigned Challenge.
2. **Slide 2 – Team & Responsibilities:** Giới thiệu 2 thành viên (University of Science, VNU-HCM), thế mạnh chuyên môn và phân công rõ ràng.
3. **Slide 3 – Industry Pain Points:** 4 điểm đau cốt tử của giáo viên K12/Đại học khi soạn giảng STEM và phân hóa học sinh.
4. **Slide 4 – Why Existing AI Fails:** Phân tích 4 lỗ hổng của LLM thuần (Curriculum Hallucination, STEM Math Errors, Uneditable Slides, Closed Architecture).
5. **Slide 5 – User Journey & Target Scenarios:** Luồng trải nghiệm giáo viên (Input tối giản -> 1-click -> Giáo án + Bảng ánh xạ + 3-tier/3-node + PPTX chỉnh sửa được).
6. **Slide 6 – System Architecture (Overview):** Sơ đồ LangGraph Orchestrator điều phối 4 MCP Server độc lập.
7. **Slide 7 – Core Innovation 1 (Curriculum Knowledge Graph):** Cơ chế gắn thẻ điều khoản chuẩn HKDSE/PEP và sinh Bảng ánh xạ truy xuất nguồn gốc 100%.
8. **Slide 8 – Core Innovation 2 (Neurosymbolic STEM Verification):** Cơ chế SymPy/Z3 Sandbox + Self-Repair Loop triệt tiêu sai số lời giải và đáp án nhiễu.
9. **Slide 9 – Core Innovation 3 (Editable PPTX & Subject Tools):** Cơ chế `python-pptx` giữ nguyên text box/image placeholder + sinh đồ thị chuyên môn + Layout Auditor.
10. **Slide 10 – Semi-final Qualification Checklist:** Bảng đối chiếu trực tiếp 6/6 điều kiện cứng của BTC mà hệ thống đã đáp ứng.
11. **Slide 11 – Quantitative Evaluation Results:** Biểu đồ so sánh Baseline LLM vs. VeriLesson MCP trên 24 kịch bản (Citation Accuracy, STEM Correctness, Layout Integrity, Cost/Time).
12. **Slide 12 – Security & Responsible AI:** Cơ chế cô lập Sandbox, bảo vệ quyền riêng tư học sinh (no PII) và vai trò Human-in-the-loop.
13. **Slide 13 – Business Model & Commercialization:** Tích hợp MCP vào LMS trường học và hệ sinh thái EdTech (như NetDragon); cấu trúc chi phí thấp, dễ nhân rộng.
14. **Slide 14 – Roadmap & Social Impact:** Lộ trình mở rộng sang các môn khác (Hóa, Sinh, Anh), tác động xã hội (ESG – bình đẳng chất lượng giáo dục).

### 7.2. Kịch bản Video Demo (3 phút 30 giây – Tốc độ nhanh, chứng minh thực chất)
* **0:00 – 0:30 (Vấn đề & Định vị):** Nêu nhanh điểm đau soạn giảng STEM và giới thiệu VeriLesson MCP.
* **0:30 – 1:15 (Chạy Live End-to-End):** Chọn khung **HKDSE Mathematics**, chương *Quadratic Equations*, hồ sơ lớp trình độ trung bình; bấm nút tạo và quay cận cảnh giao diện hiển thị log gọi lần lượt 4 MCP Server.
* **1:15 – 2:00 (Chứng minh chiều sâu nghiên cứu):** Phóng to một câu hỏi nâng cao nơi **SymPy Verifier** phát hiện lỗi sai ở lần sinh đầu tiên và tự động sửa thành công (`Self-Repair -> VERIFIED`); trình chiếu **Bảng ánh xạ điều khoản chuẩn** và bộ **3-tier / 3-node**.
* **2:00 – 2:50 (Chứng minh PPTX chỉnh sửa được & Công cụ môn học):** Tải file `.pptx` về, mở trực tiếp bằng Microsoft PowerPoint, **nhấp chuột gõ sửa chữ ngay trên text box, kéo thả biểu đồ parabol** và bấm mở link mô phỏng tương tác.
* **2:50 – 3:30 (Kết quả định lượng & Mở rộng đa chương trình):** Chuyển nhanh sang 1 chương mẫu hệ **PEP** để chứng minh tính mở rộng, chốt lại bằng bảng số liệu thực nghiệm vượt trội so với Baseline.