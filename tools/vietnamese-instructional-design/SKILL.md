---
name: vietnamese-instructional-design
description: "Dùng khi cần quyết định cách dạy và nêu được căn cứ khoa học cho THPT Việt Nam — chọn playbook, đọc đúng một playbook, rồi bàn giao cho skill tuân thủ văn bản để render hồ sơ."
version: 1.0.0
author: Mai Xuan Van
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    category: giao-duc
    tags: [Education, Instructional-Design, Learning-Science, Retrieval-Practice, Spacing, Competency-Mapping, Vietnam, THPT, Evidence-Based]
    related_skills: [vietnamese-teaching-plan-production, moet-teaching-plan-compliance, cv5512-compliance-audit, assessment-instrument-validity]
---

# Thiết kế dạy học có bằng chứng — THPT Việt Nam

## Khi nào dùng

Dùng khi cần **quyết định cách dạy** và **nêu được căn cứ**, không phải khi cần đúng biểu mẫu.
13 playbook chia 5 nhóm; mã đầy đủ kèm một dòng mô tả ở `references/index.md`:

- **Học tập và trí nhớ** — `retrieval-practice-designer`, `spaced-practice-planner`,
  `interleaving-planner`, `cognitive-load-analyser`, `worked-example-fading-designer`,
  `dual-coding-slide-designer`
- **Đánh giá vì học tập** — `hinge-question-designer`, `formative-feedback-designer`,
  `criterion-rubric-builder`
- **Ánh xạ GDPT 2018** — `competency-task-mapper`
- **Hiểu biết AI** — `ai-output-audit-protocol`, `ai-hallucination-fact-check-protocol`
- **Dạy học Tin học** — `program-tracing-error-analyser`

**Không dùng khi** cần xuất hồ sơ đúng mẫu: việc đó thuộc `moet-teaching-plan-compliance` và
`vietnamese-teaching-plan-production`. Gói này **không** sinh `.docx`.

## Cách dùng — hai bước

1. Đọc `references/index.md` để chọn playbook.
2. Đọc **đúng một** playbook trong `references/<nhóm>/<mã>.md`.

Không nạp cả bộ. Mỗi playbook khoảng 3 KB; nạp hết là tự trả giá context mà không cần.

## Luật cứng

- Mỗi khuyến nghị phải kèm căn cứ lấy từ mục **Căn cứ** của playbook. Không có căn cứ thì ghi
  thẳng là suy đoán của người soạn.
- Không nâng mức bằng chứng. Playbook ghi `practitioner` thì phải nói rõ: chưa có thực nghiệm.
- Tôn trọng mục **Ràng buộc bối cảnh Việt Nam**: lớp khoảng 45 học sinh, tiết 45 phút, không có
  trợ giảng, thường chỉ có máy chiếu. Bỏ qua mục này là dùng lại thiết kế của hệ khác.
- Đầu ra là **quyết định thiết kế kèm căn cứ**, không phải bài giảng hoàn chỉnh.

## Ba cổng của gói

Chạy trước khi tin bất cứ con số nào:

```bash
python3 scripts/build_playbooks.py --check     # references/ có khớp asset không
python3 scripts/validate_playbooks.py          # schema + bằng chứng + ngân sách context
python3 scripts/public_hygiene_check.py        # không lộ định danh nội bộ
```

`scripts/citation_check.py` cần mạng: nó resolve từng DOI qua Crossref và đối chiếu tiêu đề.
Chạy khi sửa asset, không chạy trong CI mặc định.

## Bàn giao

- Cần ra kế hoạch bài dạy: `vietnamese-teaching-plan-production`.
- Cần rà hồ sơ theo văn bản: `cv5512-compliance-audit`.
- Cần kiểm định công cụ đánh giá: `assessment-instrument-validity`.

Ràng buộc dùng chung: `references/vi-context.md`.
