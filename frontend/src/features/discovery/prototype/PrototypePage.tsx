/** P11 開發原型。移植自 next/TrialCard.tsx。「送去測試」只換頁，不回覆 trial 關卡（mvp-screens.md）。 */
import { useState } from "react";
import { useNavigate } from "react-router";
import { useQuery } from "@tanstack/react-query";
import { api } from "../../../shared/api/client";
import { projectKey, useFlow, useProject } from "../../../shared/api/queries";
import { Button } from "../../../shared/ui/Button";
import { useClosed } from "../../../shared/ui/Closed";
import { DecisionCard } from "../../../shared/ui/DecisionCard";
import { LostFixes } from "../../../shared/ui/LostFixes";
import { TextArea } from "../../../shared/ui/Field";
import { FileBar, PrototypeFrame, VersionSelect } from "../../../shared/ui/Prototype";
import { Notice } from "../../../shared/ui/Notice";
import { EmptyState } from "../../../shared/ui/States";
import { DiscoveryShell } from "../DiscoveryShell";
import { writeError, pendingOf, useDecide } from "../data";
import type { Checkpoint, Project, TrialNotes, UnmetCriterion } from "../types";
import s from "./PrototypePage.module.css";

type Control = { label?: string; page?: string };

/** 同一頁上文字相同的控制項只列一次。 */
const unique = (items: Control[]) => [...new Set(items.map((c) => (c.page ? `${c.page}：` : "") + (c.label ?? "")))];

/** 驗收摘要：一行帶過、展開看條目。「無法判定」不是「沒過」。 */
function Unmet({ items }: { items: UnmetCriterion[] }) {
  const failed = items.filter((u) => u.status === "fail").length;
  const counts = [failed && `${failed} 條沒過`, items.length - failed && `${items.length - failed} 條無法判定`].filter(Boolean).join("、");
  return (
    <details className={s.fold}>
      <summary>驗收：{counts}（仍可送去測試）</summary>
      <ul>{items.map((u) => <li key={u.id}>{u.status === "fail" ? "沒過" : "無法判定"}：{u.description}</li>)}</ul>
    </details>
  );
}

function Viewer({ p }: { p: Project }) {
  const closed = useClosed(p.id);
  const builds = p.poc_builds;
  const [picked, setPicked] = useState<number>();
  const [reload, setReload] = useState(0);
  const ours = useProject(p.id).data?.mode === "0to1"; // 我們產生的原型才能下載檔案
  const flow = useFlow(p.id).data; // hook 一律無條件呼叫：關卡消失時數量不能變
  const gate = pendingOf(p, "trial");
  // 撤回重做後，流程所在的版本不一定是編號最大的那版
  const current = (gate?.context as { poc_version?: number } | undefined)?.poc_version ?? flow?.current_version;
  const build = builds.find((b) => b.version === picked) ?? builds.find((b) => b.version === current) ?? builds.at(-1);
  const controls = useQuery({
    queryKey: [...projectKey(p.id), "controls", build?.version],
    queryFn: () => api<{ available: boolean; controls: Control[] }>(`/projects/${p.id}/poc/controls?version=${build!.version}`),
    enabled: Boolean(build),
  });
  if (!build) return <EmptyState title="原型還沒做好">選好設計方案後，開發大師（AI）會做成可以點的原型。</EmptyState>;
  // 驗收摘要與功能說明只屬於目前版本；看其他版本時不顯示，避免配錯
  const isCurrent = current == null || build.version === current;
  const notes = isCurrent ? (gate?.context as { trial_notes?: TrialNotes } | undefined)?.trial_notes : undefined;
  const stale = new Set((p.artifact_refs ?? []).filter((r) => r.type === "poc_build" && r.stale).map((r) => r.version));
  const mark = (v: number) => (v === current ? "（目前）" : stale.has(v) ? "（已過期）" : "");
  const unmet = notes?.unmet_criteria ?? [];
  const clickable = controls.data?.available ? unique(controls.data.controls) : [];
  return (
    <>
      <FileBar name={`原型 v${build.version}`} url={build.preview_url} downloadUrl={`/api/projects/${p.id}/poc.html?version=${build.version}`} />
      <div className={s.bar}>
        {builds.length > 1 && <VersionSelect versions={builds.map((b) => b.version!)} value={build.version!} onChange={setPicked} describe={mark} />}
        <Button small onClick={() => setReload((n) => n + 1)}>重新載入</Button>
        <a href={`/api/projects/${p.id}/deliverable.zip`} download>下載交付包</a>
      </div>
      {!isCurrent && (
        <Notice tone="warn" title={`你在看 v${build.version}，目前用的是 v${current}`} actions={<Button small onClick={() => setPicked(undefined)}>回到 v{current}</Button>}>
          <p>送去測試和修改都以 v{current} 為準</p>
        </Notice>
      )}
      {/* 放在預覽上方：第一屏就要看得到，使用者才不會不知情就送測 */}
      {isCurrent && <LostFixes version={build.version!} lost={notes?.lost_fixes ?? []} advice={closed ? undefined : "先在下面的原型試一次；問題還在，可以再改一次。"} />}
      {unmet.length > 0 && <Unmet items={unmet} />}
      <PrototypeFrame key={reload} src={build.preview_url} title={`原型 v${build.version} 預覽`} downloads={ours} />
      <div className={s.lists}>
        {/* 不顯示 poc_build.known_limitations：那是給程式比對的內部字串。給使用者的說明在 trial_notes。 */}
        {isCurrent && <section aria-label="功能對照">
          <h2>這一版做了什麼</h2>
          {notes?.audit_note && <p>{notes.audit_note}</p>}
          <ul>{notes?.by_feature?.length
            ? notes.by_feature.map((f) => <li key={f.feature}>{f.feature}：{f.note}</li>)
            : build.features_implemented.map((f) => <li key={f}>{f}</li>)}</ul>
          {(["not_implemented", "simulated"] as const).map((key) => notes?.[key]?.length
            ? <div key={key}>
                <h3>{key === "simulated" ? "模擬的部分" : "還沒做到"}</h3>
                <ul>{notes[key].map((x) => <li key={x.id}>{x.name}{x.detail && `：${x.detail}`}</li>)}</ul>
              </div>
            : null)}
        </section>}
        {clickable.length > 0 && (
          <details className={s.fold}>
            <summary>可以點的地方（{clickable.length} 個）</summary>
            <ul>{clickable.map((text) => <li key={text}>{text}</li>)}</ul>
          </details>
        )}
      </div>
    </>
  );
}

function Trial({ pid, checkpoint }: { pid: string; checkpoint: Checkpoint }) {
  const navigate = useNavigate();
  const decide = useDecide(pid);
  const [editing, setEditing] = useState(false);
  const [text, setText] = useState("");
  const flow = useFlow(pid).data;
  // 有報告可依才換成「依內測報告修改」；只做過人設或直接改過原型，都還能在這裡寫
  const tested = Boolean(flow?.actions?.some((a) => a === "propose" || a === "select_proposal"));
  return (
    <DecisionCard kind="decide" title="這個原型可以送去測試了嗎？"
      primary={editing && !tested
        ? { label: "送出修改", onClick: () => decide.mutate({ checkpointId: checkpoint.id, optionIds: ["revise"], text: text.trim() }), blockedReason: text.trim() ? undefined : "寫下要改什麼" }
        : { label: "送去測試", onClick: () => void navigate(`/projects/${pid}/testing/personas`) }}
      secondary={tested
        ? { label: "依內測報告修改", onClick: () => void navigate(`/projects/${pid}/iteration/proposals`) }
        : { label: editing ? "先不改" : "需要修改", onClick: () => setEditing(!editing) }}
      busy={decide.isPending} error={decide.isError ? writeError(decide.error) : undefined}
    >
      {editing && !tested
        ? <TextArea label="要改什麼？" hint="例如：新增支出那頁要能點" rows={3} value={text} onChange={(e) => setText(e.target.value)} />
        : <p>下一步是 AI 內測：用模擬人設實際操作原型。</p>}
    </DecisionCard>
  );
}

export function PrototypePage() {
  return (
    <DiscoveryShell title="開發原型" checkpointKind="trial" artifacts={["poc_build", "acceptance_report"]}
      card={(p) => {
        const gate = pendingOf(p, "trial");
        return gate && <Trial key={gate.id} pid={p.id} checkpoint={gate} />;
      }}
    >
      {(p) => <Viewer p={p} />}
    </DiscoveryShell>
  );
}
