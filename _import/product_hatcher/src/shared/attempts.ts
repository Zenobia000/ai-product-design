// 續跑時，同一位人設的任務會再做一次；同一人設、同一任務以 order 最大的那一筆為準（MVP 契約 §2.5）。
type Attempt = { attemptId: string; personaId: string; taskId: string; order: number };

/** 每位人設 × 每項任務只留最新的一筆，順序不變。 */
export function latestAttempts<T extends Attempt>(attempts: readonly T[]): T[] {
  const latest = new Map<string, T>(), key = (a: Attempt) => `${a.personaId}/${a.taskId}`;
  for (const a of attempts) if (a.order >= (latest.get(key(a))?.order ?? 0)) latest.set(key(a), a);
  return attempts.filter((a) => latest.get(key(a)) === a);
}
