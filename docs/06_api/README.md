# API 草案總覽

各模組的端點草案索引與共通約定。**共通約定只放連結，內容以 [CORE 對外介面草案](./CORE-interface-draft.md) 為準，本檔不重寫。**

## 草案索引

狀態說明：**已實作**＝程式在整合版、有測試；**只有草案**＝文件規劃期，尚未有程式；**分支上**＝程式在 feature 分支、尚未整合。

| 模組 | 草案 | 狀態 | 對應 SRS |
| --- | --- | --- | --- |
| CORE（共用能力） | [CORE-interface-draft](./CORE-interface-draft.md)（§8 實作對照） | 已實作（CORE-1～4）；量測見 [CORE-nfr-measurements](./CORE-nfr-measurements.md) | [00-CORE](../18_srs/00-CORE-core-shared-capabilities.md) |
| PLAN（專案與測試計畫） | [PLAN-api-draft](./PLAN-api-draft.md) | 已實作（PLAN-1） | [01-PLAN](../18_srs/01-PLAN-project-and-test-plan.md) |
| KICK（0→1 研究設定） | [KICK-api-draft](./KICK-api-draft.md) | 已實作（KICK-1） | [01-KICK](../18_srs/01-KICK-zero-to-one-kickoff.md) |
| TRIA（真人證據判定） | [TRIA-api-draft](./TRIA-api-draft.md) | 已實作（TRIA-1） | [02-TRIA](../18_srs/02-TRIA-human-evidence-triage.md) |
| PREC（AI 預檢） | [PREC-api-draft](./PREC-api-draft.md) | 已實作（PREC-1） | [02-PREC](../18_srs/02-PREC-ai-precheck.md) |
| REDS（改版方案與核可） | [REDS-api-draft](./REDS-api-draft.md) | 已實作（REDS-1） | [03-REDS](../18_srs/03-REDS-redesign-proposal-approval.md) |
| CMPR（複測對照與採用決策） | [CMPR-api-draft](./CMPR-api-draft.md) | 已實作（CMPR-1） | [04-CMPR](../18_srs/04-CMPR-v1-v2-comparison-decision.md) |
| DLVR（交付草稿與匯出） | [DLVR-api-draft](./DLVR-api-draft.md) | 只有草案（程式 WIP 在分支，未整合） | [05-DLVR](../18_srs/05-DLVR-deliverables-export.md) |
| GUIDE（AI 管家與階段軌） | [GUIDE-api-draft](./GUIDE-api-draft.md) | GUIDE-1（階段與下一步）在分支 `feat/guide-backend`，未整合；GUIDE-2 以後只有草案 | [06-GUIDE](../18_srs/06-GUIDE-ai-guide-stage-rail.md) |
| DIRC（方向決策） | [DIRC-api-draft](./DIRC-api-draft.md) | 只有草案 | [03-DIRC](../18_srs/03-DIRC-direction-approval-first-prototype.md) |
| ONPR（地端機敏分析） | [ONPR-api-draft](./ONPR-api-draft.md) | 只有草案 | [03-ONPR](../18_srs/03-ONPR-onprem-sensitive-analysis.md) |
| HNDF（0→1 交接） | [HNDF-api-draft](./HNDF-api-draft.md) | 只有草案 | [05-HNDF](../18_srs/05-HNDF-zero-to-hundred-handoff.md) |
| CLIP（精華片段） | 無 | 延後（隨影音） | [04-CLIP](../18_srs/04-CLIP-highlight-clip-delivery.md) |

> 狀態是撰寫當時（2026-12-21）的快照；以各草案頁首與 CORE 草案 §8 的「實作對照」為準。草案中的路徑與狀態碼多是提議，欄位名以 [ADR-004 附錄 A](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) 為準（A.11 與上文衝突時以 A.11 為準）。

## 共通約定（連結）

| 主題 | 在哪裡看 |
| --- | --- |
| 錯誤格式、錯誤碼表 | [CORE §4](./CORE-interface-draft.md)（§4.1 統一格式、§4.2 錯誤碼） |
| 冪等四層（任務層、建立層、寫入層、流程節點層） | [CORE §3.0](./CORE-interface-draft.md) |
| 身分：`X-Demo-User` 標頭、`GET /demo/accounts` | [CORE §8 實作對照](./CORE-interface-draft.md)（身分）；缺標頭回 401 `authentication_failed`（§4.2） |
| `Idempotency-Key`：建立新物件（v1）一律必帶，沒帶回 422 | [CORE §3.0](./CORE-interface-draft.md)、各端點「請求標頭」 |
| 權限：demo 不分角色，專案成員皆可；他案成員一律 404（與「不存在」不可區分） | [CORE §2、§2.1](./CORE-interface-draft.md)、§4.2 `not_found` |
| `computed=`／系統欄位（`system_fields`、`system_only_fields`） | [CORE §3.3.0 版本寫入契約](./CORE-interface-draft.md)、§8 的「系統計算欄位」列；規則來源 [ADR-004 A.1](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) |
| 型別化請求與回應模型（OpenAPI 帶出型別） | 各草案 §1 的「型別化模型」段；前端型別由 OpenAPI 產生 |
| run 與 fallback（受理、進度、重試、改走人工） | [CORE §3.1 `create_run`、§3.2 `get_run`、§3.8 `choose_fallback`](./CORE-interface-draft.md)；端點 `POST /api/v1/runs/{run_id}/fallback` |
| 版本與舊版阻擋（`expected_prev_version`、`stale_version`） | [CORE §3.3、§3.6](./CORE-interface-draft.md) |
| 模型呼叫與資料邊界（敏感度路由、預算、失敗不改走外部） | [CORE §3.9 `invoke_model`](./CORE-interface-draft.md)；[ADR-003](../04_adr/ADR-003-model-routing-and-data-boundary.md) |

## 讀的順序建議

1. CORE 草案 §1、§2、§3.0、§4：約定與錯誤。
2. 要做的模組草案：頁首「依據與權威」、§1 規則表、端點、FR／BDD 對照、最後的「待確認與差異」。
3. 遇到實作踩雷，查 [除錯經驗庫](../lessons-learned/README.md)。
