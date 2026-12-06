# Vietnamese Instructional Design — playbook thiết kế dạy học có bằng chứng

Bộ playbook trả lời một câu hỏi khác với các skill tuân thủ văn bản:

- Skill tuân thủ hỏi: *hồ sơ này có đúng mẫu không?* → xuất `.docx` đúng biểu mẫu.
- Gói này hỏi: *thiết kế này có làm học sinh học thật không, và bằng chứng đâu?* → xuất quyết
  định thiết kế kèm căn cứ.

Hai lớp bổ sung nhau. Gói này **không** sinh tài liệu; nó quyết định rồi bàn giao.

## Nội dung hiện có

| Mã | Nhóm | Mức bằng chứng |
|---|---|---|
| `retrieval-practice-designer` | Học tập và trí nhớ | strong |
| `spaced-practice-planner` | Học tập và trí nhớ | strong |
| `interleaving-planner` | Học tập và trí nhớ | moderate |
| `cognitive-load-analyser` | Học tập và trí nhớ | strong |
| `worked-example-fading-designer` | Học tập và trí nhớ | strong |
| `dual-coding-slide-designer` | Học tập và trí nhớ | moderate |
| `hinge-question-designer` | Đánh giá vì học tập | moderate |
| `formative-feedback-designer` | Đánh giá vì học tập | strong |
| `criterion-rubric-builder` | Đánh giá vì học tập | moderate |
| `competency-task-mapper` | Ánh xạ chương trình GDPT 2018 | practitioner |
| `ai-output-audit-protocol` | Hiểu biết AI cho học sinh | emerging |
| `ai-hallucination-fact-check-protocol` | Hiểu biết AI cho học sinh | emerging |
| `program-tracing-error-analyser` | Dạy học Tin học | moderate |

Danh mục đầy đủ: [`references/index.md`](references/index.md).
Ràng buộc bối cảnh dùng chung: [`references/vi-context.md`](references/vi-context.md).

## Ngân sách context là một cổng, không phải lời khuyên

- `SKILL.md` (router) ≤ 4096 byte.
- mỗi file trong `references/` ≤ 3500 byte.
- một lượt dùng thật = router + **một** playbook, khoảng 5–7 KB.

Thư viện giáo dục nước ngoài mà gói này học cách tổ chức bằng chứng có SKILL.md trung vị
21,6 KB — khoảng 5.400 token trước khi làm được việc gì. Đó là mức phải tránh, nên ngưỡng ở
đây bị chặn bằng script chứ không bằng thiện chí.

## Ba cổng

```bash
python3 scripts/build_playbooks.py --check     # references/ khớp asset?
python3 scripts/validate_playbooks.py          # schema + bằng chứng + ngân sách
python3 scripts/public_hygiene_check.py        # định danh nội bộ
```

Thêm một cổng cần mạng, chạy khi sửa asset:

```bash
python3 scripts/citation_check.py              # DOIs resolve qua Crossref + tiêu đề khớp
```

`citation_check.py` không nằm trong CI mặc định, vì build xanh không nên phụ thuộc
`api.crossref.org` đang sống.

## Bộ test chứng minh cổng cắn được

```bash
python3 -m unittest discover -s tests -v
```

17 test, trong đó 8 test gieo đúng lỗi mà từng cổng sinh ra để bắt (thiếu DOI cho mức `strong`,
`vi_fit` rỗng, chain trỏ vào hư không, reference quá cỡ, reference bị sửa tay, file mồ côi,
đường dẫn nội bộ lọt vào). Một cổng chưa từng đỏ là một đề xuất, nên trường hợp đỏ nằm trong CI.

## Thêm một playbook

1. Sửa `assets/playbooks.json` — đây là **nguồn duy nhất**.
2. `python3 scripts/build_playbooks.py` để sinh lại `references/`.
3. `python3 scripts/citation_check.py` nếu vừa thêm DOI.
4. `python3 -m unittest discover -s tests -v`.

Không sửa tay file trong `references/`: `--check` sẽ báo `drift` và build đỏ.

Mức bằng chứng `strong` hoặc `moderate` **bắt buộc** có ít nhất một nguồn kiểu `doi` kèm
`expect_title`. Mức `practitioner` được phép không có thực nghiệm, nhưng phải nói thẳng khi dùng.

## Giấy phép và nguồn

MIT (xem `LICENSE`). Nội dung playbook viết mới từ **bài báo gốc**, không sao chép văn bản của
bất kỳ thư viện giáo dục nào khác. Việc trích dẫn một bài báo khoa học không bị ràng buộc
ShareAlike của giấy phép mà thư viện kia dùng; sao chép lời văn của họ thì có. Đây là lý do gói
này giữ được MIT, và cũng là lý do mỗi playbook phải có mục ràng buộc bối cảnh Việt Nam viết
riêng — một bản dịch không thể có mục đó.
