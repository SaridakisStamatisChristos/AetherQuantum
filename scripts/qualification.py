"""Capture actual installed package metadata; unresolved licenses remain explicit."""
import importlib.metadata as md,hashlib,json,platform,sys,subprocess,os
from pathlib import Path
root=Path(sys.argv[1]);root.mkdir(parents=True,exist_ok=True)
packages=[]
for dist in sorted(md.distributions(),key=lambda d:(d.metadata.get("Name") or "").lower()):
    name=dist.metadata.get("Name"); version=dist.version
    if not name:continue
    notices=[]
    for f in dist.files or []:
        if any(s in f.name.lower() for s in ("license","licence","copying","notice")) and ".dist-info" in str(f):
            p=dist.locate_file(f)
            if p.is_file():
                with p.open("rb") as stream: digest=hashlib.file_digest(stream,"sha256").hexdigest()
                notices.append({"path":str(f),"sha256":digest})
    packages.append({"name":name,"version":version,"license_expression":dist.metadata.get("License-Expression"),"license_text":dist.metadata.get("License"),"license_classifiers":[c for c in dist.metadata.get_all("Classifier",[]) if c.startswith("License ::")],"notice_files":notices})
(root/"dependency-inventory.json").write_text(json.dumps({"sha":os.environ.get("GITHUB_SHA"),"platform":platform.platform(),"python":sys.version,"packages":packages},indent=2),encoding="utf-8")
(root/"pip-inspect.json").write_bytes(subprocess.check_output([sys.executable,"-X","utf8","-m","pip","inspect","--local"],env=dict(os.environ,PYTHONUTF8="1",PYTHONIOENCODING="utf-8")))
(root/"resolved.txt").write_bytes(subprocess.check_output([sys.executable,"-X","utf8","-m","pip","freeze"],env=dict(os.environ,PYTHONUTF8="1",PYTHONIOENCODING="utf-8")))
print(f"Collected metadata for {len(packages)} installed distributions; metadata is evidence, not legal clearance.")

components=[{"type":"library","name":p["name"],"version":p["version"],"purl":"pkg:pypi/"+p["name"].lower().replace("_","-")+"@"+p["version"]} for p in packages]
(root/"sbom.cdx.json").write_text(json.dumps({"bomFormat":"CycloneDX","specVersion":"1.5","version":1,"components":components},indent=2),encoding="utf-8")
