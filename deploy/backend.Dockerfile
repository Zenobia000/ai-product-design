# backend、預覽伺服器與一次性的 tokens 共用。資料夾位置由 compose.yaml 傳入，這裡不寫。
# 映像固定到版本加 digest；套件照 lock 檔安裝。
ARG NODE_IMAGE=node:26.15.1-bookworm-slim@sha256:91800df00693b328158b9ed5ed77eb28d63afdba500fed37789eed57dc17e214
# 本機已有；Python 3.12.16
ARG PYTHON_IMAGE=python:3.12-slim@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76

FROM ${NODE_IMAGE} AS node
FROM ${PYTHON_IMAGE}
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
# libatomic1：Node 要用，精簡的 Python 映像沒有
COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -s ../lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
 && apt-get update && apt-get install -y --no-install-recommends fonts-noto-cjk libatomic1 && rm -rf /var/lib/apt/lists/*
WORKDIR /srv/app
# 版本取自跑測試用的映像；backend/pyproject.toml 增加相依時要一起更新
COPY deploy/requirements.lock /tmp/requirements.lock
RUN pip install --no-cache-dir --no-deps -r /tmp/requirements.lock && pip check && python -m playwright install --with-deps chromium
# 來源位置（*_DIR）與映像內的位置（*_PATH），值只寫在 compose.yaml 的 x-paths
ARG BACKEND_DIR SHARED_DIR RUNTIME_DIR RUNTIME_PATH TESTER_DIR TESTER_PATH
ENV PYTHONPATH=/srv/app:/srv/app/${RUNTIME_PATH}
COPY ${BACKEND_DIR} backend
COPY ${SHARED_DIR} shared
COPY ${RUNTIME_DIR} ${RUNTIME_PATH}
# 1→100 的契約檔只有執行器那邊一份；少了它內測每一輪都失敗，所以建映像時就確認讀得到
COPY ${TESTER_DIR}/contracts ${TESTER_PATH}/contracts
RUN python -c "from backend.agents.testing import contracts; assert not contracts.missing(), contracts.missing()"
COPY deploy/health.py deploy/tokens.py deploy/start.sh deploy/real_check.py /srv/deploy/
# 原型的建置套件與截圖工具在建映像時裝好，執行時不下載
RUN cd ${RUNTIME_PATH}/screenshot && npm ci --no-audit --no-fund && node node_modules/playwright/cli.js install --with-deps chromium
# 先照 lock 裝好並留下記號，sandbox.ensure_deps() 就不會在執行時 npm install
COPY deploy/template-lock.json ${RUNTIME_PATH}/.deps/package-lock.json
RUN cp ${RUNTIME_PATH}/template/package.json ${RUNTIME_PATH}/.deps/package.json \
 && (cd ${RUNTIME_PATH}/.deps && npm ci --include=dev --no-audit --no-fund) \
 && python -c "import hashlib,pathlib; r=pathlib.Path('${RUNTIME_PATH}'); (r/'.deps/.pkg.sha').write_text(hashlib.sha256((r/'template/package.json').read_bytes()).hexdigest())"
RUN useradd -r -m app && mkdir -p /var/lib/app/data /var/lib/app/versions /var/lib/app/tokens && chown -R app:app /var/lib/app
USER app
CMD ["sh", "/srv/deploy/start.sh"]
