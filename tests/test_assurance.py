from dataclasses import replace
import numpy as np
import pytest
from aetherquantum import Circuit,RunSpec,simulate,estimate,Project,save_project,load_project,simulation_hash,analyze
from aetherquantum.gates import REGISTRY,unitary,kraus
from aetherquantum.model import Operation
from aetherquantum.errors import ResourceLimit,ValidationError,NumericalError
from test_reference import oracle

def test_inverse_and_norm_1000_gates():
    rng=np.random.default_rng(505)
    ops=[]
    for i in range(1000):
        name=str(rng.choice(list(REGISTRY)))
        arity,pn=REGISTRY[name];qs=tuple(int(x) for x in rng.choice(3,arity,replace=False))
        ops.append(Operation("gate",qs,name,tuple(float(x) for x in rng.normal(size=pn))))
    c=replace(Circuit.empty(3),operations=tuple(ops),global_phase_rad=.43)
    r=simulate(c)
    assert abs(np.linalg.norm(r.statevector)**2-1)<1e-10
    inv=c.inverse()
    back=simulate(replace(c,operations=c.operations+inv.operations,global_phase_rad=c.global_phase_rad+inv.global_phase_rad))
    np.testing.assert_allclose(back.statevector,[1,0,0,0,0,0,0,0],atol=1e-10,rtol=0)
    with pytest.raises(ValidationError):Circuit.empty(1,1).measure([0],[0]).inverse()

def test_density_and_channel_oracle():
    rng=np.random.default_rng(611)
    for i in range(100):
        n=1+i%4;d=1<<n
        v=rng.normal(size=d)+1j*rng.normal(size=d);v/=np.linalg.norm(v)
        c=replace(Circuit.empty(n),initial_state=tuple(v));rho=np.outer(v,v.conj())
        for j in range(5):
            name=str(rng.choice([g for g,(a,_) in REGISTRY.items() if a<=n]))
            arity,pn=REGISTRY[name];qs=tuple(int(x) for x in rng.choice(n,arity,replace=False));p=tuple(float(x) for x in rng.normal(size=pn))
            c=c.gate(name,qs,*p);u=oracle(n,qs,unitary(name,p));rho=u@rho@u.conj().T
        pure=simulate(c).statevector
        np.testing.assert_allclose(simulate(c,RunSpec(mode="density")).density,np.outer(pure,pure.conj()),atol=1e-9,rtol=0)
        if i<50:
            q=i%n;ch=("bit_flip","phase_flip","depolarizing","amplitude_damping")[i%4];p=float(rng.random())
            c=c.channel(ch,q,p);ks=[oracle(n,[q],k) for k in kraus(ch,p)]
            expected=sum(k@rho@k.conj().T for k in ks)
            np.testing.assert_allclose(simulate(c,RunSpec(mode="density")).density,expected,atol=1e-9,rtol=0)

def test_ordered_reduction_independent_enumeration():
    rng=np.random.default_rng(707)
    for i in range(100):
        n=2+i%3;d=1<<n;v=rng.normal(size=d)+1j*rng.normal(size=d);v/=np.linalg.norm(v)
        q=tuple(int(x) for x in rng.choice(n,2,replace=False));rest=[k for k in range(n) if k not in q]
        rho=np.outer(v,v.conj());r=np.zeros((4,4),complex)
        for a in range(d):
            for b in range(d):
                if all(((a>>k)&1)==((b>>k)&1) for k in rest):
                    x=sum(((a>>k)&1)<<j for j,k in enumerate(q));y=sum(((b>>k)&1)<<j for j,k in enumerate(q))
                    r[x,y]+=rho[a,b]
        np.testing.assert_allclose(analyze.reduced_density(v,q),r,atol=1e-10,rtol=0)
        np.testing.assert_allclose(analyze.reduced_density(rho,q),r,atol=1e-10,rtol=0)

def test_admission_before_engine_allocation(monkeypatch):
    import aetherquantum.reference as ref
    def forbidden(*args):raise AssertionError("allocation reached")
    monkeypatch.setattr(ref,"initial",forbidden)
    assert estimate(Circuit.empty(20),RunSpec(memory_budget=512*1024**2)).raw_bytes==16777216
    assert estimate(Circuit.empty(10),RunSpec(mode="density",memory_budget=512*1024**2)).raw_bytes==16777216
    with pytest.raises(ResourceLimit):simulate(Circuit.empty(20),RunSpec(memory_budget=1))

def test_twenty_project_roundtrips(tmp_path):
    for i in range(20):
        c=replace(Circuit.empty(2).ry(0,i/10).cx(0,1),name=f"Δοκιμή {i}")
        path=tmp_path/f"{i}.aqproj";save_project(Project((c,Circuit.empty(1)),view={"zoom":i+1}),path)
        q=load_project(path)
        assert simulation_hash(q.circuits[0])==simulation_hash(c)
        assert simulation_hash(replace(c,global_phase_rad=.2))!=simulation_hash(c)
        assert simulation_hash(replace(c,operations=tuple(reversed(c.operations))))!=simulation_hash(c)
