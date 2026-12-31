# CONTENT UX — Windows dockable workspaces
Keep R2 theme/design tokens, original interface, keyboard/accessibility, DPI. Default layout adds workspace tabs Research / Concepts / Script / Creative Memory to existing Studio. One shared project rev, selection and event stream. Responsive dock widths min ~260 px; panel collapse/focus, restore layout, read-only source previews escaped text, no embedded website or external navigation by default.
## Screens
| Screen | Panels / controls / real states |
|---|---|
| Research Desk | topic/goal, domain/profile & source policy, question tree, selected source list+date+rights, evidence/claim matrix, conflicting/unresolved/stale filters, source preview/locator/hash, assign specialist, retry scoped retrieval |
| Innovation Lab | trend board sample scope/dates/denominator, saturation/gap hypotheses, creative memory matches/method, creative direction switch (confirm config revision), concept cards with premise/visual opener/payoff/feasibility/refs, N/assignment/cap, compare blind then disclose |
| Script Arena | split candidate beat lists with hook, promise/payoff/time/evidence/lineage, locked user text diff, selected components, synthesis preview, judge rubric weights with evidence/confidence, compare reviewer disagreement, targeted rewrite/recheck, user approval gate |
| Audience Map | timeline hook/promise/reveal/payoff, per-beat friction hypothesis, emotion and visual plan; measured watch curve separate tab only if actual metric available, no fake percentages |
| Creative Memory | user-approved internal concepts/script refs, nearest memory records/limits, proposal next creative direction; delete/export scoped |
## Wireframe (1920x1080 illustrative)
```
[Project | step 04 SCRIPT | running 2/5 | token actual/est | cost | elapsed | Pause]
[Research] [Innovation] [Script Arena*] [Storyboard] [Timeline] [Creative Memory]
+------------------+-------------------------------------------+---------------------+
| Sources / claims | A: Visual mystery | B: Result first | C... | Inspector: Judge    |
| pack finance     | promise + beat list | differences          | hard pass/blocked  |
| conflicts (1)    | [select hook] [select payoff] [synthesize] | evidence/score      |
| locked brief     | final draft / diff (user locked text)     | model/tool/repo     |
+------------------+-------------------------------------------+---------------------+
| Audience map: [hook]---[question]---[reveal]---[payoff]  (hypothesis labels)          |
| Activity / token ledger | [Request revision] [Approve exact version] [Budget]      |
+------------------------------------------------------------------------------------+
```
States: CONFIG_REQUIRED (model/pack/permissions), RUNNING (observed subtask/phase/units), WAITING_APPROVAL (exact hash/rev and changed diff), BLOCKED (missing evidence/rights/budget), STALE (upstream change), empty/unknown (no public trend). No progress extrapolation without sufficient known units. Add task metadata substage/pack/version/strategy/source connector/repo ID/claim count checked and real known totals, not thought process; existing input/output/cache/reasoning/cost/time/CPU/RAM/retries/logs. 
## Acceptance
Keyboard compare, no UI blocking when research/render, dark/light/DPI, empty/partial/no data/403, user locked script diff, click claim shows validated evidence, user approval locks bundle and next step cannot run ahead; mode switch gate consent; invalid public aggregate sample rejected. Show same exact revision throughout preview/score/export. No UI exposing hidden reasoning or private viewer profiling. 

R3.2: [CHANNEL_INTELLIGENCE](CHANNEL_INTELLIGENCE.md) and [FACEBOOK_READINESS](FACEBOOK_READINESS.md) Channel Desk/Calendar/Originality/Readiness/Publication Kit, reuse dock/theme/real event monitor and approval. No publish button.
