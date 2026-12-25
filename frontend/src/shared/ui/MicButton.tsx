/** 瀏覽器內建語音辨識（Web Speech API）。不支援的瀏覽器整顆不顯示。 */
import { useEffect, useRef, useState } from "react";
import { Button } from "./Button";

type Recognition = {
  lang: string;
  continuous: boolean;
  interimResults: boolean;
  onresult: ((e: { resultIndex: number; results: ArrayLike<ArrayLike<{ transcript: string }> & { isFinal: boolean }> }) => void) | null;
  onend: (() => void) | null;
  onerror: ((e: { error?: string }) => void) | null;
  start(): void;
  stop(): void;
  abort(): void;
};

const recognitionClass = (): (new () => Recognition) | undefined => {
  const w = window as unknown as { SpeechRecognition?: new () => Recognition; webkitSpeechRecognition?: new () => Recognition };
  return w.webkitSpeechRecognition ?? w.SpeechRecognition;
};

/** 辨識結果接在原文字後面；中文之間不加空白。 */
export function appendText(base: string, add: string, max?: number): string {
  const text = add.trim();
  if (!text) return base;
  const space = /[A-Za-z0-9]$/.test(base) && /^[A-Za-z0-9]/.test(text) ? " " : "";
  const out = base + space + text;
  return max ? out.slice(0, max) : out;
}

export type SpeechError = "" | "denied" | "unheard";

/** 辨識的狀態與開關；一般按鈕與首頁的圓形麥克風共用。 */
export function useSpeech(onText: (text: string) => void) {
  const [listening, setListening] = useState(false);
  const [error, setError] = useState<SpeechError>("");
  const recognition = useRef<Recognition | null>(null);
  const latest = useRef(onText);
  latest.current = onText;
  useEffect(() => () => recognition.current?.abort(), []);
  const Recognizer = recognitionClass();

  function toggle() {
    if (!Recognizer) return;
    if (recognition.current) return recognition.current.stop();
    const r = new Recognizer();
    r.lang = "zh-TW";
    r.continuous = true;
    r.interimResults = false;
    r.onresult = (e) => {
      for (let i = e.resultIndex; i < e.results.length; i++) {
        const result = e.results[i];
        if (result?.isFinal) latest.current(result[0]!.transcript);
      }
    };
    r.onerror = (e) => setError(e.error === "not-allowed" || e.error === "service-not-allowed" ? "denied" : e.error === "aborted" ? "" : "unheard");
    r.onend = () => { setListening(false); recognition.current = null; };
    setError("");
    recognition.current = r;
    try {
      r.start();
      setListening(true);
    } catch {
      recognition.current = null;
    }
  }
  const stop = () => recognition.current?.stop();

  return { supported: Boolean(Recognizer), listening, error, toggle, stop };
}

const MESSAGE: Record<SpeechError, string> = { "": "", denied: "麥克風權限被拒絕", unheard: "沒有聽清楚，請再試一次" };

export function MicButton({ onText, disabled }: { onText(text: string): void; disabled?: boolean }) {
  const { supported, listening, error, toggle } = useSpeech(onText);
  if (!supported) return null;

  return (
    <>
      <span role="status">{listening ? "正在聽…再按一下停止" : MESSAGE[error]}</span>
      <Button small aria-pressed={listening} title="語音由瀏覽器辨識" blockedReason={disabled} onClick={toggle}>
        {listening ? "停止語音" : "語音輸入"}
      </Button>
    </>
  );
}
