param([string]$PythonPath="", [switch]$Headless, [switch]$Offline, [string]$Wheelhouse="")
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
function Check-Exit { if ($LASTEXITCODE -ne 0) { throw "Command failed: $LASTEXITCODE" } }
$venv = if ($env:AETHERQUANTUM_VENV) { $env:AETHERQUANTUM_VENV } else { ".venv" }
if (-not (Test-Path $venv)) {
    if ($PythonPath) {
        & $PythonPath -c 'import sys; assert sys.version_info[:2] in ((3,11),(3,12))'; Check-Exit
        & $PythonPath -m venv $venv; Check-Exit
    } else {
        & py -3.12 -c 'import sys' 2>$null
        if ($LASTEXITCODE -eq 0) { & py -3.12 -m venv $venv; Check-Exit }
        else { & py -3.11 -m venv $venv; Check-Exit }
    }
}
$vp = Join-Path $venv "Scripts\python.exe"
& $vp -c 'import sys; assert sys.version_info[:2] in ((3,11),(3,12)), "Existing venv has incompatible Python"'; Check-Exit
$extra = if ($Headless) { "" } else { "[studio,video]" }
if ($Offline) {
    if (-not $Wheelhouse) { throw "Provide -Wheelhouse" }
    & $vp scripts/verify_wheelhouse.py $Wheelhouse; Check-Exit
    & $vp scripts/check_wheelhouse_profile.py $Wheelhouse ([int][bool]$Headless); Check-Exit
    & $vp -m pip install --no-index --find-links $Wheelhouse --require-hashes -r (Join-Path $Wheelhouse "requirements.lock"); Check-Exit
} else { & $vp -m pip install ".$extra"; Check-Exit }
& $vp -m pip check; Check-Exit
& $vp -m aetherquantum doctor --json; Check-Exit
Write-Host "Start with .\.venv\Scripts\python.exe -m aetherquantum studio"
