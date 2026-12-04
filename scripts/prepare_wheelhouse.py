"""Acquire a platform-specific wheelhouse and content-verified locked requirements."""
import argparse,hashlib,json,subprocess,sys,platform
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument("directory")
p.add_argument("--profile",choices=["headless","studio","verify"],default="studio")
a=p.parse_args()
root=Path(a.directory);root.mkdir(parents=True,exist_ok=False)
extra={"headless":"","studio":"[studio,video]","verify":"[studio,video,verify]"}[a.profile]
subprocess.run([sys.executable,"-m","pip","wheel","."+extra,"--wheel-dir",str(root),"--only-binary=:all:"],check=True)
manifest={};locked={}
for p in sorted(root.glob("*.whl")):
    with p.open("rb") as f: digest=hashlib.file_digest(f,"sha256").hexdigest()
    manifest[p.name]=digest
    parts=p.name.split("-");name,version=parts[:2]
    key=(name.replace("_","-"),version)
    locked.setdefault(key,[]).append(digest)
if len({name for name,_ in locked})!=len(locked):raise SystemExit("multiple versions in platform wheelhouse")
(root/"sha256.json").write_text(json.dumps(manifest,indent=2,sort_keys=True),encoding="utf-8")
(root/"requirements.lock").write_text("# Platform-specific wheel resolution; generated from actual wheel bytes.\n"+"\n".join(f"{n}=={v} "+" ".join("--hash=sha256:"+h for h in hs) for (n,v),hs in sorted(locked.items()))+"\n",encoding="utf-8")
(root/"platform.json").write_text(json.dumps({"system":platform.system(),"machine":platform.machine(),"python":list(sys.version_info[:2]),"profile":a.profile},indent=2),encoding="utf-8")
