# Ràng buộc bối cảnh Việt Nam — dùng chung cho mọi playbook

File này viết tay, không sinh từ asset. Mọi playbook phải đọc nó trước khi đề xuất thiết kế.

## Vì sao có file này

Bộ playbook này học cách tổ chức bằng chứng từ một thư viện giáo dục nước ngoài, nhưng **không**
chép nội dung của nó. Lý do không phải né tránh: thư viện kia gắn với hệ Year/GCSE/A-level, cỡ lớp
nhỏ, có trợ giảng và thiết bị cá nhân. Áp nguyên vào lớp Việt Nam là sai từ điều kiện vật chất.

## Ràng buộc vật chất mặc định

- Cỡ lớp khoảng 40 đến 48 học sinh.
- Tiết 45 phút; thời gian thực dạy sau khi trừ ổn định lớp còn khoảng 38 đến 40 phút.
- Hầu như không có trợ giảng trong lớp.
- Thiết bị: máy chiếu là mặc định; không giả định học sinh có thiết bị cá nhân.
- Không giả định có hệ thống nhắc học tập, không giả định in màu.

Hệ quả: hoạt động phải chạy được **trên giấy và lời nói**. Nếu một thiết kế chỉ hay khi có thiết bị
cá nhân hoặc nhóm nhỏ, phải nêu rõ nó cần điều kiện gì.

## Ràng buộc văn bản

- Khung năng lực và phẩm chất: Thông tư 32/2018/TT-BGDĐT.
- Mẫu kế hoạch bài dạy: Công văn 5512/BGDĐT-GDTrH.
- Đánh giá định kỳ: các văn bản hiện hành về kiểm tra, đánh giá cấp trung học phổ thông.

Playbook này **không** thay thế việc đối chiếu văn bản. Nó quyết định *cách dạy*; việc *đúng mẫu*
thuộc các skill tuân thủ.

## Cách ghi mức bằng chứng

- `strong` — có phân tích gộp hoặc nhiều thực nghiệm độc lập, có DOI kiểm được.
- `moderate` — có thực nghiệm nhưng kết quả biến thiên theo bối cảnh.
- `emerging` — nghiên cứu sớm, chưa đủ để khuyến nghị bắt buộc.
- `practitioner` — kinh nghiệm nghề, **không** phải kết quả thực nghiệm; phải nói thẳng khi dùng.

Ghi `strong` mà không kèm DOI là lỗi và `validate_playbooks.py` sẽ chặn.

## Điều không được làm

- Không suy mức bằng chứng của một playbook sang playbook khác.
- Không biến một khuyến nghị `moderate` thành quy định bắt buộc cho cả tổ chuyên môn.
- Không dùng số liệu hiệu quả (effect size) như con số dự báo cho một lớp cụ thể.
