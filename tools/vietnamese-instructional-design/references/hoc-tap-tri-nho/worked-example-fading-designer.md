# Thiết kế ví dụ mẫu rồi bỏ dần (worked example fading)

> Sinh tự động từ `assets/playbooks.json`. Không sửa tay file này —
> sửa asset rồi chạy `python3 scripts/build_playbooks.py`.

- **Mã:** `worked-example-fading-designer`
- **Nhóm:** Học tập và trí nhớ (`hoc-tap-tri-nho`)
- **Mức bằng chứng:** `strong`
- **Dùng khi:** khi học sinh chưa thể tự giải một dạng bài mới và cần chuỗi ví dụ mẫu trước khi tự làm

## Quyết định playbook này đưa ra
- Đặt ví dụ mẫu ở đầu bài, trong 10 đến 15 phút đầu, không để cuối tiết
- Mỗi bước bỏ dần chỉ nên một bước, không bỏ nửa bài cùng lúc
- Ví dụ mẫu phải làm đúng ngay đặc điểm khó nhất mà học sinh sắp gặp, kể cả dấu âm hoặc điều kiện biên
- Không yêu cầu học sinh tự phát hiện cách giải khi chưa từng thấy dạng này

## Đầu vào
- `dang_bai` (string) — Dạng bài hoặc kỹ năng cần dạy
- `diem_kho` (string) — Đặc điểm khó nhất học sinh sẽ gặp trong dạng này
- `so_buoc_bo_dan` (integer) — Số bước dự kiến bỏ dần trong một tiết

## Đầu ra
- `chuoi_vi_du` (array) — Ví dụ đầy đủ, rồi các bản đã bỏ dần từng bước
- `bai_tu_giai` (array) — Bài học sinh tự làm sau khi hết chuỗi
- `canh_bao_qua_tai` (string) — Điểm dễ bỏ dần quá nhanh trong 45 phút

## Ràng buộc bối cảnh Việt Nam
- Tiết 45 phút: tối đa 3 ví dụ mẫu và 2 bài tự giải, không nhiều hơn
- Chỉ có máy chiếu: chiếu từng bước và giữ bước cũ trên bảng để học sinh đối chiếu
- Lớp khoảng 45 học sinh: ví dụ mẫu phải chép được vào vở trong thời gian cho phép
- Không giả định học sinh tự xem lại ví dụ ở nhà, nên chuỗi phải trọn trong tiết

## Căn cứ
- Sweller & Cooper (1985), Cognition and Instruction 2(1), 59-89 — Học bằng ví dụ mẫu tiết kiệm thời gian và giảm lỗi so với giải ngay từ bài đầu (DOI: `10.1207/s1532690xci0201_3`)
- Renkl & Atkinson (2003), Educational Psychologist 38(1), 15-22 — Bỏ dần từng bước của ví dụ mẫu giúp chuyển sang tự giải mà không tăng tải đột ngột (DOI: `10.1207/S15326985EP3801_3`)

## Tham chiếu văn bản
- Thông tư 32/2018/TT-BGDĐT — dạy học phát triển năng lực, có hướng dẫn ban đầu
- Công văn 5512/BGDĐT-GDTrH — hoạt động hình thành kiến thức mới

## Cách dùng sai điển hình
- Đưa ví dụ mẫu nhưng ví dụ không chứa chính đặc điểm khó học sinh sẽ gặp
- Bỏ dần quá nhanh vì hết thời gian, biến tiết dạy thành tự phát hiện
- Cho học sinh chép ví dụ mà không yêu cầu giải thích từng bước

## Đi kèm
- `cognitive-load-analyser`
- `interleaving-planner`
- `program-tracing-error-analyser`
