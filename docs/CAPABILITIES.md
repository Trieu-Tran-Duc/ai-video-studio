# CAPABILITIES — dynamic specialist assembly
Only active, approved role IDs in assignments; alias = skill recipe (not separate model call by default). Existing 31 role IDs stable. 6 optional true slots: domain-expert, insight-analyst, innovation-director, originality-reviewer, critical-reviewer, audience-intelligence. All six have blank model selection. Existing role may do task if approved plan names capability and valid schema; independent reviewer cannot self-certify. 
| Capability / requested specialist | Default role SLOT candidate (not model) | Task |
|---|---|---|
| Content Director, Content Strategist, Chief Editor | director, story-editor | brief, goals, final editorial recommendation |
| Deep Researcher, Trend Hunter, Market Researcher | researcher | question plan, evidence, trend sample |
| News/Finance/Cinema/Education/Science/Math/Marketing/History Expert | domain-expert | selected domain pack, terminology, domain correctness |
| Insight Analyst | insight-analyst | mechanism, counterexample, value, uncertainty |
| Saturation Analyst, Innovation Director, Creative Director (content) | innovation-director | sample gap, strategy diversity, originality |
| Hook Specialist, Unconventional Writer, Storytelling Expert | scriptwriter | original script variants & hooks |
| Curiosity Designer/Architect, Surprise Designer, Emotional Designer | audience-strategist | audience question, surprise, emotional arc |
| Visual Hook Designer | art-director | feasible visual premise, only preproduction plan |
| Retention Strategist, Pacing Editor, Payoff Reviewer | story-editor | beat map, risk/friction, close promises |
| Audience Analyst, Facebook Strategy, Audience Intelligence | audience-intelligence | public trends, Audience Bible and platform guidance |
| Fact-checker | fact-checker | verify claims/source mapping |
| Originality Judge/Reviewer | originality-reviewer | corpus similarity, copyright/identity risk |
| Critical Reviewer | critical-reviewer | challenge inference, domain mistakes, blind review |
| AI Judge | creative-judge | rubric evidence and eligibility |
| AI Synthesizer | synthesizer | provenance, coherent rewrite |
Role activation UI: proposal → show why, pack, required capability/tool, expected calls/cost estimate or unknown → user picks exact model/pool/fallback or chooses manual task → assignment revision confirm → preflight. Missing model blocks actual call; no default or automatic model set. Auto only runs explicitly approved binding/capability. 

R3.2 Facebook aliases: Channel Intelligence/Facebook Strategy→audience-intelligence; Series Planning→director; Originality & Transformation→originality-reviewer; Replay Design→story-editor; Shareability→audience-strategist; Title/Caption→scriptwriter; Cover→art-director; Facebook Readiness→creative-judge + technical/visual judge as applicable. User selects exact model per active existing role, no auto call for alias. Details CHANNEL_INTELLIGENCE + FACEBOOK_READINESS.
