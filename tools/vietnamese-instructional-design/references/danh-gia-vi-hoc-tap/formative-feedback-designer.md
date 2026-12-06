# Thiết kế phản hồi có ích cho học sinh

> Sinh tự động từ `assets/playbooks.json`. Không sửa tay file này —
> sửa asset rồi chạy `python3 scripts/build_playbooks.py`.

- **Mã:** `formative-feedback-designer`
- **Nhóm:** Đánh giá vì học tập (`danh-gia-vi-hoc-tap`)
- **Mức bằng chứng:** `strong`
- **Dùng khi:** khi cần viết nhận xét cho bài làm của học sinh mà không biến nó thành lời khen hoặc lời chê chung chung

## Quyết định playbook này đưa ra
- Phản hồi nhắm vào việc làm và bước tiếp theo, không nhắm vào phẩm chất học sinh
- Nêu cụ thể một chỗ đúng và một chỗ cần sửa, không liệt kê mọi lỗi
- Kèm một việc làm được ngay, không chỉ mô tả lỗi
- Không dùng lời khen chung ở đầu bài nhận xét, vì nó lấn át thông tin sửa lỗi

## Đầu vào
- `bai_lam` (string) — Bài làm hoặc sản phẩm của học sinh
- `tieu_chi` (string) — Tiêu chí đánh giá đã công bố trước
- `muc_tieu` (string) — Điều học sinh cần đạt sau bài này

## Đầu ra
- `nhan_xet` (string) — Nhận xét ngắn theo ba câu hỏi của phản hồi hiệu quả
- `buoc_tiep` (string) — Một việc học sinh làm được ngay
- `canh_bao` (string) — Câu chữ nên tránh vì nhắm vào con người thay vì bài làm

## Ràng buộc bối cảnh Việt Nam
- Lớp khoảng 45 học sinh: nhận xét phải viết nhanh, ưu tiên 1 đến 2 câu mỗi em
- Sổ nhận xét giấy: dùng mẫu câu cố định để viết nhanh mà vẫn cụ thể
- Học sinh quen nhận điểm hơn nhận xét: phải nói rõ nhận xét này dùng để làm gì

## Căn cứ
- Hattie & Timperley (2007), Review of Educational Research 77(1), 81-112 — Phản hồi hiệu quả khi trả lời được: đi đâu, đang ở đâu, bước tiếp theo là gì (DOI: `10.3102/003465430298487`)
- Kluger & DeNisi (1996), Psychological Bulletin 119(2), 254-284 — Một phần ba phản hồi làm giảm kết quả, thường khi nhắm vào bản thân học sinh thay vì vào việc (DOI: `10.1037/0033-2909.119.2.254`)

## Tham chiếu văn bản
- Thông tư 32/2018/TT-BGDĐT — đánh giá bằng nhận xét và đánh giá vì sự tiến bộ
- Công văn 5512/BGDĐT-GDTrH — hoạt động luyện tập kèm phản hồi

## Cách dùng sai điển hình
- Mở đầu bằng lời khen chung rồi mới nêu lỗi, làm học sinh chỉ nhớ lời khen
- Nhận xét nhắm vào thái độ hay năng khiếu của học sinh thay vì bài làm
- Liệt kê mọi lỗi khiến học sinh không biết sửa chỗ nào trước

## Đi kèm
- `criterion-rubric-builder`
- `hinge-question-designer`
- `assessment-instrument-validity`
