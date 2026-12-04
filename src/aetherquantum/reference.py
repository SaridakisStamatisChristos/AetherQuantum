"""CPU exact reference execution with explicit readout and ensemble semantics."""
from collections import Counter
from dataclasses import dataclass, field, replace
from types import MappingProxyType
from time import perf_counter
import hashlib, platform, sys
from importlib.metadata import version,PackageNotFoundError
import numpy as np
from .admission import RunSpec, estimate
from .errors import ValidationError, NumericalError, Cancelled, UnsupportedOperation, DependencyUnavailable, ResourceLimit
from .gates import unitary, local_apply, kraus, X
from .model import resolve, integer
from .project import simulation_hash, canonical
from .initial_states import ArrayState, pure_array

def check_cancel(cancel):
    if cancel is not None and (cancel.is_set() if hasattr(cancel,"is_set") else cancel()):
        raise Cancelled("simulation cancelled")

def initial(c):
    if type(c.initial_state) is int:
        a=np.zeros(1<<c.qubits,dtype=np.complex128)
        a[c.initial_state]=1
    else:
        a=pure_array(c.initial_state,c.qubits)
    return a*np.exp(1j*c.global_phase_rad)

def readonly(a):
    if a is None: return None
    # bytes-backed, not merely a mutable owner with writeable=False.
    return np.frombuffer(a.tobytes(),dtype=a.dtype).reshape(a.shape)

def probabilities(a):
    p=np.abs(a)**2 if a.ndim==1 else np.diag(a).real.copy()
    if not np.isfinite(p).all() or p.min() < -1e-12 or abs(p.sum()-1)>1e-10:
        raise NumericalError("invalid probability distribution")
    return np.maximum(p,0)

def checked_state(a):
    if not np.isfinite(a).all() or abs(np.vdot(a,a).real-1)>1e-10:
        raise NumericalError("statevector lost normalization")
    return a

def checked_density(a):
    if not np.isfinite(a).all() or abs(np.trace(a)-1)>1e-10 or np.max(np.abs(a-a.conj().T))>1e-10:
        raise NumericalError("density trace or Hermiticity drift")
    return a

def bit_map(indices, qubits):
    out=np.zeros(len(indices),dtype=np.int64)
    for i,q in enumerate(qubits): out |= ((indices>>q)&1)<<i
    return out

def marginal(p, qubits):
    p=np.asarray(p,dtype=float)
    if p.ndim!=1 or len(p)==0 or len(p)&(len(p)-1): raise ValidationError("distribution dimension")
    n=len(p).bit_length()-1
    if len(set(qubits))!=len(qubits): raise ValidationError("duplicate marginal operands")
    for q in qubits: integer(q,0,n-1,"qubit")
    if not np.isfinite(p).all() or p.min() < 0 or abs(p.sum()-1)>1e-10: raise NumericalError("invalid marginal input")
    return np.bincount(bit_map(np.arange(len(p),dtype=np.int64),qubits),weights=p,minlength=1<<len(qubits))

def collapse(a, qubits, outcome):
    integer(outcome,0,(1<<len(qubits))-1,"outcome")
    p=probabilities(a); m=bit_map(np.arange(len(a),dtype=np.int64),qubits)==outcome
    weight=float(p[m].sum())
    if weight<=1e-15: raise NumericalError("impossible or unresolved postselection")
    return checked_state(np.where(m,a,0)/np.sqrt(weight)),weight

def rng_for(seed,index):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence(seed,spawn_key=(index,))))

def choose(rng,p):
    # rng.choice requires normalized probabilities; compensate only machine-roundoff
    # after validation rather than repairing the physical state.
    if not np.isfinite(p).all() or p.min()<0 or abs(p.sum()-1)>1e-10:
        raise NumericalError("invalid sampling weights")
    return int(rng.choice(len(p),p=p/p.sum()))

def density_local(rho,u,qubits,n):
    x=local_apply(rho.reshape(-1),u,tuple(n+q for q in qubits),2*n)
    x=local_apply(x,u.conj(),qubits,2*n)
    return x.reshape(rho.shape)

def terminal_mapping(ops):
    return [(q,b) for op in ops if op.kind=="measure" for q,b in zip(op.qubits,op.cbits)]

def label(x,width):
    return format(x,f"0{width}b")

def readout(index,mapping):
    value=0
    for q,b in mapping: value=(value&~(1<<b))|(((index>>q)&1)<<b)
    return value

def terminal_counts(p,mapping,width,shots,seed,cancel):
    rng=rng_for(seed,0)
    # sample in bounded batches; aggregate by actual classical key.
    counts=Counter()
    for i in range(0,shots,4096):
        check_cancel(cancel)
        batch=rng.choice(len(p),size=min(4096,shots-i),p=p/p.sum())
        counts.update(label(readout(int(x),mapping),width) for x in batch)
    return dict(sorted(counts.items()))

def trajectory(c,ops,s,index=0,forced=None,cancel=None,trace=False):
    a=initial(c); reg=0; rng=rng_for(s.seed,index); record=[]; branch_p=1.0; m_index=0
    if forced is not None: forced=tuple(forced)
    for pos,op in enumerate(ops):
        check_cancel(cancel)
        if op.condition is not None and ((reg>>op.condition[0])&1)!=op.condition[1]:
            if trace: record.append((pos+1,reg,None,False))
            continue
        outcome=None
        if op.kind=="gate":
            a=local_apply(a,unitary(op.gate,resolve(c,op,s.bindings),op.matrix),op.qubits,c.qubits)
        elif op.kind in ("measure","reset"):
            p=marginal(probabilities(a),op.qubits)
            if forced is not None:
                if m_index>=len(forced): raise ValidationError("not enough forced outcomes")
                outcome=forced[m_index]
            else: outcome=choose(rng,p)
            m_index+=1
            a,w=collapse(a,op.qubits,outcome); branch_p*=w
            if op.kind=="measure":
                for i,b in enumerate(op.cbits): reg=(reg&~(1<<b))|(((outcome>>i)&1)<<b)
            elif outcome: a=local_apply(a,X,op.qubits,c.qubits)
        elif op.kind!="barrier":
            raise UnsupportedOperation("channel in pure trajectory")
        if trace: record.append((pos+1,reg,outcome,True))
    if forced is not None and m_index!=len(forced): raise ValidationError("unused forced outcomes")
    return checked_state(a),reg,tuple(record),branch_p

def postselect(c,s, outcomes, *, cancel=None):
    if s.mode!="trajectory": raise ValidationError("postselection requires trajectory mode")
    estimate(c,s)
    a,reg,trace,p=trajectory(c,c.operations[:s.boundary],s,forced=outcomes,cancel=cancel,trace=True)
    return {"statevector":readonly(a),"classical":reg,"trace":trace,"probability":p,"success":True}

def qiskit_state(c,ops,s):
    try:
        from qiskit import QuantumCircuit
        from qiskit.quantum_info import Statevector
        from qiskit.circuit.library import UnitaryGate
    except ImportError as e: raise DependencyUnavailable("Qiskit not installed") from e
    qc=QuantumCircuit(c.qubits)
    for op in ops:
        if op.kind=="barrier": continue
        p=resolve(c,op,s.bindings)
        if op.gate=="custom": qc.append(UnitaryGate(unitary("custom",custom=op.matrix)),list(op.qubits))
        else:
            name="id" if op.gate=="i" else op.gate
            getattr(qc,name)(*p,*op.qubits)
    return np.asarray(Statevector(initial(c)).evolve(qc).data,dtype=np.complex128)

@dataclass(frozen=True)
class RunResult:
    mode: str
    semantics: str
    statevector: np.ndarray|None
    density: np.ndarray|None
    probabilities: np.ndarray|None
    counts: object
    classical_width: int
    classical_record: int|None
    trace: tuple
    manifest: object
    status: str="complete"

    def probability(self,basis):
        if self.probabilities is None: raise UnsupportedOperation("exact probabilities unavailable")
        n=len(self.probabilities).bit_length()-1
        if isinstance(basis,str):
            if len(basis)!=n or set(basis)-{"0","1"}: raise ValidationError("invalid basis string")
            basis=int(basis,2)
        integer(basis,0,len(self.probabilities)-1,"basis")
        return float(self.probabilities[basis])

    def classical_probability(self,bits):
        """Exact terminal readout, distinct from quantum basis probabilities."""
        if self.probabilities is None or not self.manifest.get("measurement_map"):
            raise UnsupportedOperation("exact classical readout unavailable")
        if not isinstance(bits,str) or len(bits)!=self.classical_width or set(bits)-{"0","1"}:
            raise ValidationError("invalid classical bit string")
        target=int(bits,2)
        mapping=dict((b,q) for q,b in self.manifest["measurement_map"])
        written=sum(1<<b for b in mapping)
        if target & ~written: return 0.0
        mask=np.ones(len(self.probabilities),dtype=bool)
        indices=np.arange(len(mask),dtype=np.int64)
        for b,q in mapping.items(): mask &= ((indices>>q)&1)==((target>>b)&1)
        return float(self.probabilities[mask].sum())

def simulate(c,s=None,*,cancel=None,progress=None):
    return _simulate(c,s,cancel=cancel,progress=progress)

def _simulate(c,s=None,*,cancel=None,progress=None,checkpoint=None):
    s=s or RunSpec()
    s=replace(s,bindings=dict(s.bindings))
    started=perf_counter(); est=estimate(c,s); mode=est.effective_mode
    ops=c.operations[:s.boundary]; check_cancel(cancel)
    a=None; rho=None; p=None; counts={}; trace=(); reg=None
    start=0
    if checkpoint is not None:
        start,previous=checkpoint
        if s.backend!='reference_cpu' or mode not in ('statevector','terminal_shots','density') or not 0<=start<=len(ops):raise ValidationError('invalid internal checkpoint')
        if mode=='density':rho=previous['density'].copy()
        else:a=previous['statevector'].copy()
    mapping=terminal_mapping(ops); width=c.classical_bits
    if not mapping and s.implicit_all: mapping=[(q,q) for q in range(c.qubits)]; width=c.qubits
    if mode=="trajectory":
        out=Counter()
        for i in range(s.shots):
            check_cancel(cancel)
            a,reg,trace,_=trajectory(c,ops,s,i,cancel=cancel,trace=(i==s.shots-1))
            if s.implicit_all and not terminal_mapping(ops):
                reg=choose(rng_for(s.seed,i+s.shots),probabilities(a))
                a,_=collapse(a,tuple(range(c.qubits)),reg)
            out[label(reg,width)]+=1
            if progress: progress(i+1,s.shots)
        counts=dict(sorted(out.items()))
        semantics="conditional_last_shot"
    elif mode=="density":
        if rho is None:
            if isinstance(c.initial_state,ArrayState) and c.initial_state.kind=="density":rho=c.initial_state.array().copy()
            else:
                psi=initial(c);rho=np.outer(psi,psi.conj())
        for i,op in enumerate(ops[start:],start):
            check_cancel(cancel)
            if op.kind=="gate": rho=density_local(rho,unitary(op.gate,resolve(c,op,s.bindings),op.matrix),op.qubits,c.qubits)
            elif op.kind in ("reset","channel"):
                ks=kraus("reset") if op.kind=="reset" else kraus(op.gate,resolve(c,op,s.bindings)[0])
                total=np.zeros_like(rho)
                for k in ks: total+=density_local(rho,k,op.qubits,c.qubits)
                rho=total
            elif op.kind not in ("measure","barrier"): raise UnsupportedOperation(op.kind)
            if progress: progress(i+1,len(ops))
        checked_density(rho); p=probabilities(rho); semantics="unconditioned_ensemble_premeasurement"
    else:
        if s.backend=="qiskit_cpu": a=qiskit_state(c,ops,s)
        else:
            if a is None:a=initial(c)
            for i,op in enumerate(ops[start:],start):
                check_cancel(cancel)
                if op.kind=="gate": a=local_apply(a,unitary(op.gate,resolve(c,op,s.bindings),op.matrix),op.qubits,c.qubits)
                if progress: progress(i+1,len(ops))
        checked_state(a); p=probabilities(a); semantics="pure_premeasurement"
        if mode=="terminal_shots":
            counts=terminal_counts(p,mapping,width,s.shots,s.seed,cancel)
    check_cancel(cancel)
    manifest={"schema_version":1,"circuit_hash":simulation_hash(c),"mode":mode,"requested_mode":s.mode,
              "backend":s.backend,"precision":s.precision,"seed":s.seed,"seed_derivation":"PCG64-SeedSequence-index-v1",
              "shots":sum(counts.values()),"bindings":dict(s.bindings),"basis_order":"qubit0_lsb",
              "semantics":semantics,"boundary":len(ops),"classical_width":width,
              "measurement_map":mapping,"implicit_all":s.implicit_all,"approximation":"none_intentional",
              "numpy":np.__version__,"python":platform.python_version(),"platform":platform.platform(),
              "estimate":{"peak_bytes":est.peak_bytes,"work":est.work},"status":"complete",
              "diagnostics":{"norm":None if a is None else float(np.vdot(a,a).real),"trace":None if rho is None else float(np.trace(rho).real),"probability_sum":None if p is None else float(p.sum())},
              "backend_version":np.__version__ if s.backend=="reference_cpu" else version("qiskit")}
    manifest["counts_hash"]=hashlib.sha256(canonical(counts)).hexdigest()
    manifest["record_hash"]=hashlib.sha256(canonical({"classical_record":reg,"trace":trace})).hexdigest()
    manifest["array_hashes"]={name:hashlib.sha256(arr.astype(arr.dtype.newbyteorder("<"),copy=False).tobytes()).hexdigest() for name,arr in (("statevector",a),("density",rho),("probabilities",p)) if arr is not None}
    digest=hashlib.sha256(canonical(manifest))
    for arr in (a,rho,p):
        if arr is not None: digest.update(arr.astype(arr.dtype.newbyteorder("<"),copy=False).tobytes())
    digest.update(canonical(counts)); manifest["scientific_hash"]=digest.hexdigest()
    manifest["duration_seconds"]=perf_counter()-started
    return RunResult(mode,semantics,readonly(a),readonly(rho),readonly(p),MappingProxyType(counts),width,reg,trace,MappingProxyType(manifest))
