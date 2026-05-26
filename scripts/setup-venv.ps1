# Creates or recreates .venv safely on Windows.
# Run from project root: .\scripts\setup-venv.ps1

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$VenvPath = Join-Path $ProjectRoot ".venv"
$PythonExe = Join-Path $VenvPath "Scripts\python.exe"

Set-Location $ProjectRoot

function Stop-ProjectPython {
    Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
        Where-Object {
            $_.CommandLine -like "*$ProjectRoot*" -or
            $_.ExecutablePath -like "*$ProjectRoot*"
        } |
        ForEach-Object {
            Write-Host "Stopping PID $($_.ProcessId) ..."
            Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue
        }
    Start-Sleep -Seconds 1
}

if (Test-Path $PythonExe) {
    Write-Host ".venv already exists. Activating is enough:"
    Write-Host "  .\.venv\Scripts\Activate.ps1"
    Write-Host "  pip install -r requirements.txt"
    exit 0
}

if (Test-Path $VenvPath) {
    Write-Host "Broken or locked .venv detected. Stopping processes and removing..."
    Stop-ProjectPython
    Remove-Item -Recurse -Force $VenvPath
}

Write-Host "Creating virtual environment..."
python -m venv $VenvPath
if ($LASTEXITCODE -ne 0) {
    Write-Error @"
Failed to create .venv.
Common causes on Windows:
  1) runserver or another Python process still uses .venv — stop it first
  2) terminal has .venv activated while recreating — run: deactivate
  3) antivirus locks python.exe — retry or exclude project folder

Manual fix:
  Get-Process python | Stop-Process -Force
  Remove-Item -Recurse -Force .venv
  python -m venv .venv
"@
}

Write-Host "Done. Next:"
Write-Host "  .\.venv\Scripts\Activate.ps1"
Write-Host "  pip install -r requirements.txt"
