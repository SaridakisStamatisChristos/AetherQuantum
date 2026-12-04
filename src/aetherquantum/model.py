from dataclasses import dataclass, field, replace
from uuid import uuid4, UUID
from math import isfinite
from typing import Optional
import numpy as np
from .gates import REGISTRY, unitary, kraus
from .errors import ValidationError, ResourceLimit
from .initial_states import ProductState, ArrayState, validate_initial

def uid():
    return str(uuid4())

def integer(v, lo, hi, path):
    if type(v) is not int or not lo <= v <= hi:
        raise ValidationError(f"{path}: expected integer {lo}..{hi}")
    return v

def number(v, path):
    try:
        if type(v) not in (int,float) or not isfinite(v):raise ValueError()
        return float(v)
    except (ValueError,OverflowError):raise ValidationError(f"{path}: expected finite number") from None

def identity(v):
    try:
        if not isinstance(v,str) or str(UUID(v)) != v: raise ValueError()
    except (ValueError,TypeError):
        raise ValidationError("invalid UUID") from None

@dataclass(frozen=True)
class Parameter:
    name: str

@dataclass(frozen=True)
class ParameterDecl:
    default: float
    lower: float|None=None
    upper: float|None=None
    unit: str="dimensionless"
    description: str=""

    def resolve(self,value):
        x=number(value,"parameter")
        lo=None if self.lower is None else number(self.lower,"lower bound")
        hi=None if self.upper is None else number(self.upper,"upper bound")
        if (lo is not None and hi is not None and lo>hi) or (lo is not None and x<lo) or (hi is not None and x>hi):
            raise ValidationError("parameter outside declared bounds")
        if self.unit not in ("rad","dimensionless") or not isinstance(self.description,str):
            raise ValidationError("invalid parameter declaration metadata")
        return x

def default_value(v):
    return v.resolve(v.default) if isinstance(v,ParameterDecl) else number(v,"parameter default")

@dataclass(frozen=True)
class Operation:
    kind: str
    qubits: tuple[int,...]
    gate: str = ""
    params: tuple = ()
    cbits: tuple[int,...] = ()
    condition: Optional[tuple[int,int]] = None
    matrix: Optional[tuple] = None
    id: str = field(default_factory=uid)

@dataclass(frozen=True)
class Circuit:
    qubits: int
    classical_bits: int = 0
    operations: tuple[Operation,...] = ()
    global_phase_rad: float = 0.0
    initial_state: object = 0
    parameters: tuple[tuple[str,float],...] = ()
    name: str = "Circuit"
    id: str = field(default_factory=uid)

    @classmethod
    def empty(cls, qubits, classical_bits=0):
        c = cls(qubits,classical_bits)
        validate_circuit(c)
        return c

    def append(self, op):
        c=replace(self,operations=self.operations+(op,))
        validate_circuit(c)
        return c

    def gate(self, name, qubits, *params, condition=None, matrix=None):
        if matrix is not None and (len(matrix) not in (2,4) or any(len(row)!=len(matrix) for row in matrix)):
            raise ValidationError("custom matrix must be 2x2 or 4x4")
        mat = None if matrix is None else tuple(tuple(complex(v) for v in row) for row in matrix)
        return self.append(Operation("gate",tuple(qubits),name,tuple(params),condition=condition,matrix=mat))
    def inverse(self, bindings=None):
        """Inverse unitary sequence; resolve parameters explicitly, retain phase."""
        if any(o.kind not in ("gate","barrier") or o.condition is not None for o in self.operations):
            raise ValidationError("inverse requires unconditional unitary circuit")
        ops=[]
        for o in reversed(self.operations):
            p=resolve(self,o,bindings)
            name=o.gate
            matrix=o.matrix
            if o.kind=="gate":
                if name in ("s","sdg","t","tdg"): name={"s":"sdg","sdg":"s","t":"tdg","tdg":"t"}[name]
                elif name in ("rx","ry","rz","p","cp"): p=(-p[0],)
                elif name=="u": p=(-p[0],-p[2],-p[1])
                elif name=="custom": matrix=tuple(tuple(v.conjugate() for v in col) for col in zip(*matrix))
            ops.append(replace(o,gate=name,params=p,matrix=matrix,id=uid()))
        return validate_circuit(replace(self,operations=tuple(ops),global_phase_rad=-self.global_phase_rad,initial_state=0,id=uid()))
    def h(self,q): return self.gate("h",(q,))
    def x(self,q): return self.gate("x",(q,))
    def y(self,q): return self.gate("y",(q,))
    def z(self,q): return self.gate("z",(q,))
    def cx(self,c,t): return self.gate("cx",(c,t))
    def ry(self,q,theta): return self.gate("ry",(q,),theta)
    def rx(self,q,theta): return self.gate("rx",(q,),theta)
    def rz(self,q,theta): return self.gate("rz",(q,),theta)
    def measure(self,qubits,cbits): return self.append(Operation("measure",tuple(qubits),cbits=tuple(cbits)))
    def reset(self,q): return self.append(Operation("reset",(q,)))
    def channel(self,name,q,p): return self.append(Operation("channel",(q,),name,(p,)))

def resolve(c, op, bindings=None):
    decls=dict(c.parameters)
    values={k:default_value(v) for k,v in decls.items()}
    for k,v in (bindings or {}).items():
        if k not in values:raise ValidationError(f"unknown parameter: {k}")
        values[k]=decls[k].resolve(v) if isinstance(decls[k],ParameterDecl) else number(v,k)
    return tuple(number(values[p.name] if isinstance(p,Parameter) and p.name in values else p,"parameter") for p in op.params)

def validate_circuit(c):
    if type(c.qubits) is not int or not 1<=c.qubits<=24:
        raise ResourceLimit("qubit width must be 1..24")
    integer(c.classical_bits,0,64,"classical_bits")
    number(c.global_phase_rad,"global_phase_rad")
    identity(c.id)
    if not isinstance(c.operations,tuple) or len(c.operations)>100000:
        raise ResourceLimit("operation limit 100000")
    if not isinstance(c.parameters,tuple) or len(dict(c.parameters))!=len(c.parameters):
        raise ValidationError("invalid parameter declarations")
    for k,v in c.parameters:
        if not isinstance(k,str) or not k: raise ValidationError("parameter name")
        default_value(v)
    if not isinstance(c.name,str) or len(c.name)>4096:raise ValidationError("invalid circuit name")
    if type(c.initial_state) is int:
        integer(c.initial_state,0,(1<<c.qubits)-1,"initial basis")
    elif isinstance(c.initial_state,tuple):
        if len(c.initial_state)!=(1<<c.qubits): raise ValidationError("initial vector length")
        if not all(np.isfinite(x) for x in c.initial_state): raise ValidationError("initial state nonfinite")
        if abs(sum(abs(x)**2 for x in c.initial_state)-1)>1e-10: raise ValidationError("initial state norm")
    else:
        validate_initial(c.initial_state,c.qubits)
    seen=set()
    for op in c.operations:
        if not isinstance(op,Operation) or not isinstance(op.qubits,tuple) or not isinstance(op.params,tuple) or not isinstance(op.cbits,tuple):
            raise ValidationError("operation must contain immutable tuples")
        identity(op.id)
        if op.id in seen: raise ValidationError("duplicate operation ID")
        seen.add(op.id)
        if not op.qubits or any(type(q) is not int for q in op.qubits) or len(set(op.qubits))!=len(op.qubits):
            raise ValidationError("empty or duplicate operands")
        for q in op.qubits: integer(q,0,c.qubits-1,"qubit")
        if op.kind not in ("gate","measure","reset","barrier","channel"):
            raise ValidationError("unknown operation kind")
        if op.condition is not None:
            if op.kind!="gate" or len(op.condition)!=2: raise ValidationError("condition only on gate")
            integer(op.condition[0],0,c.classical_bits-1,"condition bit")
            integer(op.condition[1],0,1,"condition value")
        if op.kind=="gate":
            p=resolve(c,op)
            if op.gate=="custom":
                if op.params or len(op.qubits)>2 or len(unitary("custom",custom=op.matrix))!=1<<len(op.qubits):
                    raise ValidationError("custom arity")
            elif op.gate not in REGISTRY or REGISTRY[op.gate]!=(len(op.qubits),len(p)) or op.matrix is not None:
                raise ValidationError("gate arity or parameters")
        elif op.kind=="channel":
            if len(op.qubits)!=1 or len(op.params)!=1 or op.matrix is not None:
                raise ValidationError("channel arity")
            kraus(op.gate,resolve(c,op)[0])
        else:
            if op.gate or op.params or op.matrix is not None: raise ValidationError("unexpected operation fields")
            if op.kind=="reset" and len(op.qubits)!=1: raise ValidationError("reset arity")
        if op.kind=="measure":
            if len(op.cbits)!=len(op.qubits) or any(type(b) is not int for b in op.cbits) or len(set(op.cbits))!=len(op.cbits):
                raise ValidationError("measurement mapping")
            for b in op.cbits: integer(b,0,c.classical_bits-1,"classical bit")
        elif op.cbits:
            raise ValidationError("unexpected classical destinations")
    return c
