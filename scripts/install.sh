#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
py=""; headless=0; offline=0; wheelhouse=""
while (($#)); do
  case "$1" in
    --python) py="$2"; shift 2;;
    --headless) headless=1; shift;;
    --offline) offline=1; shift;;
    --wheelhouse) wheelhouse="$2"; shift 2;;
    *) echo "Unknown option: $1" >&2; exit 2;;
  esac
done
if [[ -z "$py" ]]; then
  py="$(command -v python3.12 || command -v python3.11 || true)"
fi
if [[ -z "$py" ]]; then echo "Python 3.11 or 3.12 required" >&2; exit 3; fi
"$py" -c 'import sys; assert sys.version_info[:2] in ((3,11),(3,12)), "Python 3.11/3.12 required"'
venv="${AETHERQUANTUM_VENV:-.venv}"
if [[ ! -e "$venv" ]]; then "$py" -m venv "$venv"; fi
vp="$venv/bin/python"
"$vp" -c 'import sys; assert sys.version_info[:2] in ((3,11),(3,12)), "Existing venv has incompatible Python"'
extra="[studio,video]"; [[ "$headless" == 1 ]] && extra=""
if [[ "$offline" == 1 ]]; then
  [[ -n "$wheelhouse" ]] || { echo "Provide --wheelhouse" >&2; exit 2; }
  "$vp" scripts/verify_wheelhouse.py "$wheelhouse"
  "$vp" scripts/check_wheelhouse_profile.py "$wheelhouse" "$headless"
  "$vp" -m pip install --no-index --find-links "$wheelhouse" --require-hashes -r "$wheelhouse/requirements.lock"
else
  "$vp" -m pip install ".$extra"
fi
"$vp" -m pip check
"$vp" -m aetherquantum doctor --json
echo "Start with .venv/bin/python -m aetherquantum studio"
