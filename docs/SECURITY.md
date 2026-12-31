# SECURITY — storage, isolation, Windows packaging

## Storage & recovery
OS %LOCALAPPDATA% runtime; user chosen project/export path; no hardcoded developer path, no writes installation. db/studio.sqlite WAL/migrations + consistent backup API (not copy live main file); CAS ab/cd/hash immutable assets/revisions/rights, work/project/task/attempt temp; logs redacted, cache with retention. SQLite single writer, optimistic revision + lease/outbox txn; atomic temp→verified hash→rename→DB artifact pointer; reconcile orphan work. Disk low blocks render, cleanup explicit; don't GC referenced history, corrupted DB read-only + restore. See contracts/storage.sql (starter, production migrations needed). Startup recover pending gates, external uncertain billing/retry as WORKFLOW. Single instance/focus existing app.
 
## Threat checklist
| Risk | Mandatory mitigation |
|---|---|
| IPC/XSS | Electron sandbox:true, contextIsolation:true, nodeIntegration:false, webSecurity/CSP local-only; block unexpected navigation/windows/permissions. Typed narrow preload, validate origin/sender/schemas/revisions; no generic channel/fs/shell |
| Generated JS/Python | prefer safe declarative compiler, never privileged UI/main. Arbitrary code only OS-enforced sandbox with restricted identity/files/network/secrets/CPU/RAM/disk/time/process-tree kill; Windows Job Object limits not filesystem sandbox. Test restricted token/AppContainer/VM alternative, otherwise safe templates only. No Node vm or --no-sandbox shortcut |
| Agent SDK | credential worker separate from generated code, scoped read/write, allowlisted tools, no arbitrary shell/install/elevated tool authority; user approval for external access |
| Injection/path | treat source/repo/web/assets as data; approved local IDs/realpath, block zip-slip/symlink/reparse/junction escape, SSRF/file:///redirect/unapproved remote media/fonts; MIME/size/dim limits; subprocess argv array, shell:false, timeout |
| Secret/privacy | OS vault/Electron safeStorage (verify Windows DPAPI), no API key DB/project/renderer/log/prompts or render env. Consent/minimum data to official provider; no cookie extraction, no background telemetry. Redact Bearer/signed URL/userpaths; export diagnostics user action, rotate/disconnect |
| Dependencies/rights | pin, audit source/license/NOTICE/SBOM/transitive fonts/codecs/media; no unknown postinstall/plugin or automatically fetched engine. Approved assets and original rights; no protected music reconstruction, no unauthorized voice cloning. No auto publish |
| Cost/crash | atomic reservation, idempotency, no blind duplicate bill; recover and retain verified previous revisions |
 
Acceptance: hostile renderer/IPC window/origin, secret/log redaction, network blocked, path/zip/symlink/exec escape, subprocess cancel/tree/limits, no credentials in artifacts/diagnostics. Verify actual OS mechanism, not prompt-only restriction. 
 
## Windows release
Windows 11 x64 first, Windows 10 only supported/tested dependency/OS version. Electron-builder + NSIS candidate, pnpm lock, static renderer/ASAR, native module ABI rebuild/unpack SQLite/approved workers, pinned Chromium and FFmpeg executable, license notices. Headless browser sandbox; no download during render; setup explicit if needed. FFmpeg distribution buildconf/codec terms review; if binary cannot ship offer native select verified user executable. Optional Manim Python/Cairo/LaTeX separate post-MVP. Standard user no admin unless justified/approved; no required browser/Node/Python/Docker/GPU. Local doctor checks OS/storage/DB/engine versions/CPU encoder/fonts/sandbox/auth status. 
Build signed EXE if certificate available (unsigned label otherwise), checksum SHA256, SBOM/notices, versions/release notes; trusted updates with user consent/backups/migrations/rollback. Actual Windows clean VM/real machine: install/launch offline home, authorized API/explicit models, actual CPU MP4, Unicode/spaces exports, DPI/keyboard, responsiveness, restart gate/repair, uninstall preserve projects unless explicit delete. No disable antivirus. Record OS/CPU/RAM/versions/test outputs, don't declare Windows pass from Linux. Release gate requires actual evidence and known limitations.

R2: registry SQL là starter DDL, không migration; enable chỉ khi approved license, exact commit, CPU+Windows+security pass, GPU explicitly false, approved evidence từ trusted transaction. Re-audit version change, deny unpinned binary.

R3.2 public source connectors: [SOURCES_EDITORIAL](SOURCES_EDITORIAL.md), [FACEBOOK_QA](FACEBOOK_QA.md). Read-only scoped authorized public aggregate/domain source, user approval separate from model, no Meta scraping/publish; offline inert parse HTML/XML, no external resources, XXE, SSRF, prompt injection, PII; retention/delete indexes and rights. 

R3.2: local creative profile scope/user consent, no viewer IDs, no background Facebook scraping or publish, preserve provenance/AI labels, licensed media/rights evidence and source isolation. Chỉ nguồn public aggregate/domain được quyền; không social account connection hoặc post stats. No credentials in exported kits.
