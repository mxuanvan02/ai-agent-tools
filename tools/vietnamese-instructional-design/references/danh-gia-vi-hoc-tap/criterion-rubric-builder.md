# Dựng rubric theo tiêu chí

> Sinh tự động từ `assets/playbooks.json`. Không sửa tay file này —
> sửa asset rồi chạy `python3 scripts/build_playbooks.py`.

- **Mã:** `criterion-rubric-builder`
- **Nhóm:** Đánh giá vì học tập (`danh-gia-vi-hoc-tap`)
- **Mức bằng chứng:** `moderate`
- **Dùng khi:** khi cần một bộ tiêu chí chấm công bố trước cho học sinh, dùng được cho nhiều bài khác nhau

## Quyết định playbook này đưa ra
- Tiêu chí mô tả việc quan sát được trong bài làm, không mô tả thái độ hay năng khiếu
- Tách các tiêu chí độc lập: một tiêu chí không quyết định điểm của tiêu chí khác
- Công bố rubric trước khi học sinh làm bài, không chỉ dùng khi chấm
- Chỉ dùng rubric để chẩn đoán và phản hồi; kiểm định công cụ thuộc skill khác

## Đầu vào
- `san_pham` (string) — Sản phẩm học sinh nộp và yêu cầu của đề
- `muc_do` (array) — Các mức đạt dự kiến và mô tả từng mức
- `trong_so` (string) — Cách quy điểm nếu môn yêu cầu điểm số

## Đầu ra
- `rubric` (array) — Bảng tiêu chí, mức đạt và mô tả quan sát được
- `huong_dan_dung` (string) — Cách giới thiệu rubric cho học sinh trước khi làm bài
- `diem_mo_ho` (array) — Chỗ dễ chấm lệch giữa hai giáo viên

## Ràng buộc bối cảnh Việt Nam
- Lớp khoảng 45 học sinh, nhiều bài cùng lúc: tối đa 4 tiêu chí để chấm được trong thời gian có
- Tổ chuyên môn chấm chung: rubric phải đủ rõ để hai giáo viên cho kết quả gần nhau
- Mẫu trình bày dạng bảng in được trên một trang A4, không cần thiết bị

## Căn cứ
- Panadero & Jonsson (2013), Educational Research Review 9, 129-144 — Rubric có lợi cho học tập khi dùng để phản hồi và khi học sinh hiểu tiêu chí trước khi làm (DOI: `10.1016/j.edurev.2013.01.002`)

## Tham chiếu văn bản
- Thông tư 32/2018/TT-BGDĐT — đánh giá theo tiêu chí và mức đạt
- Công văn 5512/BGDĐT-GDTrH — tiêu chí đánh giá trong kế hoạch bài dạy

## Cách dùng sai điển hình
- Trộn nhiều tiêu chí vào một ô nên không biết học sinh yếu ở đâu
- Công bố rubric sau khi chấm, biến nó thành công cụ biện minh điểm
- Dùng từ mô tả cảm xúc như trình bày đẹp, chăm chỉ thay vì mô tả quan sát được

## Đi kèm
- `formative-feedback-designer`
- `assessment-instrument-validity`
- `vietnamese-assessment-dossier`
