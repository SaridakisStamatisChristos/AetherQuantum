$ErrorActionPreference="Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
& .\.venv\Scripts\python.exe -m aetherquantum doctor --json @args
exit $LASTEXITCODE
