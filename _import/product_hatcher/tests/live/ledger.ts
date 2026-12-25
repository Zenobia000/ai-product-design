// 跨多次執行的累計花費。每次請求送出前先記下最壞金額，結束後改記實際金額；中途當掉時，那一筆仍以最壞金額計。
// 帳本只有編號、型號、步驟與金額，不含請求內容或金鑰。
import { appendFileSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";

export type Ledger = {
  /** 已花費，加上還沒結算的最壞金額。 */
  spent(): number;
  hold(id: string, worstUsd: number, about: { model: string; label: string }): void;
  settle(id: string, chargedUsd: number): void;
  close(): void;
};
type Line = { id: string; at: string; worstUsd?: number; chargedUsd?: number; model?: string; label?: string };

const alive = (pid: number): boolean => { try { process.kill(pid, 0); return true; } catch (e) { return (e as NodeJS.ErrnoException).code === "EPERM"; } };

/** 同一個資料夾一次只能有一個程式使用，否則兩邊各自檢查上限時會一起超過。 */
function lock(path: string): void {
  for (let again = true; ; again = false) {
    try { writeFileSync(path, String(process.pid), { flag: "wx" }); return; } catch (error) {
      if ((error as NodeJS.ErrnoException).code !== "EEXIST") throw error;
      const owner = Number(readFileSync(path, "utf8"));
      if (!again || !Number.isInteger(owner) || owner < 1 || alive(owner)) throw new Error(`沒有執行：另一個對照測試正在使用帳本（${path}）。確定沒有在執行時，刪除這個檔案再試。`);
      rmSync(path);
    }
  }
}

export function openLedger(dir: string): Ledger {
  mkdirSync(dir, { recursive: true });
  const path = join(dir, "ledger.jsonl"), lockPath = join(dir, "ledger.lock"), amounts = new Map<string, number>();
  lock(lockPath);
  try {
    // 第一次使用：把帳本出現以前的結果算進來。
    if (!existsSync(path)) {
      const old = readdirSync(dir).filter((name) => existsSync(join(dir, name, "result.json"))).map((name): Line => {
        const { chargedUsd } = JSON.parse(readFileSync(join(dir, name, "result.json"), "utf8")) as { chargedUsd?: unknown };
        if (typeof chargedUsd !== "number") throw new Error(`沒有執行：${name} 沒有花費紀錄，無法計算累計。`);
        return { id: name, at: new Date().toISOString(), chargedUsd };
      });
      writeFileSync(path, old.map((line) => `${JSON.stringify(line)}\n`).join(""));
    }
    for (const text of readFileSync(path, "utf8").split("\n").filter(Boolean)) {
      let line: Line | null = null;
      try { line = JSON.parse(text) as Line; } catch { /* 由下面的檢查處理 */ }
      const amount = line?.chargedUsd ?? line?.worstUsd;
      if (!line?.id || typeof amount !== "number" || !(amount >= 0)) throw new Error(`沒有執行：帳本 ${path} 有一行讀不出來，累計花費不可靠。`);
      amounts.set(line.id, amount);
    }
  } catch (error) { rmSync(lockPath, { force: true }); throw error; }
  const add = (line: Line) => { appendFileSync(path, `${JSON.stringify(line)}\n`); amounts.set(line.id, line.chargedUsd ?? line.worstUsd!); };
  return {
    spent: () => [...amounts.values()].reduce((a, b) => a + b, 0),
    hold: (id, worstUsd, { model, label }) => add({ id, at: new Date().toISOString(), worstUsd, model, label }),
    settle: (id, chargedUsd) => add({ id, at: new Date().toISOString(), chargedUsd }),
    close: () => rmSync(lockPath, { force: true }),
  };
}
