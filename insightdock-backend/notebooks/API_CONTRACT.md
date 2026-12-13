# InsightDock Backend API Contract

**Status:** Current contract snapshot for frontend integration  
**Backend:** FastAPI `0.2.0` (three-model endpoints added)  
**Base path:** `/api` for application endpoints  
**Interactive schema:** `/docs` and `/openapi.json` when the backend is running  
**Checked-in schema:** `docs/openapi.json` (regenerate with `python course_utils/export_openapi.py`;
`tests/test_openapi.py` fails when it drifts from the code)

This document describes the routes and Pydantic models currently present in
the backend. It does not add routes. Keep this contract and `app/schemas.py`
aligned when an API change is approved.

## Authentication

- Development mode (`AUTH_DISABLED=true`, current default): send
  `X-Dev-Role: researcher`, `team`, or `client`. If omitted, the backend uses
  `researcher`.
- Authenticated mode: send `Authorization: Bearer <access_token>`.
- Role restrictions are listed per route. Authentication is not a substitute
  for project/interview membership checks in a production data store.

## Routes

| Method | Path | Request | Success response | Allowed role |
|---|---|---|---|---|
| `GET` | `/health` | None | `{"status":"ok","fake_transcribe":boolean,"fake_diarize":boolean,"llm_provider":string,"auth_disabled":boolean}` | Public |
| `POST` | `/api/interviews` | `InterviewCreate` JSON | `Interview` (`200`) | researcher |
| `GET` | `/api/interviews/{interview_id}` | None | `Interview` | researcher, team |
| `POST` | `/api/interviews/{interview_id}/recording` | multipart field `file` | `Job` (`202`) | researcher |
| `GET` | `/api/jobs/{job_id}` | None | `Job` | researcher, team |
| `GET` | `/api/interviews/{interview_id}/transcript` | None | `Segment[]` | researcher, team; raw text for researcher, redacted text for team |
| `GET` | `/api/interviews/{interview_id}/findings` | None | `Finding[]` | researcher, team |
| `PATCH` | `/api/findings/{finding_id}` | `ReviewAction` JSON | `Finding` | researcher |
| `GET` | `/api/interviews/{interview_id}/report` | None | `ClientReport` | any authenticated role; confirmed findings, plus the latest approved report draft in client-safe form when one exists |
| `POST` | `/api/interviews/{interview_id}/coverage-check` | `CoverageRequest` JSON | `CoverageResponse` | researcher, team |
| `POST` | `/api/redact` | `RedactRequest` JSON | `RedactResponse` | researcher |
| `POST` | `/api/admin/retention/run` | None | `{"deleted":string[],"count":integer}` | researcher |

Recording file extensions currently accepted: `.mp4`, `.webm`, `.mov`, `.m4a`,
`.mp3`, `.wav`. FastAPI validation and authorization errors use the default
`{"detail": ...}` response envelope.

## Request and response models

```text
InterviewCreate {
  title: string,
  outline?: string[],                 // defaults to []
  participant_names?: string[],       // defaults to []
  retention_days?: integer | null
}

Interview {
  id: string,
  title: string,
  outline: string[],
  participant_names: string[],
  recording_path?: string | null,
  status: "created" | "processing" | "ready" | "failed",
  created_at: datetime,
  expires_at: datetime
}

Job {
  id: string,
  interview_id: string,
  status: "queued" | "running" | "done" | "failed",
  step?: string | null,
  error?: string | null,
  warnings?: string[]                  // defaults to []; e.g. the LLM failed and rule-based analysis was used
}

Segment {
  id: string,
  start: number,                       // seconds
  end: number,                         // seconds
  speaker: string,
  text: string,                        // role-dependent raw or redacted text
  pii?: PiiSpan[]                      // defaults to []
}

PiiSpan {
  type: "姓名" | "電話" | "身分證" | "Email" | "地址" | "其他",
  start: integer,
  end: integer,
  source: string
}

Finding {
  id: string,
  interview_id: string,
  kind: "summary" | "topic",
  text: string,
  topic?: string | null,
  segment_ids: string[],
  status: "pending" | "accepted" | "edited" | "rejected",
  generator?: "llm" | "rule"           // defaults to "rule"; "rule" = keyword rules (fake mode or LLM failure)
}

ReviewAction { action: "accept" | "edit" | "reject", text?: string | null }

ClientReport {
  interview_id: string,
  title: string,                       // the approved draft's title when source = "approved_draft"
  findings: ReportFinding[],           // always present (confirmed findings)
  source: "approved_draft" | "findings",
  executive_summary?: string | null,   // set when source = "approved_draft"
  sections: ClientReportSection[],     // [] when source = "findings"
  approved_at?: datetime | null
}
ClientReportSection { heading: string, text: string, quotes: string[] }   // quotes are redacted transcript text
ReportFinding { text: string, topic?: string | null, quotes: string[] }

CoverageRequest { transcript?: string | null }
CoverageResponse { missing: string[], items: CoverageItem[], generator?: "llm" | "rule" }  // generator defaults to "rule"
CoverageItem { question: string, covered: boolean, score: number, evidence?: string | null }

RedactRequest { text: string, known_names?: string[] }
RedactResponse { redacted: string, spans: PiiSpan[] }
```

## Change log

| Date | Change | Compatibility |
|---|---|---|
| 2026-12-02 | Added `Job.warnings`, `Finding.generator`, `CoverageResponse.generator` so the UI can show when results came from keyword rules instead of the LLM | Additive; existing clients unaffected |
| 2026-12-02 | Added `POST /model-sessions/{id}/close` and `ModelSession.closed_at`. `/report` adds `source`, `executive_summary`, `sections`, `approved_at`: when a report draft is approved, the client sees its title, summary and sections with redacted quotes only (no IDs, reviewers or warnings). If a finding cited by that draft is later withdrawn, `/report` falls back to `source: "findings"`. Retention now deletes report drafts with the interview | Additive; `title` may change to the approved draft's title |
| 2026-12-02 | Three-model endpoints tested: added `generator`/`warnings` to model replies and report drafts, `source_finding_ids`, `updated_at`, `ModelSessionDetail`, and the `edit` review action. `GET /report-drafts/{id}` now works after review; re-reviewing returns `409` | Additive except: reviewed drafts can no longer be re-reviewed |

## Example calls

Create an interview:

```http
POST /api/interviews
Content-Type: application/json
X-Dev-Role: researcher

{"title":"結帳流程訪談","outline":["請描述最近一次結帳經驗"],"participant_names":[],"retention_days":90}
```

Review a finding:

```http
PATCH /api/findings/fd_example
Content-Type: application/json
X-Dev-Role: researcher

{"action":"accept"}
```

## Stability rule for frontend integration

Treat the route paths, field names, enum values, status codes, and role behavior
above as the current frontend contract. API changes require updating this
document and the corresponding schema/route together. The backend currently
does not expose report-draft, chart, or conversation-session endpoints; those
remain proposed additions in the architecture notebook.


# Three model API addendum

Add these routes to the frontend API contract. All paths are relative to the
backend origin. Error responses use FastAPI's `{"detail": ...}` envelope.

## Model 1 and Model 2: conversational sessions

### Create a session

`POST /api/model-sessions` — researcher or team role.

```json
{
  "model_kind": "respondent",
  "title": "模擬新手使用者",
  "persona": "合成角色：第一次使用線上訂餐服務，重視操作簡單。",
  "outline": []
}
```

`model_kind` is `respondent` or `interviewer`. `respondent` requires a
synthetic `persona`; `interviewer` requires a non-empty `outline`. The response
is a `ModelSession` with `id`, `model_kind`, `title`, `persona`, `outline`,
`created_by`, `status`, and `created_at`.

### Read a session

`GET /api/model-sessions/{session_id}` — creator only; researcher/team role.

Returns `ModelSessionDetail`: `{ "session": ModelSession, "messages": ModelMessage[] }`.
`ModelMessage` is `{ id, role: "user" | "assistant", content, created_at, generator }`;
`generator` is `null` for user messages and `"llm" | "rule"` for assistant messages.

### Close a session

`POST /api/model-sessions/{session_id}/close` — creator only; researcher/team role; no body.

Returns the `ModelSession` with `status: "closed"` and `closed_at`. A closed
session stays readable; sending a turn returns `409`. Closing again returns the
current session unchanged.

### Send a turn

`POST /api/model-sessions/{session_id}/turns` — creator only; researcher/team
role.

```json
{"message":"請描述你最近一次使用這項服務的經驗。"}
```

Returns `ModelTurnResponse`: `session_id`, `model_kind`, one sanitized
`message` (`id`, `role`, `content`, `created_at`, `generator`), and
`warnings: string[]` (e.g. the LLM failed and a rule-based reply was used).
Model 1 responds as a synthetic respondent; Model 2 proposes one neutral next
question from the interview guide. The researcher controls whether to ask it.
When `generator` is `"rule"`, the UI should say the reply is not from the model.

Redaction in sessions is rule-based only (phone, ID number, email). Person
names are not detected unless `USE_CKIP_NER=true`, so personas must stay synthetic.

## Model 3: report draft

### Generate a draft

`POST /api/interviews/{interview_id}/report-drafts` — researcher role; no body.

Requires at least one accepted or edited finding with a valid segment ID
(otherwise `409`). Returns `ReportDraft`:

```text
ReportDraft {
  id, interview_id,
  status: "draft" | "approved" | "rejected",
  title, executive_summary,
  sections: ReportSection[],
  generator: "llm" | "rule",           // "rule" = laid out directly from approved findings
  warnings: string[],                  // e.g. approved findings not cited by any section
  created_by, created_at,
  updated_at?: datetime | null,        // last researcher edit
  reviewed_by?: string | null, reviewed_at?: datetime | null
}
ReportSection {
  heading, text,
  source_segment_ids: string[],        // at least one; only segments cited by approved findings
  source_finding_ids: string[]         // set by the backend from the segment IDs
}
```

All text is redacted with the interview's `participant_names` before it is
returned or stored, including model output and researcher edits.

### Read/review a draft

- `GET /api/report-drafts/{report_id}` — creator only; researcher role; any status.
- `PATCH /api/report-drafts/{report_id}` — creator only; researcher role; only while
  `status` is `draft` (otherwise `409`).

```json
{"action":"approve"}
```

```json
{"action":"edit","executive_summary":"…","sections":[{"heading":"結帳","text":"…","source_segment_ids":["iv_x_s0004"]}]}
```

`action` is `approve`, `reject`, or `edit`. `edit` keeps the draft in `draft`
status and needs at least one of `title`, `executive_summary`, `sections`
(the full section list). A section citing a segment that no approved finding
cites is rejected with `422`. Once approved, the draft is what the client
report shows (see `ClientReport` above).

## Implementation limits

- Session and draft storage currently uses process memory and is lost on restart.
- `supabase/three_models.sql` is a schema draft only; no Supabase repository is
  wired to these routes yet.
- Current role checks are global and creator-based in memory. Production must
  bind sessions to a verified project and interview and enforce membership/RLS.
- Configure `LLM_PROVIDER=openai_compatible` plus the existing model settings
  for generated responses. `fake` mode uses deterministic fallbacks.

