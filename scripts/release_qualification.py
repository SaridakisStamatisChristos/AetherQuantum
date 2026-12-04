"""Cross-platform candidate qualification, with captured evidence from actual commands."""
import json,os,platform,subprocess,sys,time,shutil
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8",errors="backslashreplace")
ROOT=Path.cwd()
evidence=ROOT/"qualification-evidence";evidence.mkdir(exist_ok=True)
report={"candidate_sha":os.environ.get("GITHUB_SHA"),"platform":platform.platform(),"python":sys.version,"steps":[],"limitations":["GitHub-hosted CI is not reference hardware","Qt offscreen and platform/virtual-display automation are not native physical-display acceptance","Documented offline scripts, Python socket-denial guard on both OSes and Linux isolated network namespace; physical Windows network disconnection is not asserted","License inventory is metadata evidence, not legal clearance"]}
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
    envdir=ROOT/(".qualification "+profile)
    py=envdir/("Scripts/python.exe" if os.name=="nt" else "bin/python")
    env=dict(os.environ,PIP_NO_INDEX="1",PIP_DISABLE_PIP_VERSION_CHECK="1",AETHERQUANTUM_VENV=str(envdir),PYTHONPATH=str(ROOT/"scripts/offline_guard"))
    if os.name=="nt":
        cmd=["pwsh","-NoProfile","-File","scripts/install.ps1","-PythonPath",sys.executable,"-Offline","-Wheelhouse",house]
        if profile=="headless":cmd.append("-Headless")
    else:
        cmd=["bash","scripts/install.sh","--python",sys.executable,"--offline","--wheelhouse",house]
        if profile=="headless":cmd.append("--headless")
    run("documented-offline-install-"+profile,cmd,env)
    run("network-guard-probe-"+profile,[py,"-c","import socket; s=socket.socket();\ntry: s.connect(('192.0.2.1',9))\nexcept PermissionError: pass\nelse: raise AssertionError('network guard absent')"],env)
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
run("benchmark-smoke",[py,"scripts/reference_benchmark.py",evidence/"benchmark.json","--reference-machine","GitHub hosted runner","--hosted-smoke"],env)
if os.name!="nt":
    run("xcb-linkage",[py,"-c","import PySide6,subprocess,pathlib; p=pathlib.Path(PySide6.__file__).parent / 'Qt/plugins/platforms/libqxcb.so'; o=subprocess.check_output(['ldd',str(p)],text=True); print(o); assert 'not found' not in o, 'Qt xcb dependency missing'"],env)
    # Separate OS-level network namespace, no interfaces/routes to external networks.
    run("isolated-network-smoke",["sudo","unshare","--net","--setgid",str(os.getgid()),"--setuid",str(os.getuid()),"env","HOME="+str(Path.home()),"QT_QPA_PLATFORM=offscreen","MPLBACKEND=Agg",py,"scripts/smoke.py","--gui","--video","--evidence-dir",evidence/"isolated-media"],env)
native=dict(env,QT_QPA_PLATFORM="windows" if os.name=="nt" else "xcb",QT_SCALE_FACTOR="1.5")
cmd=[py,"scripts/native_qualification.py",evidence/"native","--hosted"]
if os.name!="nt":cmd=["xvfb-run","-a","-s","-screen 0 2560x1600x24",*cmd]
run("platform-desktop-qualification",cmd,native)
report["status"]="all_automated_steps_passed"
(evidence/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
