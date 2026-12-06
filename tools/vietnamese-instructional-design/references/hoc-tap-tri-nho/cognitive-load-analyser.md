# Phân tích tải nhận thức của một hoạt động

> Sinh tự động từ `assets/playbooks.json`. Không sửa tay file này —
> sửa asset rồi chạy `python3 scripts/build_playbooks.py`.

- **Mã:** `cognitive-load-analyser`
- **Nhóm:** Học tập và trí nhớ (`hoc-tap-tri-nho`)
- **Mức bằng chứng:** `strong`
- **Dùng khi:** khi học sinh làm sai nhiều dù đã giảng kỹ, hoặc khi một slide hay một bài tập có quá nhiều thứ cùng lúc

## Quyết định playbook này đưa ra
- Tách nội dung cần học khỏi phần trang trí: bỏ mọi thứ không mang thông tin cần thiết
- Với nội dung mới, giảm số bước phải tự suy ra cùng lúc; không gộp hai kỹ năng mới trong một bài
- Bỏ dần hỗ trợ khi học sinh đã có nền, vì hỗ trợ thừa gây hiệu ứng đảo ngược
- Đo bằng lỗi cụ thể học sinh mắc, không đo bằng cảm giác bài học nặng hay nhẹ

## Đầu vào
- `hoat_dong` (string) — Mô tả hoạt động hoặc bài tập cần phân tích
- `trinh_do` (string) — Mức nền của nhóm học sinh sẽ làm hoạt động này
- `loi_thuong_gap` (array) — Các lỗi học sinh hay mắc khi làm dạng bài này

## Đầu ra
- `nguon_tai` (array) — Các nguồn tải nhận thức đã xác định, tách theo loại
- `de_xuat_cat_giam` (array) — Việc cần bỏ hoặc tách khỏi hoạt động
- `muc_ho_tro` (string) — Mức hỗ trợ phù hợp với trình độ nhóm đang dạy

## Ràng buộc bối cảnh Việt Nam
- Máy chiếu độ phân giải thấp: chữ nhỏ và sơ đồ nhiều nhánh tự tạo tải không cần thiết
- Lớp khoảng 45 học sinh: một hoạt động chỉ nên có một yêu cầu mới, không ghép thêm kỹ năng số
- Học sinh vừa làm vừa nghe: giảm số bước phải nhớ đồng thời, ghi các bước lên bảng

## Căn cứ
- Sweller (1988), Cognitive Science 12(2), 257-285 — Giải bài tập không có hướng dẫn tạo tải lớn và cản việc hình thành lược đồ nhận thức (DOI: `10.1207/s15516709cog1202_4`)
- Kalyuga, Ayres, Chandler & Sweller (2003), Educational Psychologist 38(1), 23-31 — Hỗ trợ giúp người mới lại cản trở người đã có nền, nên mức hỗ trợ phải theo trình độ (DOI: `10.1207/S15326985EP3801_4`)

## Tham chiếu văn bản
- Thông tư 32/2018/TT-BGDĐT — nội dung dạy học phải phù hợp trình độ và phát triển năng lực
- Công văn 5512/BGDĐT-GDTrH — mục tiêu bài dạy phải đo được, tránh gộp quá nhiều mục tiêu

## Cách dùng sai điển hình
- Đổ lỗi cho học sinh lười thay vì xem lại hoạt động quá tải
- Giữ nguyên hỗ trợ cho lớp đã khá, làm học sinh chán và giảm chú ý
- Đo tải bằng cảm nhận của giáo viên thay vì bằng lỗi thực tế của học sinh

## Đi kèm
- `worked-example-fading-designer`
- `dual-coding-slide-designer`
