# Lập lịch ôn tập giãn cách (spaced practice)

> Sinh tự động từ `assets/playbooks.json`. Không sửa tay file này —
> sửa asset rồi chạy `python3 scripts/build_playbooks.py`.

- **Mã:** `spaced-practice-planner`
- **Nhóm:** Học tập và trí nhớ (`hoc-tap-tri-nho`)
- **Mức bằng chứng:** `strong`
- **Dùng khi:** khi cần chia một khối kiến thức thành nhiều lần ôn rải theo thời gian thay vì dồn vào một buổi

## Quyết định playbook này đưa ra
- Đặt khoảng giãn theo thời điểm cần nhớ, không theo số buổi còn lại của chương
- Lần ôn đầu ngắn, các lần sau dài dần; không chia đều máy móc
- Mỗi lần ôn là một lượt nhớ lại, không phải một lượt đọc lại tóm tắt
- Ghi lịch ôn vào kế hoạch bài dạy để không bị tiết khác chiếm chỗ

## Đầu vào
- `noi_dung` (string) — Khối kiến thức cần giữ lại lâu
- `moc_can_nho` (string) — Thời điểm cần nhớ tốt: kiểm tra giữa kỳ, cuối kỳ, hay thi tốt nghiệp
- `quy_mo_tiet` (integer) — Số tiết có thể dành cho ôn tập trong quỹ thời gian thực tế

## Đầu ra
- `lich_on` (array) — Các mốc ôn kèm nội dung từng mốc
- `ly_do_khoang_giang` (string) — Giải thích ngắn vì sao chọn các khoảng đó
- `canh_bao_tai` (string) — Điểm dễ quá tải nếu ghép với môn khác cùng tuần

## Ràng buộc bối cảnh Việt Nam
- Tiết 45 phút, lớp khoảng 45 học sinh: mỗi lần ôn chỉ chiếm 5 đến 10 phút đầu tiết
- Không có hệ thống nhắc tự động: lịch ôn phải ghi trong kế hoạch dạy, không dựa vào ứng dụng
- Tuần có nhiều bài kiểm tra: giảm số mốc ôn thay vì tăng thời lượng mỗi mốc
- Học sinh học nhiều môn: mỗi mốc ôn tối đa 2 khối kiến thức để tránh dồn ứ

## Căn cứ
- Cepeda, Pashler, Vul, Wixted & Rohrer (2006), Psychological Bulletin 132(3), 354-380 — Học giãn cách giữ được nhiều hơn học dồn; khoảng giãn tối ưu phụ thuộc khoảng thời gian cần nhớ (DOI: `10.1037/0033-2909.132.3.354`)
- Cepeda, Vul, Rohrer, Wixted & Pashler (2008), Psychological Science 19(11), 1095-1102 — Khoảng giãn tối ưu tăng theo độ dài cần nhớ, gần một tỉ lệ cố định của khoảng đó (DOI: `10.1111/j.1467-9280.2008.02209.x`)

## Tham chiếu văn bản
- Thông tư 32/2018/TT-BGDĐT (CTGDPT 2018) — yêu cầu ôn tập và củng cố trong từng mạch nội dung
- Công văn 5512/BGDĐT-GDTrH — phân phối chương trình làm căn cứ đặt mốc ôn

## Cách dùng sai điển hình
- Chia đều khoảng giãn cho đẹp lịch, bỏ qua việc lần ôn đầu phải ngắn
- Biến lần ôn thành buổi đọc lại tóm tắt, mất chính cơ chế tạo hiệu quả
- Dồn toàn bộ mốc ôn vào tuần cuối trước khi kiểm tra

## Đi kèm
- `retrieval-practice-designer`
- `vietnamese-teaching-plan-production`
