// 同一個資料夾只允許一個產品程序。
import { join } from "node:path";
import { DatabaseSync } from "node:sqlite";

export class StorageLockedError extends Error {
  constructor() { super("資料夾正由另一個本工具程序使用"); this.name = "StorageLockedError"; }
}

const SQLITE_BUSY = 5;
/** 使用中的鎖。沒有人參照的連線會被回收並放開鎖，所以由這裡留著。 */
const held = new Set<DatabaseSync>();

/**
 * 用資料夾內 .lock 檔的 SQLite 獨佔交易當鎖；檔案一直是空的，不存任何資料。
 * 鎖由作業系統持有，程序不論怎麼結束都會放開，因此留下的 .lock 檔不會擋住下一次啟動，也不必猜 PID 是否還活著。
 * Windows 與 Linux 相同；兩個容器掛載同一個資料夾時也擋得住（具名管道與 socket 只在同一個容器內有效）。
 */
export async function lockFolder(realDir: string): Promise<() => Promise<void>> {
  const lock = new DatabaseSync(join(realDir, ".lock"), { timeout: 0 });
  try { lock.exec("PRAGMA journal_mode = MEMORY; BEGIN EXCLUSIVE"); } catch (error) {
    lock.close();
    if ((error as { errcode?: number }).errcode === SQLITE_BUSY) throw new StorageLockedError();
    throw error;
  }
  held.add(lock);
  return async () => { if (held.delete(lock)) lock.close(); };
}
