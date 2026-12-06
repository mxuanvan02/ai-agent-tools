# Phân tích lỗi khi học sinh đọc và chạy tay chương trình

> Sinh tự động từ `assets/playbooks.json`. Không sửa tay file này —
> sửa asset rồi chạy `python3 scripts/build_playbooks.py`.

- **Mã:** `program-tracing-error-analyser`
- **Nhóm:** Dạy học Tin học (`didactics-tin-hoc`)
- **Mức bằng chứng:** `moderate`
- **Dùng khi:** khi học sinh viết được code nhưng không đoán đúng chương trình làm gì, hoặc sửa lỗi bằng thử ngẫu nhiên

## Quyết định playbook này đưa ra
- Kiểm tra kỹ năng lần theo luồng thực thi riêng, không gộp vào điểm viết code
- Dùng bài tập sắp xếp dòng lệnh để tách kỹ năng cấu trúc khỏi cú pháp
- Yêu cầu học sinh ghi giá trị biến theo từng bước trên giấy trước khi chạy máy
- Phân loại lỗi theo ba nhóm: hiểu sai luồng, hiểu sai kiểu dữ liệu, lỗi cú pháp

## Đầu vào
- `doan_chuong_trinh` (string) — Đoạn code học sinh cần đọc hiểu
- `ngon_ngu` (string) — Ngôn ngữ lập trình dùng trong bài
- `loi_da_gap` (array) — Các lỗi học sinh đã mắc khi làm dạng này

## Đầu ra
- `bang_lan_theo` (array) — Bảng giá trị biến theo từng bước thực thi
- `nhom_loi` (array) — Lỗi được phân vào ba nhóm kèm câu hỏi chẩn đoán
- `bai_sap_xep` (array) — Bài tập sắp xếp dòng lệnh cho đúng cấu trúc

## Ràng buộc bối cảnh Việt Nam
- Phòng máy có thể không đủ máy cho từng em: phần lần theo luồng làm trên giấy, máy chỉ để chạy kiểm
- Tiết 45 phút: một đoạn code không quá 12 dòng, nếu dài phải chia nhỏ
- Học sinh quen sửa bằng cách chạy thử: phải yêu cầu ghi dự đoán trước khi chạy

## Căn cứ
- Ericson, Foley & Rick (2018), Proc. ICER 2018, 60-68 — Bài tập sắp xếp lại dòng lệnh đạt hiệu quả học tập tương đương viết code nhưng tốn ít thời gian hơn (DOI: `10.1145/3230977.3231000`)
- Helminen, Ihantola & Karavirta (2012), Proc. ICER 2012, 119-126 — Học sinh giải bài sắp xếp dòng lệnh bằng nhiều chiến lược khác nhau, một số mô phỏng lại luồng thực thi (DOI: `10.1145/2361276.2361300`)
- Lister và cộng sự (2004), SIGCSE Bulletin 36(4), 119-150 — Nhiều sinh viên năm đầu không lần theo được luồng thực thi, dù viết được code mẫu (DOI: `10.1145/1041624.1041673`)

## Tham chiếu văn bản
- Thông tư 32/2018/TT-BGDĐT — năng lực tin học: sử dụng và quản lí phương tiện công nghệ thông tin
- Công văn 5512/BGDĐT-GDTrH — hoạt động luyện tập và vận dụng trong môn Tin học

## Cách dùng sai điển hình
- Cho chạy thử ngay, học sinh sửa được nhưng không hiểu vì sao đúng
- Chấm điểm viết code rồi kết luận học sinh hiểu chương trình
- Đưa đoạn code quá dài khiến học sinh bỏ cuộc trước khi lần theo được luồng

## Đi kèm
- `worked-example-fading-designer`
- `cognitive-load-analyser`
