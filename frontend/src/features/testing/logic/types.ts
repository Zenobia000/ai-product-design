// 內測報告的型別，直接取自 openapi 產生的契約。
import type { Schemas } from '../../../shared/api/types'

export type Report = Schemas['Report']
export type Action = Schemas['Action']
export type Issue = Schemas['Issue']
export type ScreenGroup = Schemas['ScreenGroup']
export type Point = Schemas['Point']
export type Severity = Issue['severity']
export type Outcome = NonNullable<Schemas['AttemptResult']['outcome']>
