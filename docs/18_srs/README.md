# InsightDock 功能模組 SRS 總覽

> **版本:** v0.3 | **更新:** 2026-12-21 | **狀態:** 草稿；各模組進度見各 SRS 檔頭「切片進度」
>
> **語域**：L2/L3 橋接，業務詞與工程詞並列。
>
> **舊程式狀態（2026-12-26）**：本檔與各模組 SRS 寫的「已完成」「切片進度」「程式狀態」，指的是 MVP 融合前的 `backend/`、`frontend/`，封存在 tag `archive/insightdock-demo-2026-12-25`。現在的程式是另一套（見 [ADR-017](../04_adr/ADR-017-mvp-merge-architecture.md) 與 [專案結構指南](../08_project_structure_guide.md)），不能拿這裡的狀態當作它的進度。各模組 SRS 內容未改。
>
> **規劃假設**：本檔所有 Sprint、週次（W*）與里程碑（M1／M2）都是依相依關係排序用的**規劃假設**。PRD 沒有週次與發布日期（Q-006 待確認），M1／M2 只是內部批次，不是 PRD 的分期（PRD §4.1：兩條路徑與共用交付都在首版）。
>
> **ADR 狀態**（以 [ADR 索引](../04_adr/README.md) 為準，2026-12-21）：ADR-002、ADR-006、ADR-009、ADR-010 已接受，ADR-004 已接受為 demo 版；其餘（ADR-001、003、005、007、008、011～015）仍是「提議中」，各 SRS 中「採…（提議）」都不是既定決策。
>
> **本輪 demo 範圍（2026-12-19，PRD D-003）**：交付目標是期末展示 demo，種子資料，4 人以上、約 4 週，兩條路徑各做第 1 個切片（約 14 個，見 §3.1）。原本 CLIP（US-010 影音片段）本輪延後；**2026-12-21 起影音改排進本輪（PRD D-005）**，CLIP 另含 F12 轉錄與去識別化（US-024）。同日範圍擴大新增 9 個模組（INTK、PAIN、PERS、SURV、CNPT、PROT、SYNT、INTV、RPRT，見 §2），模組邊界仍是提議，待架構師收斂。逐項決定見 [srs-open-decisions](../archive/srs-open-decisions.md)；標「demo 預設（整批接受）」者不是各決策者逐項確認，進入真案前須重審。

---

## 1. 用途與讀法

每個功能模組一份 SRS，範本是 [18_ai_module_srs_template.md](../../VibeCoding_Workflow_Templates/18_ai_module_srs_template.md)（章節 0~6 加附錄自檢）。來源依序是 PRD（[02](../02_project_brief_and_prd.md)）、BDD（[03_bdd/features](../03_bdd/features/)）、ADR（[04_adr](../04_adr/)）、架構（[05](../05_architecture_and_design_document.md)）。

**敏捷讀法**

* **切片（slice）是最小交付單位**。每份 SRS 的 §1.5 列出切片；第一個切片都是端到端可示範的最薄 happy path，其後是邊界與失敗處理，超出首版範圍的標「延後」並指向 PRD §4.4。
* **完成的定義**：切片的 DoD 示範通過，**且**列出的 BDD Scenario 都跑過。計畫、SRS 或程式骨架都不等於完成。
* **「流程跑完」與「目標達成」是不同狀態**（`PARTIAL`）。人工把關點各自有 FR 與驗收。
* 無來源的數字、日期、人名一律寫「待確認（Q-00x）」。
* 每條 FR 對應 PRD 允收條件的可二元判定拆解，至少連到一個 BDD Scenario（用 .feature 檔名加 Scenario 標題）。BDD 沒有對應 Scenario 的 FR 已在該 SRS §6.2 登記缺口；SRS 本身不改 .feature，缺口由 PRD／BDD 維護任務補（T100b、T106 已補一部分，見 §5.4）。
* 跨模組共用的 NFR-01~03 只引用 ID，細節在 [CORE](./00-CORE-core-shared-capabilities.md) §5。
* 讀單一模組的順序：§0（上下游、來源）→ §1.5（切片）→ §3.4（FR 與驗收）→ §6.2（卡住的事）。

## 2. 模組總表

數字來自實際檔案（FR 以 §3.4 的 `FR-<代號>-NN` 列計；切片以 §1.5 計，括號為延後切片，不計入分母；AI 為 §4 的 `AI-<代號>-NN` 指標數，「不適用」者為 0）。

| Sprint（假設） | 代號 | 模組 | 主要 US | 上游 | 首版切片（延後） | FR 數 | AI 指標 | 連結 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0／W1 | CORE | 共用能力 | NFR-01~03（共用）、US-027 | 無 | 7（1） | 26 | 2 | [00-CORE](./00-CORE-core-shared-capabilities.md) |
| 1／W2–W3 | PLAN | 專案與測試計畫 | US-001 | CORE | 4（0） | 10 | 0 | [01-PLAN](./01-PLAN-project-and-test-plan.md) |
| 1／W2–W3 | KICK | 0→1 研究啟動 | US-008 | CORE | 3（1） | 9 | 0 | [01-KICK](./01-KICK-zero-to-one-kickoff.md) |
| 2／W4–W5 | TRIA | 真人證據整理與判定 | US-003 | CORE、PLAN | 2（1） | 11 | 0 | [02-TRIA](./02-TRIA-human-evidence-triage.md) |
| 2／W4–W5 | PREC | AI 預檢 | US-002 | CORE、PLAN | 4（1） | 14 | 5 | [02-PREC](./02-PREC-ai-precheck.md) |
| 3／W6–W7 | DIRC | 方向核可與首個方案驗證 | US-009 | CORE、KICK、TRIA | 4（1） | 12 | 2 | [03-DIRC](./03-DIRC-direction-approval-first-prototype.md) |
| 3／W6–W7 | REDS | 改版方案與核可 | US-004 | CORE、TRIA | 3（1） | 9 | 2 | [03-REDS](./03-REDS-redesign-proposal-approval.md) |
| 3／W6–W7 | ONPR | 地端機敏資料分析 | US-007 | CORE、TRIA | 4（1） | 11 | 5 | [03-ONPR](./03-ONPR-onprem-sensitive-analysis.md) |
| 4／W8–W9 | CMPR | v1／v2 比較與採用決策 | US-005、US-026 | CORE、REDS、TRIA（間接 PLAN） | 7（1） | 20 | 0 | [04-CMPR](./04-CMPR-v1-v2-comparison-decision.md) |
| 4／W8–W9 | CLIP | 證言片段交付；轉錄與去識別化（F12） | US-010、US-024 | CORE、TRIA | 6（1） | 18 | 8 | [04-CLIP](./04-CLIP-highlight-clip-delivery.md) |
| 5／W10–W11 | DLVR | 交付物與匯出 | US-006、US-028 | CORE、CMPR、DIRC、CLIP | 8（1） | 27 | 3 | [05-DLVR](./05-DLVR-deliverables-export.md) |
| 5／W10–W11 | HNDF | 0→1 到 1→100 交接與迭代 | US-011 | CORE、DIRC、PLAN、DLVR | 4（1） | 12 | 0 | [05-HNDF](./05-HNDF-zero-to-hundred-handoff.md) |
| 6（範圍變更 D-004） | GUIDE | AI 管家與階段軌 | US-012、US-029 | CORE；讀各模組狀態；套用寫入 KICK、PLAN、DLVR | 9（0） | 30 | 7 | [06-GUIDE](./06-GUIDE-ai-guide-stage-rail.md) |
| 擴大（D-005） | INTK | 對話式建立專案與反問補齊 | US-013、US-014 | CORE、KICK、PLAN；讀 GUIDE 階段推算 | 5（0） | 18 | 5 | [07-INTK](./07-INTK-conversational-intake.md) |
| 擴大（D-005） | PAIN | 社群痛點收集與分群 | US-015 | CORE、KICK、INTK | 4（0） | 15 | 5 | [07-PAIN](./07-PAIN-community-pain-points.md) |
| 擴大（D-005） | PERS | AI 人設與正反辯論 | US-016 | CORE、PAIN | 5（0） | 15 | 6 | [07-PERS](./07-PERS-persona-debate.md) |
| 擴大（D-005） | SURV | 競品缺口、專家問卷與結果統計 | US-017、US-018 | CORE、KICK、PAIN、PERS | 8（0） | 25 | 7 | [07-SURV](./07-SURV-gap-survey-results.md) |
| 擴大（D-005） | CNPT | 產品概念書 | US-019 | CORE；KICK、PAIN、PERS、SURV、TRIA（皆可略過） | 6（0） | 16 | 6 | [07-CNPT](./07-CNPT-concept-brief.md) |
| 擴大（D-005） | PROT | 自動產生可互動原型 | US-020 | CORE、CNPT | 7（0） | 18 | 6 | [07-PROT](./07-PROT-auto-prototype.md) |
| 擴大（D-005） | SYNT | AI 受測人設與內測視覺化 | US-021、US-022 | CORE、PLAN、TRIA、PREC | 4（0） | 14 | 5 | [02-SYNT](./02-SYNT-ai-test-personas-and-pretest-visualization.md) |
| 擴大（D-005） | INTV | 真人主訪的 AI 副手 | US-023 | CORE、PLAN、SYNT、ONPR | 3（0） | 13 | 5 | [02-INTV](./02-INTV-interview-ai-copilot.md) |
| 擴大（D-005） | RPRT | 初測報告 | US-025 | CORE、PLAN、TRIA、CLIP、INTV、SYNT | 5（0） | 17 | 5 | [03-RPRT](./03-RPRT-first-test-report.md) |
| | | **合計** | | | **112（11）** | **360** | **84** | |

另有模組內的 NFR 量測項（`NFR-<代號>-NN`）共 37 條：CORE 8、INTV 1、PREC 1、SYNT 1、TRIA 1、DIRC 1、ONPR 1、RPRT 2、CLIP 3、CMPR 1、DLVR 2、GUIDE 2、CNPT 1、INTK 1、PAIN 2、PERS 3、PROT 2、SURV 4；KICK、PLAN、REDS、HNDF 無。

**計數方式（T106 重算，2026-12-21）**：疑難排解以腳本讀各 SRS：切片＝§1.5 表中 `**代號-N**` 開頭的列，狀態欄含「延後」者計入括號；FR＝`| **FR-代號-NN**` 開頭的列（各模組編號連續、無缺號）；AI＝檔內出現的 `AI-代號-NN` 不重複 ID 數。新 9 個模組的「擴大（D-005）」不是 Sprint 編號：INTK、PAIN、PERS、SURV、CNPT、PROT 的檔頭寫「本輪 demo，週次待排」，SYNT、INTV、RPRT 寫「範圍擴大批次（規劃假設）」，週次都待 Q-006。

**切片進度以各 SRS 檔頭「切片進度」與 §1.5 狀態為準**（2026-12-21 起已有切片標為已完成，例如 CORE-1、CORE-2、CORE-4、PLAN-1、TRIA-1、PREC-1、REDS-1、CMPR-1，均註明驗證範圍）。上表數字是完整規劃的盤點，本輪 demo 實際範圍見 §3.1。

## 3. Sprint 路線

> 下方 Sprint 0~5、W1~W11 是**完整規劃**的排序假設。本輪 demo 只取其中一部分並壓縮到約 4 週，範圍見 §3.1；各週分配待 PM 與團隊排定（Q-006），本檔不編造。

依相依排序，只表示順序，**不是承諾日期**（Q-006）。每個 Sprint 的「可示範」取自各 SRS 第一個切片的 DoD。

| Sprint（假設） | 目標 | 可示範的行為 |
| --- | --- | --- |
| 0／W1 | CORE-1~4：共用底層一次做好 | 兩個專案的成員帳號（demo 不分角色）：成員建立 run，取得受理與狀態，結果帶血緣欄位落地；同條件重複送出只有一份；模型呼叫依資料標籤路由；未授權帳號被擋（CORE-1）。隨後：不可變版本與舊版核可阻擋（CORE-2）、失敗與地端不可用不外送（CORE-3）、撤回與 NFR 量測（CORE-4） |
| 1／W2–W3 | PLAN（1→100 入口）與 KICK（0→1 入口），兩者互不依賴，可並行 | PLAN-1：研究員登錄七欄並儲存為「完整」，同專案另一成員可查閱。KICK-1：無原型下建立 0→1 專案，登錄研究設定並確認；KICK-2、3 加入具來源資料、材料不足存草稿並標缺口 |
| 2／W4–W5 | TRIA（真人證據判定）與 PREC（AI 預檢），並行 | TRIA-1：登錄可回查的真人證據，對候選問題判定支持／反駁／證據不足並留理由。PREC-1：授權範圍內啟動預檢，看進度，得到帶位置、步驟、版本、標示「AI 觀察」的候選問題清單 |
| 3／W6–W7 | DIRC、REDS、ONPR，三者並行 | DIRC-1：PM 看支持／反對／未知並選「推進」填理由，決策被記錄。REDS-1：設計師對「支持」的問題提交方案，PM 核可後成為可複測版本。ONPR-1：資料負責人指定一份資料走地端，授權研究員分析，結果標「地端」進入一般引用與審核流程 |
| 4／W8–W9 | CMPR 與 CLIP，並行 | CMPR-1：兩輪足量且可比，對照後判定「達標」，PM 記錄採用決策。CLIP-1：從引文跳到原始影片時間點，AI 建議起訖，研究員調整核可並匯出片段 |
| 5／W10–W11 | DLVR 與 HNDF | DLVR-1：由採用決策與證據產生三份草稿，PM 編輯後匯出決策報告 Markdown 並留匯出紀錄。HNDF-1：把已核可的 0→1 成果帶入 1→100 新輪次並保留來源版本 |

> 範圍擴大（D-005）新增的 9 個模組沒有排進上表的 Sprint 0～5；依賴順序見 §2「上游」欄與各 SRS §1.5，週次待 PM（Q-006）。

**兩條路徑最早可端到端示範**（依上表的規劃假設推得；正式驗收仍受 §5 待決項影響）

| 路徑 | 最早可示範「決策閉環」 | 最早可示範「含交付」 |
| --- | --- | --- |
| 0→1（KICK → TRIA → DIRC → DLVR → HNDF） | **Sprint 3**（DIRC-1，W6）：KICK-1 登錄的 0→1 專案，經 TRIA 判定後，PM 記錄方向決策 | **Sprint 5**（DLVR-1、HNDF-1，W10）：交付並接到 1→100 新輪次 |
| 1→100（PLAN → TRIA → REDS → CMPR → DLVR） | **Sprint 4**（CMPR-1，W8）：計畫 → 判定 → 核可複測版本 → 對照 → 採用決策（上游未就緒時需用種子資料） | **Sprint 5**（DLVR-1，W10；上線成效閉環為 HNDF-3，W11） |

### 3.1 本輪 demo 範圍（2026-12-19，約 14 切片）

依本檔 §2 各模組第 1 個切片推算（CORE 取 CORE-1~4，其餘各取第 1 個切片，CLIP 不含）：

| 原 Sprint（假設） | 本輪納入的切片 |
| --- | --- |
| 0 | CORE-1、CORE-2、CORE-3、CORE-4 |
| 1 | PLAN-1、KICK-1 |
| 2 | TRIA-1、PREC-1 |
| 3 | DIRC-1、REDS-1、ONPR-1 |
| 4 | CMPR-1；CLIP-1（2026-12-21 起改排進本輪，D-005） |
| 5 | DLVR-1、HNDF-1 |
| 6（D-004，2026-12-21 追加） | GUIDE-1、GUIDE-2、GUIDE-3、GUIDE-4（依賴順序 1 → 2 → 3／4 並行；週次與容量待 PM，GUIDE §6.2 #9） |

* 合計 4 + 10 = 14（2026-12-19）；2026-12-21 依範圍變更 D-004 追加 GUIDE 4 個切片，合計 18。此組成是依本檔推算；A1 當初試算「每模組第 1 個切片＝14」是否含 CLIP-1，來源未註明，**待 PM 確認**。
* ~~CLIP 延後後，DLVR 的主管摘要沒有可引用的核可片段，本輪以無片段處理~~：影音已改排進本輪，此前提不成立（待決總表 #21 已關閉，PM 2026-12-21）。
* 2026-12-21 範圍擴大（D-005）後，本輪納入的切片另含 CLIP 與 9 個新模組；本輪實際切片組成與週次待 PM 排定（Q-006），本表只保留 2026-12-19 的原始組成，不另推算新總數。
* 其餘切片（各模組第 2 個起）與延後切片不在本輪。
* 「地端」以開發者本機小模型示範（ONPR、PREC）；資料庫沿用 Supabase（ADR-005 維持 Proposed）。

排序風險：CORE 四個切片全排在 W1，是最擠的一週（假設，需 Q-006 與團隊容量確認）；DLVR 與 HNDF 同在 Sprint 5，HNDF-3 須待 DLVR 的決策與交付紀錄可連結（HNDF §6.2 #13）。

## 4. 追溯表

### 4.1 US → 模組 → FR → BDD

| US | 主責模組 | FR 範圍 | BDD Feature | 另見（支援、非主責） |
| --- | --- | --- | --- | --- |
| US-001 | PLAN | FR-PLAN-01~10 | [01-project-and-test-plan](../03_bdd/features/01-project-and-test-plan.feature) | CMPR（取事前標準） |
| US-002 | PREC | FR-PREC-01~13 | [02-ai-precheck](../03_bdd/features/02-ai-precheck.feature) | ONPR（機敏原型走地端邊界） |
| US-003 | TRIA | FR-TRIA-01~11 | [03-human-evidence-triage](../03_bdd/features/03-human-evidence-triage.feature) | CORE（證據血緣 FR-CORE-03）、KICK／DIRC（來源可回查） |
| US-004 | REDS | FR-REDS-01~09 | [04-redesign-proposal-approval](../03_bdd/features/04-redesign-proposal-approval.feature) | CORE（版本、核可 FR-CORE-06、07） |
| US-005 | CMPR | FR-CMPR-01~12 | [05-v1-v2-comparison-decision](../03_bdd/features/05-v1-v2-comparison-decision.feature) | PLAN（事前標準）、REDS |
| US-006 | DLVR | FR-DLVR-01~18 | [06-deliverables-export](../03_bdd/features/06-deliverables-export.feature) | CORE（匯出授權 FR-CORE-01、02） |
| US-007 | ONPR | FR-ONPR-01~11 | [07-onprem-sensitive-analysis](../03_bdd/features/07-onprem-sensitive-analysis.feature) | CORE（路由與邊界 FR-CORE-11~13） |
| US-008 | KICK | FR-KICK-01~09 | [08-zero-to-one-kickoff](../03_bdd/features/08-zero-to-one-kickoff.feature) | — |
| US-009 | DIRC | FR-DIRC-01~12 | [09-direction-approval-first-prototype](../03_bdd/features/09-direction-approval-first-prototype.feature) | KICK、TRIA（上游） |
| US-010 | CLIP | FR-CLIP-01~09 | [10-highlight-clip-delivery](../03_bdd/features/10-highlight-clip-delivery.feature) | ONPR（地端路徑，僅引用） |
| US-011 | HNDF | FR-HNDF-01~12 | [11-zero-to-hundred-handoff](../03_bdd/features/11-zero-to-hundred-handoff.feature) | DIRC、PLAN、DLVR（上游） |
| US-012 | GUIDE | FR-GUIDE-01~18 | [12-ai-guide](../03_bdd/features/12-ai-guide.feature) | CORE（模型閘道、預算、隔離）；KICK、PLAN、DLVR（套用寫入） |
| US-013 | INTK | FR-INTK-01~18（與 US-014 共用；逐句對照見 INTK SRS 的 US 對照表） | [13-conversational-project-setup](../03_bdd/features/13-conversational-project-setup.feature) | KICK、PLAN（寫入）、GUIDE（階段推算） |
| US-014 | INTK | FR-INTK-01~18（同上） | [14-ai-guided-requirement-draft](../03_bdd/features/14-ai-guided-requirement-draft.feature) | KICK（研究設定） |
| US-015 | PAIN | FR-PAIN-01~15 | [15-community-pain-points](../03_bdd/features/15-community-pain-points.feature) | CORE（Evidence 血緣） |
| US-016 | PERS | FR-PERS-01~15 | [16-persona-debate](../03_bdd/features/16-persona-debate.feature) | PAIN（上游）、SURV、CNPT（下游） |
| US-017 | SURV | FR-SURV-01~25（與 US-018 共用；對照見 SURV §3.4） | [17-competitor-gap-expert-survey](../03_bdd/features/17-competitor-gap-expert-survey.feature) | CORE（AccessLink）、PERS |
| US-018 | SURV | FR-SURV-01~25（同上） | [18-expert-survey-results](../03_bdd/features/18-expert-survey-results.feature) | CNPT（下游） |
| US-019 | CNPT | FR-CNPT-01~16 | [19-product-concept-brief](../03_bdd/features/19-product-concept-brief.feature) | PAIN、PERS、SURV（可略過的上游） |
| US-020 | PROT | FR-PROT-01~18 | [20-auto-prototype](../03_bdd/features/20-auto-prototype.feature) | CNPT（上游）、PLAN（下游） |
| US-021 | SYNT | FR-SYNT-01~14（與 US-022 共用） | [21-ai-test-personas](../03_bdd/features/21-ai-test-personas.feature) | PLAN、TRIA |
| US-022 | SYNT | FR-SYNT-01~14（同上） | [22-ai-pretest-visualization](../03_bdd/features/22-ai-pretest-visualization.feature) | PREC（規則延伸）、RPRT（下游） |
| US-023 | INTV | FR-INTV-01~13 | [23-interview-ai-copilot](../03_bdd/features/23-interview-ai-copilot.feature) | ONPR（地端規則）、CLIP（下游） |
| US-024 | CLIP | FR-CLIP-10~18（F12） | [24-transcription-deidentification](../03_bdd/features/24-transcription-deidentification.feature) | INTV（場次來源）、ONPR |
| US-025 | RPRT | FR-RPRT-01~17 | [25-first-test-report](../03_bdd/features/25-first-test-report.feature) | TRIA、CLIP、INTV、SYNT（上游） |
| US-026 | CMPR | FR-CMPR-13~20（F14） | [26-retest-comparison-extended](../03_bdd/features/26-retest-comparison-extended.feature) | RPRT（共用場次紀錄） |
| US-027 | CORE | FR-CORE-23~26（F15） | [27-decision-record-review](../03_bdd/features/27-decision-record-review.feature) | GUIDE（AI 回答用唯讀上下文） |
| US-028 | DLVR | FR-DLVR-19~27（F16） | [28-closeout-share-link](../03_bdd/features/28-closeout-share-link.feature) | CLIP（遮蔽狀態）、HNDF |
| US-029 | GUIDE | FR-GUIDE-19~30（F17） | [29-app-shell-save-and-versions](../03_bdd/features/29-app-shell-save-and-versions.feature) | 各模組（決策按鈕呼叫擁有模組端點） |
| NFR-01 專案隔離與地端資料邊界 | CORE | NFR-CORE-01~03（相關 FR：FR-CORE-01、02、11、12） | 借用 06、07 feature（無專屬 feature） | 各模組引用 ID |
| NFR-02 研究紀錄與決策一致性 | CORE | NFR-CORE-04、05（相關 FR：FR-CORE-04~08、14、15） | 借用 01、02、04、06 feature | 各模組引用 ID |
| NFR-03 可用性與成本 | CORE | NFR-CORE-06、07（相關 FR：FR-CORE-10、13、16；v0.2 新增 FR-CORE-17～21：續跑、心跳、失敗通知、分佇列、改用地端重試） | 借用 05、07 feature；19、20、24 有標 @NFR-03 的情境 | 各模組引用 ID |

結論：US-001~029 各有且僅有一個主責模組，NFR-01~03 歸 CORE，**沒有孤兒**（T106 依各 SRS 檔頭與關聯欄核對）。CORE 只有 US-027 有專屬 feature（27）；共用能力部分其 FR 借用其他 feature 的 Scenario，其中 FR-CORE-01（讀取與修改面）與 FR-CORE-15（撤回）沒有專屬 Scenario（CORE §6.2 #3）。

### 4.2 檢查結果

* 22 份 SRS 內所有相對連結（含 PRD、BDD、ADR、架構）目標檔案皆存在（T106 以 docs 全域連結檢查重跑，0 斷）。
* 原 13 份 SRS 引用的 BDD Scenario 標題，當時已逐條對照 12 份 .feature。新 9 份與 v0.2 擴充部分 T106 **未逐條重對**：引用格式不一，只抽查 SURV 的「`17`／標題」格式，發現 3 處仍引用 T100 改名前的「由人確認後寄出免註冊連結並回收答案」（現為「由人確認後產生免註冊連結並回收答案」），待 SURV 負責人更新。
* 360 條 FR、84 條 AI 指標、37 條模組內 NFR（T106 重算）；FR 編號各模組連續無缺號，ID 以模組代號為前綴，全域不重複。

## 5. 跨模組阻擋項與待決彙整

取自各 SRS §6.2，去重。「模組」欄是該項在哪些 SRS 登記（括號為 §6.2 項次）。

### 5.1 來源未定（PRD §5 Q-*）

| Q | 內容（PRD §5） | 影響模組（§6.2 項次） | 卡住什麼 |
| --- | --- | --- | --- |
| Q-001 | 0→1 首案的研究問題、目標族群、研究材料、商業實驗與方向核可條件 | KICK(1)、DIRC(1,7)、HNDF(1) | 「材料足夠」與方向核可的判準、支持／反對／未知分類規則、商業訊號門檻 |
| Q-002 | 1→100 首案的授權原型或上線版本、受測族群、複測門檻與上線指標 | PLAN(1)、CMPR(1,2,9)、REDS(6)、HNDF(2)、DLVR(4)、PREC(2) | 複測門檻、最小有效樣本、條件可比欄位、「已改善」規則；CMPR 正式驗收 |
| Q-003 | 訪談媒體與逐字稿格式、時間戳來源、片段審核與匯出範圍 | CLIP(1,11)、TRIA(7)、KICK(8)、DLVR(1) | CLIP-1 匯出細節、CSV 欄位、跳轉容許誤差。原 demo 範圍答案「只匯入文字逐字稿，CLIP 延後」已由 D-005 取代（影音改排進本輪，demo 轉錄在展示機現場跑）；格式與審核範圍須重審 |
| Q-004 | 客戶核准的地端環境、模型能力及可處理資料範圍 | CORE(1)、ONPR(1,8)、PREC(1)、CLIP(3)、DLVR(8)、PLAN(8)、KICK(8)、DIRC(6) | 地端路徑無法真實示範；機敏原型預檢、遮蔽審核角色、Sanitized Storage 位置。**demo 範圍已答**：以本機小模型視為地端，機敏預檢可跑；客戶核准的真實環境仍待確認 |
| Q-005 | 證據保存、撤回、匯出政策及專案執行預算 | CORE(2,8)、ONPR(2)、TRIA(6)、DIRC(8)、REDS(4)、CLIP(2,5)、DLVR(3)、HNDF(4) | 撤回行為（CORE-4、DLVR-5）、預算數值（FR-CORE-13、ONPR-4） |
| Q-006 | 具名需求負責人、業務驗收人與首版發布時程 | 全部 12 份 | 週次、Sprint、負責人具名皆為假設。**demo 預設（2026-12-19，archive A3）**：具名負責人以組員分工取代，名字與發布日期之後補 |

### 5.2 缺口：PRD 沒有對應 Q 編號

| 項目 | 登記處 | 說明與建議 |
| --- | --- | --- |
| AI 品質門檻沒有專屬 Q | PREC(2)、REDS(5)、DLVR(9)、DIRC、ONPR、CLIP | PRD §2.1 只給 AI 預檢確認率「初始參考值 ≥ 70%」。各 SRS 暫掛不同 Q（PREC、REDS 掛 Q-002，DLVR 掛 Q-006，DIRC 掛 Q-001，ONPR 掛 Q-004，CLIP 掛 Q-003／Q-004），皆「只記錄」。建議 PM 登記一個專屬 Q，統一掛帳 |
| 工程驗收條件格式、草稿產生時限 | DLVR(4,8) | PRD 無對應 Q，建議登記 |
| 任務逾時、Worker 數、預期任務量 | CORE(5)、PREC(8)、ONPR(8) | ADR-006 待確認項，無 Q 編號。**已決（demo 預設，2026-12-19，archive D3）**：沿用 ADR-002、006 暫定寫法；數值 demo 取小值，記入量測紀錄 |
| 資料分級表與設定者 | CORE(2)、ONPR(3) | ADR-003 三級（機敏、可外送、未知）為假設。**已決（2026-12-19，archive B4）**：三級，未知視同機敏；專案資料負責人在建案或匯入時標記 |

### 5.3 架構與 ADR（皆 Proposed）

| 項目 | 登記處 |
| --- | --- |
| ADR-004 物件清單、欄位表、版本號規則未定（各模組欄位皆為草案） | KICK(4)、PLAN(8)、TRIA(3)、DIRC(4)、CMPR(6)、DLVR(5)、HNDF(9) |
| 「標記待複核」與「版本不可變」如何並存（新版本或狀態欄位） | CORE(8)、TRIA(3)、DLVR(3)、HNDF(4)。**已決（demo 預設，2026-12-19，archive D2）**：新增狀態版本，原紀錄不可變 |
| ADR-002 LangGraph 與 ADR-006 Celery 狀態以誰為準；run 對外狀態名稱 | CORE(5)、DIRC(5)、REDS(8) |
| ADR-005 託管資料庫是否可存機敏原型內容；截圖、DOM 存放位置 | CORE(7)、PLAN(8)、KICK(4)、PREC(7) |
| 架構 §4.4 API 清單缺端點：0→1、計畫、方向核可、對照與決策、匯出與逐項審核、片段、交接 | KICK(4)、PLAN(6)、DIRC(5)、CMPR(6)、DLVR(5)、CLIP(7)、HNDF(8) |
| 影音轉錄、遮蔽與審核管線由哪個模組實作：CORE §1.3 寫屬 CLIP／ONPR，CLIP §6.2 #6 寫「CORE 或 ONPR」，ONPR(7) 寫須先經遮蔽審核 | CORE、CLIP(6)、ONPR(7)（見 §6 未解決）。2026-12-21 起 CLIP v0.2 承接 F12（FR-CLIP-10～18），歸屬仍待架構師收斂 |
| `PARTIAL` 與 run 狀態名稱為 SRS 假設，BDD 未出現 | CORE(5)、TRIA(4)、PREC(4)、ONPR(5)、CLIP(4)、DLVR(2)、HNDF |

### 5.4 BDD 缺口（SA 需補 .feature，本批文件未改 .feature）

> **2026-12-21 更新**：T100b 依 INTK、PAIN、PERS、SURV、CNPT、PROT、GUIDE 的 §6.2 補了 13～20、29 的情境；T106 依 CORE、CLIP、CMPR、DLVR、SYNT、INTV、RPRT 的 §6.2 補了 05、06、10、22～26、28 的情境（05、06 已綁自動測試的情境未改，新增者尚未綁定）。下表是 v0.2 時的原始缺口清單，未逐列刪除；新 9 個模組的 §6.2 尚未併入本節 §5.1～§5.5。

| Feature | 缺的 Scenario | 受影響 FR |
| --- | --- | --- |
| 跨 feature 通用 | 重複送出只一份（NFR-02）：KICK、DIRC、CMPR、CLIP、HNDF 皆缺；舊版核可被阻擋：DIRC、CMPR、CLIP、HNDF 缺；整輪或批次 `PARTIAL`：TRIA、PREC、ONPR、CLIP、DLVR、HNDF 缺；證據撤回：CORE、CLIP、DLVR 缺 | 各模組對應 FR |
| 01 | 草稿不可開始輪次（反向行為） | FR-PLAN-07 |
| 02 | 前置不齊不可啟動、操作越界被拒、研究員檢視後才納入真人測試 | FR-PREC-01、06、13 |
| 03 | 缺必填欄位、理由留空、AI／真人觀察分開標示 | FR-TRIA-06、10、11 |
| 04 | 核可前不可建立複測、對已取代版本核可被阻擋 | FR-REDS-03、04、08、09 |
| 05 | AI 預檢不計入有效樣本、無法判定時不可直接採用 | FR-CMPR-11、12 |
| 06 | 缺採用決策、有未審核項、匯出紀錄、撤回阻擋、`PARTIAL` | FR-DLVR-06、13、16、17、18 |
| 07 | 分級未知視同機敏、多筆部分失敗 | FR-ONPR-09、11 |
| 08 | 加入資料未註明來源、判定條件未確認不得 READY | FR-KICK-05、06 |
| 09 | 無證據不得推進、理由必填、方案登錄須先有推進決策 | FR-DIRC-05、06 等 |
| 10 | AI 建議失敗或逾時、地端不可用、證據撤回、部分批次 PARTIAL | CLIP §3.3 |
| 11 | 不自動開輪次、缺項標示、待觀察、原型與上線分區 | FR-HNDF-01、02、09、11、12 |

### 5.5 其他待 PM／SA 決定（PRD、BDD 皆未規定，各 SRS 已標「待確認」未編造）

* TRIA(1)：候選問題清單由 PLAN、PREC 或兩者產出（影響 TRIA-1 與 PREC-4 的銜接）。
* TRIA(2)：「反駁」「證據不足」是否同樣要求可回查的真人觀察。**已決（使用者 2026-12-21，取代 archive C8）：只有「支持」必須有。**
* REDS(1–3)：非「支持」的問題能否提方案；方案缺必含項目時的行為；PM 不核可時的行為。
* 核可人是否僅限 PM、可否代理：REDS、CMPR、DLVR。
* HNDF(3,10)：「已核可方向」的精確定義；新輪次與專案的對應。
* DLVR(6)：0→1 首版需求草稿是否適用「正式改版 PRD」同一道閘門。
* CMPR(3)、DIRC(6)、PLAN(7)：這些模組是否有 AI 行為（PRD 未明言，目前依「不適用」或「提議」處理）。
* 量測紀錄位置與格式尚未建立：CORE(9)、PREC(10)、CLIP(8)、TRIA(10) 等；各 SRS 附錄「參數寫進量測紀錄」一項因此未勾。

## 6. 跨模組一致性檢查與狀態

本批已檢查並直接修正的項目、仍未解決的項目，記在交付回報；此處只留與讀者有關的結論：

* **已修正**：TRIA 與 CMPR 的切片進度分母（原把延後切片算進分母）；PLAN、TRIA、ONPR 缺少的雙向關聯。
* **未解決（需人決定）**：§5 全部項目，尤其是影音遮蔽管線歸屬、AI 品質門檻的 Q 編號、BDD 缺口。

## 7. 狀態

| 項目 | 狀態 |
| --- | --- |
| 22 份模組 SRS | 草稿（GUIDE 2026-12-21 新增；INTK、PAIN、PERS、SURV、CNPT、PROT、SYNT、INTV、RPRT 同日範圍擴大新增，模組邊界為提議） |
| 112 個首版切片 | 各模組進度見各 SRS 檔頭；11 個延後切片不計入。2026-12-19 的本輪組成為 18 個（14 個＋GUIDE 4 個）；範圍擴大後 CLIP 與新模組納入本輪，組成待 PM（見 §3.1） |
| 360 條 FR | 狀態見各 SRS §3.4 |
| ADR-001~015 | ADR-002、006、009、010 已接受，ADR-004 為 demo 版已接受，其餘提議中（以 ADR 索引為準） |
| 週次、Sprint、M1／M2、負責人具名 | 規劃假設，待 Q-006 |
