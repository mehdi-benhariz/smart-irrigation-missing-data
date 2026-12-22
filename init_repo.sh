#!/usr/bin/env bash
# Run from Terminal (Full Disk Access) — OpenMausBot shell cannot init git under ~/Documents.
set -euo pipefail
cd "$(dirname "$0")"
git init -b main
git add .
git commit -m "Initial reproducible smart irrigation missing-data experiments"
echo "Local repo ready. Link remote: git remote add origin https://github.com/mehdi-benhariz/smart-irrigation-missing-data.git"