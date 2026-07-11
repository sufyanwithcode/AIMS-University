#!/usr/bin/env bash
# One-command AWS deployment via Terraform.
# Prereqs: awscli configured (`aws configure`) and terraform installed.
set -euo pipefail
cd "$(dirname "$0")/../terraform"

terraform init -input=false
terraform apply -auto-approve

echo ""
echo "✅ AWS deployment complete."
terraform output
echo ""
echo "Note: the instance takes ~2 minutes to pull the image and start."
echo "Destroy everything with:  (cd terraform && terraform destroy)"
