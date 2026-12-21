# demo 後端映像（migrate、api、worker 共用）。build context 是 repo 根目錄（見 docker-compose.yml）。
FROM python:3.12-slim
WORKDIR /app
COPY backend/pyproject.toml ./
COPY backend/src ./src
# INSTALL_LLM=1 才裝 LiteLLM（model.client=litellm 時需要）；預設用替身，映像較小
ARG INSTALL_LLM=0
RUN pip install --no-cache-dir -e . && if [ "$INSTALL_LLM" = "1" ]; then pip install --no-cache-dir "litellm>=1.50"; fi
COPY backend/alembic.ini ./
COPY backend/migrations ./migrations
COPY backend/seed ./seed
COPY backend/scripts ./scripts
COPY configs ./configs
ENV INSIGHTDOCK_CONFIGS=/app/configs \
    INSIGHTDOCK_SEED=/app/seed \
    PYTHONUNBUFFERED=1
CMD ["uvicorn", "insightdock.main:app", "--host", "0.0.0.0", "--port", "8000"]
