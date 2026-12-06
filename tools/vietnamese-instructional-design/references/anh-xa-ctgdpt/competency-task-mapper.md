# Ánh xạ nhiệm vụ học tập vào phẩm chất và năng lực

> Sinh tự động từ `assets/playbooks.json`. Không sửa tay file này —
> sửa asset rồi chạy `python3 scripts/build_playbooks.py`.

- **Mã:** `competency-task-mapper`
- **Nhóm:** Ánh xạ chương trình GDPT 2018 (`anh-xa-ctgdpt`)
- **Mức bằng chứng:** `practitioner`
- **Dùng khi:** khi cần chứng minh một hoạt động hoặc nhiệm vụ thật sự bồi dưỡng phẩm chất và năng lực đã khai trong kế hoạch bài dạy, thay vì khai cho đủ mục

## Quyết định playbook này đưa ra
- Mỗi nhiệm vụ chỉ ánh xạ tới tối đa 2 năng lực, để không biến bảng thành danh sách trang trí
- Chỉ nhận ánh xạ khi có bằng chứng quan sát được: sản phẩm, lời nói, hay hành vi cụ thể
- Tách năng lực chung khỏi năng lực đặc thù môn, không gộp chung một cột
- Khai đúng mức: nhiệm vụ nhỏ thì nhận 1 năng lực, không suy ra cả 5 phẩm chất

## Đầu vào
- `nhiem_vu` (string) — Mô tả nhiệm vụ học sinh thực hiện trong tiết
- `mon_hoc` (string) — Môn và lớp, để xác định năng lực đặc thù cần xét
- `san_pham` (string) — Sản phẩm hoặc hành vi quan sát được dùng làm bằng chứng

## Đầu ra
- `bang_anh_xa` (array) — Từng nhiệm vụ kèm phẩm chất, năng lực chung, năng lực đặc thù và bằng chứng
- `anh_xa_bi_tu_choi` (array) — Các ánh xạ đã cân nhắc nhưng loại, kèm lý do thiếu bằng chứng
- `goi_y_dieu_chinh` (string) — Sửa nhiệm vụ để bằng chứng quan sát được rõ hơn

## Ràng buộc bối cảnh Việt Nam
- Bảng mục tiêu trong kế hoạch bài dạy thường bị khai trùng: công cụ này phải chỉ ra chỗ trùng để cắt
- Lớp đông, thời gian quan sát ít: chỉ nhận ánh xạ có bằng chứng thu được trong 45 phút
- Giữ nguyên mẫu phụ lục của Công văn 5512, không tự đổi cột
- Nhiều trường yêu cầu đủ 5 phẩm chất trong mọi bài: nêu rõ đây là khai cho đủ, không phải bằng chứng

## Căn cứ
- Thông tư 32/2018/TT-BGDĐT — Chương trình giáo dục phổ thông — Khung phẩm chất chủ yếu và năng lực cốt lõi làm căn cứ khai báo (32/2018/TT-BGDĐT)
- Công văn 5512/BGDĐT-GDTrH — Mẫu kế hoạch bài dạy yêu cầu nêu mục tiêu về phẩm chất và năng lực (5512/BGDĐT-GDTrH)

## Tham chiếu văn bản
- Thông tư 32/2018/TT-BGDĐT — 5 phẩm chất chủ yếu, 10 năng lực cốt lõi
- Công văn 5512/BGDĐT-GDTrH — mục tiêu về phẩm chất và năng lực trong kế hoạch bài dạy

## Cách dùng sai điển hình
- Khai cả 5 phẩm chất cho một tiết 45 phút mà không có bằng chứng nào
- Gán năng lực chung cho mọi hoạt động, khiến bảng mất khả năng phân biệt
- Ánh xạ theo tên gọi của hoạt động thay vì theo việc học sinh thực sự làm

## Đi kèm
- `moet-teaching-plan-compliance`
- `cv5512-compliance-audit`
