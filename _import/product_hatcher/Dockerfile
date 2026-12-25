# 1→100 的瀏覽器執行器（tester）。
#   測試：docker build --target test -t tester-test . && docker run --rm --shm-size=1g tester-test npm run test:code
#   執行：docker build -t tester .（容器內要設定 UXT_HOST 與 UXT_ALLOWED_HOSTS，見 docs/architecture/api-and-events.md）
FROM node:26.15.1-bookworm-slim@sha256:91800df00693b328158b9ed5ed77eb28d63afdba500fed37789eed57dc17e214 AS base
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright
# 不用 /app、/data 這種名稱：匯出前會檢查內容有沒有本機路徑，受測網站剛好有同名網址時會被誤擋。
WORKDIR /opt/tester
# tini：瀏覽器的子程序會改由 1 號程序接手，要有人回收。
# fonts-noto-cjk：沒有中文字型時，截圖裡的中文會變成方框，AI 就看不懂畫面。
RUN apt-get update \
 && apt-get install -y --no-install-recommends tini fonts-noto-cjk \
 && rm -rf /var/lib/apt/lists/*
COPY package.json package-lock.json ./
RUN npm ci --omit=dev --no-audit --no-fund \
 && npx playwright install --with-deps --no-shell chromium \
 && rm -rf /var/lib/apt/lists/*

FROM base AS test
RUN npm ci --no-audit --no-fund
COPY contracts/package.json contracts/package-lock.json contracts/
RUN npm --prefix contracts ci --no-audit --no-fund
COPY --chown=node:node . .
# 離線報告的測試與匯出功能都要用到 dist；vitest 會在 node_modules 寫暫存檔。
RUN npm run build && rm -rf node_modules/.vite* && chown -R node:node dist && chown node:node . node_modules
USER node
ENTRYPOINT ["tini", "--"]
CMD ["npm", "run", "test:code"]

FROM base AS runtime
ENV NODE_ENV=production UXT_DATA_DIR=/var/lib/tester/data UXT_SECRETS_DIR=/var/lib/tester/secrets
COPY contracts contracts
COPY prompts prompts
COPY src src
COPY --from=test /opt/tester/dist dist
RUN mkdir -p "$UXT_DATA_DIR" "$UXT_SECRETS_DIR" && chown -R node:node /var/lib/tester
USER node
VOLUME ["/var/lib/tester/data"]
EXPOSE 4310
ENTRYPOINT ["tini", "--"]
CMD ["node", "src/server/main.ts"]
