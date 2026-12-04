"""Local matrix indices use operand zero as the least significant bit."""
import numpy as np
from .errors import ValidationError

I = np.eye(2, dtype=np.complex128)
X = np.array([[0, 1], [1, 0]], dtype=np.complex128)
Y = np.array([[0, -1j], [1j, 0]], dtype=np.complex128)
Z = np.diag([1, -1]).astype(np.complex128)
H = np.array([[1, 1], [1, -1]], dtype=np.complex128) / np.sqrt(2)
FIXED = {"i": I, "id": I, "x": X, "y": Y, "z": Z, "h": H,
         "s": np.diag([1, 1j]), "sdg": np.diag([1, -1j]),
         "t": np.diag([1, np.exp(1j*np.pi/4)]),
         "tdg": np.diag([1, np.exp(-1j*np.pi/4)])}
for _m in FIXED.values():
    _m.setflags(write=False)
REGISTRY = {**{k: (1, 0) for k in FIXED},
            **{k: (1, 1) for k in ("rx","ry","rz","p")},
            "u": (1, 3), "cx": (2, 0), "cz": (2, 0),
            "swap": (2, 0), "cp": (2, 1), "ccx": (3, 0)}

def unitary(name, params=(), custom=None):
    if name == "custom":
        a = np.asarray(custom, dtype=np.complex128)
        if a.shape not in ((2,2),(4,4)) or not np.isfinite(a).all():
            raise ValidationError("custom: expected finite 2x2 or 4x4 matrix")
        if np.linalg.norm(a.conj().T @ a - np.eye(len(a)), ord=2) > 1e-10:
            raise ValidationError("custom matrix is not unitary")
        return a.copy()
    if name not in REGISTRY or len(params) != REGISTRY[name][1]:
        raise ValidationError(f"unknown gate or wrong parameter count: {name}")
    if not all(np.isfinite(p) for p in params):
        raise ValidationError("nonfinite gate parameter")
    if name in FIXED:
        return FIXED[name].copy()
    if name in ("rx","ry","rz"):
        a = params[0]/2
        return np.cos(a)*I - 1j*np.sin(a)*{"rx":X,"ry":Y,"rz":Z}[name]
    if name == "p":
        return np.diag([1,np.exp(1j*params[0])])
    if name == "u":
        t,p,l = params
        return np.array([[np.cos(t/2),-np.exp(1j*l)*np.sin(t/2)],
                         [np.exp(1j*p)*np.sin(t/2),np.exp(1j*(p+l))*np.cos(t/2)]])
    if name in ("cz","cp"):
        return np.diag([1,1,1,-1 if name=="cz" else np.exp(1j*params[0])])
    perm = {"cx":[0,3,2,1], "swap":[0,2,1,3], "ccx":[0,1,2,7,4,5,6,3]}[name]
    return np.eye(len(perm),dtype=np.complex128)[:,perm]

def local_apply(state, matrix, qubits, n):
    axes = [n-1-q for q in reversed(qubits)]
    order = [i for i in range(n) if i not in axes] + axes
    inv = np.argsort(order)
    blocks = state.reshape((2,)*n).transpose(order).reshape(-1, 1<<len(qubits))
    return (blocks @ matrix.T).reshape((2,)*n).transpose(inv).reshape(-1)

def kraus(name, p=None):
    if name == "reset":
        return (np.array([[1,0],[0,0]],complex),np.array([[0,1],[0,0]],complex))
    if p is None or not np.isfinite(p) or not 0 <= p <= 1:
        raise ValidationError("channel probability must be in [0,1]")
    if name in ("bit_flip","phase_flip"):
        return (np.sqrt(1-p)*I,np.sqrt(p)*(X if name=="bit_flip" else Z))
    if name == "depolarizing":
        return (np.sqrt(1-3*p/4)*I, *(np.sqrt(p/4)*a for a in (X,Y,Z)))
    if name == "amplitude_damping":
        return (np.diag([1,np.sqrt(1-p)]),np.array([[0,np.sqrt(p)],[0,0]]))
    raise ValidationError(f"unknown channel {name}")
