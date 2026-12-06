# Thiết kế lời và hình song song (dual coding)

> Sinh tự động từ `assets/playbooks.json`. Không sửa tay file này —
> sửa asset rồi chạy `python3 scripts/build_playbooks.py`.

- **Mã:** `dual-coding-slide-designer`
- **Nhóm:** Học tập và trí nhớ (`hoc-tap-tri-nho`)
- **Mức bằng chứng:** `moderate`
- **Dùng khi:** khi bài trình chiếu chỉ toàn chữ, hoặc khi hình minh họa không giúp hiểu thêm mà chỉ để trang trí

## Quyết định playbook này đưa ra
- Mỗi slide một ý, hình phải mang thông tin không thể thay bằng chữ mà không mất nghĩa
- Đặt nhãn ngay cạnh chi tiết trên hình, không dùng chú thích đánh số rời
- Bỏ hình trang trí và hiệu ứng không mang nội dung
- Lời giảng đặt ở phần ghi chú, không đọc nguyên văn chữ trên slide

## Đầu vào
- `noi_dung` (string) — Nội dung cần trình bày
- `y_chinh` (array) — Các ý chính, mỗi ý sẽ thành một slide

## Đầu ra
- `bo_cuc_slide` (array) — Từng slide: ý chính, dạng hình, nhãn, lời giảng
- `canh_bao_thua` (array) — Chi tiết nên bỏ vì không mang thông tin

## Ràng buộc bối cảnh Việt Nam
- Máy chiếu cũ, độ tương phản thấp: dùng nền sáng, chữ đậm, tránh ảnh tối
- Slide tối đa khoảng 30 từ, vì học sinh vừa đọc vừa nghe sẽ bỏ một kênh
- Không in màu: hình phải đọc được khi in đen trắng nếu dùng làm phiếu
- Bàn cuối lớp: cỡ chữ phải đủ lớn, không nhồi sơ đồ nhiều nhánh

## Căn cứ
- Paivio (1991), Canadian Journal of Psychology 45(3), 255-287 — Thông tin được mã hóa bằng cả lời và hình thì nhớ lại tốt hơn chỉ một kênh (DOI: `10.1037/h0084295`)
- Mayer & Moreno (2003), Educational Psychologist 38(1), 43-52 — Giảm tải khi học đa phương tiện: bỏ chi tiết thừa, đặt nhãn cạnh hình, tránh chồng kênh (DOI: `10.1207/S15326985EP3801_6`)

## Tham chiếu văn bản
- Thông tư 32/2018/TT-BGDĐT — yêu cầu sử dụng phương tiện dạy học phù hợp
- Công văn 5512/BGDĐT-GDTrH — thiết bị dạy học ghi trong kế hoạch bài dạy

## Cách dùng sai điển hình
- Thêm hình chỉ để slide đỡ trống, làm tăng tải mà không thêm thông tin
- Đọc nguyên văn chữ trên slide khiến học sinh không phải xử lý gì
- Nhồi cả bài vào một slide vì sợ thiếu nội dung

## Đi kèm
- `cognitive-load-analyser`
- `vietnamese-classroom-slide-production`
