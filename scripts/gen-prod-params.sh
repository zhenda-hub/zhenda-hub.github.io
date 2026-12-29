#!/usr/bin/env bash
# 从环境变量生成生产配置 config/production/params.toml（Cloudflare Pages 构建用）
# 本地已有真实配置的话不要跑，会覆盖。
set -euo pipefail
cd "$(dirname "$0")/.."

: "${FIREBASE_API_KEY:?FIREBASE_API_KEY 未设置}"
: "${FIREBASE_AUTH_DOMAIN:?}"
: "${FIREBASE_PROJECT_ID:?}"
: "${FIREBASE_STORAGE_BUCKET:?}"
: "${FIREBASE_MESSAGING_SENDER_ID:?}"
: "${FIREBASE_APP_ID:?}"

mkdir -p config/production
cat > config/production/params.toml <<EOF
# 由 scripts/gen-prod-params.sh 生成，勿手改
[firebase]
  apiKey = "${FIREBASE_API_KEY}"
  authDomain = "${FIREBASE_AUTH_DOMAIN}"
  projectId = "${FIREBASE_PROJECT_ID}"
  storageBucket = "${FIREBASE_STORAGE_BUCKET}"
  messagingSenderId = "${FIREBASE_MESSAGING_SENDER_ID}"
  appId = "${FIREBASE_APP_ID}"
  measurementId = "${FIREBASE_MEASUREMENT_ID:-}"
EOF
