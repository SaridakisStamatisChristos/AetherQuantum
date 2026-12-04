"""Measure the actual host, never infer reference-hardware performance from CI."""
import argparse,hashlib,json,os,platform,statistics,subprocess,sys,time,threading,tempfile
from pathlib import Path
from dataclasses import replace
import psutil,numpy as np
from aetherquantum import Circuit,RunSpec,simulate,estimate
from aetherquantum.model import Operation
from aetherquantum.project import simulation_hash
from aetherquantum.experiments import load_experiment,sweep
from aetherquantum.errors import ResourceLimit
from aetherquantum.render import animate

def verify_ideal_result(c,r):
    assert abs(np.vdot(r.statevector,r.statevector).real-1)<1e-10
    # Independent product-state analytic amplitudes, including repeated rotations.
    a=np.ones(1,complex)
    for q in range(c.qubits):
        theta=.2*sum(op.qubits==(q,) for op in c.operations)
        a=np.kron([np.cos(theta/2),np.sin(theta/2)],a)
    np.testing.assert_allclose(r.statevector,a,atol=1e-10,rtol=0)

def workloads(root):
    def seq(n,m):
        return replace(Circuit.empty(n),operations=tuple(Operation("gate",(i%n,),"ry",(.2,)) for i in range(m)))
    bell=Circuit.empty(2,2).h(0).cx(0,1).measure([0,1],[0,1])
    c12=seq(12,200);c18=seq(18,100);c8=seq(8,30)
    e=load_experiment("bloch")
    def ideal(c):
        return simulate(c)
    def shot():
        r=simulate(bell,RunSpec(mode="terminal_shots",shots=4096))
        assert set(r.counts)=={"00","11"} and sum(r.counts.values())==4096 and abs(r.probability("11")-.5)<1e-10
    def density():
        r=simulate(c8,RunSpec(mode="density"))
        assert abs(np.trace(r.density)-1)<1e-10 and np.max(np.abs(r.density-r.density.conj().T))<1e-10
    def sw():
        x=np.linspace(0,2*np.pi,101);r=sweep(e.circuit,"theta",x,e.spec,["Z0"])
        np.testing.assert_allclose([z["estimate"] for z in r["rows"]],np.cos(x),atol=1e-10,rtol=0)
    def denied():
        try:Circuit.empty(10**9)
        except ResourceLimit:return
        raise AssertionError("invalid width accepted")
    counter=0
    def video():
        nonlocal counter
        counter+=1
        p=root/f"bell-{counter}.mp4"
        animate(bell,RunSpec(mode="terminal_shots",shots=4096),p,fps=30,duration=6)
        d=json.loads(p.with_suffix(".frames.json").read_text())
        assert len(d["frames"])==180
        for x in (p,p.with_suffix(".frames.json"),p.with_suffix(".srt")):x.unlink()
    return {"bell_4096":(shot,.25,bell,RunSpec(mode="terminal_shots",shots=4096)),
            "state_12q_200g":(lambda:ideal(c12),2.,c12,RunSpec()),
            "state_18q_100g":(lambda:ideal(c18),10.,c18,RunSpec()),
            "density_8q_30g":(density,5.,c8,RunSpec(mode="density")),
            "sweep_101":(sw,3.,e.circuit,e.spec),
            "large_width_denial":(denied,.1,None,None),
            "bell_video_180":(video,90.,bell,RunSpec(mode="terminal_shots",shots=4096))}

def main():
    p=argparse.ArgumentParser();p.add_argument("out",type=Path);p.add_argument("--reference-machine",required=True,help="Owner-supplied hardware identifier; not independently attested")
    p.add_argument("--include-video",action="store_true");p.add_argument("--hosted-smoke",action="store_true");a=p.parse_args()
    if a.out.exists():raise SystemExit("output exists")
    a.out.parent.mkdir(parents=True,exist_ok=True)
    proc=psutil.Process()
    def rss():
        total=proc.memory_info().rss
        for child in proc.children(recursive=True):
            try:total+=child.memory_info().rss
            except psutil.Error:pass
        return total
    out={"hardware_label":a.reference_machine,"qualification_scope":"hosted smoke" if a.hosted_smoke else "owner-labeled reference host","hosted_ci":bool(os.environ.get("GITHUB_ACTIONS")),"platform":platform.platform(),"cpu":platform.processor(),"logical_cores":psutil.cpu_count(),"physical_cores":psutil.cpu_count(logical=False),"ram_bytes":psutil.virtual_memory().total,"python":sys.version,"numpy":np.__version__,"threads":{k:os.environ.get(k) for k in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS")},"revision":subprocess.run(["git","rev-parse","HEAD"],capture_output=True,text=True).stdout.strip(),"workloads":{},"unmeasured":["native studio startup","editor input latency","event-loop latency"],"rss_method":"5 ms sampled process-tree RSS; lower bound on instantaneous peak; includes interpreter and children"}
    import contextlib,io
    capture=io.StringIO()
    with contextlib.redirect_stdout(capture):np.show_config()
    out["blas"]=capture.getvalue()
    def save():a.out.write_text(json.dumps(out,indent=2),encoding="utf-8")
    with tempfile.TemporaryDirectory() as d:
        for name,(fn,target,c,s) in workloads(Path(d)).items():
            if name=="bell_video_180" and not a.include_video:out["unmeasured"].append(name);continue
            rec={"target_median_seconds":target,"samples":[],"failures":[],"warmups":2,"circuit_hash":simulation_hash(c) if c else None,"seed":s.seed if s else None,"estimate_peak_bytes":estimate(c,s).peak_bytes if c else None}
            out["workloads"][name]=rec
            for i in range(12):
                result=None
                baseline=rss();peak=[baseline];stop=threading.Event()
                def sample():
                    while not stop.wait(.005):peak[0]=max(peak[0],rss())
                t=threading.Thread(target=sample,daemon=True);t.start();start=time.perf_counter()
                try:result=fn()
                except Exception as e:rec["failures"].append({"repeat":i,"error":repr(e)})
                finally:
                    seconds=time.perf_counter()-start;peak[0]=max(peak[0],rss());stop.set();t.join()
                if result is not None and name in ("state_12q_200g","state_18q_100g"):
                    try:verify_ideal_result(c,result)
                    except Exception as e:rec["failures"].append({"repeat":i,"oracle_error":repr(e)})
                if i>=2:rec["samples"].append({"seconds":seconds,"baseline_rss":baseline,"sampled_peak_rss":peak[0],"sampled_delta_rss":peak[0]-baseline})
                save()
            vals=[x["seconds"] for x in rec["samples"]]
            rec.update(median=statistics.median(vals),p95_nearest_rank=max(vals),minimum=min(vals),maximum=max(vals),observed_max_delta_rss=max(x["sampled_delta_rss"] for x in rec["samples"]))
            rec["meets_target"]=not rec["failures"] and rec["median"]<=target
            save()
    save();print(json.dumps(out,indent=2))
    return 0 if all(not x["failures"] and (a.hosted_smoke or x["meets_target"]) for x in out["workloads"].values()) else 1

if __name__=="__main__":raise SystemExit(main())
