# Thiết kế câu hỏi bản lề (hinge question)

> Sinh tự động từ `assets/playbooks.json`. Không sửa tay file này —
> sửa asset rồi chạy `python3 scripts/build_playbooks.py`.

- **Mã:** `hinge-question-designer`
- **Nhóm:** Đánh giá vì học tập (`danh-gia-vi-hoc-tap`)
- **Mức bằng chứng:** `moderate`
- **Dùng khi:** khi cần biết ngay giữa tiết học sinh đã hiểu đủ để đi tiếp hay chưa, trước khi chuyển sang nội dung mới

## Quyết định playbook này đưa ra
- Một câu duy nhất, trả lời trong 2 phút, cả lớp cùng trả lời được
- Mỗi phương án sai phải ứng với một hiểu sai cụ thể đã lường trước
- Kết quả quyết định đi tiếp hay dạy lại, chứ không chỉ để ghi sổ
- Đặt câu hỏi ở điểm chuyển ý, không đặt ở cuối tiết khi không còn thời gian sửa

## Đầu vào
- `diem_chuyen` (string) — Chỗ trong bài mà sau đó học sinh phải hiểu đúng mới đi tiếp được
- `hieu_sai` (array) — Các hiểu sai đã biết của học sinh ở điểm này

## Đầu ra
- `cau_hoi` (string) — Câu hỏi bản lề kèm các phương án
- `doc_ket_qua` (string) — Mỗi phương án cho biết học sinh hiểu sai điều gì
- `nhanh_xu_ly` (string) — Việc làm ngay nếu quá nửa lớp chọn sai

## Ràng buộc bối cảnh Việt Nam
- Lớp khoảng 45 học sinh: dùng giơ tay hoặc thẻ A/B/C/D, đếm nhanh, không thu phiếu
- Tiết 45 phút: tối đa 2 câu bản lề, mỗi câu không quá 3 phút
- Chỉ có máy chiếu: hiện câu hỏi, không phát đề, để giữ nhịp tiết

## Căn cứ
- Black & Wiliam (1998), Assessment in Education 5(1), 7-74 — Đánh giá trong lớp có tác động rõ khi kết quả được dùng để điều chỉnh dạy ngay (DOI: `10.1080/0969595980050102`)
- Black & Wiliam (2009), Educational Assessment, Evaluation and Accountability 21(1), 5-31 — Đánh giá vì học tập: thu thập bằng chứng rồi điều chỉnh, không chỉ ghi điểm (DOI: `10.1007/s11092-008-9068-5`)

## Tham chiếu văn bản
- Thông tư 32/2018/TT-BGDĐT — đánh giá vì sự tiến bộ của học sinh
- Công văn 5512/BGDĐT-GDTrH — hoạt động luyện tập và củng cố

## Cách dùng sai điển hình
- Đặt câu hỏi quá dễ để cả lớp đúng, mất khả năng phát hiện hiểu sai
- Có kết quả nhưng vẫn dạy tiếp cho kịp phân phối chương trình
- Dùng phương án nhiễu không ứng với hiểu sai nào nên không đọc được gì

## Đi kèm
- `retrieval-practice-designer`
- `formative-feedback-designer`
- `cv5512-compliance-audit`
