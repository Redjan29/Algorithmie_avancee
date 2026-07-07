#!/bin/bash
# Réentraînement hebdo — à mettre dans le crontab
# Exemple : 0 3 * * 1 /chemin/vers/projet/cron/retrain_cron.sh

set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT_DIR"

if [ -d ".venv" ]; then
  source .venv/bin/activate
fi

mkdir -p logs
python scripts/retrain.py >> logs/retrain.log 2>&1

echo "[$(date '+%Y-%m-%d %H:%M:%S')] Réentraînement terminé" >> logs/retrain.log
