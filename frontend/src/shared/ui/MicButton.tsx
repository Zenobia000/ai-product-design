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

export function MicButton({ onText, disabled }: { onText(text: string): void; disabled?: boolean }) {
  const [listening, setListening] = useState(false);
  const [error, setError] = useState("");
  const recognition = useRef<Recognition | null>(null);
  const latest = useRef(onText);
  latest.current = onText;
  useEffect(() => () => recognition.current?.abort(), []);
  const Recognizer = recognitionClass();
  if (!Recognizer) return null;

  function toggle() {
    if (recognition.current) return recognition.current.stop();
    const r = new Recognizer!();
    r.lang = "zh-TW";
    r.continuous = true;
    r.interimResults = false;
    r.onresult = (e) => {
      for (let i = e.resultIndex; i < e.results.length; i++) {
        const result = e.results[i];
        if (result?.isFinal) latest.current(result[0]!.transcript);
      }
    };
    r.onerror = (e) => setError(e.error === "not-allowed" || e.error === "service-not-allowed" ? "麥克風權限被拒絕" : e.error === "aborted" ? "" : "沒有聽清楚，請再試一次");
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

  return (
    <>
      <span role="status">{listening ? "正在聽…再按一下停止" : error}</span>
      <Button small aria-pressed={listening} title="語音由瀏覽器辨識" blockedReason={disabled} onClick={toggle}>
        {listening ? "停止語音" : "語音輸入"}
      </Button>
    </>
  );
}
