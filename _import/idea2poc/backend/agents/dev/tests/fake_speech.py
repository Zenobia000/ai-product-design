"""測試頁用的假 speechSynthesis：無頭瀏覽器唸不出聲音（synthesis-failed），測試要看的是頁面怎麼反應。只給測試用。"""
import json

_JS = """(() => {
  const mode = %s
  const voice = { name: 'fake zh-TW', lang: 'zh-TW', default: true, localService: true, voiceURI: 'fake' }
  const fire = (u, name, extra) => setTimeout(() => u['on' + name] && u['on' + name]({ type: name, utterance: u, ...extra }), 20)
  Object.defineProperty(window, 'speechSynthesis', { configurable: true, value: {
    getVoices: () => (mode === 'no_voice' ? [] : [voice]),
    speak(u) { if (mode === 'fail') return fire(u, 'error', { error: 'synthesis-failed' }); fire(u, 'start'); fire(u, 'end') },
    cancel() {}, pause() {}, resume() {}, addEventListener() {}, removeEventListener() {},
  } })
  window.SpeechSynthesisUtterance = class { constructor(text) { this.text = text } }
  // 頁面在自動化瀏覽器裡不檢查有沒有中文語音；要測「沒有語音」就得像一般瀏覽器
  if (mode === 'no_voice') Object.defineProperty(Navigator.prototype, 'webdriver', { configurable: true, get: () => false })
})();"""


def speech(mode: str = "ok") -> str:
    """ok＝唸得出來；fail＝朗讀失敗；no_voice＝這台裝置沒有中文語音。"""
    assert mode in ("ok", "fail", "no_voice")
    return _JS % json.dumps(mode)
