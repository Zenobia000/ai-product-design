/** /testing/* 的 MSW 假資料（線 B）。 */
import { http, HttpResponse, type RequestHandler } from "msw";

export const testingHandlers: RequestHandler[] = [
  http.get("/api/upload-limits", () => HttpResponse.json({ max_bytes: 20 * 1024 * 1024, extensions: [".html", ".zip"] })),
  http.post("/api/projects/upload", () => HttpResponse.json({ id: "demo-upload" }, { status: 201 })),
];
