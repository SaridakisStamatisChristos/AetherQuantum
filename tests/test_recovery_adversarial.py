from dataclasses import replace
import json
import numpy as np
import pytest
from aetherquantum import Circuit,RunSpec,simulate,Project,save_project,load_project,simulation_hash,analyze
from aetherquantum.recovery import RecoveryStore
from aetherquantum.errors import ValidationError,StorageError,UnsupportedOperation
from aetherquantum.export import write_run,load_run
from aetherquantum.qasm2 import compile_qasm2,export_qasm2
from aetherquantum.gates import kraus,unitary
from test_reference import oracle

def test_recovery_atomic_failure(tmp_path,monkeypatch):
    c=Circuit.empty(2).h(0);p=Project((c,))
    original=tmp_path/"original.aqproj";save_project(p,original)
    store=RecoveryStore(tmp_path/"recovery");q=replace(p,circuits=(c.cx(0,1),))
    path=store.save(q);old=path.read_bytes()
    assert simulation_hash(store.recover(path).circuits[0])==simulation_hash(q.circuits[0])
    def fail(*args):raise OSError("injected replace failure")
    monkeypatch.setattr("aetherquantum.project.os.replace",fail)
    with pytest.raises(StorageError):store.save(p)
    assert path.read_bytes()==old and simulation_hash(load_project(original).circuits[0])==simulation_hash(c)

def test_manifest_tamper(tmp_path):
    c=Circuit.empty(1).h(0);p=write_run(c,simulate(c),tmp_path/"run")
    d=json.loads(p.read_text());d["seed"]=999;p.write_text(json.dumps(d))
    with pytest.raises(ValidationError,match="scientific manifest hash"):load_run(p)

def test_multiregister_roundtrip():
    for i in range(30):
        src=f'OPENQASM 2.0; include "qelib1.inc"; qreg a[1]; qreg b[2]; creg ca[1]; creg cb[2]; h b[1]; cx b[1],a[0]; u3({i/11},0.2,-0.5) b[0]; measure b[1] -> ca[0]; measure a[0] -> cb[1];'
        report=compile_qasm2(src);c=report.circuit
        assert report.registers[1]==("qreg","b",(1,2))
        q=compile_qasm2(export_qasm2(c)).circuit
        np.testing.assert_allclose(simulate(c).statevector,simulate(q).statevector,atol=1e-10,rtol=0)
        s=RunSpec(mode="terminal_shots",shots=128)
        assert simulate(c,s).counts==simulate(q,s).counts

@pytest.mark.parametrize("source",['OPENQASM 3.0; qubit q;', 'OPENQASM 2.0; include "../qelib1.inc"; qreg q[1];','OPENQASM 2.0; qreg q[1]; gate foo a { x a; }','OPENQASM 2.0; qreg q[1]; creg c[1]; if(c==1) x q[0];'])
def test_bad_qasm(source):
    with pytest.raises((ValidationError,UnsupportedOperation)):compile_qasm2(source)

def test_noise_endpoints_and_noncommutation():
    c=Circuit.empty(1).x(0);s=RunSpec(mode="density")
    for name in ("bit_flip","phase_flip","depolarizing","amplitude_damping"):
        np.testing.assert_allclose(simulate(c.channel(name,0,0),s).density,np.diag([0,1]),atol=1e-10)
        ks=kraus(name,1);np.testing.assert_allclose(sum(k.conj().T@k for k in ks),np.eye(2),atol=1e-10)
    a=simulate(c.channel("bit_flip",0,1).channel("amplitude_damping",0,1),s).density
    b=simulate(c.channel("amplitude_damping",0,1).channel("bit_flip",0,1),s).density
    assert analyze.trace_distance(a,b)==1

def test_random_pauli_oracle():
    rng=np.random.default_rng(42)
    for i in range(100):
        v=rng.normal(size=8)+1j*rng.normal(size=8);v/=np.linalg.norm(v)
        paulis={q:str(rng.choice(list("xyz"))) for q in range(3)}
        m=np.eye(8,dtype=complex)
        for q,p in paulis.items():m=oracle(3,[q],unitary(p))@m
        expected=np.vdot(v,m@v).real
        assert abs(analyze.expectation(v,paulis)-expected)<1e-9
        assert abs(analyze.expectation(np.outer(v,v.conj()),paulis)-expected)<1e-9
