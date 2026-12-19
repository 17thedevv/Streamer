# Stage 1 — Review của chủ dự án và phân tích sự hội tụ phản hồi

Ngày ghi nhận: 2026-12-19 UTC. **VERIFIED**: đã nhận review định tính trên cả bốn ứng viên chấm mù. **NOT RUN**: điểm số định lượng, Stage 2 và mọi inference bổ sung trong lần phân tích này.

> Cả 4 đều khá generic, chưa được tự nhiên, giống trợ lý hơn là một nhân vật có cá tính.

Đây là nhận xét của chủ dự án, không phải điểm do AI tự chấm. Nhận xét đã được lưu nguyên văn vào bản ghi review riêng và phần concrete_evidence của cả bốn scorecard. Điểm 0–4, lựa chọn ưu tiên và severe_failure vẫn để null vì người chấm chưa cung cấp chúng. Không mở bản đồ gán ứng viên mù sang cấu hình trong lần phân tích này. Tài liệu này không chứa phản hồi live nguyên văn hay bản đồ unblinding.

## Kết quả kiểm tra có bằng chứng

| Cấu hình | Profile | Input token do provider báo | Context ước tính offline | Văn hóa được chọn, token ước tính | Pragmatic overhead ước tính | Context bị loại |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| A | Original | 873 | 925 | 0 | 0 | 0 |
| B | V2 | 1.538 | 1.686 | 0 | 0 | 0 |
| C | V2 | 1.544 | 1.686 | 0 | 0 | 0 |
| D | V2 | 1.798 | 2.008 | 0 | 322 | 0 |

Các số provider là metadata của bốn lượt đã chạy. Các số ước tính là số đo context selector, không phải token billing. Cả bốn phiên có prior_history rỗng. Audit ghi đúng experimental_variant; trường context variant D chung là chính sách chọn context đã đóng băng, không phải việc cả bốn thí nghiệm bị chạy thành cấu hình D.

**VERIFIED offline reconstruction:** dùng đúng profile, compiler và cultural retrieval đã đóng băng, cùng lời chào, Store mới và event ID tổng hợp 32 ký tự dùng chung. Không khởi tạo Gateway/provider và không sinh phản hồi mô phỏng. Kết quả:

- B và C có compiled messages giống hệt sau khi chuẩn hóa event ID.
- D trở thành cùng compiled messages như C khi bỏ hai lớp pragmatic_guidance và situational_frame.
- Profile Original và V2 thực sự khác trong core_identity; lớp này được đưa vào system message, là mandatory và không bị loại. Mức context ước tính tái dựng khớp metadata đã lưu cho cả bốn lượt.
- Cultural search của C/D không có hit; creative retrieval tắt. Không có cultural snippet nào được đưa vào prompt.
- Các phiên bắt đầu với revision 0, emotion bình thản, intention/topic rỗng và frame unspecified; không có ký ức hay mạch trò chuyện trước.

Giới hạn chứng cứ: runner không lưu nguyên compiled live messages. Đây là tái dựng offline từ nguồn đóng băng và đối chiếu metadata, không phải khôi phục request byte-for-byte. Event ID gốc và tokenization của nó có thể khác; không gán chênh lệch 6 input token giữa B/C cho dữ liệu văn hóa. Fingerprint cấu hình khác không bảo đảm compiled context có nội dung khác có ý nghĩa.

## Vì sao các câu trả lời có thể gần giống nhau

### 1. B/C không có treatment văn hóa hoạt động ở tình huống này — VERIFIED

Khác biệt thiết kế duy nhất giữa B/C là culture enabled. Lời chào không khớp tri thức văn hóa và creative=false, nên hai cấu hình nhận cùng nội dung sau chuẩn hóa ID. Sự giống nhau giữa B/C có giải thích trực tiếp ở đầu vào. Đây không phải bằng chứng retrieval hỏng hoặc văn hóa không có giá trị; không nhét meme vào một lời chào là hành vi phù hợp với điều kiện hiện tại.

### 2. Cả bốn đều trả lời cùng một lời chào ở cold start — VERIFIED; tác động đến chất lượng là diễn giải

Không có câu chuyện đang diễn ra, quan hệ đã hình thành, ý kiến để phản biện, nội dung cảm xúc cụ thể hay điểm cần hiểu ngầm. Chỉ một lượt ở mỗi cấu hình không quan sát được callback, chuyển chủ đề, duy trì cảm xúc hoặc thói quen hỏi lặp trong một phiên. Cả bốn đầu ra đã xem có cùng cấu trúc giao tiếp: chào, đón nhận và hỏi người dùng chọn chủ đề. Chủ dự án đánh giá cấu trúc này generic và chưa tự nhiên; kết luận đó có giá trị cho chính lần chào này.

### 3. Profile và guidance được nạp, nhưng yêu cầu giọng nhân vật chưa chuyển thành hành vi đủ rõ — HYPOTHESIS, UNVERIFIED về quan hệ nhân quả

V2 mô tả nhiều phẩm chất và cách tránh phản ứng không phù hợp. D bổ sung cách cân nhắc ngữ cảnh và phân biệt sự thật với giả lập. Những khác biệt ấy không tự cung cấp một chủ đề đang được nhân vật quan tâm hay một góc nhìn cụ thể trong lời chào. Chúng có thể vẫn cho phép model chọn một câu đón tiếp chung chung.

Các chỉ dẫn không hỏi cuối mỗi lượt và không hỏi theo khuôn đã có trong profile/contract. Tuy nhiên, hỏi một câu ở lượt đầu chưa đủ để chứng minh vi phạm một quy tắc tần suất qua nhiều lượt. Việc cả bốn phiên đều kết thúc bằng câu hỏi cho thấy kết quả chưa đạt kỳ vọng giọng nói của người dùng; chưa chứng minh được nguyên nhân duy nhất là thiếu một câu cấm. Không nên tự động thêm một câu chào mẫu để chữa hiện tượng.

### 4. Runtime đánh giá tính hợp lệ kỹ thuật, chưa đánh giá độ tự nhiên — VERIFIED

Runtime.validate kiểm tra action/speech, dữ liệu nhạy cảm, metadata và binding của proposal. Nó không chấm personality depth hay phát hiện văn phong trợ lý. Vì vậy cả bốn có thể nhận status valid trong khi bị người chấm đánh giá chất lượng hội thoại thấp. Đây là hai tiêu chí khác nhau, không phải một kết quả benchmark mâu thuẫn.

Repeat suppression hiện chỉ kiểm tra speech trùng nguyên văn với lượt trước trong cùng Runtime. Stage 1 cố ý dùng các phiên riêng và không có lời trước đó, nên nó không chặn các câu mở đầu gần nghĩa giữa các cấu hình. Không nên phá cô lập phiên để tạo khác biệt nhân tạo cho phép thử.

### 5. Cấu hình sinh chung có thể góp phần, nhưng chưa được tách biến — UNVERIFIED

Cả bốn cùng model, minimal thinking, schema và output cap. Temperature/topP không được gửi; không có cơ sở nói chúng đã bị đặt thấp hoặc bằng 0. Không có đối chứng thinking/model/sampling, nên chưa quy được hiện tượng cho Flash-Lite hoặc minimal thinking. Thinking token không được báo riêng cũng không cho phép suy ra model hoàn toàn không thinking.

Không có context omission, lỗi proposal hoặc lỗi parse được ghi nhận. Vì vậy hiện không có bằng chứng rằng profile bị cắt, fallback sang mock hoặc metadata Conflict là nguyên nhân của văn phong generic. Số output token gồm toàn bộ structured Decision, không thể dùng trực tiếp làm số token lời nói. Không có raw finishReason được lưu để khẳng định thêm về giới hạn sinh phía server.

## Quyết định sau review

**VERIFIED:** phần kỹ thuật đã thực hiện bốn request thật; chủ dự án đánh giá cả bốn lời chào chưa đạt tính tự nhiên/cá tính mong muốn. **UNVERIFIED:** V2 hay D có cải thiện ở các tình huống khác, cơ chế nào gây hội tụ bên trong model, và cấu hình nào nên làm baseline. Không có điểm 9/10 hoặc xác nhận intelligence feasibility.

Giữ nguyên profile, prompt, corpus, generation config và cognitive architecture. Stage 2 vẫn dừng; authorization hiện không cho stage nào chạy. Lần phân tích này không tiêu thêm API, không giải phóng các cost hold và không đụng vào 36 held-out.

Hướng chẩn đoán tiếp theo, chưa thực thi: khi có quyết định tiếp tục, chọn các tình huống development làm lộ khác biệt về chủ động chọn chủ đề, ý kiến riêng, cảm xúc và liên tục ngữ cảnh; nếu cần sửa profile thì tạo phiên bản thí nghiệm mới thay vì sửa lén baseline đang đóng băng. Phân biệt hiệu quả của profile với riêng hiệu ứng guidance/culture. Không tăng context, nạp thêm văn hóa hay đổi thinking chỉ vì cả bốn câu chào nghe giống nhau.

## Nguồn đối chiếu

- [Profile Original](../../configs/cognitive/reference.yaml), [Profile V2](../../configs/cognitive/may-v2.yaml), [guidance](../../configs/pragmatics/enhanced.yaml), [generation chung](../../configs/experiments/pragmatic/common-generation.json).
- [Compiler context](../../src/cognitive/context.py), [Runtime](../../src/cognitive/runtime.py), [orchestrator thí nghiệm](../../src/evaluation/live_runner.py), [cultural retrieval](../../src/culture/engine.py).
- Bằng chứng riêng dưới artifacts/private/phase0525/: stage1-owner-review.json, exports/human-scorecards.jsonl, stage1-context-reconstruction.json, stage1-summary.json và evaluation.sqlite. Không commit các tệp riêng hoặc bản đồ unblinding.
