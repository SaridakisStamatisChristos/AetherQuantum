from dataclasses import replace
from time import monotonic,sleep
import numpy as np
from aetherquantum import Circuit,RunSpec,simulate
from aetherquantum.experiments import sweep,load_experiment
from aetherquantum.session import WorkerSession,snapshot

def test_classical_readout_order_and_last_write():
    c=Circuit.empty(3,4).x(2).measure([2],[1]).measure([0],[1]).measure([2],[3])
    r=simulate(c,RunSpec(mode="terminal_shots",shots=32))
    assert r.classical_probability("1000")==1 and r.classical_probability("1010")==0
    assert r.counts=={"1000":32}

def test_sampled_sweep_real_pauli_measurements():
    c=load_experiment("bloch").circuit
    s=RunSpec(mode="terminal_shots",shots=2048,seed=51)
    a=sweep(c,"theta",[0,np.pi/2],s,["Z0","X0","Y0"])
    b=sweep(c,"theta",[0,np.pi/2],s,["Z0","X0","Y0"])
    assert a==b
    assert a["rows"][0]["estimate"]==1
    assert a["rows"][4]["estimate"]==1
    assert all(r["shots"]==2048 and -1<=r["ci_low"]<=r["ci_high"]<=1 for r in a["rows"])
    assert abs(a["rows"][5]["estimate"])<.1

def test_spawn_and_stale_generation():
    session=WorkerSession()
    try:
        c=Circuit.empty(2).h(0).cx(0,1)
        session.submit(c,RunSpec(),2)
        session.submit(Circuit.empty(2).x(1),RunSpec(),1)
        deadline=monotonic()+30
        result=None
        while monotonic()<deadline and result is None:
            result=session.poll()
            sleep(.01)
        assert result is not None
        status,kind,r=result
        assert status=="success" and kind=="snapshot"
        assert r.probability("10")==1
    finally: session.close()

def test_branch_replay():
    c=Circuit.empty(2,1).h(0).measure([0],[0]).gate("x",[1],condition=(0,1))
    s=RunSpec(mode="trajectory",shots=17,seed=49)
    middle=snapshot(c,s,2)
    final=snapshot(c,s,3)
    assert middle.classical_record==final.classical_record
    assert middle.trace==final.trace[:2]


def test_selected_teleportation_branch():
    c=load_experiment("teleportation").circuit
    s=RunSpec(mode="trajectory",bindings={"theta":.8,"phi":.4},shots=1)
    from aetherquantum import analyze
    for b in range(4):
        r=snapshot(c,s,len(c.operations),forced=[b])
        assert abs(r.manifest["branch_probability"]-.25)<1e-10
        target=simulate(Circuit.empty(1).ry(0,.8).gate("p",[0],.4)).statevector
        assert analyze.fidelity(target,analyze.reduced_density(r.statevector,[2]))>=1-1e-10
