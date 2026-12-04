from dataclasses import replace
import numpy as np
import pytest
from aetherquantum import Circuit,RunSpec,simulate,analyze
from aetherquantum.reference import marginal
from aetherquantum.errors import ValidationError,ResourceLimit,UnsupportedOperation
from aetherquantum.experiments import sweep,load_experiment
from aetherquantum.algorithms import grover
from aetherquantum.session import snapshot
from aetherquantum.gates import unitary

def test_asymmetric_custom_matrix_adapter_and_inverse():
    rng=np.random.default_rng(1337)
    for i in range(12):
        m=rng.normal(size=(4,4))+1j*rng.normal(size=(4,4))
        u,_=np.linalg.qr(m)
        c=replace(Circuit.empty(3),global_phase_rad=.37).h(1).gate("custom",(2,0),matrix=u)
        a=simulate(c).statevector;b=simulate(c,RunSpec(backend="qiskit_cpu")).statevector
        np.testing.assert_allclose(a,b,atol=1e-10,rtol=0)
        inv=c.inverse()
        combined=replace(c,operations=c.operations+inv.operations,global_phase_rad=0.)
        np.testing.assert_allclose(simulate(combined).statevector,[1,0,0,0,0,0,0,0],atol=1e-10,rtol=0)
    with pytest.raises(ValidationError):Circuit.empty(1).gate("custom",(0,),matrix=[[1,1],[0,1]])

def test_ordered_marginal_topk_and_readout():
    p=np.zeros(8);p[4]=1
    np.testing.assert_array_equal(marginal(p,[2,0]),[0,1,0,0])
    top,res=analyze.top_probabilities(np.ones(8)/8,3)
    assert [i for i,_ in top]==[0,1,2] and abs(res-.625)<1e-10

def test_multi_marked_grover():
    for marked in ((1,4),(0,2,7)):
        for count in range(5):
            r=simulate(grover(3,marked,count))
            expected=np.sin((2*count+1)*np.arcsin(np.sqrt(len(marked)/8)))**2
            assert abs(sum(r.probability(k) for k in marked)-expected)<1e-9
    for marked in ((1,1),(8,)):
        with pytest.raises(ValidationError):grover(3,marked,1)

def test_sweep_seed_and_duplicates():
    e=load_experiment("bloch")
    a=sweep(e.circuit,"theta",[.2,.2],RunSpec(mode="terminal_shots",shots=128),["Z0","X0"])
    assert [x["index"] for x in a["rows"]]==[0,0,1,1]
    assert len({x["seed"] for x in a["rows"]})==4
    with pytest.raises(ResourceLimit):
        sweep(e.circuit,"theta",[.2]*100,RunSpec(work_budget=100),["Z0"])

def test_boundary_conflict_rejected():
    c=Circuit.empty(2).h(0).cx(0,1)
    with pytest.raises(ValidationError):snapshot(c,RunSpec(boundary=1),2)
    assert snapshot(c,RunSpec(),0).probability("00")==1

def test_exact_and_sampled_sweep_observation_reconstruction():
    from aetherquantum.experiments import inspect_sweep_observation
    c=load_experiment("bloch").circuit
    for mode in ("statevector","terminal_shots"):
        s=RunSpec(mode=mode,shots=256)
        data=sweep(c,"theta",[.2,.7],s,["Y0","Z0"])
        for row in data["rows"]:
            prepared,result=inspect_sweep_observation(c,s,row)
            assert result.manifest["scientific_hash"]==row["run_hash"]
            if mode=="terminal_shots":assert sum(result.counts.values())==256
        with pytest.raises(ValidationError):inspect_sweep_observation(c,s,{**data["rows"][0],"seed":999})

def test_wheelhouse_hash_adversary(tmp_path):
    import hashlib,json,subprocess,sys
    from pathlib import Path
    p=tmp_path/"package-1-py3-none-any.whl";p.write_bytes(b"fixture")
    (tmp_path/"sha256.json").write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest()}))
    script=Path(__file__).resolve().parents[1]/"scripts/verify_wheelhouse.py"
    assert subprocess.run([sys.executable,str(script),str(tmp_path)],capture_output=True).returncode==0
    p.write_bytes(b"damaged")
    assert subprocess.run([sys.executable,str(script),str(tmp_path)],capture_output=True).returncode!=0

def test_full_sweep_exports_and_ambiguous_cli(tmp_path,capsys):
    import csv,json
    from aetherquantum import Project,save_project
    from aetherquantum.cli import main
    c=load_experiment("bloch").circuit
    project=tmp_path/"multi.aqproj";save_project(Project((c,Circuit.empty(1))),project)
    assert main(["estimate",str(project)])==2
    capsys.readouterr()
    out=tmp_path/"sweep"
    assert main(["sweep",str(project),"--circuit",c.id,"--param","theta","--start","0","--stop","1","--count","3","--observable","Z0","--out",str(out)])==0
    rows=json.loads((out/"sweep.json").read_text())["rows"]
    with (out/"sweep.csv").open(newline="",encoding="utf-8") as stream:csvrows=list(csv.DictReader(stream))
    with np.load(out/"sweep.npz",allow_pickle=False) as arrays:
        for i,row in enumerate(rows):
            assert arrays["seed"][i]==row["seed"] and arrays["run_hash"][i]==row["run_hash"]
            assert float(csvrows[i]["estimate"])==row["estimate"]==arrays["estimate"][i]

def test_no_explicit_dense_operator_allocation(monkeypatch):
    import aetherquantum.gates as gates
    original=gates.np.eye
    def bounded_eye(n,*args,**kwargs):
        assert n<=8,"full-system operator allocated"
        return original(n,*args,**kwargs)
    monkeypatch.setattr(gates.np,"eye",bounded_eye)
    c=Circuit.empty(12).h(0).cx(0,11).gate("ccx",(0,11,3)).ry(7,.3)
    r=simulate(c)
    assert r.statevector.shape==(4096,) and abs(np.linalg.norm(r.statevector)-1)<1e-10

@pytest.mark.parametrize("bad",[[],[float("nan"),1],[-.1,1.1],[.2,.2],[[1,0]]])
def test_invalid_topk_distribution(bad):
    with pytest.raises(ValidationError):analyze.top_probabilities(bad)

def test_malformed_manifest_has_typed_cli_error(tmp_path,capsys):
    import json
    from aetherquantum.cli import main
    p=tmp_path/"manifest.json";p.write_text("[]")
    assert main(["export",str(p),"--format","json","--out",str(tmp_path/"out.json")])==2
    assert json.loads(capsys.readouterr().err)["error"]=="validation"
    assert not (tmp_path/"out.json").exists()
