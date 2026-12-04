$ErrorActionPreference="Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
& .\.venv\Scripts\python.exe scripts/smoke.py @args
exit $LASTEXITCODE
