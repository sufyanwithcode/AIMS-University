#!/usr/bin/env bash
# Initialise git and push this project to your GitHub repository.
# Repo: https://github.com/sufyanwithcode/aims-university-devops
set -euo pipefail
cd "$(dirname "$0")/.."

REMOTE="https://github.com/sufyanwithcode/aims-university-devops.git"

if [ ! -d .git ]; then
  git init
  git branch -M main
fi

git add .
git commit -m "AIMS University — full DevOps deployment" || echo "Nothing new to commit."

if git remote | grep -q origin; then
  git remote set-url origin "$REMOTE"
else
  git remote add origin "$REMOTE"
fi

echo "==> Pushing to $REMOTE"
echo "    (GitHub will ask for your username and a Personal Access Token as the password)"
git push -u origin main
