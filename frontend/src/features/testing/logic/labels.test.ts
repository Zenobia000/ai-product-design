import { expect, test } from 'vitest'
import catalog from './catalog/reason-codes.v1.json'
import strategy from './catalog/persona-strategy.v1.json'
import { actionResult, actionText, elapsedText, groundedLabel, reasonLabel, stopLabel, strategyText } from './labels'

test('八種操作都有白話說明', () => {
  const say = (kind: Parameters<typeof actionText>[0]['kind'], label: string | null = '欄位') => actionText({ kind, target: { label, role: null } })
  expect(['click', 'type_text', 'press_key', 'scroll', 'hover', 'select_option', 'navigate', 'respond_dialog'].map((k) => say(k as 'click')))
    .toEqual(['點擊「欄位」', '在「欄位」輸入文字', '按下鍵盤按鍵', '捲動畫面', '把游標移到「欄位」', '在「欄位」選擇選項', '換頁', '回應對話框'])
  expect(actionText({ kind: 'click', target: null, click: { click_count: 2, point: { x: 10.4, y: 20 } } })).toBe('連點兩下畫面位置（10, 20）')
  expect(say('click', null)).toBe('點擊沒有文字的項目')
})

test('有操作參數就寫出來；敏感內容不顯示', () => {
  const say = (kind: Parameters<typeof actionText>[0]['kind'], input: Parameters<typeof actionText>[0]['input']) =>
    actionText({ kind, target: { label: '欄位', role: null }, input: input! })
  expect(say('type_text', { text: '王小明' })).toBe('在「欄位」輸入「王小明」')
  expect(say('type_text', { text: null, sensitive: true })).toBe('在「欄位」輸入文字（內容已隱藏）')
  expect(say('type_text', { text: '' })).toBe('清空「欄位」')
  expect(say('press_key', { key: 'Enter' })).toBe('按下 Enter 鍵')
  expect(say('scroll', { direction: 'down', amount_px: 600 })).toBe('往下捲 600 px')
  expect(say('select_option', { option_label: '下午' })).toBe('在「欄位」選「下午」')
  expect(say('navigate', { destination: 'back' })).toBe('返回上一頁')
  expect(say('respond_dialog', { response: 'dismiss' })).toBe('在對話框按取消')
})

test('結果照後端給的狀態，不確定就說不確定', () => {
  const result = (x: Partial<Parameters<typeof actionResult>[0]>) =>
    actionResult({ status: 'succeeded', error: null, progress_result: 'indeterminate', ...x })
  expect(result({ progress_result: 'progress' })).toBe('有進展')
  expect(result({ progress_result: 'no_progress' })).toBe('沒有進展')
  expect(result({})).toBe('無法確認是否有進展')
  expect(result({ status: 'failed', progress_result: 'no_progress', error: { code: 'x', message: '找不到元件。' } })).toBe('操作失敗，找不到元件，沒有進展')
  expect(result({ status: 'rejected', progress_result: 'no_progress', error: { code: 'x', message: '遇到停止邊界。' } })).toBe('操作被攔下，遇到停止邊界')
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
