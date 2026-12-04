from dataclasses import replace
import numpy as np
import pytest
from aetherquantum import Circuit,RunSpec,simulate
from aetherquantum.qasm2 import compile_qasm2,export_qasm2
from aetherquantum.export import write_run,load_run
from aetherquantum.errors import ValidationError,UnsupportedOperation,ResourceLimit

def test_qasm_roundtrip():
    rng=np.random.default_rng(42)
    for _ in range(30):
        c=Circuit.empty(3,3).h(2).cx(2,0).gate("cp",(0,1),float(rng.normal())).ry(1,float(rng.normal())).gate("u",[2],.2,.3,.4).measure([2,0],[1,2])
        b=compile_qasm2(export_qasm2(c)).circuit
        np.testing.assert_allclose(simulate(c).statevector,simulate(b).statevector,atol=1e-10,rtol=0)
        s=RunSpec(mode="terminal_shots",shots=32)
        assert simulate(c,s).counts==simulate(b,s).counts
    with pytest.raises(UnsupportedOperation): compile_qasm2('OPENQASM 2.0; include "../file"; qreg q[1];')
    with pytest.raises(ResourceLimit): compile_qasm2('OPENQASM 2.0; qreg q[99999999];')
    with pytest.raises(UnsupportedOperation): export_qasm2(replace(Circuit.empty(1),global_phase_rad=.2))

def test_integrity(tmp_path):
    c=Circuit.empty(2,2).h(0).cx(0,1).measure([0,1],[0,1]);r=simulate(c,RunSpec(mode="terminal_shots"))
    p=write_run(c,r,tmp_path/"run")
    b,s=load_run(p)
    np.testing.assert_array_equal(s.statevector,r.statevector)
    assert s.counts==r.counts
    (p.parent/"counts.json").write_text("{}")
    with pytest.raises(ValidationError): load_run(p)
