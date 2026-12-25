// 測試共用的內部 token；都是假的，正式環境由部署設定。
export const TOKENS = { UXT_INTERNAL_TOKEN: "fake-internal-token-for-tests-000001", UXT_BACKEND_TOKEN: "fake-backend-token-for-tests-0000002" };
export const AUTH = { "x-internal-token": TOKENS.UXT_INTERNAL_TOKEN };
