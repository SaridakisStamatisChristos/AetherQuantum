"""Cross-platform candidate qualification, with captured evidence from actual commands."""
import json,os,platform,subprocess,sys,time,shutil
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8",errors="backslashreplace")
ROOT=Path.cwd()
evidence=ROOT/"qualification-evidence";evidence.mkdir(exist_ok=True)
report={"candidate_sha":os.environ.get("GITHUB_SHA"),"platform":platform.platform(),"python":sys.version,"steps":[],"limitations":["GitHub-hosted CI is not reference hardware","Qt offscreen is not native physical-display acceptance","No runtime network calls are expected; --no-index installation is enforced, physical network disconnection is not asserted","License inventory is metadata evidence, not legal clearance"]}
def run(name,args,env=None):
    started=time.monotonic()
    p=subprocess.run([str(x) for x in args],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=dict(env or os.environ,PYTHONUTF8="1",PYTHONIOENCODING="utf-8"))
    (evidence/(name+".log")).write_bytes(p.stdout)
    print(p.stdout.decode("utf-8",errors="replace"),flush=True)
    report["steps"].append({"name":name,"argv":[str(x) for x in args],"exit_code":p.returncode,"duration_seconds":time.monotonic()-started})
    (evidence/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    if p.returncode:raise SystemExit(p.returncode)
def install(profile):
    house=ROOT/("wheelhouse-"+profile)
    run("prepare-"+profile,[sys.executable,"scripts/prepare_wheelhouse.py",house,"--profile",profile])
    for name in ("sha256.json","requirements.lock","platform.json"):
        shutil.copyfile(house/name,evidence/(profile+"-"+name))
    run("verify-hashes-"+profile,[sys.executable,"scripts/verify_wheelhouse.py",house])
    envdir=ROOT/(".qualification-"+profile)
    run("venv-"+profile,[sys.executable,"-m","venv",envdir])
    py=envdir/("Scripts/python.exe" if os.name=="nt" else "bin/python")
    env=dict(os.environ,PIP_NO_INDEX="1",PIP_DISABLE_PIP_VERSION_CHECK="1")
    run("offline-install-"+profile,[py,"-m","pip","install","--no-index","--find-links",house,"--require-hashes","-r",house/"requirements.lock"],env)
    run("pip-check-"+profile,[py,"-m","pip","check"],env)
    run("inventory-"+profile,[py,"scripts/qualification.py",evidence/profile],env)
    run("doctor-"+profile,[py,"-m","aetherquantum","doctor","--json"],env)
    run("help-"+profile,[py,"-m","aetherquantum","--help"],env)
    if profile=="headless":
        run("headless-import",[py,"-c","import sys,aetherquantum;assert not any(k.startswith('PySide6') for k in sys.modules);from aetherquantum import Circuit,simulate;assert abs(simulate(Circuit.empty(1).h(0)).probability('1')-.5)<1e-10"],env)
        run("headless-smoke",[py,"scripts/smoke.py"],env)
    return py,env
base,_=install("headless")
py,env=install("verify")
env=dict(env,QT_QPA_PLATFORM="offscreen",MPLBACKEND="Agg",OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",AETHER_EVIDENCE_DIR=str(evidence))
run("full-pytest",[py,"-m","pytest","-q","--junitxml",evidence/"pytest.xml"],env)
run("studio-video-smoke",[py,"scripts/smoke.py","--gui","--video","--evidence-dir",evidence/"media"],env)
run("benchmark-smoke",[py,"scripts/benchmark.py",evidence/"benchmark.json"],env)
report["status"]="all_automated_steps_passed"
(evidence/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
