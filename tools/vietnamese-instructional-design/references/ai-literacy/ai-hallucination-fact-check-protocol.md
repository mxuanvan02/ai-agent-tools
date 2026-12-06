# Quy trình phát hiện AI bịa (hallucination)

> Sinh tự động từ `assets/playbooks.json`. Không sửa tay file này —
> sửa asset rồi chạy `python3 scripts/build_playbooks.py`.

- **Mã:** `ai-hallucination-fact-check-protocol`
- **Nhóm:** Hiểu biết AI cho học sinh (`ai-literacy`)
- **Mức bằng chứng:** `emerging`
- **Dùng khi:** khi cần dạy học sinh nhận ra AI có thể bịa nguồn, bịa số liệu hoặc bịa trích dẫn một cách rất tự tin

## Quyết định playbook này đưa ra
- Mọi trích dẫn do AI đưa ra phải tra tận nguồn gốc trước khi dùng, không tin tên tác giả và năm
- Tách ba trạng thái: kiểm được và đúng, kiểm được và sai, không kiểm được vì không tồn tại
- Dạy học sinh nhận dấu hiệu nghi vấn: nguồn quá khớp câu hỏi, số liệu tròn, không có DOI
- Không dùng chính AI để xác nhận nguồn do AI đưa ra

## Đầu vào
- `trich_dan` (string) — Trích dẫn hoặc số liệu AI đưa ra cần kiểm
- `nguon_cho_phep` (array) — Các nguồn học sinh được phép tra trong bài

## Đầu ra
- `bang_kiem` (array) — Từng trích dẫn kèm trạng thái và bằng chứng tra được
- `dau_hieu_nghi` (array) — Dấu hiệu cho thấy một trích dẫn có khả năng bị bịa
- `cach_ghi_lai` (string) — Cách ghi trong bài khi không kiểm được nguồn

## Ràng buộc bối cảnh Việt Nam
- Nhiều nguồn nước ngoài không truy cập được từ lớp: phải có phương án ghi nhận chưa kiểm được thay vì bỏ qua
- Tiết 45 phút: kiểm 2 đến 3 trích dẫn mỗi nhóm, không kiểm cả danh mục
- Dùng được trên giấy: phiếu kiểm ba cột phát cho nhóm, không cần máy

## Căn cứ
- Ji và cộng sự (2023), ACM Computing Surveys 55(12), 1-38 — Tổng quan về hiện tượng sinh nội dung không có căn cứ trong mô hình ngôn ngữ (DOI: `10.1145/3571730`)
- Walters & Wilder (2023), Scientific Reports 13, 14045 — Đo được tỉ lệ lớn trích dẫn do mô hình sinh ra là bịa hoặc sai thông tin thư mục (DOI: `10.1038/s41598-023-41032-5`)

## Tham chiếu văn bản
- Thông tư 32/2018/TT-BGDĐT — năng lực tin học, yêu cầu đánh giá độ tin cậy thông tin
- Quy định hiện hành của Bộ GDĐT về liêm chính học thuật trong nhà trường

## Cách dùng sai điển hình
- Tin trích dẫn vì nó trông chuyên nghiệp và có năm xuất bản
- Hỏi lại AI để xác nhận, nhận được câu xác nhận bịa thứ hai
- Xoá trích dẫn khi không kiểm được thay vì ghi rõ chưa kiểm chứng

## Đi kèm
- `ai-output-audit-protocol`
- `evidence-verified-auditing`
