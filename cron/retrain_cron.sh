#!/bin/bash
# Cron hebdomadaire — réentraînement du modèle (Linux/macOS)
# Exemple crontab : 0 3 * * 1 /chemin/vers/projet/cron/retrain_cron.sh

set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT_DIR"

if [ -d ".venv" ]; then
  source .venv/bin/activate
fi

python scripts/retrain.py >> logs/retrain.log 2>&1
