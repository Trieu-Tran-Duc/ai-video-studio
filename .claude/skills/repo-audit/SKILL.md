---
name: repo-audit
description: Đọc đánh giá đúng một repository ID
disable-model-invocation: true
context: fork
agent: repository-auditor
background: false
---
Audit repo: $ARGUMENTS. Đọc STATE, dòng repo trong docs/repos/INDEX.md, card và evidence pin local nếu có. Tuân thủ no install/no network/no exec; kiểm license, module, API, CPU/security, test plan. Nếu thiếu actual source/POC thì BLOCKED/UNVERIFIED; không approve. Trả status + path/line + 3 việc cần làm, không chép source.
