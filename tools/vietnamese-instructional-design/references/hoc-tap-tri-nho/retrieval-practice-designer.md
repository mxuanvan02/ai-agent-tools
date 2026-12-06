# Thiết kế hoạt động nhớ lại (retrieval practice)

> Sinh tự động từ `assets/playbooks.json`. Không sửa tay file này —
> sửa asset rồi chạy `python3 scripts/build_playbooks.py`.

- **Mã:** `retrieval-practice-designer`
- **Nhóm:** Học tập và trí nhớ (`hoc-tap-tri-nho`)
- **Mức bằng chứng:** `strong`
- **Dùng khi:** khi cần hoạt động khởi động hoặc ôn tập buộc học sinh lấy lại thông tin từ trí nhớ thay vì đọc lại tài liệu

## Quyết định playbook này đưa ra
- Chọn dạng nhớ lại theo mức khó của nội dung, không theo thời gian còn lại của tiết
- Số lượt nhớ lại phải nhiều hơn số lượt đọc lại trong cùng một tiết
- Đặt câu hỏi sau khi học xong một khối nội dung, không xen ngay sau từng ý nhỏ
- Giữ điểm thấp hoặc không điểm: mục tiêu là chẩn đoán chỗ hổng, không xếp hạng học sinh

## Đầu vào
- `noi_dung` (string) — Khối kiến thức hoặc kỹ năng cần học sinh nhớ lại
- `trinh_do` (string) — Lớp và mức nền hiện có của học sinh
- `so_cau` (integer) — Số câu tối đa cho một lượt, gợi ý 6 đến 8 với tiết 45 phút

## Đầu ra
- `bo_cau_hoi` (array) — Danh sách câu hỏi kèm đáp án chấp nhận được
- `thang_do_hieu` (string) — Cách đọc kết quả để biết cả lớp đã nắm hay chưa
- `ghi_chu_cham` (string) — Tiêu chí chấp nhận câu trả lời, tránh chấm theo cảm tính

## Ràng buộc bối cảnh Việt Nam
- Lớp khoảng 45 học sinh, tiết 45 phút: tối đa 6 đến 8 câu mỗi lượt, giữ trong 5 đến 7 phút
- Không có trợ giảng: dùng phiếu A4 cắt đôi hoặc thẻ màu giơ tay, không chấm từng em
- Chỉ có máy chiếu: hiện từng câu, học sinh viết vào vở, không phát đề in
- Không yêu cầu điện thoại cá nhân, để hoạt động chạy được ở lớp không có thiết bị

## Căn cứ
- Roediger & Karpicke (2006), Psychological Science 17(3), 249-255 — Kiểm tra lại sau khi học giữ được nhiều hơn đọc lại, hiệu ứng rõ nhất ở lần đo chậm (DOI: `10.1111/j.1467-9280.2006.01693.x`)
- Rowland (2014), Psychological Bulletin 140(6), 1432-1463 — Phân tích gộp: hiệu ứng kiểm tra cỡ trung bình, lớn hơn khi có phản hồi đúng sai (DOI: `10.1037/a0037559`)
- Karpicke & Roediger (2008), Science 319(5865), 966-968 — Nhớ lại nhiều lần hiệu quả hơn đọc lại nhiều lần, dù học sinh tự đánh giá ngược lại (DOI: `10.1126/science.1152408`)

## Tham chiếu văn bản
- Thông tư 32/2018/TT-BGDĐT (CTGDPT 2018) — năng lực tự chủ và tự học
- Công văn 5512/BGDĐT-GDTrH — hoạt động khởi động và luyện tập trong kế hoạch bài dạy

## Cách dùng sai điển hình
- Gọi là nhớ lại nhưng thực chất là đọc lại ghi chú rồi chép xuống
- Câu hỏi quá rộng nên không chẩn đoán được lỗ hổng cụ thể nào
- Cho điểm cao vào hoạt động đầu tiết, khiến học sinh giấu chỗ chưa biết

## Đi kèm
- `vietnamese-teaching-plan-production`
- `spaced-practice-planner`
