/** 後端把狀態拆成多個端點，這裡抓完後組成畫面用的 Project。移植自 next 版的 api/http.ts。 */
import { ApiFailure, api } from '../../shared/api/client'
import type { ArtifactRef as ArtifactRefT, AcceptanceReport, ArtifactKind, DesignSpec, Checkpoint, Draft, IdeaBrief, Message, POCBuild, Project, ResearchReport, Stage } from './types'

const maybe = <T>(path: string) => api<T>(path).catch((e: unknown) => (e instanceof ApiFailure && e.status === 404 ? undefined : Promise.reject(e)))

interface Snapshot {
  id: string; title: string; idea: string
  mode?: '0to1'; status_label?: string; pending_action?: Project['pending_action']; short_title?: string
  status: 'created' | 'running' | 'waiting' | 'delivered' | 'failed'
  stage: string; round: number
  stages: { key: Stage['id']; label: string; status: Stage['status'] }[]
  waiting_for?: { type: 'message' } | { type: 'checkpoint'; checkpoint_id: string } | null
  pending_checkpoint?: Checkpoint | null
  error?: string | null
  failure?: Project['failure']
  created_at: string
  updated_at: string
}
interface ApiMessage {
  id: string; role: 'user' | 'assistant'; agent?: string | null; content: string
  meta?: { questions?: { id: string; text: string; options?: (string | { label: string; desc?: string })[]; allow_free_text?: boolean; field?: string; multi?: boolean }[]; reopen?: boolean; checkpoint_id?: string; draft?: Draft; skipped?: string[]; images?: { name: string; url?: string; omitted?: boolean }[]; files?: { name: string; bytes?: number; url?: string; omitted?: boolean }[]; urls?: { url: string; ok: boolean; title?: string; reason?: string; truncated?: boolean }[] } | null
  created_at: string
}
interface ApiUsage {
  total: { prompt_tokens: number; completion_tokens: number; cost_usd: number }
  budget: { limit_usd: number; spent_usd: number; exceeded: boolean }
}
interface ArtifactRef { type: string; version: number; created_by: string; created_at: string; stale?: boolean }

const LABEL: Partial<Record<string, string>> = {
  idea_brief: '需求書', research_report: '研究報告', poc_build: '原型', acceptance_report: '驗收報告',
}
const CARD_AGENT: Record<string, 'pm' | 'research' | 'uiux' | 'dev'> = { idea_brief: 'pm', research_report: 'research', poc_build: 'dev', acceptance_report: 'research' }

function baseProject(s: Snapshot, progress: Project['progress'] = null): Project {
  return {
    id: s.id, idea: s.idea, stages: s.stages.map((x) => ({ id: x.key, label: x.label, status: x.status })),
    messages: [], checkpoints: s.pending_checkpoint ? [s.pending_checkpoint] : [], poc_builds: [], artifacts: {},
    delivered: s.status === 'delivered', awaiting_message: s.waiting_for?.type === 'message',
    progress, created_at: s.created_at, round: s.round,
    mode: s.mode, status_label: s.status_label, pending_action: s.pending_action, short_title: s.short_title, error: s.status === 'failed' ? (s.error ?? '後端執行失敗') : null, failure: s.status === 'failed' ? (s.failure ?? null) : null, updated_at: s.updated_at,
  }
}

export async function compose(id: string, progress: Project['progress'] = null): Promise<Project> {
  const [snap, msgs, cps, refs, usage] = await Promise.all([
    api<Snapshot>(`/projects/${id}`),
    api<ApiMessage[]>(`/projects/${id}/messages`),
    api<Checkpoint[]>(`/projects/${id}/checkpoints`),
    api<ArtifactRef[]>(`/projects/${id}/artifacts`),
    maybe<ApiUsage>(`/projects/${id}/usage`).catch(() => undefined), // 用量取不到不應拖垮整頁
  ])
  const p = baseProject(snap, progress)
  if (p.error) { // 失敗才多取一次任務列表，找最後一筆失敗任務的分類
    const tasks = await api<{ status: string; error_kind?: string | null }[]>(`/projects/${id}/tasks`).catch(() => [])
    p.error_kind = [...tasks].reverse().find((t) => t.status === 'failed')?.error_kind ?? null
  }
  p.checkpoints = cps
  p.regenerating = (snap as Snapshot & { regenerating?: Project["regenerating"] }).regenerating ?? null
  p.stale_artifacts = (snap as Snapshot & { stale_artifacts?: string[] }).stale_artifacts ?? []
  p.artifact_refs = refs.map((r): ArtifactRefT => ({ type: r.type, version: r.version, created_at: r.created_at, stale: !!r.stale }))
  if (usage) {
    p.usage = {
      cost_usd: usage.total.cost_usd, prompt_tokens: usage.total.prompt_tokens, completion_tokens: usage.total.completion_tokens,
      limit_usd: usage.budget.limit_usd, exceeded: usage.budget.exceeded,
    }
  }

  const latest = (t: string) => Math.max(0, ...refs.filter((r) => r.type === t).map((r) => r.version))
  const get = <T>(t: string, v: number) => (v ? maybe<T>(`/projects/${id}/artifacts/${t}?version=${v}`) : Promise.resolve(undefined))
  const pocVersions = refs.filter((r) => r.type === 'poc_build').map((r) => r.version).sort((a, b) => a - b)
  const accVersions = refs.filter((r) => r.type === 'acceptance_report').map((r) => r.version).sort((a, b) => a - b)
  const [brief, report, design, ...rest] = await Promise.all([
    get<IdeaBrief>('idea_brief', latest('idea_brief')),
    get<ResearchReport>('research_report', latest('research_report')),
    get<DesignSpec>('design_spec', latest('design_spec')),
    ...accVersions.map((v) => get<AcceptanceReport>('acceptance_report', v)),
    ...pocVersions.map((v) => get<POCBuild>('poc_build', v)),
  ])
  const accs = rest.slice(0, accVersions.length) as (AcceptanceReport | undefined)[]
  const pocs = rest.slice(accVersions.length) as (POCBuild | undefined)[]
  const acc = accs[accs.length - 1]
  p.acceptance_history = accs.filter((x): x is AcceptanceReport => !!x)
  p.artifacts = { idea_brief: brief, research_report: report, acceptance_report: acc, design_spec: design }
  p.poc_builds = pocs.filter((x): x is POCBuild => !!x)
  const atTrial = (p.checkpoints.find((c) => (c.kind as string) === 'trial' && c.status === 'pending')?.context as { poc_version?: number } | undefined)?.poc_version
  p.artifacts.poc_build = p.poc_builds.find((b) => b.version === atTrial) ?? p.poc_builds[p.poc_builds.length - 1]

  // 依時間戳合併成對話流
  const items: { at: string; m: Message }[] = []
  p.reopen_reasons = {}
  for (const m of msgs) {
    // 撤回決策的原因：後端存成一則 meta.reopen 的使用者訊息；改顯示在「↺ 你修改了…」分隔線上，不當一般對話
    if (m.meta?.reopen && m.meta.checkpoint_id) { p.reopen_reasons[m.meta.checkpoint_id] = m.content.replace(/^（撤回決策）/, ''); continue }
    const qs = m.meta?.questions?.map((q) => {
      const opts = q.options ?? []
      const descs: Record<string, string> = {}
      const labels = opts.map((o) => { if (typeof o === 'string') return o; if (o.desc) descs[o.label] = o.desc; return o.label })
      return { id: q.id, text: q.text, options: labels, allow_free_text: q.allow_free_text, field: q.field, multi: q.multi, descs: Object.keys(descs).length ? descs : undefined }
    })
    items.push({
      at: m.created_at,
      m: {
        id: m.id, role: m.role === 'user' ? 'user' : 'pm', text: m.content, questions: qs?.length ? qs : undefined, draft: m.meta?.draft, created_at: m.created_at,
        files: m.meta?.files?.length ? m.meta.files.map((x) => ({ name: x.name, bytes: x.bytes, omitted: x.omitted })) : undefined,
        urls: m.meta?.urls?.length ? m.meta.urls.map((x) => ({ url: x.url, ok: x.ok, title: x.title, reason: x.reason, truncated: x.truncated })) : undefined,
        images: m.meta?.images?.length ? m.meta.images.map((x) => ({ name: x.name, omitted: x.omitted, url: x.url ? (/^https?:|^data:/.test(x.url) ? x.url : x.url) : undefined })) : undefined,
      },
    })
  }
  for (const r of refs) {
    const label = LABEL[r.type]
    if (!label) continue // design_spec 不單獨顯示
    items.push({
      at: r.created_at,
      m: { id: `art_${r.type}_${r.version}`, role: 'agent', agent: CARD_AGENT[r.type], text: '', created_at: r.created_at, artifact: { kind: r.type as ArtifactKind, label, version: r.version } },
    })
  }
  for (const c of cps) {
    items.push({ at: c.created_at ?? '', m: { id: `cpm_${c.id}`, role: 'pm', text: '', checkpoint_id: c.id, created_at: c.created_at ?? '' } })
  }
  items.sort((a, b) => a.at.localeCompare(b.at))
  p.messages = items.map((i) => i.m)
  return p
}

