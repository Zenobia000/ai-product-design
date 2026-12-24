import { flow, globalFlow, linkTexts, nameFlow, navFlow, railFlow, workbench, workbenchNav } from './flow'

// 依元件名稱判斷哪些是按鈕
const buttonNames = [
  /(Button|Button Hero|Button Disabled|Link|Toggle|Tab|Select|Option|Back)$/,
  /^(Nav (?!Label)|Segment |Entry [01]|Symptom Chip|Add To Plan)/,
  /(File|Upload|Handoff|Prompt|Context|Source) Chip$/,
  /(Filter|Persona|Session|Clip|Continue) Pill$/,
]

export type Result = { to: string } | { missing: string } | null

export function resolve(el: Element, screenId: string): Result {
  const name = (el as HTMLElement).dataset.name ?? ''
  const text = el.textContent?.trim() ?? ''
  const isWorkbench = workbench.includes(screenId)
  const to =
    flow[screenId]?.[text] ??
    (el.closest('[data-name="Project Nav"]') ? (isWorkbench ? workbenchNav : navFlow)[text] : undefined) ??
    (el.closest('[data-name="Stage Rail"]') ? (isWorkbench ? workbenchNav : navFlow)[railFlow[text]] : undefined) ??
    nameFlow[name] ??
    globalFlow[text]
  if (to && to !== screenId) return { to }
  const isButton = !/^(View|Map) Toggle$/.test(name) && buttonNames.some((re) => re.test(name))
  if (isButton || linkTexts.includes(text)) return { missing: text || name.replace(/ (Button|Toggle)$/, '') }
  return null
}
