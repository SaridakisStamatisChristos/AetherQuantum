"""Ordered reductions and observables. Mixed marginal entropy is not an entanglement test."""
import numpy as np
from .errors import ValidationError, NumericalError, ResourceLimit
from .model import integer
from .gates import FIXED, local_apply
from .reference import marginal, checked_state, checked_density

def state_shape(state):
    a=np.asarray(state,dtype=np.complex128)
    if a.ndim not in (1,2) or not len(a) or len(a)&(len(a)-1) or (a.ndim==2 and a.shape!=(len(a),len(a))):
        raise ValidationError("expected power-of-two vector or square density")
    if a.ndim==1: checked_state(a)
    else:
        checked_density(a)
        if len(a)>1024: raise ResourceLimit("density analysis cap")
        if np.linalg.eigvalsh(a)[0]<-1e-10: raise NumericalError("density not positive semidefinite")
    return a,len(a).bit_length()-1

def subsystem(qubits,n):
    q=tuple(qubits)
    if len(q)!=len(set(q)): raise ValidationError("duplicate subsystem")
    for k in q: integer(k,0,n-1,"subsystem")
    return q

def partition(state,qubits,n):
    q=subsystem(qubits,n)
    axes=[n-1-i for i in reversed(q)]
    rest=[i for i in range(n) if i not in axes]
    return state.reshape((2,)*n).transpose(axes+rest).reshape(1<<len(q),-1)

def reduced_density(state,qubits):
    a,n=state_shape(state); q=subsystem(qubits,n)
    if len(q)>10: raise ResourceLimit("reduced density width cap 10")
    if a.ndim==1:
        m=partition(a,q,n)
        return m@m.conj().T
    axes=[n-1-i for i in reversed(q)]
    rest=[i for i in range(n) if i not in axes]
    order=axes+rest+[n+i for i in axes]+[n+i for i in rest]
    d=1<<len(q); e=1<<(n-len(q))
    return np.trace(a.reshape((2,)*(2*n)).transpose(order).reshape(d,e,d,e),axis1=1,axis2=3)

def bloch(state,qubit=0):
    rho=reduced_density(state,[qubit])
    return np.array([2*rho[0,1].real,-2*rho[0,1].imag,(rho[0,0]-rho[1,1]).real])

def entropy(rho):
    a,_=state_shape(rho)
    if a.ndim!=2: raise ValidationError("entropy expects density matrix")
    ev=np.linalg.eigvalsh(a); ev=ev[ev>0]
    return float(-np.sum(ev*np.log2(ev)))

def schmidt(state,qubits):
    a,n=state_shape(state)
    if a.ndim!=1: raise ValidationError("Schmidt spectrum requires pure state")
    if min(len(qubits),n-len(qubits))>10: raise ResourceLimit("Schmidt matrix cap")
    return np.linalg.svd(partition(a,qubits,n),compute_uv=False)

def entanglement_entropy(state,qubits):
    p=schmidt(state,qubits)**2
    p=p[p>0]
    return float(-np.sum(p*np.log2(p)))

def purity(rho):
    a,_=state_shape(rho)
    if a.ndim!=2: raise ValidationError("purity expects density matrix")
    return float(np.vdot(a,a).real)

def expectation(state,paulis):
    a,n=state_shape(state)
    b=a.copy()
    for q,p in paulis.items():
        integer(q,0,n-1,"Pauli qubit")
        if p.lower() not in ("i","x","y","z"): raise ValidationError("invalid Pauli")
        if a.ndim==1: b=local_apply(b,FIXED[p.lower()],(q,),n)
        else: b=local_apply(b.reshape(-1),FIXED[p.lower()],(n+q,),2*n).reshape(a.shape)
    value=np.vdot(a,b) if a.ndim==1 else np.trace(b)
    if abs(value.imag)>1e-9: raise NumericalError("non-real Hermitian expectation")
    return float(value.real)

def variance(state,paulis):
    return max(0,1-expectation(state,paulis)**2)

def fidelity(pure,target):
    a,n=state_shape(pure); b,m=state_shape(target)
    if a.ndim!=1 or n!=m: raise ValidationError("fidelity requires matching pure target")
    return float(abs(np.vdot(a,b))**2 if b.ndim==1 else np.vdot(a,b@a).real)

def trace_distance(rho,sigma):
    a,n=state_shape(rho); b,m=state_shape(sigma)
    if a.ndim!=2 or b.ndim!=2 or n!=m: raise ValidationError("trace distance needs matching density matrices")
    return float(np.abs(np.linalg.eigvalsh(a-b)).sum()/2)

def top_probabilities(p,k=32):
    p=np.asarray(p)
    if type(k) is not int or k<1: raise ValidationError("positive top-k required")
    if p.ndim!=1 or not len(p) or not np.isrealobj(p) or not np.isfinite(p).all() or p.min()<0 or abs(p.sum()-1)>1e-10:raise ValidationError("invalid probability distribution")
    # Deterministic ordering including boundary ties, without allocating a dense permutation.
    if k>=len(p): indices=np.arange(len(p))
    else:
        threshold=np.partition(p,len(p)-k)[len(p)-k]
        greater=np.flatnonzero(p>threshold)
        ties=np.flatnonzero(p==threshold)[:k-len(greater)]
        indices=np.concatenate((greater,ties))
    indices=indices[np.lexsort((indices,-p[indices]))]
    return [(int(i),float(p[i])) for i in indices],max(0.,float(p.sum()-p[indices].sum()))
