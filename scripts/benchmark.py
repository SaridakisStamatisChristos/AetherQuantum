"""Observed CI smoke timings, not reference-machine performance claims."""
import json,platform,time,statistics,sys,os
from pathlib import Path
from dataclasses import replace
import psutil,numpy as np
from aetherquantum import Circuit,RunSpec,simulate
from aetherquantum.model import Operation
from aetherquantum.experiments import load_experiment,sweep
def sequence(n,d):
    return replace(Circuit.empty(n),operations=tuple(Operation("gate",(i%n,),"ry",(.2,)) for i in range(d)))
bell=Circuit.empty(2,2).h(0).cx(0,1).measure([0,1],[0,1])
c12=sequence(12,200);c18=sequence(18,100);c8=sequence(8,30)
ex=load_experiment("bloch")
def shot():
    r=simulate(bell,RunSpec(mode="terminal_shots",shots=4096))
    assert sum(r.counts.values())==4096 and abs(r.probability("11")-.5)<1e-10
def ideal(c):
    r=simulate(c);assert abs(np.vdot(r.statevector,r.statevector).real-1)<1e-10
def mixed():
    r=simulate(c8,RunSpec(mode="density"));assert abs(np.trace(r.density)-1)<1e-10
def sw():
    x=np.linspace(0,2*np.pi,101);r=sweep(ex.circuit,"theta",x,ex.spec,["Z0"])
    np.testing.assert_allclose([z["estimate"] for z in r["rows"]],np.cos(x),atol=1e-10,rtol=0)
jobs={"bell_4096":shot,"state_12q_200g":lambda:ideal(c12),"state_18q_100g":lambda:ideal(c18),"density_8q_30g":mixed,"sweep_101":sw}
out={"qualification":"shared-runner smoke; no reference-hardware SLA","platform":platform.platform(),"python":sys.version,"cpu":platform.processor(),"logical_cores":psutil.cpu_count(),"ram_bytes":psutil.virtual_memory().total,"numpy":np.__version__,"threads":os.environ.get("OPENBLAS_NUM_THREADS"),"workloads":{}}
for name,fn in jobs.items():
    fn();fn();values=[]
    for i in range(10):
        start=time.perf_counter();fn();values.append(time.perf_counter()-start)
    out["workloads"][name]={"seconds":values,"median":statistics.median(values),"p95_nearest_rank":sorted(values)[-1],"rss_after_bytes":psutil.Process().memory_info().rss}
    Path(sys.argv[1]).write_text(json.dumps(out,indent=2),encoding="utf-8")
print(json.dumps(out,indent=2))
