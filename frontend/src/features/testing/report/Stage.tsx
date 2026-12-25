/** 舞台：一張畫面，上面疊卡點圈或點擊 ×。截圖比例與座標都取畫面的 viewport。 */
import { useState } from "react";
import { clicksOf, toPercent } from "../logic/chart";
import { actionText } from "../logic/labels";
import type { Action, ScreenGroup } from "../logic/types";
import s from "./ReportPage.module.css";

export type Spot = { number: number; issueId: string; title: string; point: { x: number; y: number }; personas: number };
type Props = {
  group: ScreenGroup;
  name: string;
  image: string | undefined;
  view: "stuck" | "clicks";
  spots: Spot[];
  actions: Action[];
  persona: string | undefined;
  personaName(id: string): string;
  selected: string | undefined;
  /** 圈的說明；整份報告沒有任何圈時換成別的話或不寫。 */
  legend: string | null;
  onSelect(issueId: string): void;
};

export function Stage({ group, name, image, view, spots, actions, persona, personaName, selected, legend, onSelect }: Props) {
  const [broken, setBroken] = useState<string>();
  const { viewport } = group;
  const clicks = clicksOf(group, actions, persona);
  return (
    <figure className={s.figure} data-phone={viewport.width < 768 || undefined}
      style={{ maxWidth: viewport.width < 768 ? Math.round((640 * viewport.width) / viewport.height) : undefined }}>
      <div className={s.screen} style={{ aspectRatio: `${viewport.width} / ${viewport.height}` }}>
        {!image || broken === image
          ? <p className={s.missing}>這張畫面讀不到</p>
          : <img src={image} alt={`${name} 的截圖`} onError={() => setBroken(image)} />}
        {view === "stuck" && spots.map((spot) => (
          <button key={`${spot.issueId}-${spot.point.x}-${spot.point.y}`} type="button" className={s.spot}
            style={{ ...toPercent(spot.point, viewport), width: 28 + spot.personas * 8, height: 28 + spot.personas * 8 }}
            aria-pressed={selected === spot.issueId} aria-label={`問題 ${spot.number}：${spot.title}，${spot.personas} 位人設卡住`}
            onClick={() => onSelect(spot.issueId)}>
            <span>{spot.number}</span>
          </button>
        ))}
        {view === "clicks" && (
          <>
            <div className={s.veil} aria-hidden="true" />
            {clicks.map((a) => <span key={a.action_id} className={s.cross} style={toPercent(a.click!.point, viewport)} aria-hidden="true">×</span>)}
          </>
        )}
      </div>
      {(view === "clicks" || legend) && <figcaption>{view === "stuck" ? legend : "每個 × 是一次實際送出的點擊，不代表真人會看哪裡。"}</figcaption>}
      {view === "clicks" && (
        <details>
          <summary>這個畫面的點擊（{clicks.length} 次）</summary>
          <ul>{clicks.map((a) => <li key={a.action_id}>{personaName(a.persona_id)}：{actionText(a)}</li>)}</ul>
        </details>
      )}
    </figure>
  );
}
