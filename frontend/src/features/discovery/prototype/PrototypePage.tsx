/** P11 開發原型。移植自 next/TrialCard.tsx。「送去測試」只換頁，不回覆 trial 關卡（mvp-screens.md）。 */
import { useState } from "react";
import { useNavigate } from "react-router";
import { useQuery } from "@tanstack/react-query";
import { api } from "../../../shared/api/client";
import { projectKey } from "../../../shared/api/queries";
import { Button } from "../../../shared/ui/Button";
import { DecisionCard } from "../../../shared/ui/DecisionCard";
import { TextArea } from "../../../shared/ui/Field";
import { Notice } from "../../../shared/ui/Notice";
import { FileBar, PrototypeFrame, VersionSelect } from "../../../shared/ui/Prototype";
import { EmptyState } from "../../../shared/ui/States";
import { DiscoveryShell } from "../DiscoveryShell";
import { pendingOf, useDecide } from "../data";
import type { Checkpoint, Project, TrialNotes } from "../types";
import s from "./PrototypePage.module.css";

type Control = { label?: string; page?: string };

function Viewer({ p }: { p: Project }) {
  const builds = p.poc_builds;
  const [picked, setPicked] = useState<number>();
  const [reload, setReload] = useState(0);
  const build = builds.find((b) => b.version === picked) ?? builds.at(-1);
  const controls = useQuery({
    queryKey: [...projectKey(p.id), "controls", build?.version],
    queryFn: () => api<{ available: boolean; controls: Control[] }>(`/projects/${p.id}/poc/controls?version=${build!.version}`),
    enabled: Boolean(build),
  });
  if (!build) return <EmptyState title="原型還沒做好">選好設計方案後，開發大師（AI）會做成可以點的原型。</EmptyState>;
  const gate = pendingOf(p, "trial");
  const notes = (gate?.context as { trial_notes?: TrialNotes } | undefined)?.trial_notes;
  const unmet = notes?.unmet_criteria ?? [];
  return (
    <>
      <FileBar name={`原型 v${build.version}`} url={build.preview_url} downloadUrl={`/api/projects/${p.id}/poc.html?version=${build.version}`} />
      <div className={s.bar}>
        {builds.length > 1 && <VersionSelect versions={builds.map((b) => b.version!)} value={build.version!} onChange={setPicked} />}
        <Button small onClick={() => setReload((n) => n + 1)}>重新載入</Button>
        <a href={`/api/projects/${p.id}/deliverable.zip`} download>下載交付包</a>
      </div>
      {unmet.length > 0 && (
        <Notice tone="warn" title={`還有 ${unmet.length} 條驗收條件沒過`}>
          <ul>{unmet.map((u) => <li key={u.id}>{u.description}</li>)}</ul>
          <p>仍然可以送去測試。</p>
        </Notice>
      )}
      <PrototypeFrame key={reload} src={build.preview_url} title={`原型 v${build.version} 預覽`} />
      <div className={s.lists}>
        <section aria-label="功能對照">
          <h2>這一版做了什麼</h2>
          <ul>{build.features_implemented.map((f) => <li key={f}>{f}</li>)}</ul>
          {build.known_limitations.length > 0 && <><h3>已知限制</h3><ul>{build.known_limitations.map((f) => <li key={f}>{f}</li>)}</ul></>}
        </section>
        {controls.data?.available && controls.data.controls.length > 0 && (
          <section aria-label="可點的地方">
            <h2>可以點的地方</h2>
            <ul>{controls.data.controls.map((c, i) => <li key={i}>{c.page ? `${c.page}：` : ""}{c.label}</li>)}</ul>
          </section>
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
  return (
    <DecisionCard kind="decide" title="這個原型可以送去測試了嗎？"
      primary={editing
        ? { label: "送出修改", onClick: () => decide.mutate({ checkpointId: checkpoint.id, optionIds: ["revise"], text: text.trim() }), blockedReason: text.trim() ? undefined : "寫下要改什麼" }
        : { label: "送去測試", onClick: () => void navigate(`/projects/${pid}/testing/personas`) }}
      secondary={{ label: editing ? "先不改" : "修改", onClick: () => setEditing(!editing) }}
      busy={decide.isPending} error={decide.isError ? "沒有收到結果，請先重新讀取" : undefined}
    >
      {editing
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
