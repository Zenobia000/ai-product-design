/**
 * 設計稿以 1440 寬畫，尺寸都是固定 px：螢幕更寬時整頁等比例放大，字和欄寬維持設計稿的比例。
 * 用 outerWidth 算，瀏覽器自己的縮放（Ctrl＋加減）仍然有效；1440 以下不縮小，交給原本的窄版規則。
 * 用到 vh／vw 的樣式要除以 --pv-zoom，否則會跟著被放大而超出畫面。
 */
export function screenScale(outerWidth: number, innerWidth: number, innerHeight: number): number {
  const scale = Math.min(outerWidth / 1440, innerWidth / 1280, innerHeight / 680, 2);
  return Math.max(1, Math.round(scale * 100) / 100);
}

export function fitScreen(): void {
  const root = document.documentElement;
  const apply = () => {
    const scale = screenScale(window.outerWidth, window.innerWidth, window.innerHeight);
    root.style.setProperty("--pv-zoom", String(scale));
    root.style.setProperty("zoom", String(scale));
  };
  apply();
  window.addEventListener("resize", apply);
}
