from dataclasses import replace
from time import monotonic,sleep
import numpy as np
import pytest
from aetherquantum import Circuit,RunSpec,simulate
from aetherquantum.session import WorkerSession,snapshot,encode_result
from aetherquantum.checkpoints import CheckpointStore,identity

@pytest.mark.parametrize("mode",["statevector","density"])
def test_resume_all_boundaries(mode):
    c=Circuit.empty(3)
    for i in range(30):c=c.ry(i%3,.23)
    s=RunSpec(mode=mode)
    for start in range(30):
        prior=snapshot(c,s,start)
        r=snapshot(c,s,start+1,checkpoint=(start,encode_result(prior)))
        fresh=snapshot(c,s,start+1)
        np.testing.assert_allclose(r.probabilities,fresh.probabilities,atol=1e-10,rtol=0)
        np.testing.assert_array_equal(r.statevector if mode=="statevector" else r.density,fresh.statevector if mode=="statevector" else fresh.density)
        assert r.manifest["scientific_hash"]==fresh.manifest["scientific_hash"]

def test_budget_and_identity():
    c=Circuit.empty(2).h(0);s=RunSpec()
    k=identity(c,s,None);assert k!=identity(c,replace(s,seed=43),None)
    assert k!=identity(c.x(1),s,None)
    cache=CheckpointStore(4096)
    for i in range(20):cache.put(k,i,{"a":np.zeros(64)})
    assert cache.bytes<=4096 and len(cache.entries)<20
    assert cache.nearest(k,19)[0]==19
    cache.trim(0);assert cache.bytes==0

def test_worker_cache_real_resume():
    c=Circuit.empty(2).h(0).cx(0,1).ry(0,.3)
    w=WorkerSession()
    def run(b):
        w.submit(c,RunSpec(),b)
        end=monotonic()+30
        while monotonic()<end:
            r=w.poll()
            if r:
                assert r[0]=="success";return r[2]
            sleep(.01)
        pytest.fail("worker timeout")
    try:
        run(1);r=run(2);assert w.cache_hits==1
        np.testing.assert_array_equal(r.statevector,snapshot(c,RunSpec(),2).statevector)
        run(1);assert w.cache_hits==2
        w.invalidate();assert w.cache.bytes==0
    finally:w.close()
