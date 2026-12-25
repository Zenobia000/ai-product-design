/** P10 設計方案。移植自 next/steps/Step8Styles.tsx、StyleCard.tsx。數值與截圖後端沒給就不列。 */
import { useState } from "react";
import { usePicks } from "../Regenerate";
import { DecisionCard } from "../../../shared/ui/DecisionCard";
import { Choice, TextArea } from "../../../shared/ui/Field";
import { EmptyState } from "../../../shared/ui/States";
import { Tag } from "../../../shared/ui/Tag";
import { DiscoveryShell } from "../DiscoveryShell";
import { writeError, decidedOf, pendingOf, useDecide } from "../data";
import type { Checkpoint } from "../types";
import s from "./StylePage.module.css";

type Preview = {
  screens?: { name: string; image_url: string }[];
  metrics?: { body_px?: number; contrast?: number };
  error?: string | null;
};
const previewsOf = (cp: Checkpoint) => (cp.context as { style_previews?: Record<string, Preview> } | undefined)?.style_previews ?? {};
const letter = (i: number) => String.fromCharCode(65 + i);

function Proposals({ checkpoint }: { checkpoint: Checkpoint }) {
  const previews = previewsOf(checkpoint);
  const chosen = checkpoint.user_decision?.option_ids[0];
  return (
    <div className={s.grid}>
      {checkpoint.options.map((o, i) => {
        const preview = previews[o.id];
        const tokens = (o.preview ?? {}) as Record<string, unknown>;
        return (
          <section key={o.id} className={s.card} aria-label={`提案 ${letter(i)} ${o.label}`}>
            <h2>{letter(i)}　{o.label}</h2>
            <p>{o.recommended && <Tag tone="ai">AI 建議</Tag>}{chosen === o.id && <Tag tone="ok">已選</Tag>}</p>
            {o.description && <p>{o.description}</p>}
            <div className={s.swatches} aria-hidden>
              {["bg", "primary", "ink", "accent"].map((k) => (typeof tokens[k] === "string" ? <i key={k} style={{ background: tokens[k] as string }} /> : null))}
            </div>
            {/* 沒開預覽時後端整份不給；有給但沒截到才算沒產生 */}
            {preview && (
              <div className={s.shots}>
                {preview.screens?.length && !preview.error
                  ? preview.screens.slice(0, 3).map((shot) => <img key={shot.name} src={shot.image_url} alt={`提案 ${letter(i)}：${shot.name}`} />)
                  : <p className={s.noshot}>預覽圖沒有產生</p>}
              </div>
            )}
            <dl>
              {preview?.metrics?.body_px !== undefined && <div><dt>內文字級</dt><dd>{preview.metrics.body_px} px</dd></div>}
              {preview?.metrics?.contrast !== undefined && <div><dt>文字對比</dt><dd>{preview.metrics.contrast}:1</dd></div>}
            </dl>
          </section>
        );
      })}
    </div>
  );
}

type Draft = { chosenFor: ReturnType<typeof usePicks>; note: string; setNote(v: string): void };

function Pick({ pid, checkpoint, draft }: { pid: string; checkpoint: Checkpoint; draft: Draft }) {
  const decide = useDecide(pid);
  const [chosen, setChosen] = draft.chosenFor(checkpoint);
  const { note, setNote } = draft;
  return (
    <DecisionCard kind="decide" title="用哪個視覺提案做原型？"
      primary={{
        label: "做成原型",
        onClick: () => decide.mutate({ checkpointId: checkpoint.id, optionIds: chosen, ...(note.trim() && { text: note.trim() }) }),
        blockedReason: chosen.length ? undefined : "先選一個提案",
      }}
      busy={decide.isPending} error={decide.isError ? writeError(decide.error) : undefined}
    >
      <Choice legend="提案" value={chosen} onChange={setChosen} options={checkpoint.options.map((o, i) => ({ value: o.id, label: `${letter(i)} ${o.label}` }))} />
      {checkpoint.allow_text && <TextArea label="選好後要微調什麼？（選填）" hint="例如：字再大一點、主色換成藍色。只調整你選的風格，不會重出三個提案" rows={2} value={note} onChange={(e) => setNote(e.target.value)} />}
    </DecisionCard>
  );
}

export function StylePage() {
  const chosenFor = usePicks();
  const [note, setNote] = useState("");
  return (
    <DiscoveryShell title="設計方案" checkpointKind="select_style" artifacts={["design_spec"]}
      card={(p) => {
        const gate = pendingOf(p, "select_style");
        return gate && <Pick key={gate.id} pid={p.id} checkpoint={gate} draft={{ chosenFor, note, setNote }} />;
      }}
    >
      {(p) => {
        // 重做中舊關卡已標 superseded：上一次的提案照樣顯示（只能看）
        const gate = p.regenerating?.kind === "select_style"
          ? p.checkpoints.filter((c) => c.kind === "select_style").at(-1)
          : pendingOf(p, "select_style") ?? decidedOf(p, "select_style");
        return gate ? <Proposals checkpoint={gate} /> : <EmptyState title="還沒有視覺提案">概念書定案後，設計大師（AI）會在這裡放提案。</EmptyState>;
      }}
    </DiscoveryShell>
  );
}
