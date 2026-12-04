import json,platform,sys
from pathlib import Path
d=json.loads((Path(sys.argv[1])/"platform.json").read_text(encoding="utf-8"))
expected="headless" if int(sys.argv[2]) else "studio"
if d.get("system")!=platform.system() or d.get("machine")!=platform.machine() or d.get("python")!=list(sys.version_info[:2]) or d.get("profile") not in (expected,"verify" if expected=="studio" else expected):
    raise SystemExit("wheelhouse OS, architecture, Python or installation profile mismatch")
