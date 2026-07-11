#!/usr/bin/env bash
# One-command LOCAL deployment (Docker + Nginx LB + HTTPS + monitoring).
set -euo pipefail
cd "$(dirname "$0")/.."

echo "==> Generating self-signed TLS certificate..."
bash nginx/generate-certs.sh

echo "==> Building and starting the stack..."
docker compose -f docker/docker-compose.yml up -d --build

echo ""
echo "✅ AIMS University is live locally:"
echo "   Portal      : https://localhost        (accept the self-signed cert)"
echo "   Prometheus  : http://localhost:9090"
echo "   Grafana     : http://localhost:3000     (admin / admin)"
echo ""
echo "   Stop with:  docker compose -f docker/docker-compose.yml down"
