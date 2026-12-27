# Easy installer for GLOBAL AI AUTOMATION (Windows PowerShell).
# Usage: powershell -ExecutionPolicy Bypass -File install.ps1 [-DryRun] [-App]
param([switch]$DryRun, [switch]$App)
$ErrorActionPreference = "Stop"
$py = Get-Command py -ErrorAction SilentlyContinue
if ($py) { $exe = "py"; $pre = @("-3") } else {
  $py = Get-Command python -ErrorAction SilentlyContinue
  if (-not $py) {
    Write-Host "Python 3.10+ not found. Install it from https://www.python.org/downloads/ and run again."
    exit 1
  }
  $exe = "python"; $pre = @()
}
& $exe @pre -c "import sys; raise SystemExit(0 if sys.version_info >= (3,10) else 1)"
if ($LASTEXITCODE -ne 0) { Write-Host "Python 3.10+ is required."; exit 1 }
Write-Host "Installing ai-automation-toolkit for the current user (no admin needed)..."
if ($DryRun) {
  Write-Host "DRY RUN: $exe $($pre -join ' ') -m pip install --user --upgrade ai-automation-toolkit"
  Write-Host "DRY RUN: $exe $($pre -join ' ') -m automation_cli doctor"
  exit 0
}
& $exe @pre -m pip install --user --upgrade ai-automation-toolkit
& $exe @pre -m automation_cli doctor
Write-Host "Done. Start:  automation-toolkit app"
if ($App) { & $exe @pre -m automation_cli app }
