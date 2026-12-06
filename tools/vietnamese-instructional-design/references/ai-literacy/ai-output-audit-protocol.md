# Quy trình kiểm chứng câu trả lời của AI

> Sinh tự động từ `assets/playbooks.json`. Không sửa tay file này —
> sửa asset rồi chạy `python3 scripts/build_playbooks.py`.

- **Mã:** `ai-output-audit-protocol`
- **Nhóm:** Hiểu biết AI cho học sinh (`ai-literacy`)
- **Mức bằng chứng:** `emerging`
- **Dùng khi:** khi học sinh dùng công cụ AI để làm bài và cần một quy trình kiểm tra thay vì tin ngay câu trả lời

## Quyết định playbook này đưa ra
- Bắt buộc kiểm chứng ít nhất hai nguồn độc lập trước khi dùng một khẳng định của AI
- Tách rõ phần học sinh tự kiểm chứng được với phần chỉ tin được vì nguồn uy tín
- Yêu cầu học sinh ghi lại câu hỏi đã hỏi AI, không chỉ ghi kết quả
- Chấm quy trình kiểm chứng, không chỉ chấm câu trả lời cuối

## Đầu vào
- `cau_tra_loi_ai` (string) — Nội dung AI đã trả lời cho học sinh
- `muc_tieu_bai` (string) — Điều học sinh cần học từ bài này

## Đầu ra
- `danh_sach_khang_dinh` (array) — Các khẳng định trong câu trả lời, tách riêng từng câu kiểm được
- `ket_qua_kiem` (array) — Từng khẳng định kèm trạng thái: xác nhận được, sai, hay chưa kiểm được
- `ghi_chu_quy_trinh` (string) — Học sinh đã kiểm bằng cách nào, để giáo viên chấm quy trình

## Ràng buộc bối cảnh Việt Nam
- Không phải học sinh nào có thiết bị: tổ chức kiểm chứng theo nhóm 4, dùng một máy của giáo viên nếu cần
- Tiết 45 phút: chỉ kiểm 3 đến 5 khẳng định, không kiểm cả bài
- Nhiều em dùng AI ở nhà: quy trình phải làm được trên giấy, không phụ thuộc ứng dụng

## Căn cứ
- Ng, Leung, Chu & Qiao (2021), Computers and Education: Artificial Intelligence 2, 100041 — Hiểu biết AI gồm bốn nhóm năng lực: biết, dùng, đánh giá và đạo đức, không chỉ biết dùng công cụ (DOI: `10.1016/j.caeai.2021.100041`)

## Tham chiếu văn bản
- Thông tư 32/2018/TT-BGDĐT — năng lực tin học và năng lực tự chủ
- Quy định hiện hành của Bộ GDĐT về nội dung giáo dục trí tuệ nhân tạo trong nhà trường

## Cách dùng sai điển hình
- Học sinh chép câu trả lời rồi ghi nguồn là AI, coi đó là kiểm chứng
- Giáo viên cấm dùng AI thay vì dạy cách kiểm, khiến học sinh vẫn dùng nhưng giấu
- Kiểm bằng cách hỏi lại chính AI đó, tạo vòng xác nhận khép kín

## Đi kèm
- `ai-hallucination-fact-check-protocol`
- `evidence-verified-auditing`
