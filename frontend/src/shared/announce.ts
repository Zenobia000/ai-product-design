/** 全站 live region 播報（AppShell 提供）。放在 shared，避免 features 反向 import app。 */
import { createContext, useContext } from "react";

export interface AnnounceContextValue {
  announce: (message: string) => void;
}
export const AnnounceContext = createContext<AnnounceContextValue>({ announce: () => {} });
export const useAnnounce = () => useContext(AnnounceContext);
