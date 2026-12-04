"""Headless command surface. Desktop imports are lazy."""
import argparse, csv, importlib.metadata as md, importlib.util, json, os, platform, shutil, subprocess, sys
from pathlib import Path
from dataclasses import asdict,replace
import numpy as np
from .admission import RunSpec,estimate
from .errors import QuantumError,ValidationError,StorageError,DependencyUnavailable,ResourceLimit
from .project import Project,load_project,save_project,validate,canonical
from .reference import simulate
from .experiments import list_experiments,load_experiment,sweep
from .qasm2 import compile_qasm2,export_qasm2
from .export import write_run,load_run,export_result
from .exchange import export_exchange,load_exchange

MODES=("statevector","terminal_shots","trajectory","density")
def capabilities():
    def available(name): return importlib.util.find_spec(name) is not None
    return {"reference_cpu":{"available":True,"modes":list(MODES),"precision":"complex128"},
            "qiskit_cpu":{"available":available("qiskit"),"modes":["statevector"],"precision":"complex128"},
            "aer_cpu":{"available":False,"reason":"not qualified in this release"},
            "desktop":{"available":available("PySide6") and available("matplotlib"),"native_display_verified":False},
            "video":{"available":available("matplotlib") and bool(shutil.which("ffmpeg")) and bool(shutil.which("ffprobe"))}}

def doctor(profile="core"):
    cap=capabilities()
    versions={}
    for m in ("aetherquantum","numpy","scipy","qiskit","PySide6","matplotlib","psutil"):
        try:versions[m]=md.version(m)
        except md.PackageNotFoundError:versions[m]=None
    core=all(versions[m] for m in ("numpy","scipy","qiskit")) and (3,11)<=sys.version_info[:2]<=(3,12)
    ffmpeg=shutil.which("ffmpeg"); ffprobe=shutil.which("ffprobe"); h264=False
    if ffmpeg:
        try:
            p=subprocess.run([ffmpeg,"-hide_banner","-encoders"],capture_output=True,text=True,timeout=10)
            h264=p.returncode==0 and "libx264" in p.stdout
        except (OSError,subprocess.TimeoutExpired):pass
    import psutil
    display=bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")) if sys.platform.startswith("linux") else True
    readiness={"core":bool(core),"desktop":bool(core and cap["desktop"]["available"] and display),"video":bool(core and cap["video"]["available"] and h264)}
    return {"python":platform.python_version(),"platform":platform.platform(),"versions":versions,"capabilities":cap,
            "ffmpeg":ffmpeg,"ffprobe":ffprobe,"h264_encoder":h264,"memory_available":psutil.virtual_memory().available,
            "disk_free":shutil.disk_usage(Path.cwd()).free,"display_environment":display,"ready":readiness,"requested_profile":profile}

def print_json(d): print(json.dumps(d,ensure_ascii=False,allow_nan=False,indent=2))
def choose_project(path,cid=None):
    p=load_project(path)
    if cid:
        for c in p.circuits:
            if c.id==cid:return c
        raise ValidationError("unknown circuit ID")
    if len(p.circuits)!=1:raise ValidationError("multiple circuits: specify --circuit ID")
    return p.circuits[0]
def require_new(path):
    p=Path(path)
    if p.exists():raise StorageError(f"output exists: {p}")
    p.parent.mkdir(parents=True,exist_ok=True)
    return p
def add_run(p):
    p.add_argument("--mode",choices=MODES,default="statevector")
    p.add_argument("--backend",choices=("reference_cpu","qiskit_cpu"),default="reference_cpu")
    p.add_argument("--shots",type=int,default=1024)
    p.add_argument("--seed",type=int,default=42)
    p.add_argument("--bind",action="append",default=[],metavar="NAME=VALUE")
    p.add_argument("--implicit-all",action="store_true")
    p.add_argument("--boundary",type=int)
    p.add_argument("--memory-mib",type=int)
def spec(a):
    bindings={}
    for item in getattr(a,"bind",[]):
        k,v=item.split("=",1)
        if k in bindings:raise ValidationError("duplicate binding")
        bindings[k]=float(v)
    return RunSpec(mode=a.mode,backend=a.backend,shots=a.shots,seed=a.seed,bindings=bindings,
                   implicit_all=a.implicit_all,boundary=a.boundary,
                   memory_budget=None if a.memory_mib is None else a.memory_mib*1024**2)
def project_args(p):
    p.add_argument("project");p.add_argument("--circuit")
def parser():
    p=argparse.ArgumentParser(prog="aetherquantum",description="Offline quantum computing and information studio")
    p.add_argument("--verbose",action="store_true")
    subs=p.add_subparsers(dest="command",required=True)
    d=subs.add_parser("doctor");d.add_argument("--json",action="store_true");d.add_argument("--profile",choices=("core","desktop","video"),default="core")
    st=subs.add_parser("studio");st.add_argument("project",nargs="?")
    v=subs.add_parser("validate");v.add_argument("project");v.add_argument("--json",action="store_true")
    e=subs.add_parser("estimate");project_args(e);add_run(e);e.add_argument("--json",action="store_true")
    r=subs.add_parser("run");project_args(r);add_run(r);r.add_argument("--out",required=True)
    x=subs.add_parser("experiment").add_subparsers(dest="action",required=True)
    x.add_parser("list")
    x1=x.add_parser("run");x1.add_argument("name");x1.add_argument("--seed",type=int,default=42);x1.add_argument("--shots",type=int,default=1024);x1.add_argument("--out",required=True)
    x2=x.add_parser("save");x2.add_argument("name");x2.add_argument("--out",required=True)
    sw=subs.add_parser("sweep");project_args(sw);add_run(sw);sw.add_argument("--param",required=True);sw.add_argument("--start",type=float,required=True);sw.add_argument("--stop",type=float,required=True);sw.add_argument("--count",type=int,required=True);sw.add_argument("--observable",action="append",required=True);sw.add_argument("--out",required=True)
    q=subs.add_parser("qasm").add_subparsers(dest="action",required=True)
    qi=q.add_parser("import");qi.add_argument("source");qi.add_argument("--out",required=True)
    qe=q.add_parser("export");project_args(qe);qe.add_argument("--out",required=True)
    ex=subs.add_parser("export");ex.add_argument("manifest");ex.add_argument("--format",required=True,choices=("svg","png","csv","json","npz"));ex.add_argument("--out",required=True)
    exchange=subs.add_parser("exchange").add_subparsers(dest="action",required=True)
    ee=exchange.add_parser("export");ee.add_argument("manifest");ee.add_argument("--kind",choices=("statevector","density","counts"),required=True);ee.add_argument("--out",required=True)
    ev=exchange.add_parser("validate");ev.add_argument("manifest")
    an=subs.add_parser("animate");project_args(an);add_run(an);an.add_argument("--fps",type=int,default=30);an.add_argument("--duration",type=float,default=6.);an.add_argument("--out",required=True)
    return p

def main(argv=None):
    a=parser().parse_args(argv)
    try:
        if a.command=="doctor":
            d=doctor(a.profile);print_json(d);return 0 if d["ready"][a.profile] else 3
        if a.command=="studio":
            try:from .studio import main as gui
            except ImportError as e:raise DependencyUnavailable("install the studio extra") from e
            return gui(a.project)
        if a.command=="validate":print_json(validate(load_project(a.project)))
        elif a.command=="estimate":print_json(asdict(estimate(choose_project(a.project,a.circuit),spec(a))))
        elif a.command=="run":
            c=choose_project(a.project,a.circuit);p=require_new(a.out);r=simulate(c,spec(a));print_json({"manifest":str(write_run(c,r,p)),"scientific_hash":r.manifest["scientific_hash"]})
        elif a.command=="experiment":
            if a.action=="list":print_json(list_experiments())
            else:
                e=load_experiment(a.name);p=require_new(a.out)
                if a.action=="save":save_project(Project((e.circuit,),e.title,runs=({"circuit_id":e.circuit.id,"mode":e.spec.mode,"backend":e.spec.backend,"shots":e.spec.shots,"seed":e.spec.seed,"bindings":{},"precision":"complex128"},)),p);print_json({"project":str(p)})
                else:
                    s=replace(e.spec,seed=a.seed,shots=a.shots);r=simulate(e.circuit,s)
                    print_json({"manifest":str(write_run(e.circuit,r,p)),"scientific_hash":r.manifest["scientific_hash"]})
        elif a.command=="sweep":
            if not 1<=a.count<=10000:raise ResourceLimit("sweep point cap 10000")
            c=choose_project(a.project,a.circuit);p=require_new(a.out);result=sweep(c,a.param,np.linspace(a.start,a.stop,a.count),spec(a),a.observable)
            p.mkdir()
            rows=result["rows"]
            (p/"sweep.json").write_bytes(canonical(result))
            columns=("index","parameter","value","observable","estimate","shots","ci_low","ci_high","semantics","seed","run_hash")
            with (p/"sweep.csv").open("x",encoding="utf-8",newline="") as f:
                w=csv.writer(f);w.writerow(columns)
                for row in rows:
                    w.writerow([("'"+v if isinstance(v,str) and v.startswith(("=","+","-","@")) else v) for v in (row[k] for k in columns)])
            arrays={k:np.asarray([r[k] for r in rows],dtype=np.float64) for k in ("value","estimate","ci_low","ci_high")}
            arrays.update({k:np.asarray([r[k] for r in rows],dtype=np.uint64) for k in ("index","shots","seed")})
            arrays.update({k:np.asarray([r[k] for r in rows],dtype=str) for k in ("parameter","observable","semantics","run_hash")})
            np.savez(p/"sweep.npz",**arrays)
            print_json({"output":str(p),"scientific_hash":result["scientific_hash"]})
        elif a.command=="qasm":
            p=require_new(a.out)
            if a.action=="import":
                with Path(a.source).open("rb") as f:raw=f.read(1024*1024+1)
                report=compile_qasm2(raw.decode("utf-8"))
                save_project(Project((report.circuit,),view={"import_registers":report.registers}),p)
                print_json({"project":str(p),"warnings":report.warnings,"registers":report.registers})
            else:
                content=export_qasm2(choose_project(a.project,a.circuit))
                with p.open("x",encoding="utf-8") as f:f.write(content)
                print_json({"qasm":str(p)})
        elif a.command=="export":
            c,r=load_run(a.manifest);p=require_new(a.out)
            if a.format in ("svg","png"):
                from .render import save_figure
                if p.suffix.lower()!="."+a.format:raise ValidationError("output extension does not match format")
                save_figure(c,r,p)
            else:export_result(r,p,a.format)
            print_json({"output":str(p)})
        elif a.command=="exchange":
            if a.action=="export":
                _,r=load_run(a.manifest);print_json({"manifest":str(export_exchange(r,require_new(a.out),a.kind))})
            else:
                _,d=load_exchange(a.manifest);print_json({"valid":True,"kind":d["kind"],"artifact_id":d["artifact_id"]})
        elif a.command=="animate":
            from .render import animate
            c=choose_project(a.project,a.circuit);p=require_new(a.out)
            print_json({"video":str(animate(c,spec(a),p,fps=a.fps,duration=a.duration))})
        return 0
    except KeyboardInterrupt:return 130
    except (QuantumError,ValueError,OSError) as e:
        if a.verbose:raise
        error=e if isinstance(e,QuantumError) else StorageError(str(e)) if isinstance(e,OSError) else ValidationError(str(e))
        print(json.dumps({"error":error.code,"message":str(error)},ensure_ascii=False),file=sys.stderr)
        return error.exit_code
