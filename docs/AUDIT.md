# AUDIT — repository selection & POC
Đọc [INDEX](repos/INDEX.md), đúng card R01–R21 và [AI](repos/AI.md) khi làm provider. Card chốt phần lấy/bỏ, đầu vào/ra, API/lệnh tham chiếu, CPU/giấy phép, POC cụ thể và mức bằng chứng; [SOURCES](SOURCES.md) chỉ tra nguồn. Không auto clone/install. Ưu tiên tái sử dụng ý tưởng hoặc API ổn định, không copy whole projects/UI/assets. Các repo mặc định OFF.
## Registry record / audit gate
`contracts/repo-audit.schema.json`: upstream URL/release/commit, manifests/entrypoints/license/NOTICE/dependencies/SBOM, pin và source path+line proof, CPU/GPU & offline test, sandbox/security, Windows evidence, approval. Verify exact checkout/package diff, package scripts/transitive license/asset licenses, no remote auth/telemetry; source audit thật mới được điền pass. CPU phải kiểm tra software rendering và no hardware acceleration, không đồng nghĩa chạy được vì README ghi hỗ trợ. License legal approval thực trước redistribution. Design reference (R01) không cài dependency; dùng registry audit policy trước đưa component vào production.
## POC tasks
1. F03 lập entry off; chỉ audit card cần, ghi source evidence/commit/license.
2. V02/V03 chạy minimal scene+probe+decode trên CPU, kiểm deterministic seek/keyframes, fonts/Unicode, output dimensions/fps/frame count, time/CPU/RAM, cancellation, network denied; Windows target thực. R09 có Linux smoke ở evidence/, không Windows pass.
3. X01 so sánh chất lượng/chi phí và dependency complexity với baseline; chỉ nhận module tốt nhất khi chứng minh giá trị. Any failed/unknown gate => disabled. Không tự động chuyển sang GPU hoặc tải engine khác.
4. User ký release record; SQL registry enable check + trusted adapter recheck, no LLM-writable flag. Re-audit khi pin change.

R3 content R15–R21 same pin/license/security/CPU/Windows gate, Node/local deterministic stack first; source API entitlement/terms separately. E02 use approved local source import first; if parser needed perform F03/POC before enabling; E12 benchmarks optional expansions. 
