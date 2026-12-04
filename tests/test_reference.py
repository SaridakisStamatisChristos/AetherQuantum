from dataclasses import replace
from itertools import permutations
import numpy as np
import pytest
from aetherquantum import Circuit, RunSpec, simulate, postselect, estimate, analyze, Project, save_project, load_project, simulation_hash
from aetherquantum.gates import unitary, REGISTRY
from aetherquantum.errors import ValidationError, ResourceLimit, UnsupportedOperation, NumericalError, Cancelled

def oracle(n, qs, u):
    # Independent basis enumeration; no reshape or production axis ordering.
    d=1<<n; out=np.zeros((d,d),complex)
    for j in range(d):
        local=sum(((j>>q)&1)<<i for i,q in enumerate(qs))
        base=j
        for q in qs: base &= ~(1<<q)
        for k in range(1<<len(qs)):
            dest=base|sum(((k>>i)&1)<<q for i,q in enumerate(qs))
            out[dest,j]=u[k,local]
    return out

def test_explicit_order():
    assert np.argmax(abs(simulate(Circuit.empty(3).x(0).cx(0,2)).statevector))==5
    assert np.argmax(abs(simulate(Circuit.empty(3).x(2).cx(0,2)).statevector))==4
    assert np.argmax(abs(simulate(Circuit.empty(3).x(0).x(1).gate("ccx",(0,1,2))).statevector))==7

@pytest.mark.parametrize("name",REGISTRY)
def test_all_placements(name):
    arity,pn=REGISTRY[name]; params=(.2,.7,-.9)[:pn]
    u=unitary(name,params)
    np.testing.assert_allclose(u.conj().T@u,np.eye(len(u)),atol=1e-12,rtol=0)
    for n in range(arity,6):
        for qs in permutations(range(n),arity):
            base=(1<<n)-1
            c=replace(Circuit.empty(n),initial_state=base).gate(name,qs,*params)
            result=simulate(c).statevector
            np.testing.assert_allclose(result,oracle(n,qs,u)[:,base],atol=1e-10,rtol=0)

def test_200_random_circuits():
    rng=np.random.default_rng(20261203)
    names=list(REGISTRY)
    for trial in range(200):
        n=int(rng.integers(1,7)); c=Circuit.empty(n); state=np.zeros(1<<n,complex); state[0]=1
        for _ in range(int(rng.integers(1,25))):
            name=str(rng.choice([x for x in names if REGISTRY[x][0]<=n]))
            arity,pn=REGISTRY[name]; qs=tuple(int(x) for x in rng.choice(n,arity,replace=False)); p=tuple(float(x) for x in rng.normal(size=pn))
            c=c.gate(name,qs,*p); state=oracle(n,qs,unitary(name,p))@state
        np.testing.assert_allclose(simulate(c).statevector,state,atol=1e-10,rtol=0)

def test_bell_sampling_and_analysis():
    c=Circuit.empty(2,2).h(0).cx(0,1)
    r=simulate(c); np.testing.assert_allclose(r.probabilities,[.5,0,0,.5],atol=1e-10)
    np.testing.assert_allclose(analyze.reduced_density(r.statevector,[1]),np.eye(2)/2,atol=1e-10)
    assert abs(analyze.entanglement_entropy(r.statevector,[0])-1)<1e-10
    for pauli,value in (("x",1),("z",1),("y",-1)):
        assert abs(analyze.expectation(r.statevector,{0:pauli,1:pauli})-value)<1e-10
    c=c.measure([0,1],[0,1]); s=RunSpec(mode="terminal_shots",shots=8192,seed=42)
    a=simulate(c,s); b=simulate(c,s)
    assert a.counts==b.counts and sum(a.counts.values())==8192
    assert set(a.counts)=={"00","11"} and abs(a.counts["11"]/8192-.5)<=5*np.sqrt(.25/8192)+1/8192
    assert not a.statevector.flags.writeable

def test_measure_reset_and_overwrite():
    c=Circuit.empty(2,2).h(0).cx(0,1).measure([0],[0]).gate("x",[1],condition=(0,1)).measure([1],[1])
    r=simulate(c,RunSpec(mode="trajectory",shots=256))
    assert set(r.counts)<={"00","01"} and sum(r.counts.values())==256
    c=Circuit.empty(1,1).x(0).measure([0],[0]).x(0).measure([0],[0])
    assert simulate(c,RunSpec(mode="terminal_shots",shots=8)).counts=={"0":8}
    c=Circuit.empty(2).h(0).cx(0,1).reset(0)
    r=simulate(c,RunSpec(mode="density"))
    np.testing.assert_allclose(r.density,np.diag([.5,0,.5,0]),atol=1e-10)

def test_channels():
    a=simulate(Circuit.empty(1).x(0).channel("amplitude_damping",0,.3),RunSpec(mode="density"))
    np.testing.assert_allclose(a.density,np.diag([.3,.7]),atol=1e-10)
    a=simulate(Circuit.empty(1).h(0).channel("phase_flip",0,.25),RunSpec(mode="density"))
    assert abs(analyze.expectation(a.density,{0:"x"})-.5)<1e-10
    a=simulate(Circuit.empty(1).channel("depolarizing",0,.4),RunSpec(mode="density"))
    assert abs(analyze.expectation(a.density,{0:"z"})-.6)<1e-10
    assert abs(analyze.bloch(simulate(Circuit.empty(1).h(0).gate("s",[0])).statevector)[1]-1)<1e-10

def test_mixed_entropy_not_entanglement():
    rho=np.diag([.5,0,0,.5]).astype(complex)
    assert abs(analyze.entropy(analyze.reduced_density(rho,[0]))-1)<1e-10
    assert analyze.expectation(rho,{0:"x",1:"x"})==0
    with pytest.raises(ValidationError): analyze.entanglement_entropy(rho,[0])

def test_postselection():
    c=Circuit.empty(1,1).h(0).measure([0],[0]); r=postselect(c,RunSpec(mode="trajectory",shots=1),[1])
    assert r["classical"]==1 and abs(r["probability"]-.5)<1e-10
    with pytest.raises(NumericalError): postselect(Circuit.empty(1,1).measure([0],[0]),RunSpec(mode="trajectory",shots=1),[1])

def test_adversarial_and_storage(tmp_path):
    with pytest.raises(ResourceLimit): Circuit.empty(10**9)
    with pytest.raises(ValidationError): Circuit.empty(2).cx(0,0)
    with pytest.raises(ValidationError): Circuit.empty(1).ry(0,float("nan"))
    with pytest.raises(ResourceLimit): estimate(Circuit.empty(20),RunSpec(memory_budget=100))
    with pytest.raises(UnsupportedOperation): simulate(Circuit.empty(1).reset(0))
    with pytest.raises(Cancelled): simulate(Circuit.empty(1),cancel=lambda:True)
    p=tmp_path/"δοκιμή.aqproj"; c=Circuit.empty(2).h(0).cx(0,1)
    save_project(Project((c,)),p)
    assert simulation_hash(load_project(p).circuits[0])==simulation_hash(c)
    p.write_text('{"schema_version":1,"schema_version":1}')
    with pytest.raises(ValidationError): load_project(p)
