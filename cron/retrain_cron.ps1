# Cron hebdomadaire — réentraînement du modèle (Windows Task Scheduler)
# Exemple : lundi à 03h00
# Action : python scripts\retrain.py
# Démarrer dans : racine du projet

$ProjectDir = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectDir

$venvPython = Join-Path $ProjectDir ".venv\Scripts\python.exe"
$python = if (Test-Path $venvPython) { $venvPython } else { "python" }

$logDir = Join-Path $ProjectDir "logs"
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$logFile = Join-Path $logDir "retrain.log"

& $python (Join-Path $ProjectDir "scripts\retrain.py") *>> $logFile
