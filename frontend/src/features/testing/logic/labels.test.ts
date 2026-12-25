import { expect, test } from 'vitest'
import catalog from './catalog/reason-codes.v1.json'
import strategy from './catalog/persona-strategy.v1.json'
import { actionResult, actionText, elapsedText, groundedLabel, reasonLabel, stopLabel, strategyText } from './labels'

test('八種操作都有白話說明；帳號密碼不顯示內容', () => {
  const say = (kind: Parameters<typeof actionText>[0]['kind'], params: Record<string, unknown>, label: string | null = '欄位') =>
    actionText({ kind, params, target: { label }, click: null })
  expect(say('click', { click_count: 2 })).toBe('連點兩下「欄位」')
  expect(say('click', { click_count: 1, requested_point: { x: 10.4, y: 20 } }, null)).toBe('點擊畫面位置（10, 20）')
  expect(say('type_text', { sensitive: false, text: '海邊' })).toBe('在「欄位」輸入「海邊」')
  expect(say('type_text', { sensitive: true, text: null, credential_field: 'password' })).toBe('在「欄位」輸入測試帳號的密碼（內容不保存）')
  expect(say('type_text', { sensitive: false, text: '' })).toBe('清空「欄位」')
  expect(say('press_key', { key: 'Enter' })).toBe('按下 Enter 鍵')
  expect(say('scroll', { direction: 'down', amount_px: 600 })).toBe('往下捲動 600 px')
  expect(say('scroll', { direction: 'down' })).toBe('捲動畫面')
  expect(say('scroll', { amount_px: 600 })).toBe('捲動畫面')
  expect(say('hover', {})).toBe('把游標移到「欄位」')
  expect(say('select_option', { option_label: '甲' })).toBe('在「欄位」選擇「甲」')
  expect(say('navigate', { destination: 'previous_tab' })).toBe('回到上一個分頁')
  expect(say('respond_dialog', { response: 'dismiss' })).toBe('在對話框按下取消')
})

test('結果照後端給的狀態，不確定就說不確定', () => {
  const result = (x: Partial<Parameters<typeof actionResult>[0]>) =>
    actionResult({ status: 'succeeded', error: null, state_changed: null, no_progress_streak: 0, ...x })
  expect(result({ state_changed: true })).toBe('畫面有改變')
  expect(result({ state_changed: false, no_progress_streak: 3 })).toBe('畫面沒有改變，連續 3 次沒有進展')
  expect(result({})).toBe('無法確認畫面是否改變')
  expect(result({ status: 'rejected', state_changed: false, error: { message: '遇到停止邊界。' } })).toBe('操作被攔下，遇到停止邊界')
})

test('原因文字取自契約目錄；不認得的代碼照實說', () => {
  for (const { code, label } of catalog.reasons) expect(reasonLabel(code)).toBe(label)
  for (const { code } of catalog.loopStopReasons) expect(stopLabel(code)).not.toBe('原因不明')
  expect(reasonLabel('nope')).toBe('原因不明')
})

test('策略六個欄位都寫得出來', () => {
  const chosen = Object.fromEntries(strategy.fields.map((f) => [f.field.replace(/[A-Z]/g, (c) => `_${c.toLowerCase()}`), f.options[0]!.value]))
  const text = strategyText(chosen)
  for (const f of strategy.fields) expect(text).toContain(f.options[0]!.label)
})

test('依據只說則數', () => {
  expect(groundedLabel([])).toBe('沒有依據')
  expect(groundedLabel(['a', 'b'])).toBe('有依據 2 則')
})

test('經過時間', () => {
  expect([0, 9_000, 728_000, 3_725_000, -5].map(elapsedText)).toEqual(['0 分 00 秒', '0 分 09 秒', '12 分 08 秒', '1 小時 02 分 05 秒', '0 分 00 秒'])
})
