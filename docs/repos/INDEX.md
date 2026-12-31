# Repo routing — chỉ mở card cần cho task
Đây là **lựa chọn kỹ thuật ứng viên**, không phải danh sách dependency mặc định. Tất cả OFF cho đến khi giấy phép + pinned source + CPU/security/Windows POC đúng scope được user duyệt. D = public docs/API/entrypoints đã đối chiếu; P = chưa chạy/pin; S = smoke Linux thực, không phải Windows pass. Card ghi đường dẫn audit target, không cam kết tồn tại ở mọi version. Repo recipe không phải lệnh để tự tải/exec; parent xác minh binary/package đã duyệt. Không chép upstream UI/assets/templates; adapter studio độc lập.

| ID / repository | Agent dùng | Chọn chính xác | Khi dùng / status |
|---|---|---|---|
| [R01 Bang Motion](R01.md) | Art/Motion | design rules, master clock, frame review | tri thức, không runtime dep; D/P |
| [R02 HyperFrames](R02.md) | Scene/Render | CLI local; producer/engine nếu cần | baseline ứng viên HTML, D/P |
| [R03 Remotion](R03.md) | Scene/Render | renderer, composition, frame | optional React / license gate; D/P |
| [R04 Motion Canvas](R04.md) | Animator | core/2d signals/generators/exporter | optional vector, D/P |
| [R05 GSAP](R05.md) | Motion | paused timeline/seek/ease | optional component, license gate; D/P |
| [R06 Three.js](R06.md) | 3D | scene/camera/mixer | software CPU only/off; D/P |
| [R07 D3](R07.md) | Data Visualizer | scale/shape/array/format/geo | SVG charts, D/P |
| [R08 Manim](R08.md) | Math Animator | Cairo scene/math layout | optional sidecar, D/P |
| [R09 FFmpeg](R09.md) | Editor/QC/Render | filters/concat/encode/ffprobe | P0 CPU, D/S; Windows+license pending |
| [R10 OpenTimelineIO](R10.md) | Editor | TimeRange/Track/Clip exchange | export/import optional, D/P |
| [R11 LangGraph](R11.md) | Director/workflow | interrupt/checkpointer concepts | optional, SQLite owner, D/P |
| [R12 Lottie](R12.md) | Visual/Motion | approved SVG animation playback | optional, D/P |
| [R13 Promptfoo](R13.md) | QA | local regression assertions | optional dev tooling, no paid default |
| [R14 PySceneDetect](R14.md) | Editor/QC | non-AI detector | optional source footage, D/P |
| [AI provider adapters](AI.md) | all active roles | official Claude/Codex APIs, explicit model | user auth only, D/P |

Default **workflow technology, not model**: safe declarative DSL + owned SVG/CSS compiler → HyperFrames candidate CPU local → FFmpeg software; no app clone. D3/GSAP packages only when approved. If HyperFrames blocked then safe SVG/frame renderer POC, ask user; no GPU. Manim/Motion Canvas/Remotion only extra capability demonstrated, no duplicate engine. For any recipe record contracts/repo-audit.schema.json; status OFF until released.

## R3: content and editorial tooling
All new candidates OFF until exact source/license/deps/security/CPU/Windows tests and user approval. Prefer Node/TS tools with existing SQLite, no new AI services or local inference. Read only chosen card.
| ID / repository | Agent / task | Take | Priority |
|---|---|---|---|
| [R15 Mozilla Readability](R15.md) | Researcher | main article text/metadata | candidate P0 for permitted HTML |
| [R16 RSS Parser](R16.md) | Trend Hunter/Researcher | RSS/Atom parseString | candidate P0 |
| [R17 Trafilatura](R17.md) | Deep Researcher | extract + metadata only | alternative if R15 inadequate |
| [R18 Fountain.js](R18.md) | Scriptwriter/Story Editor | screenplay parse | optional interchange |
| [R19 SymPy](R19.md) | Domain Expert / math | exact symbolic checks | optional Python CPU |
| [R20 big.js](R20.md) | Domain Expert / finance | decimal calculation | candidate when needed |
| [R21 MiniSearch](R21.md) | Originality Reviewer/Research | lexical retrieval | optional fallback vs SQLite FTS5 |
SQLite FTS5 [official](https://www.sqlite.org/fts5.html) is existing stack capability, not extra repo or semantic AI. Prefer it if pinned driver supports; deterministic Unicode 3-gram Jaccard for novelty screening, not proof. Promptfoo R13 optional fixtures including editorial. Source/API candidates separate in SOURCES_EDITORIAL; no AI other than Claude/OpenAI.
