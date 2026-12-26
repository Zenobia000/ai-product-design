# 靜態檔，以及轉送 /api 與產品預覽。這是唯一對本機開埠的服務。
ARG NODE_IMAGE=node:26.15.1-bookworm-slim@sha256:91800df00693b328158b9ed5ed77eb28d63afdba500fed37789eed57dc17e214
ARG NGINX_IMAGE=nginxinc/nginx-unprivileged:1.30.6-alpine@sha256:f5116ed4606f3eb015dd4a8e28cb9b351476dc0ad4bc6e9f93b19cec130cdf03

FROM ${NODE_IMAGE} AS build
ARG FRONTEND_DIR
WORKDIR /opt/web
COPY ${FRONTEND_DIR}/package.json ${FRONTEND_DIR}/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY ${FRONTEND_DIR} .
RUN npm run build

FROM ${NGINX_IMAGE}
COPY deploy/nginx.conf.template /etc/nginx/templates/default.conf.template
COPY --from=build /opt/web/dist /usr/share/nginx/html
