/** 頁首的示範帳號選單（docs/12_frontend_architecture.md §4）。帳號清單來自 GET /demo/accounts。 */
import { useQuery } from "@tanstack/react-query";
import { api } from "../api/client";
import type { DemoAccount } from "../api/manual";
import { useAccount } from "./AccountProvider";
import styles from "./AppShell.module.css";

export function useDemoAccounts() {
  return useQuery({
    queryKey: ["demo-accounts"],
    queryFn: async () => {
      const { data } = await api.GET("/demo/accounts");
      return ((data as { accounts?: DemoAccount[] } | undefined)?.accounts ?? []) as DemoAccount[];
    },
    staleTime: Infinity,
  });
}

export function AccountSwitcher() {
  const { account, switchAccount } = useAccount();
  const { data: accounts, isError } = useDemoAccounts();
  // 清單還沒回來時至少列出目前帳號，選單不會空白
  const options = accounts?.length ? accounts : [{ user_id: account, projects: [] }];

  return (
    <div className={styles.account}>
      <span className="tag" aria-hidden="true">示範帳號</span>
      <label htmlFor="demo-account">
        <span className="sr-only">示範帳號（不是正式登入）</span>
        <select
          id="demo-account"
          className={styles.accountSelect}
          value={account}
          onChange={(e) => switchAccount(e.target.value)}
        >
          {options.map((a) => (
            <option key={a.user_id} value={a.user_id}>
              {a.user_id}
              {a.projects.length ? `（${a.projects.join("、")}）` : ""}
            </option>
          ))}
        </select>
      </label>
      {isError && <span className="errtxt">帳號清單載入失敗</span>}
    </div>
  );
}
