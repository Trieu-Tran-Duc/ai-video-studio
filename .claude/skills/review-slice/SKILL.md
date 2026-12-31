---
name: review-slice
description: Review độc lập task nhỏ và evidence
disable-model-invocation: true
context: fork
agent: quality-reviewer
background: false
---
Review task: $ARGUMENTS. Đọc STATE, dòng task docs/TASK_MAP.tsv và evidence/diff path được ghi. Đọc acceptance trong QUALITY đúng phần. Chỉ review: hard fail/unknown, test actual/skip, scope fix. Không sửa code, không tự chạy test/API. Trả ngắn; parent xử lý.
