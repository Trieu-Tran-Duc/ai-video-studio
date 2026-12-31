# FACEBOOK QA — nghiên cứu xu hướng & đánh giá trước xuất bản
## Public guidance & trend sources
Kế thừa đối chiếu nguồn Meta ngày 31/12/2026 từ R3.1, không phải tái kiểm chứng/live audit R3.2. Recheck source khi triển khai/áp dụng.
- [Ranking (2023)](https://about.fb.com/news/2023/06/how-ai-ranks-content-on-facebook-and-instagram/), [AI performance (2026)](https://about.fb.com/news/2026/01/2026-ai-drives-performance/), [Your algorithm (2026)](https://about.fb.com/news/2026/10/introducing-your-algorithm-facebook/): hành vi, sở thích, dự đoán và nhiều tín hiệu; không một công thức cố định.
- [Original creators (2026)](https://about.fb.com/news/2026/03/rewarding-original-creators-on-facebook/), [Anti-spam (2025)](https://about.fb.com/news/2025/04/cracking-down-spammy-content-facebook/): giá trị sáng tạo thực, tránh reupload minor-edit, spam/hashtag không liên quan/giả tương tác.
- [Video/Reels (2025)](https://about.fb.com/news/2025/06/making-it-easier-create-videos-facebook/): thông báo chuyển video mới sang Reels, đa dạng độ dài/format, verify target; không luật universal 9:16/60s.
- [AI labels (updated 2026 per prior audit)](https://about.fb.com/news/2024/04/metas-approach-to-labeling-ai-generated-content-and-manipulated-media/): disclosure/indicator cho synthetic/manipulated media; verify policy hiện hành.
Help Center URL user cung cấp không truy cập trực tiếp được trong R3.1; không xác nhận “test nhóm nhỏ rồi đẩy rộng”, trọng số ranking, nhạc hot, quota, comment/share mạnh nhất hay giờ đăng cố định. Không suy ra số liệu tài khoản, không phân tích từng video/kênh, không Graph API/Insights.
## Trend evidence
Researcher dùng nguồn chính thức, báo cáo nghiên cứu/industry công khai hoặc public aggregate dataset đã được phép: chủ đề, thể loại, nhu cầu, format, thị trường/locale, cửa sổ thời gian, publisher, methodology/sample/denominator nếu có, evidence span và hash, được kiểm tra ngày. Dùng editorial trend-snapshot v2 (sourceScope=public-aggregate; sourceType allowlist); input tài liệu được host xác minh tổng hợp, không danh sách video/account/post; không scrape/profile. Số liệu frequency phải đúng phạm vi, tử số ≤ mẫu số ≤ sampleSize, unknown giữ null, không suy rộng từ mẫu. Báo cáo định tính không có số lượng mẫu: evidence/insight qualitative, trendCoverage unavailable/partial đúng schema; không invent sample. Policy-snapshot giữ nguồn official, date/version/TTL/limitations và user confirmation; tách policy (hard khi áp dụng), trend evidence (soft), hypothesis sáng tạo.
QA dùng digest liên quan đến brief (không nạp toàn bộ báo cáo), refs đã verify. `trendSnapshotHashes` exact scoped refs, `trendCoverage` available/partial/unavailable; khi no data: không fabricated score, fit có thể là hypothesis confidence low hoặc null, không auto-pass unknown. Public trend không phải hành vi của kênh hoặc dự báo view/retention. User chỉ chọn model và duyệt, không cần kết nối Facebook.
## Rubric
Đề xuất `fb-r32-v1` (user chấp thuận profile/threshold, không phải Meta weights).
| ID | Trọng số | Evidence |
|---|---:|---|
| originality | 20 | original insight/premise/visual/contribution |
| hook | 20 | visual/narration opener mới, promise chính xác |
| retention-potential | 20 | pacing, discovery, reveal, payoff, replay design |
| content-value | 15 | fact/insight/clarity + nguồn |
| trend-audience-fit | 10 | public aggregate reports + Audience Bible, giới hạn rõ |
| av-quality | 10 | preview/audio/caption/contrast thực (script có thể null) |
| shareability | 5 | utility/relevance/thảo luận tự nhiên |
7 tiêu chí unique, weights sum 100. Score 0..100 hoặc null, confidence/evidence/basis (project-evidence/public-aggregate/hypothesis), reason; high confidence không từ hypothesis. Host kiểm chứng evidence; không dùng hypothesis làm auto soft pass. Không đo/ước tính watch %, reach hay monetization. Nếu thiếu tiêu chí/unknown, trình user; hard gate không waiver, soft người dùng có thể chấp nhận thấp với lý do. Không tự áp dụng score này như gate thứ hai: report input của QUALITY/WORKFLOW.
## Acceptance
| ID | Test (synthetic/offline trước, app thật sau) |
|---|---|
| FB-01 | target + local profile/series revision, audience giả thuyết riêng, không account login |
| FB-02 | episode angle distinct, lịch/timezone hợp lệ, chỉ internal produced |
| FB-03 | full media origin rights/expiry/watermark/disclosure; minor edit không pass tự động |
| FB-04 | truthful hook/payoff/title, cover/caption/hashtag, AV clarity |
| FB-05 | exact 04/08/12/13 refs; stale policy/asset/hash/approval blocks |
| FB-06 | final kit only verified rendition and licensed cover; safe export/no publish |
| FB-07 | public aggregate sourceType, scope/date/denominator; missing trend stays unknown; no per-video/channel stats |
| FB-08 | 7 soft weights, public evidence refs valid, no fabricated confidence, no auto pass hypothesis |
| FB-09 | UI Channel/Calendar/Readiness/Kit, no Insights/Performance; actual agent telemetry |
| FB-10 | end-to-end closed scope with actual user approval, generic target unchanged; illegal fields rejected |
## Benchmark
`benchmark/facebook-cases.json`; synthetic comparator generic vs Facebook-target on same approved brief/model/caps, blind human review of novelty, value, hook, clarity and preview issues, no actual FB distribution. Check exact gate/hash/rights/metadata and stale source; compare all parent+agent token/time/charge actual when authorized. No guarantee success or real data claim. Windows/profile/provider tests separate.
