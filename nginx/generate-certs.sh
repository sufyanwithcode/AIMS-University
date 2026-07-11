#!/usr/bin/env bash
# Generate a self-signed TLS certificate for LOCAL development only.
# For production use Let's Encrypt / certbot (see docs/DEPLOYMENT.md).
set -euo pipefail

CERT_DIR="$(cd "$(dirname "$0")" && pwd)/certs"
mkdir -p "$CERT_DIR"

openssl req -x509 -nodes -newkey rsa:2048 \
  -keyout "$CERT_DIR/aims.key" \
  -out    "$CERT_DIR/aims.crt" \
  -days 365 \
  -subj "/C=PK/ST=Sindh/L=Karachi/O=AIMS University/CN=aims.local" \
  -addext "subjectAltName=DNS:aims.local,DNS:localhost,IP:127.0.0.1"

echo "✅ Self-signed certificate created in $CERT_DIR"
echo "   Add '127.0.0.1 aims.local' to /etc/hosts to use https://aims.local"
