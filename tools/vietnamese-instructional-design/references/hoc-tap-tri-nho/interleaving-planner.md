# Xen kẽ dạng bài (interleaving)

> Sinh tự động từ `assets/playbooks.json`. Không sửa tay file này —
> sửa asset rồi chạy `python3 scripts/build_playbooks.py`.

- **Mã:** `interleaving-planner`
- **Nhóm:** Học tập và trí nhớ (`hoc-tap-tri-nho`)
- **Mức bằng chứng:** `moderate`
- **Dùng khi:** khi học sinh làm đúng từng dạng bài riêng lẻ nhưng lẫn lộn khi các dạng xuất hiện cùng nhau

## Quyết định playbook này đưa ra
- Chỉ xen kẽ khi các dạng bài dễ nhầm với nhau; xen kẽ dạng khác hẳn thường không có lợi
- Dạy từng dạng đến mức tạm ổn trước, rồi mới xáo trộn
- Nói rõ cho học sinh biết vì sao bị xáo trộn, nếu không các em coi là giáo viên lộn xộn
- Giữ luyện tập xen kẽ ngắn và có phản hồi ngay, không để tích tụ lỗi

## Đầu vào
- `cac_dang_bai` (array) — Các dạng bài cần phân biệt
- `muc_de_nham` (string) — Dấu hiệu học sinh đang nhầm dạng nào với dạng nào
- `so_bai` (integer) — Số bài tập dự kiến cho một lượt luyện

## Đầu ra
- `thu_tu_bai` (array) — Thứ tự bài tập đã xáo trộn kèm dạng của từng bài
- `dau_hieu_nham` (string) — Cách nhận ra học sinh chọn sai dạng ngay tại lớp

## Ràng buộc bối cảnh Việt Nam
- Tiết 45 phút, lớp khoảng 45 học sinh: một lượt xen kẽ chỉ nên 6 đến 8 bài
- Không chấm từng bài: dùng đáp án treo bảng cho học sinh tự đối chiếu theo bước
- Sách bài tập thường xếp theo dạng: phải tự xáo lại thứ tự, không dùng nguyên trình tự sách

## Căn cứ
- Rohrer & Taylor (2007), Instructional Science 35(6), 481-498 — Xáo trộn thứ tự bài tập toán cải thiện kết quả kiểm tra so với xếp theo dạng (DOI: `10.1007/s11251-007-9015-8`)
- Brunmair & Richter (2019), Psychological Bulletin 145(11), 1029-1052 — Hiệu ứng xen kẽ phụ thuộc mức giống nhau giữa các dạng bài, không đồng nhất mọi trường hợp (DOI: `10.1037/bul0000209`)

## Tham chiếu văn bản
- Thông tư 32/2018/TT-BGDĐT — yêu cầu vận dụng kiến thức vào tình huống phân biệt được
- Công văn 5512/BGDĐT-GDTrH — hoạt động luyện tập trong kế hoạch bài dạy

## Cách dùng sai điển hình
- Xen kẽ khi học sinh chưa nắm dạng nào, dẫn tới hỗn loạn thay vì phân biệt
- Không nói lý do xáo trộn nên học sinh phàn nàn và giáo viên bỏ giữa chừng

## Đi kèm
- `retrieval-practice-designer`
- `worked-example-fading-designer`
