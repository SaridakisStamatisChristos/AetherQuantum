"""Immutable state descriptors, distinct from a measured branch."""
from dataclasses import dataclass
import numpy as np
from .errors import ValidationError,ResourceLimit,UnsupportedOperation

@dataclass(frozen=True)
class ProductState:
    factors: tuple[tuple[complex,complex],...]

@dataclass(frozen=True)
class ArrayState:
    kind: str
    shape: tuple[int,...]
    data: bytes

    @classmethod
    def from_array(cls,kind,array):
        a=np.asarray(array,dtype="<c16")
        if a.nbytes>256*1024**2:raise ResourceLimit("initial state exceeds array cap")
        return cls(kind,tuple(a.shape),a.tobytes(order="C"))

    def array(self):
        return np.frombuffer(self.data,dtype="<c16").reshape(self.shape)

def validate_initial(state,n):
    if isinstance(state,ProductState):
        if not isinstance(state.factors,tuple) or len(state.factors)!=n:raise ValidationError("product state width")
        for f in state.factors:
            if not isinstance(f,tuple) or len(f)!=2 or not all(np.isfinite(v) for v in f) or abs(sum(abs(v)**2 for v in f)-1)>1e-10:
                raise ValidationError("product factors must be finite normalized pairs")
    elif isinstance(state,ArrayState):
        if state.kind not in ("statevector","density"):raise ValidationError("unknown initial array kind")
        if state.kind=="density" and n>10:raise ResourceLimit("initial density width cap 10")
        d=1<<n; shape=(d,) if state.kind=="statevector" else (d,d)
        if state.shape!=shape or not isinstance(state.data,bytes) or len(state.data)!=16*(d if state.kind=="statevector" else d*d):
            raise ValidationError("initial array shape or byte length")
        a=state.array()
        if not np.isfinite(a).all():raise ValidationError("initial array nonfinite")
        if state.kind=="statevector":
            if abs(np.vdot(a,a).real-1)>1e-10:raise ValidationError("initial vector norm")
        else:
            if abs(np.trace(a)-1)>1e-10 or np.max(np.abs(a-a.conj().T))>1e-10:raise ValidationError("invalid initial density trace/Hermiticity")
            if np.linalg.eigvalsh(a)[0]<-1e-10:raise ValidationError("initial density not positive semidefinite")
    else:raise ValidationError("invalid initial state descriptor")

def pure_array(state,n):
    if isinstance(state,ProductState):
        a=np.ones(1,dtype=np.complex128)
        for f in state.factors:a=np.kron(np.asarray(f,dtype=np.complex128),a)
        return a
    if isinstance(state,ArrayState):
        if state.kind!="statevector":raise UnsupportedOperation("mixed initial state requires density mode")
        return state.array().copy()
    return np.asarray(state,dtype=np.complex128).copy()
