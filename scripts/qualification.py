"""Capture actual installed package metadata; unresolved licenses remain explicit."""
import importlib.metadata as md,hashlib,json,platform,sys,subprocess,os,re,shutil
from pathlib import Path
root=Path(sys.argv[1]);root.mkdir(parents=True,exist_ok=True)
packages=[]
for dist in sorted(md.distributions(),key=lambda d:(d.metadata.get("Name") or "").lower()):
    name=dist.metadata.get("Name"); version=dist.version
    if not name:continue
    notices=[]
    for f in dist.files or []:
        if any(s in f.name.lower() for s in ("license","licence","copying","notice")) and (".dist-info" in str(f) or "licenses" in str(f).lower()):
            p=dist.locate_file(f)
            if p.is_file():
                with p.open("rb") as stream: digest=hashlib.file_digest(stream,"sha256").hexdigest()
                safe=re.sub(r"[^a-zA-Z0-9._-]","_",name+"-"+version)
                target=root/"notices"/safe/(digest[:16]+"-"+p.name)
                target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(p,target)
                notices.append({"path":str(f),"sha256":digest,"evidence":target.relative_to(root).as_posix()})
    packages.append({"name":name,"version":version,"license_expression":dist.metadata.get("License-Expression"),"license_text":dist.metadata.get("License"),"license_classifiers":[c for c in dist.metadata.get_all("Classifier",[]) if c.startswith("License ::")],"notice_files":notices})
(root/"dependency-inventory.json").write_text(json.dumps({"sha":os.environ.get("GITHUB_SHA"),"platform":platform.platform(),"python":sys.version,"packages":packages},indent=2),encoding="utf-8")
(root/"pip-inspect.json").write_bytes(subprocess.check_output([sys.executable,"-X","utf8","-m","pip","inspect","--local"],env=dict(os.environ,PYTHONUTF8="1",PYTHONIOENCODING="utf-8")))
(root/"resolved.txt").write_bytes(subprocess.check_output([sys.executable,"-X","utf8","-m","pip","freeze"],env=dict(os.environ,PYTHONUTF8="1",PYTHONIOENCODING="utf-8")))
print(f"Collected metadata for {len(packages)} installed distributions; metadata is evidence, not legal clearance.")

components=[{"type":"library","name":p["name"],"version":p["version"],"purl":"pkg:pypi/"+p["name"].lower().replace("_","-")+"@"+p["version"]} for p in packages]
(root/"sbom.cdx.json").write_text(json.dumps({"bomFormat":"CycloneDX","specVersion":"1.5","version":1,"components":components},indent=2),encoding="utf-8")

review=[]
for p in packages:
    n=p["name"].lower().replace("_","-")
    evidence=p["license_expression"] or p["license_classifiers"] or p["license_text"]
    if n=="aetherquantum":decision="PROJECT_MIT_NOTICE_PRESENT" if p["license_expression"]=="MIT" and p["notice_files"] else "PROJECT_LICENSE_EVIDENCE_MISSING"
    elif n.startswith(("pyside6","shiboken6")):decision="QT_MODULE_AND_DISTRIBUTION_REVIEW"
    elif not evidence or not p["notice_files"]:decision="MANUAL_METADATA_OR_NOTICE_REVIEW"
    else:decision="NOTICE_CAPTURED_REVIEW_REQUIRED"
    review.append({"name":p["name"],"version":p["version"],"decision":decision,"notice_count":len(p["notice_files"])})
(root/"license-review.json").write_text(json.dumps({"distribution_approved":False,"packages":review},indent=2),encoding="utf-8")
assert any(p["decision"]=="PROJECT_MIT_NOTICE_PRESENT" for p in review), "AetherQuantum wheel missing MIT license evidence"
for tool in ("ffmpeg","ffprobe"):
    executable=shutil.which(tool)
    if executable:
        proc=subprocess.run([executable,"-version"],capture_output=True,check=True)
        (root/(tool+"-version.txt")).write_bytes(proc.stdout)
        proc=subprocess.run([executable,"-L"],capture_output=True,check=True)
        (root/(tool+"-license.txt")).write_bytes(proc.stdout+proc.stderr)
