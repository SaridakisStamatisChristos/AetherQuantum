from dataclasses import replace
import numpy as np
import cirq
from qiskit.quantum_info import DensityMatrix
from aetherquantum import Circuit, RunSpec, simulate
from aetherquantum.gates import unitary, REGISTRY

def test_qiskit_and_cirq_independent_order():
    rng=np.random.default_rng(7)
    for k in range(100):
        c=replace(Circuit.empty(3),global_phase_rad=.37)
        q=cirq.LineQubit.range(3); cc=cirq.Circuit()
        for _ in range(12):
            name=str(rng.choice(["x","y","h","rx","rz","p","cx","cp","ccx","swap"]))
            arity,pn=REGISTRY[name]; qs=tuple(int(x) for x in rng.choice(3,arity,replace=False)); params=tuple(float(x) for x in rng.normal(size=pn))
            c=c.gate(name,qs,*params)
            if name=="cx": gate=cirq.CNOT
            elif name=="ccx": gate=cirq.TOFFOLI
            elif name=="swap": gate=cirq.SWAP
            elif name=="x": gate=cirq.X
            elif name=="y": gate=cirq.Y
            elif name=="h": gate=cirq.H
            elif name=="rx": gate=cirq.rx(params[0])
            elif name=="rz": gate=cirq.rz(params[0])
            elif name=="p": gate=cirq.ZPowGate(exponent=params[0]/np.pi)
            else: gate=cirq.CZPowGate(exponent=params[0]/np.pi)
            cc.append(gate.on(*[q[i] for i in qs]))
        a=simulate(c).statevector
        b=simulate(c,RunSpec(backend="qiskit_cpu")).statevector
        d=cirq.Simulator(dtype=np.complex128).simulate(cc,qubit_order=list(reversed(q))).final_state_vector*np.exp(.37j)
        np.testing.assert_allclose(a,b,atol=1e-10,rtol=0)
        np.testing.assert_allclose(a,d,atol=1e-10,rtol=0)
        np.testing.assert_allclose(simulate(c,RunSpec(mode="density")).density,DensityMatrix(b).data,atol=1e-9,rtol=0)
