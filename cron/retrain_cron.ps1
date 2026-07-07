# Tâche planifiée Windows — réentraînement hebdomadaire
#
# Planificateur de tâches :
#   - Déclencheur : chaque lundi à 03h00
#   - Action : powershell.exe -File "...\cron\retrain_cron.ps1"
#   - Démarrer dans : racine du projet

$ProjectDir = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectDir

$venvPython = Join-Path $ProjectDir ".venv\Scripts\python.exe"
$python = if (Test-Path $venvPython) { $venvPython } else { "python" }

$logDir = Join-Path $ProjectDir "logs"
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$logFile = Join-Path $logDir "retrain.log"

$horodatage = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
Add-Content -Path $logFile -Value "[$horodatage] Début réentraînement"

& $python (Join-Path $ProjectDir "scripts\retrain.py") *>> $logFile

Add-Content -Path $logFile -Value "[$horodatage] Fin réentraînement"
