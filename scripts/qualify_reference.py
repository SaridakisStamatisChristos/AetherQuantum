"""Owner-run physical desktop qualification: no claims from a hosted runner."""
import argparse,hashlib,json,os,platform,subprocess,sys
from pathlib import Path
from datetime import datetime,timezone

def main():
    p=argparse.ArgumentParser();p.add_argument("out",type=Path);p.add_argument("--hardware",required=True)
    p.add_argument("--offline-confirmed",action="store_true",help="Owner attests machine network was disconnected; script does not disconnect it")
    a=p.parse_args()
    if os.environ.get("GITHUB_ACTIONS"):raise SystemExit("use the hosted qualification workflow instead")
    root=a.out.resolve();root.mkdir(parents=True,exist_ok=False)
    report={"hardware":a.hardware,"platform":platform.platform(),"owner_attests_network_disconnected":a.offline_confirmed,
            "utc":datetime.now(timezone.utc).isoformat(),"revision":subprocess.run(["git","rev-parse","HEAD"],capture_output=True,text=True).stdout.strip(),"steps":[],"manual_visual_review":"PENDING_OWNER_REVIEW"}
    env=dict(os.environ,OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",PYTHONUTF8="1",PYTHONIOENCODING="utf-8")
    if env.get("QT_QPA_PLATFORM") in ("offscreen","minimal"):raise SystemExit("native physical desktop required")
    def run(name,args):
        proc=subprocess.run([sys.executable,*map(str,args)],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        (root/(name+".log")).write_bytes(proc.stdout);report["steps"].append({"name":name,"exit_code":proc.returncode})
        (root/"summary.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    run("desktop",["scripts/native_qualification.py",root/"native"])
    run("performance",["scripts/reference_benchmark.py",root/"performance.json","--reference-machine",a.hardware,"--include-video"])
    run("offline-smoke",["scripts/smoke.py","--gui","--video","--evidence-dir",root/"media"])
    run("dependency-inventory",["scripts/qualification.py",root/"dependency"])
    report["artifacts"]={x.relative_to(root).as_posix():hashlib.sha256(x.read_bytes()).hexdigest() for x in root.rglob("*") if x.is_file() and x.name!="summary.json"}
    report["automated_pass"]=all(x["exit_code"]==0 for x in report["steps"])
    (root/"summary.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k!="artifacts"},indent=2))
    return 0 if report["automated_pass"] else 1

if __name__=="__main__":raise SystemExit(main())
