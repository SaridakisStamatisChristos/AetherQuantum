from dataclasses import replace
import numpy as np
import pytest
from aetherquantum import Circuit, RunSpec, simulate, postselect, analyze
from aetherquantum.algorithms import *
from aetherquantum.experiments import load_experiment,list_experiments,sweep,wilson
from aetherquantum.reference import marginal
from aetherquantum.errors import ValidationError

def test_qft_dft_all_basis():
    for n in range(1,6):
        d=1<<n; f=np.exp(2j*np.pi*np.outer(np.arange(d),np.arange(d))/d)/np.sqrt(d)
        for k in range(d):
            c=qft(replace(Circuit.empty(n),initial_state=k),range(n))
            np.testing.assert_allclose(simulate(c).statevector,f[:,k],atol=1e-10,rtol=0)
        rng=np.random.default_rng(n)
        for _ in range(10):
            v=rng.normal(size=d)+1j*rng.normal(size=d); v/=np.linalg.norm(v)
            c=qft(qft(replace(Circuit.empty(n),initial_state=tuple(v)),range(n)),range(n),True)
            np.testing.assert_allclose(simulate(c).statevector,v,atol=1e-10,rtol=0)

@pytest.mark.parametrize("phi",[.375,.3,-.25,0.,1.])
def test_phase_estimation(phi):
    c=phase_estimation(phi); p=marginal(simulate(c).probabilities,[0,1,2])
    np.testing.assert_allclose(p,phase_distribution(phi,3),atol=1e-9,rtol=0)

def test_grover_analytic():
    for r in range(5):
        p=simulate(grover(3,(5,),r)).probability(5)
        assert abs(p-np.sin((2*r+1)*np.arcsin(np.sqrt(1/8)))**2)<1e-9
    assert simulate(grover(2,(3,),1)).probability(3)>1-1e-10
    with pytest.raises(ValidationError): grover(3,())

def test_oracles_and_dense():
    for n in range(1,5):
        for mask in range(1<<n):
            p=marginal(simulate(bernstein_vazirani(n,mask)).probabilities,range(n))
            assert p[mask]>1-1e-10
    for bits in range(4):
        r=simulate(superdense(bits),RunSpec(mode="terminal_shots",shots=32))
        assert r.counts=={format(bits,"02b"):32}
    assert abs(chsh()-2*np.sqrt(2))<1e-9

def test_all_teleportation_branches():
    for theta in (0.,.3,1.3,np.pi):
        for phi in (0.,.6,2.1):
            c=teleportation(theta,phi)
            target=simulate(Circuit.empty(1).ry(0,theta).gate("p",[0],phi)).statevector
            for b in range(4):
                r=postselect(c,RunSpec(mode="trajectory",shots=1),[b])
                assert abs(r["probability"]-.25)<1e-10
                assert analyze.fidelity(target,analyze.reduced_density(r["statevector"],[2]))>=1-1e-10

def test_catalog_and_sweep():
    assert len(list_experiments())>=12
    for name in list_experiments():
        e=load_experiment(name)
        s=replace(e.spec,shots=16)
        assert simulate(e.circuit,s).status=="complete"
    e=load_experiment("bloch")
    xs=np.linspace(0,2*np.pi,101)
    r=sweep(e.circuit,"theta",xs,e.spec,["Z0"])
    np.testing.assert_allclose([x["estimate"] for x in r["rows"]],np.cos(xs),atol=1e-10,rtol=0)
    assert r["scientific_hash"]==sweep(e.circuit,"theta",xs,e.spec,["Z0"])["scientific_hash"]
    assert wilson(0,100)[0]==0 and wilson(100,100)[1]==1


def test_constant_and_balanced_deutsch_jozsa():
    for constant in (0,1):
        c=deutsch_jozsa(3,mask=0,constant=constant)
        assert marginal(simulate(c).probabilities,[0,1,2])[0]>1-1e-10
    c=deutsch_jozsa(3,mask=5)
    assert marginal(simulate(c).probabilities,[0,1,2])[5]>1-1e-10
