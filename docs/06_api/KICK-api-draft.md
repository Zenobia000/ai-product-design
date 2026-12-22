# KICK 0→1 端點草案（KICK-1）

> **版本:** v0.2 草稿 | **任務:** T12（初稿，工程開發1）、T53（依實作改寫，工程開發2） | **語域:** L3（工程）
>
> **依據與權威**：
> * 欄位名：[ADR-004 附錄 A](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) A.2（Project）、A.3（KickoffSetup）。
> * 共通能力：[CORE 對外介面草案](./CORE-interface-draft.md)。權限（§2.1）、版本寫入（§3.3.0）、判重鍵（§3.0）、專案（§3.13）、錯誤格式（§4）引用它，本檔不重寫。
> * 需求：[01-KICK SRS](../18_srs/01-KICK-zero-to-one-kickoff.md)、[feature 08](../03_bdd/features/08-zero-to-one-kickoff.feature)、[UIUX 入口畫面規格](../design/entry-screens-spec.md)。格式比照 [REDS-api-draft](./REDS-api-draft.md)。
>
> **狀態**：欄位與規則依 ADR-004 與 CORE 草案；路徑與狀態碼是 KICK 的提議。程式在 `backend/src/insightdock/modules/kick/`。
>
> **範圍**：KICK-1（FR-KICK-01~05），加上資料缺口與草稿（FR-KICK-08、09，SRS 排在 KICK-3，但狀態規則要靠它才完整，一併實作）。KICK-2（加入具來源的資料）尚未做，見 §5。
>
> **v0.1 → v0.2 的主要變動**：建立專案改成 KICK 自己的端點（CORE 的 `POST /projects` 不能帶研究設定）；「確認判定條件」改成請求裡的勾選旗標 `criteria_confirmed`，不另設確認端點（對齊 UIUX S3 的勾選框）；補上編輯端點；錯誤碼改小寫。
>
> **T107 對齊（依 A.12 第 20 點）**：`Project.status` 加 `drafting`、KickoffSetup 加系統欄位 `ai_inferred_fields`、K6 允許 AI 預擬判定條件（標 `ai_inferred`，不可確認）；§3.5 專案列表預設排除 `drafting`，`?include=drafting` 只回本人建立的草稿（已決）。

---

## 1. 前提與已決規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| K1 | 專案建立與專案清單歸 CORE（`create_project`、`GET /projects`）；KICK 在其上登錄研究設定，並多一條「已有原型的專案不能登錄 0→1 設定」的檢查 | 已決（使用者，2026-12-21） |
| K2 | **demo 不分角色**：同專案成員都能讀、寫、確認判定條件；他案帳號一律 404（與「不存在」回應相同） | 已決（使用者，2026-12-21） |
| K3 | 研究設定七項：客群、問題、現有替代方案（**清單**）、需求假設（清單）、商業假設（清單）、研究方法、判定條件（ADR-004 A.3）。需求與商業假設分開存，不合併 | 已決 |
| K4 | 七項都可以缺，不擋儲存；缺的列在 `gaps`（資料缺口）。「材料足夠」的必填集合與筆數下限（Q-001）未定，demo 以「七項皆非空」為準 | 暫定（Q-001 待確認） |
| K5 | 「空」＝缺省、null、空字串、僅空白字元；清單欄位要至少一筆非空才算有。與 PLAN 共用 `core.contracts.text.is_blank` | 暫定 |
| K6 | **判定條件沒確認，不得是 `ready`**（FR-KICK-05）。判定條件由研究員確認；**T107：INTK 的 AI 可預擬判定條件（標 `ai_inferred`），系統自己不產生、不確認**；確認人與時間由系統寫，不接受請求自帶；`module:*` 不得確認；判定條件是空的不能確認 | 已決（使用者，2026-12-21） |
| K7 | 專案狀態（`Project.status`）：有缺口→`draft`；無缺口、未確認→`awaiting_confirmation`；無缺口、已確認→`ready`。**T107：INTK 建立的草稿專案確認前為 `drafting`（A.12 19.3，只有建立者可讀）；轉入後依本規則重算。**它與 `gaps` 都是**儲存的欄位**，由系統依內容算好寫入 | 已決（ADR-004 A.2、A.3） |
| K8 | 每次儲存都產生新版本。**編輯後確認失效**：新版沒有確認人與時間，要重新勾確認才算確認；專案狀態重新計算 | 已決（版本）；確認失效是 PM 暫定（Q5） |
| K9 | **已有原型版本的專案不能登錄 0→1 研究設定**：回 409 `kick_project_has_prototype`，不自動轉 1→100 | 暫定（PM 指示） |
| K10 | 一個專案只有一份研究設定（以版本演進）；對已有設定的專案再登錄回 409 `invalid_state`，修改走編輯 | 暫定 |
| K11 | 建立 v1 一律必須帶 `Idempotency-Key`，沒帶回 422（core 統一檢查）；編輯用 `expected_prev_version`（寫入層），前版不是最新回 `stale_version` | 已決（PM） |
| K12 | `question_or_task_ref`（TRIA 的證據）可以指向 KickoffSetup（0→1）或 TestPlan（1→100），其他種類拒絕 | 已決（架構師 T43 D9；T53 接上 KickoffSetup） |

路徑前綴：`/api/v1`。KICK 端點在架構 §4.4 目前不存在，屬缺口。

**型別化模型（OpenAPI）**：請求 `KickProjectInput`、`SetupRegistration`、`SetupEdit`（含 `SetupBody`），都 `extra=forbid`，多給 `gaps`、`status`、`path`、確認人等系統欄位會回 422；回應 `KickOut`（`project`＋`setup`）。新建回 201，重複送出命中回 200。請求格式錯在進 service 前擋下，回統一錯誤格式，`param` 是欄位名（巢狀的用 `setup.欄位`）。

---

## 2. 物件形狀

### 2.1 KickoffSetup（ADR-004 A.3）

共同信封見 [CORE §1.1](./CORE-interface-draft.md)。

| 欄位 | 型別 | 來源 | 說明 | 對應 FR |
| --- | --- | --- | --- | --- |
| `segment` | text | 使用者 | 客群 | FR-KICK-02 |
| `problem` | text | 使用者 | 問題 | FR-KICK-02 |
| `alternatives` | list&lt;text&gt; | 使用者 | 現有替代方案，每項一筆；空清單即缺口 | FR-KICK-03 |
| `need_hypotheses` | list&lt;text&gt; | 使用者 | 需求假設 | FR-KICK-04 |
| `business_hypotheses` | list&lt;text&gt; | 使用者 | 商業假設，與需求假設分開 | FR-KICK-04 |
| `method` | text | 使用者 | 研究方法 | FR-KICK-05 |
| `decision_criteria` | text | 使用者；T107：可由 INTK 的 AI 預擬（`ai_inferred`） | 判定條件（研究員確認；AI 預擬須標「AI 推測」，確認前不算數） | FR-KICK-05 |
| `ai_inferred_fields` | list&lt;text&gt; | **系統寫（T107，A.12 19.4）**，只經 `computed=`，由 INTK 依草稿 `field_sources` 計算 | 哪些欄位是 AI 推測；成員改寫後下一版去掉；請求自帶回 422 | FR-KICK-11 |
| `gaps` | list&lt;text&gt; | **系統算** | 空缺的設定項名稱，依上列順序 | FR-KICK-09 |
| `criteria_confirmed_by`、`criteria_confirmed_at` | id、ts，可空 | **系統寫** | 判定條件確認人與時間；要同時有或同時沒有；不得是 `module:*`；判定條件空白時不能有 | FR-KICK-05 |

契約另擋：`gaps` 必須等於實際空缺的設定項（判定只有 `missing_kickoff_fields` 一份，契約 validator 與 service 都用它，所以不會存出和內容不一致的缺口）。`criteria_confirmed_at` 是當下時間，不納入「同鍵是否同內容」的比對，所以重複送出確認不會變成衝突。

### 2.2 Project（節錄）

`path` 固定 `zero_to_one`；`status` 為 `drafting`（T107，INTK 草稿專案，確認前）／`draft`／`awaiting_confirmation`／`ready`（K7）；`name`。

---

## 3. 端點

### 3.1 建立 0→1 專案並登錄研究設定

`POST /api/v1/kickoff-projects`

* **對應**：FR-KICK-01~05、08、09；feature 08「登錄構想與研究設定」「材料不足時存草稿並標示缺口」。
* **CORE 操作**：[§3.13 `create_project`](./CORE-interface-draft.md)（`path` 固定 `zero_to_one`）＋ [§3.3 `write_object_version`](./CORE-interface-draft.md)（KickoffSetup）。建立者成為專案成員。
* **請求標頭**：`Idempotency-Key`（必帶，K11）。專案與設定共用同一個鍵（建立層唯一性含物件種類與範圍，互不干擾）。
* **請求 body**：

```json
{
  "name": "社區共餐預約",
  "setup": {
    "segment": "…", "problem": "…", "alternatives": ["…"],
    "need_hypotheses": ["…"], "business_hypotheses": ["…"],
    "method": "…", "decision_criteria": "…"
  },
  "criteria_confirmed": true
}
```

`setup` 的七項都可省略，缺的記成資料缺口；`setup` 整個省略也可以（七項全缺）。`criteria_confirmed` 對應畫面「我已確認以上內容與判定條件」勾選框，預設 `false`。

* **檢查順序**：人為操作者 → 勾了確認時判定條件須非空（先擋，避免留下空專案）→ 建立專案 → 登錄設定 → 依缺口與確認算出 `status`，與目前不同才寫專案新版。
* **成功回應**：`201 Created`，body 為 `KickOut`。示範：七項齊備、未確認 → `status=awaiting_confirmation`、`gaps=[]`；七項齊備且勾確認 → `status=ready`，`criteria_confirmed_by` 為操作者、`criteria_confirmed_at` 為系統時間；只填客群與問題 → `status=draft`，`gaps` 列出其餘五項。
* **失敗**：

| 情境 | 狀態碼（提議） | `code` | 備註 |
| --- | --- | --- | --- |
| 判定條件空白卻勾確認 | 422 | `validation_failed` | `param=["decision_criteria"]`；不建立專案 |
| 型別錯（例：`alternatives` 給字串）、多給系統欄位 | 422 | `validation_failed` | `param` 是欄位名 |
| 沒帶 `Idempotency-Key` | 422 | `validation_failed` | `param=["Idempotency-Key"]`；不建立專案 |
| `module:*` 身分 | 403 | `permission_denied` | |
| 同鍵同內容重複送出 | 200 | — | 回傳既有專案與設定，各只有一份 |
| 同鍵不同內容 | 409 | `version_conflict` | |

### 3.2 替既有專案登錄研究設定

`POST /api/v1/projects/{project_id}/kickoff-setup`

* **對應**：FR-KICK-01（已有原型的專案不能建 0→1，K9）。
* **請求**：標頭 `Idempotency-Key`（必帶）；body 為 `{ "setup": {…}, "criteria_confirmed": false }`。
* **權限**：專案成員即可（K2）。
* **成功回應**：`201 Created`，`KickOut`（規則同 §3.1）。
* **失敗**：

| 情境 | 狀態碼（提議） | `code` | 備註 |
| --- | --- | --- | --- |
| 非專案成員 | 404 | `not_found` | |
| 專案不是 0→1 | 422 | `validation_failed` | `param=["path"]` |
| 專案已有原型版本 | 409 | `kick_project_has_prototype` | 新增錯誤碼，放在 `modules/kick/errors.py`（D1）；不產生設定 |
| 專案已有研究設定 | 409 | `invalid_state` | K10；同鍵重送回 200 既有設定，不在此列 |
| 判定條件空白卻勾確認 | 422 | `validation_failed` | |

### 3.3 讀取研究設定

`GET /api/v1/projects/{project_id}/kickoff-setup`（`version` 缺省取最新設定）

* **對應**：FR-KICK-02~05（重開專案七項可查回）、FR-KICK-09（缺口）；UIUX S4。
* **權限**：專案成員即可。
* **成功回應**：`200`，`KickOut`：最新的專案（含 `status`）與指定版本的設定。
* **失敗**：他案、不存在、專案尚無設定、版本不存在 → 404 `not_found`。

### 3.4 編輯研究設定（寫新版本）

`POST /api/v1/projects/{project_id}/kickoff-setup/versions`

* **對應**：FR-KICK-09（補齊後缺口消失）、FR-KICK-05（確認）；UIUX S4「編輯」回 S3。
* **CORE 操作**：[§3.3 `write_object_version`](./CORE-interface-draft.md)（新增版本，寫入層）。
* **請求 body**：`{ "expected_prev_version": 1, "setup": {…}, "criteria_confirmed": false }`。`expected_prev_version` 必填，必須是整數（字串回 422）。七項**以送來的為準**，缺省＝空（表單整份送出）。
* **規則**：新版重算 `gaps`；`criteria_confirmed` 為 `false` 時確認人與時間為空（K8，編輯後確認失效）；專案狀態重新計算，與目前不同才寫專案新版；前版內容不動。
* **成功回應**：`201 Created`，`KickOut`，`setup.version` 加 1。
* **失敗**：非成員 404；`expected_prev_version` 不是最新版 409 `stale_version`；判定條件空白卻勾確認 422。

### 3.5 列出專案

`GET /api/v1/projects?path=zero_to_one`（CORE，不是 KICK 的端點）

* **對應**：FR-KICK-01 通過條件「可由專案清單查到」。只回呼叫者所屬專案。
* **drafting 專案（T107，A.12 20.6）**：預設**排除** `status=drafting` 的專案（INTK 對話式建立中的草稿）；`?include=drafting` 時額外回**本人建立**的草稿專案（不含他人草稿；他人的 drafting 專案一律不可見、直接讀取回 404）。回應的 `status` 可為 `drafting`。專案清單歸 CORE，本檔只記 KICK 側規則。

---

## 4. 與 SRS 的對照（驗收追溯）

| 端點 | FR | BDD Scenario | 切片 |
| --- | --- | --- | --- |
| `POST /kickoff-projects`（§3.1） | FR-KICK-01、02、03、04、05 | 登錄構想與研究設定 | KICK-1 |
| `POST /kickoff-projects`（§3.1，缺漏分支） | FR-KICK-08、09 | 材料不足時存草稿並標示缺口 | KICK-3（一併實作與綁定） |
| `POST …/kickoff-setup`（§3.2） | FR-KICK-01（已有原型拒絕） | 無（SRS §3.3「行為待確認」） | KICK-1 |
| `GET …/kickoff-setup`（§3.3） | FR-KICK-02~05、09 | 登錄構想與研究設定（Then 專案被建立） | KICK-1 |
| `POST …/kickoff-setup/versions`（§3.4） | FR-KICK-09、05 | 材料不足時存草稿並標示缺口（補齊缺口） | KICK-3 |
| `register_setup`／§3.4（INTK 呼叫，T107） | FR-KICK-10、11 | `drafting` 轉入與 `ai_inferred_fields`（見 D9） |

**BDD 綁定**：`backend/tests/bdd/steps/test_08_zero_to_one_kickoff.py` 綁「登錄構想與研究設定」「材料不足時存草稿並標示缺口」。未綁：「加入具來源的資料」（KICK-2）。

**種子**：專案甲（0→1）有研究設定，內容與 `evals/data/DIRC-input.json` 對齊（需求假設一字不差），判定條件已由專案建立者確認，所以專案是 `ready`。種子檔 `backend/seed/zero_to_one/project.json`，由 `seed_loader` 經 KICK 的服務載入（缺口與專案狀態由服務算，不另寫一份）。

---

## 5. KICK-2 以後（只列名稱與待決）

| 切片 | 內容 | 待決點 |
| --- | --- | --- |
| KICK-2 | 加入市場、競品、真人資料並註明來源（`Evidence.kind` 為 `market`／`competitor`／`human_observation`）；資料可被後續判定回查來源 | PM 指示「沒寫來源不擋，存成草稿並標出缺口」，但 Evidence 契約沒有「來源說明」欄位（只有受控儲存參照 `source_uri`），也沒有「草稿」狀態；來源要放哪個欄位、缺來源怎麼標缺口，需要架構師定（SRS §6.2 #2）。所以 T53 沒做 |
| 延後 | 材料齊備的判準（Q-001）、DIRC 取用研究設定 | Q-001 待確認 |

---

## 6. 待確認與差異

| # | 狀態 | 差異或問題 | 處理者 |
| --- | --- | --- | --- |
| D1 | 暫定 | CORE §4.2 沒有「專案已有原型」的錯誤碼。目前放 `modules/kick/errors.py::KickProjectHasPrototype`（`kick_project_has_prototype`，409） | CORE（工程開發1） |
| D2 | 已決 | v0.1 設想「確認判定條件」是獨立端點 `confirm-criteria`。改成請求旗標 `criteria_confirmed`：UIUX S3 是勾選後一起儲存，兩條路徑指向同一個狀態只會多出一份要維護的規則。確認只對被儲存的那個版本有效，與編輯用 `expected_prev_version` 同一個原則 | T53 |
| D3 | 已決 | 系統欄位只能經 `computed=` 寫入（core 強制，ADR-004 A.1）：KickoffSetup 的 `gaps`、確認人與時間，以及 `Project.status`（`new_version(…, computed={"status": …})`）都已改成 computed；一般欄位含這些鍵會回 422，測試有驗 | 已實作（T57） |
| D4 | 待決 | Q-001：「材料足夠」的必填集合與筆數下限。demo 以七項皆非空為準 | PM、UX、SA |
| D5 | 待決 | Q5：判定條件確認後被修改，確認失效（K8）是 PM 暫定 | PM |
| D6 | 暫定 | K9：已有原型的專案要登錄 0→1 設定：拒絕（PM 指示）。UIUX S2 用分流處理，不讓使用者走到這裡 | PM |
| D7 | 待決 | 建立專案、登錄設定、更新專案狀態是三次寫入，不是單一交易。中途失敗會留下沒有設定的專案；同鍵重送會補寫設定（`register_setup` 同鍵不同內容仍回 409）。PostgreSQL 版若要單一交易，要在 Repository 層支援 | 架構師 |
| D8 | 待決 | 專案清單（CORE）的摘要沒有 `gaps` 筆數；UIUX S1 列表要顯示「待確認判定條件」標籤靠 `status` 即可，缺口筆數得讀設定 | UIUX |
| D9 | 已決（T107） | 與 INTK 銜接：INTK 先建 `drafting` 專案，再呼叫 §3.2「替既有專案登錄研究設定」與 §3.4 編輯寫入；`drafting` 專案轉入時 `Project.status` 依 K7 重算；`ai_inferred_fields` 由 INTK 以 `computed` 傳入（FR-KICK-10、11）。`GET /projects`（§3.5）預設排除 `drafting`，`?include=drafting` 只回本人建立的草稿（A.12 20.6，已決） | — |
