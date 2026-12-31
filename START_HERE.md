# Start / resume
Giải nén vào project đã kiểm tra (không ghi đè code). Claude Code tại root:
> Đọc CLAUDE.md + STATE.md; đọc PLAN M0, trình ADR/phạm vi F01–F03 và CT01, chờ duyệt. Không tự install/API.
Khi user duyệt: `/studio-task F01`, `/content-task E05`, `/facebook-task FB01`, `/context-task CT02` đúng milestone. Hoặc `python scripts/context_compiler.py ID` rồi đọc receipt; `--stats`/ `--full-schema`/ `--max-bytes N`. Skill/agent CLI version chưa test; fallback tra task một dòng + exact headings/canonical schema. Review/audit/checkpoint chỉ khi cần.
