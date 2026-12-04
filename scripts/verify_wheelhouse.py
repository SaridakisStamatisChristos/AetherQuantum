"""Verify every local wheel before an offline installation."""
import hashlib,json,sys
from pathlib import Path
root=Path(sys.argv[1])
manifest=json.loads((root/"sha256.json").read_text(encoding="utf-8"))
files={p.name for p in root.glob("*.whl")}
if not files or files!=set(manifest):raise SystemExit("wheelhouse inventory mismatch")
for name,expected in manifest.items():
    path=root/name
    if path.is_symlink() or path.name!=name:raise SystemExit("unsafe wheel path")
    with path.open("rb") as f:actual=hashlib.file_digest(f,"sha256").hexdigest()
    if actual!=expected:raise SystemExit("damaged wheel: "+name)
print("Wheelhouse hashes verified")
