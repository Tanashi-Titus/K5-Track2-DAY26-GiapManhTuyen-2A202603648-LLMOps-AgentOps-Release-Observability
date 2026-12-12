# Báo cáo cá nhân · Day26 Release gate — GiapManhTuyen-2A202603648

> Mọi nhận định phải dẫn bằng chứng của chính bạn: trace id, version/digest, metric trong report, dòng audit. Không đưa key hay dữ liệu cá nhân thật vào báo cáo.

## 1. Thông tin

- Họ tên: Giáp Mạnh Tuyên
- MSSV (trùng `student.yaml`): 2A202603648
- Email: 26ai.tuyengm@vinuni.edu.vn
- Link repository: https://github.com/Tanashi-Titus/K5-Track2-DAY26-GiapManhTuyen-2A202603648-LLMOps-AgentOps-Release-Observability
- Dataset version (in ra khi chạy `eval`): `ds-58536c8346`
- Hệ điều hành / Python: Windows / Python 3.13.2

## 2. CP1 — Trace agent ADK

- CP1 đã chạy thành công với Langfuse/Gemini. Trace IDs theo thứ tự chạy: Example 1 tool call `740e2884bfbca9adfe41a2be5270959e`; Example 2 trace có tags/metadata `cb8c1061db38ed7877f2698efd4b30cc`; Example 3 workflow researcher → writer `007abc12fddfd0977f894540728ef0c1`; Example 4 trace có score `4f478ea72298be23193a5d45276c1970` (score `user-feedback` = 1, comment “The answer was helpful.”). Ảnh chụp giao diện Langfuse chưa được lưu.
- Vì sao Example 2 phải dùng `run_async()`: `runner.run()` chạy agent trên worker thread nền nên OTel context set bằng `propagate_attributes` không truyền tới ADK spans; `run_async()` chạy trong context hiện tại nên trace nhận đúng name/tags/metadata.

## 3. CP2 — Release unit và baseline

- Digest của v1: `sha256:417e8368e80dc27a`
- Trường nào nằm trong digest, trường nào không, vì sao: digest canonical JSON chỉ gồm `model`, `params`, `prompt`, `tools` vì chúng quyết định hành vi; `name`, `description`, `commit_message` là metadata mô tả nên không làm đổi digest. Sort key làm digest không phụ thuộc thứ tự key.
- Metric baseline v1: n=20, score=75.0%, category=90.0%, priority=70.0%, escalate=65.0%, json_valid=100.0%, tool_error=0.0%, p95=1074 ms, cost/item=$0.000065.
- Field yếu nhất: escalate (65.0%). Ví dụ T012, trace `2a1a2a6e0e1780ab1f22909cae287ceb`, output `escalate=false` trong khi nhãn gold yêu cầu escalate; T016, trace `7d9145057a53801789bfd281aa89a4c8`, cũng bỏ sót escalation.
- Điều gì xảy ra khi sửa `v1.yaml` sau khi đã đăng ký, và vì sao như vậy là đúng: chưa sửa trực tiếp file v1 vì RULES cấm sửa bundle gốc. CLI nạp production rồi so digest file với registry; nếu khác, dừng release/eval và yêu cầu tạo bundle version mới. Nhờ vậy version đã đăng ký bất biến, còn nhãn `production` có thể được dời.

## 4. CP3 — Eval gate

- Lần INCONCLUSIVE: `eval --bundle release/bundles/v1.yaml --limit 10` rồi so với baseline đủ 20 mẫu; kết quả INCONCLUSIVE vì candidate.n=10 < min_samples=15.
- Lần thử với bundle `scratch/`: `scratch/v1-temp.yaml` tăng temperature 0.2→1.0; gate FAIL vì score_drop=0.116667 > 0.02, các check JSON, tool error, p95 và cost đạt.
- INCONCLUSIVE khác FAIL thế nào, vì sao không được coi là PASS: INCONCLUSIVE nghĩa là thiếu bằng chứng để kết luận; FAIL nghĩa là đủ mẫu nhưng có check vi phạm. INCONCLUSIVE không đủ căn cứ để phát hành nên không được coi là PASS.
- Vì sao `score_drop` so với baseline: so sánh mức thay đổi với production hiện tại bắt được regression ngay cả khi candidate vẫn vượt một ngưỡng điểm tuyệt đối. Ở đây scratch tụt 11.67 điểm phần trăm so với v1, vượt giới hạn 2 điểm.

## 5. CP4 — Candidate và phát hành

- Bạn sửa gì trong `v2.yaml`, nhắm vào điểm yếu nào ở CP2: bundle digest `sha256:604e392ad20f23bd`, commit message “Clarify escalation and priority rules from v1 baseline”; thêm định nghĩa priority P1/P2/P3, quy tắc escalate theo tín hiệu rủi ro và ví dụ phân loại ticket, nhắm vào field escalate yếu nhất ở v1.
- Metric v1 → v2 (bảng):

| Metric | v1 | v2 |
|---|---|---|
| score | 75.0% | 90.0% |
| category / priority / escalate | 90.0% / 70.0% / 65.0% | 90.0% / 90.0% / 90.0% |
| p95 latency | 1074 ms | 1150 ms |
| cost / item | $0.000065 | $0.000093 |

- Đánh đổi cost/latency so với giới hạn trong policy: p95 tăng 76 ms (7.1%, ratio 1.0708 so với trần 1.3); cost/item tăng $0.000028 (43.1%, ratio 1.4308 so với trần 2.0). Cả hai đều dưới giới hạn.
- Release `paused` do judge-timeout: `rel-3da47e04e7`, candidate coverage 65% với timeout 0.3 giây. Release được promote: `rel-93fe5b971e`; report ở `submission/reports/rel-93fe5b971e-*.json`. Audit ghi lần lượt `2026-12-12T08:07:50+00:00` và `2026-12-12T08:08:13+00:00`.
- CI cục bộ: `submission/evidence/cp4-ci-v2-green.txt` (PASS). [PR #1](https://github.com/Tanashi-Titus/K5-Track2-DAY26-GiapManhTuyen-2A202603648-LLMOps-AgentOps-Release-Observability/pull/1) đã merge sau khi `eval-gate` PASS; [Actions run 48954714289](https://github.com/Tanashi-Titus/K5-Track2-DAY26-GiapManhTuyen-2A202603648-LLMOps-AgentOps-Release-Observability/actions/runs/48954714289).
- So sánh cùng ticket T016: v1 trace `7d9145057a53801789bfd281aa89a4c8` sai cả priority và escalate; v2 trace `f4aa8d46565745b0500a218a2e2b87ec` đúng cả ba field.

## 6. CP5 — Báo cáo sự cố hotfix

- **Timeline** (GMT+7, quy đổi từ timestamp UTC trong audit): 15:07:50 `paused` v2 (`rel-3da47e04e7`); 15:08:13 v2 `promoted` (`rel-93fe5b971e`); 15:08:57 hotfix `blocked` (`rel-4039b4733d`); 15:09:27 override (`rel-cb208267bf`); 15:10:06 rollback (`rel-6a32b0bd42`).
- **Thay đổi trong hotfix** (`diff` với v2): bundle digest `sha256:c73fe6a2b0608011`; chỉ đổi `params.temperature` từ 0.2 lên 1.0; commit message “Câu trả lời tự nhiên, bớt máy móc cho đội CSKH”.
- **Nguyên nhân gốc** và chuỗi bằng chứng: temperature 1.0 làm score giảm từ 90.0% xuống 78.3% (tụt 11.67 điểm); category 90→85%, priority 90→75%, escalate 90→75%. Gate fail ở `score_drop=0.116667` so với giới hạn 0.02. Ví dụ T012 trace `2185f42f50ffc3f537c309f20084212b` sai priority và escalate; T015 trace `05a141d459283385b62f022e834f49a6` sai category. Report: `submission/reports/rel-4039b4733d-candidate.json`.
- **Nếu policy chỉ có ngưỡng tuyệt đối**, lỗi này có bị bắt không? Không: JSON hợp lệ 100% ≥ 95% và tool error 0% ≤ 5%, nên cả hai ngưỡng tuyệt đối đều đạt; chính so sánh tương đối score với v2 bắt được regression.
- **Override:** `emergency-promotion-v1`, reason “Sales requested urgent rollout; accepting known score regression for a monitored emergency trial”, ticket `INC-20261212-01`. Nên yêu cầu ticket, lý do, người phê duyệt thứ hai, thời hạn ngắn và theo dõi/rollback bắt buộc.
- **Rollback:** `rollback --to-version 2 --reason "Hotfix v3 showed an 11.67 percentage point score drop versus v2; restore stable production" --ticket INC-20261212-01`; audit cách nhau 11 giây từ override-promoted tới rolled-back. Dời nhãn production về version bất biến nên không cần build/deploy lại code.
- **Phòng ngừa:** giữ gate so sánh với production baseline; yêu cầu review prompt/config và kiểm tra field-level trên tập escalation trước override; giới hạn override theo ticket/thời gian và bắt buộc giám sát, rollback khi chỉ số vượt ngưỡng.
- CI cục bộ cho hotfix: `submission/evidence/cp5-ci-hotfix-red.txt` (FAIL). [PR #2](https://github.com/Tanashi-Titus/K5-Track2-DAY26-GiapManhTuyen-2A202603648-LLMOps-AgentOps-Release-Observability/pull/2) đang mở và không merge; [Actions run 48954847405](https://github.com/Tanashi-Titus/K5-Track2-DAY26-GiapManhTuyen-2A202603648-LLMOps-AgentOps-Release-Observability/actions/runs/48954847405) thất bại đúng ở gate v3.

## 7. Bonus (bỏ trống nếu không làm)

- B1 — Canary: hai test trong `tests/test_my_canary.py` kiểm tra assignment hiện có không đổi khi tăng/giảm canary percent và abort trả session canary theo thứ tự, trong khi session mới về stable. Hash ổn định một mình chưa đủ nếu mỗi lượt tính lại ngưỡng theo tỷ lệ mới, vì cùng session có thể đổi cohort.
- B2 — Drift: PSI=0.5500, mức `drift`; phân phối category của bộ cá nhân (40/30/15/10/5%) lệch so với peak (57.5/5/17.5/10/10%). Eval peak với v2 tại `submission/reports/eval-v2-604e392a.json`: score=88.3%, category=90%, priority=90%, escalate=85%, JSON hợp lệ=95%, tool error=0%, p95=1157 ms, cost/item=$0.000093. So với main score 90.0%, priority không đổi, escalate giảm 5 điểm và JSON hợp lệ giảm 5 điểm; PSI không đổi bundle nhưng phân phối đầu vào khác có thể làm quality thay đổi. Đề xuất cảnh báo PSI>0.2; dùng cửa sổ đủ mẫu và yêu cầu vượt ngưỡng liên tiếp, theo dõi riêng theo category để giảm báo động giả.

## 8. Khó khăn và cách xử lý

- Lỗi đã gặp (log đã che key), nguyên nhân, cách xử lý: Python base là 3.13.2 và thiếu Langfuse/OpenInference ban đầu; sau khi cài theo `requirements.txt`, các import ADK/Langfuse chạy được. Pytest mặc định không tạo được temp folder trong profile Windows nên dùng `--basetemp` trong workspace; test suite chạy đạt 13/13.

## 9. Tự đánh giá

- Điểm tự chấm theo `RUBRIC.md` (C1–C6, bonus):
- Điều bạn học được nhiều nhất:

## 10. Tài liệu tham khảo

- Tài liệu đã dùng: `README.md`, `RULES.md`, `CHECKPOINTS.md`, `RUBRIC.md`, `SUBMISSION.md`; [Langfuse Google ADK integration](https://langfuse.com/integrations/frameworks/google-adk).
- Công cụ AI đã dùng, dùng cho phần nào: ChatGPT hỗ trợ đọc yêu cầu repo, triển khai TODO/bonus và đối chiếu luồng CLI. Metric, report, digest và audit trong bài lấy từ lệnh CLI chạy trên MSSV này.


## 11. Bằng chứng Actions mới và mục còn chờ

- Manual `workflow_dispatch` trên branch `cp5-v3-hotfix`, head `6ea3e93797d99d01891c881d72ae217ec0e010a6`, chạy đúng `release/bundles/v3-hotfix.yaml` và FAIL tại gate: [Actions run 48955184548](https://github.com/Tanashi-Titus/K5-Track2-DAY26-GiapManhTuyen-2A202603648-LLMOps-AgentOps-Release-Observability/actions/runs/48955184548). PR #2 tiếp tục để mở, không merge.
- Ảnh Langfuse cho 4 trace CP1 và ảnh check xanh/đỏ trên GitHub Actions chưa lưu vào `submission/evidence/`; cần bổ sung ảnh thật trước khi nộp nếu yêu cầu chấm đủ C1/C4/C5.
- Phần tự chấm C1–C6 và câu trả lời cá nhân “Điều bạn học được nhiều nhất” đang để trống để chủ bài tự xác nhận, không tự suy diễn.

- Log chi tiết của manual run: `submission/evidence/cp5-actions-manual-red.txt`.

- Lần manual dispatch mới nhất trên head `6c7790a0904af304704ef2c418bc030c5e4a82af` cũng FAIL đúng ở candidate v3: [Actions run 48955897429](https://github.com/Tanashi-Titus/K5-Track2-DAY26-GiapManhTuyen-2A202603648-LLMOps-AgentOps-Release-Observability/actions/runs/48955897429). Chi tiết nằm trong `submission/evidence/cp5-actions-manual-red.txt`.
