# demo 後端映像（api 與 worker 共用）。尚未在 Docker 上實際建置（開發機未安裝 Docker）。
FROM python:3.12-slim
WORKDIR /app
COPY backend/pyproject.toml ./
COPY backend/src ./src
COPY configs /app/configs
RUN pip install --no-cache-dir -e .
ENV INSIGHTDOCK_CONFIGS=/app/configs
CMD ["uvicorn", "insightdock.main:app", "--host", "0.0.0.0", "--port", "8000"]
