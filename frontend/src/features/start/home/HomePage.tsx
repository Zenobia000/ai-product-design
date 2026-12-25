/** P01 佔位：正式版下一段移植。 */
import { PRODUCT_NAME } from "../../../shared/ui/brand";
import { LinkButton } from "../../../shared/ui/Button";

export function HomePage() {
  return (
    <main style={{ maxWidth: "var(--pv-start-stage-w)", margin: "0 auto", padding: "var(--pv-space-44)", display: "grid", gap: "var(--pv-space-16)" }}>
      <h1>{PRODUCT_NAME}</h1>
      <p>示範版請勿輸入真實個資。</p>
      <div style={{ display: "flex", gap: "var(--pv-space-12)" }}>
        <LinkButton to="/projects" variant="primary">全部專案</LinkButton>
        <LinkButton to="/upload">1→100 做測試</LinkButton>
      </div>
    </main>
  );
}
