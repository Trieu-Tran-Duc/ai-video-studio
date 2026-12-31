# EDITORIAL QA — tests & acceptance
## Acceptance
| ID | Requirement / negative fixture |
|---|---|
| CE-01 | Active specialists blank selection blocks all calls, no hidden fallback, skill aliases no default models; Fast N=1; caps/permission/source config before dispatch |
| CE-02 | Host source IDs/hashes, approved rights/freshness/as-of, contradictory/stale/unsupported claim blocks; references to nonexistent source/span rejected; syndicated independence not double count |
| CE-03 | Injection in RSS/HTML/claim never changes policy, deny SSRF/XXE/script/raw URLs/PII/external source; no unauthorized scraping or media fetch |
| CE-04 | Trend missing data not fabricated, frequency/denominator/window valid; no universal novelty claim; empty corpus similarity unknown; Unicode and own-channel scope/delete |
| CE-05 | Distinct creative strategies, component provenance across candidates, locked words exact; promise closes, contiguous beat time and claim refs; wrong frame count/earlier payoff/fake hook hard fail |
| CE-06 | Independent review label accurate, evidence-backed dimensions/weight sum, unknown hard blocks, no model self-approve; script bundle hash stale gate fails, scoped repair invalidates descendants only |
| CE-07 | Content UI dark/light, source/candidate/claim diff, monitor actual task/model/tool/pack/time/tokens/budget/progress; manual/hybrid/auto, pause/resume, restart at exact gate |
| CE-08 | Official/public aggregate reports only; verify scope, dates, denominator and refs; no post/account data, no fake trends |
| CE-09 | compare cohorts with sample size/confounds; no causal/viral guarantee; no publish; learning proposal new approved revision; deleting data reindexes |
| CE-10 | Windows CPU source tools exact pin/license/security and no script/network/inference; no optional adapter before evidence; user authorized model/API only |
Hard gate on factual/rights/locked text/structural checks and current approved config, cannot override with score. Benchmark and human preference are soft signals. Offline Python tests are reference only, TS + DB concurrency + integration + Windows + live authorized model tests still required. 
## Benchmark
benchmark/editorial-cases.json uses synthetic prompts and facts (all labeled fixtures), test both Fast and Professional same exact approved brief/pack/caps/model selection, 3 runs where budget allows. Compare baseline single model versus arena, blinded human rubric/accuracy check, factual claim support ratio (numerator verified required claim count, denominator all required claims), promise closure and locked text hard pass, structural diversity/lexical overlap (not originality proof), median/p95 wall/token/cost actual or unknown, context bytes vs provider input token. Save evidence source refs, failed/unknown cases, actual model/version/prompt/strategy and user preferences; all fixtures synthetic, never label as public performance.
- Each variant ≥1 distinct strategy, compare actual hooks and human panel, report n and disagreement. 
- Prepublication: compare script/preview variants with same brief/model/caps; public report coverage/limitations separate from heuristic QA. No actual distribution measurement. 
- Token test R2 vs R3 startup and narrow task slice: compare same user-approved model/config/CLI session, record all parent+subagent usage/input/cache/output/time/total charge and hard quality tests; no claim actual savings from bytes alone. 

R3.2 additional FB-01..10 [FACEBOOK_QA](FACEBOOK_QA.md); preserve CE and R2 tests.
