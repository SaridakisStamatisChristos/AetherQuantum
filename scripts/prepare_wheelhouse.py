"""Run in the target OS/Python environment to acquire and hash wheels."""
import hashlib,json,subprocess,sys
from pathlib import Path
root=Path(sys.argv[1]);root.mkdir(parents=True,exist_ok=False)
subprocess.run([sys.executable,"-m","pip","wheel",".[studio,video]","--wheel-dir",str(root)],check=True)
manifest={}
for p in root.glob("*.whl"):
    with p.open("rb") as f:manifest[p.name]=hashlib.file_digest(f,"sha256").hexdigest()
(root/"sha256.json").write_text(json.dumps(manifest,indent=2,sort_keys=True),encoding="utf-8")
