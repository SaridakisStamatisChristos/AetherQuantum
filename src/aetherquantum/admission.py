from dataclasses import dataclass, field
from .model import validate_circuit, integer, resolve
from .errors import ValidationError, ResourceLimit, UnsupportedOperation
from .initial_states import ArrayState
from .gates import kraus
from .model import ParameterDecl, number

@dataclass(frozen=True)
class RunSpec:
    mode: str="statevector"
    backend: str="reference_cpu"
    shots: int=1024
    seed: int=42
    bindings: dict=field(default_factory=dict)
    precision: str="complex128"
    implicit_all: bool=False
    memory_budget: int|None=None
    work_budget: int=2_000_000_000
    boundary: int|None=None

@dataclass(frozen=True)
class ResourceEstimate:
    raw_bytes: int
    peak_bytes: int
    work: int
    budget_bytes: int
    effective_mode: str

def estimate(c,s):
    validate_circuit(c)
    if s.precision!="complex128": raise UnsupportedOperation("reference precision complex128 only")
    if s.mode not in ("statevector","terminal_shots","trajectory","density"): raise UnsupportedOperation("unknown mode")
    if s.backend not in ("reference_cpu","qiskit_cpu"): raise UnsupportedOperation("unknown backend")
    integer(s.seed,0,2**128-1,"seed")
    integer(s.shots,1,1_000_000,"shots")
    integer(s.work_budget,1,2_000_000_000_000,"work_budget")
    if s.boundary is not None: integer(s.boundary,0,len(c.operations),"boundary")
    ops=c.operations[:s.boundary]
    for key,value in s.bindings.items():
        if key not in dict(c.parameters): raise ValidationError("unknown binding")
        decl=dict(c.parameters)[key]
        if isinstance(decl,ParameterDecl):decl.resolve(value)
        else:number(value,"binding")
    for op in ops:
        p=resolve(c,op,s.bindings)
        if op.kind=="channel":kraus(op.gate,p[0])
    seen_measure=False; dynamic=False; noisy=False; mid=False
    for op in ops:
        if op.kind=="measure": seen_measure=True
        elif op.kind!="barrier" and seen_measure: dynamic=True; mid=True
        if op.kind=="reset" or op.condition is not None: dynamic=True
        if op.kind=="channel": noisy=True
    mode=s.mode
    if mode=="terminal_shots" and dynamic: mode="trajectory"
    if mode=="statevector" and (dynamic or noisy): raise UnsupportedOperation("use trajectory or density for nonunitary operations")
    if mode in ("trajectory","terminal_shots") and noisy: raise UnsupportedOperation("noise requires density mode")
    if mode=="density" and (mid or any(o.condition is not None for o in ops)):
        raise UnsupportedOperation("density supports terminal measurement only")
    if s.backend=="qiskit_cpu" and (mode!="statevector" or any(o.kind not in ("gate","barrier") for o in ops)):
        raise UnsupportedOperation("Qiskit adapter admits unitary statevector only")
    if mode in ("trajectory","terminal_shots") and not seen_measure and not s.implicit_all:
        raise ValidationError("shots require explicit readout or implicit_all")
    if mode=="trajectory" and s.shots>10000: raise ResourceLimit("trajectory shot cap")
    if isinstance(c.initial_state,ArrayState) and c.initial_state.kind=="density" and mode!="density":raise UnsupportedOperation("mixed initial state requires density")
    if mode=="density" and c.qubits>10: raise ResourceLimit("density qubit cap 10")
    d=1<<c.qubits
    raw=16*(d*d if mode=="density" else d)
    peak=raw*(8 if mode=="density" else 6)
    if mode=="terminal_shots": peak+=16*s.shots+64*min(d,s.shots)
    if mode=="trajectory": peak+=128*s.shots
    try:
        import psutil
        budget=min(512*1024**2,psutil.virtual_memory().available//4)
    except (ImportError,OSError): budget=256*1024**2
    if s.memory_budget is not None: budget=integer(s.memory_budget,1,2**40,"memory_budget")
    work=sum((1<<min(3,len(o.qubits))) * (8 if o.kind=="channel" else 1) for o in ops)
    work=max(1,work)*(d*d if mode=="density" else d)*(s.shots if mode=="trajectory" else 1)
    if mode=="terminal_shots": work+=d*((s.shots+4095)//4096)+s.shots*max(1,sum(len(o.qubits) for o in ops if o.kind=="measure"))
    if peak>budget: raise ResourceLimit(f"estimated peak {peak} exceeds budget {budget}")
    if work>s.work_budget: raise ResourceLimit(f"estimated work {work} exceeds budget {s.work_budget}")
    return ResourceEstimate(raw,peak,work,budget,mode)
