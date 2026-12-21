/** 目前帳號（docs/12_frontend_architecture.md §3.1、§4）。
 *  demo 不做登入：選單選誰，之後每個請求就帶誰的 X-Demo-User。存在 sessionStorage。
 *  切換時清空 TanStack Query 快取並導回 /projects，避免他案資料殘留在畫面上。 */
import { createContext, useCallback, useContext, useMemo, useState, type ReactNode } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import { setApiAccount } from "../api/client";

export const ACCOUNT_STORAGE_KEY = "insightdock.demoAccount";
export const DEFAULT_ACCOUNT = "alice";

interface AccountContextValue {
  account: string;
  switchAccount: (userId: string) => void;
}

const AccountContext = createContext<AccountContextValue | null>(null);

function initialAccount(): string {
  const saved = typeof sessionStorage !== "undefined" ? sessionStorage.getItem(ACCOUNT_STORAGE_KEY) : null;
  const account = saved || DEFAULT_ACCOUNT;
  setApiAccount(account); // 第一個請求送出前就要帶上
  return account;
}

export function AccountProvider({ children }: { children: ReactNode }) {
  const [account, setAccount] = useState(initialAccount);
  const queryClient = useQueryClient();
  const navigate = useNavigate();

  const switchAccount = useCallback(
    (userId: string) => {
      if (userId === account) return;
      sessionStorage.setItem(ACCOUNT_STORAGE_KEY, userId);
      setApiAccount(userId);
      queryClient.clear();
      setAccount(userId);
      navigate("/projects");
    },
    [account, navigate, queryClient],
  );

  const value = useMemo(() => ({ account, switchAccount }), [account, switchAccount]);
  return <AccountContext.Provider value={value}>{children}</AccountContext.Provider>;
}

export function useAccount(): AccountContextValue {
  const ctx = useContext(AccountContext);
  if (!ctx) throw new Error("useAccount 必須在 AccountProvider 內使用");
  return ctx;
}
