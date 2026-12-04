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
