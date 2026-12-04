"""Bounded JSON documents; atomic replacement, no executable project content."""
import json, os, tempfile, hashlib
from pathlib import Path
from dataclasses import dataclass, field
from .model import Circuit, Operation, Parameter, uid, identity, validate_circuit
from .errors import ValidationError, StorageError, ResourceLimit

def strict_object(pairs):
    out={}
    for k,v in pairs:
        if k in out: raise ValidationError(f"duplicate key: {k}")
        out[k]=v
    return out

def reject_constant(v):
    raise ValidationError(f"nonfinite JSON constant {v}")

def canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")

def keys(obj, allowed, required=()):
    if not isinstance(obj,dict) or set(obj)-set(allowed) or set(required)-set(obj):
        raise ValidationError("unexpected or missing JSON fields")

def op_dict(op):
    d={"id":op.id,"kind":op.kind,"qubits":list(op.qubits)}
    if op.kind in ("gate","channel"):
        d.update(gate=op.gate,params=[{"parameter":p.name} if isinstance(p,Parameter) else p for p in op.params])
    if op.cbits: d["cbits"]=list(op.cbits)
    if op.condition is not None: d["condition"]={"cbit":op.condition[0],"equals":op.condition[1]}
    if op.matrix is not None: d["matrix"]=[[[v.real,v.imag] for v in row] for row in op.matrix]
    return d

def circuit_dict(c):
    initial={"kind":"basis","index":c.initial_state} if type(c.initial_state) is int else {"kind":"statevector","values":[[complex(v).real,complex(v).imag] for v in c.initial_state]}
    return {"id":c.id,"name":c.name,"qubits":c.qubits,"classical_bits":c.classical_bits,
            "global_phase_rad":c.global_phase_rad,"initial_state":initial,
            "parameters":dict(c.parameters),"operations":[op_dict(o) for o in c.operations]}

def simulation_hash(c):
    d=circuit_dict(c)
    d.pop("name"); d.pop("id")
    for op in d["operations"]: op.pop("id")
    return hashlib.sha256(canonical({"canonicalizer":1,"circuit":d})).hexdigest()

def from_dict(d):
    keys(d,("id","name","qubits","classical_bits","global_phase_rad","initial_state","parameters","operations"),("id","qubits","operations"))
    try:
        init=d.get("initial_state",{"kind":"basis","index":0})
        if init["kind"]=="basis":
            keys(init,("kind","index"),("index",)); initial=init["index"]
        elif init["kind"]=="statevector":
            keys(init,("kind","values"),("values",))
            if len(init["values"])>64: raise ResourceLimit("inline state limit 64")
            initial=tuple(complex(*v) for v in init["values"])
        else: raise ValidationError("unsupported initial state descriptor")
        ops=[]
        for o in d["operations"]:
            keys(o,("id","kind","qubits","gate","params","cbits","condition","matrix"),("id","kind","qubits"))
            cond=o.get("condition")
            if cond is not None: keys(cond,("cbit","equals"),("cbit","equals"))
            params=[]
            for p in o.get("params",[]):
                if isinstance(p,dict): keys(p,("parameter",),("parameter",)); p=Parameter(p["parameter"])
                params.append(p)
            matrix=o.get("matrix")
            if matrix is not None: matrix=tuple(tuple(complex(*v) for v in row) for row in matrix)
            ops.append(Operation(o["kind"],tuple(o["qubits"]),o.get("gate",""),tuple(params),tuple(o.get("cbits",[])),None if cond is None else (cond["cbit"],cond["equals"]),matrix,o["id"]))
        return validate_circuit(Circuit(d["qubits"],d.get("classical_bits",0),tuple(ops),d.get("global_phase_rad",0),initial,tuple(d.get("parameters",{}).items()),d.get("name","Circuit"),d["id"]))
    except (KeyError,TypeError,ValueError,AttributeError,OverflowError) as e:
        raise ValidationError(f"invalid circuit: {e}") from e

@dataclass(frozen=True)
class Project:
    circuits: tuple[Circuit,...]
    title: str="Quantum laboratory"
    project_id: str=field(default_factory=uid)
    runs: tuple=()
    view: dict=field(default_factory=dict)

def validate(project):
    identity(project.project_id)
    if not project.circuits or len({c.id for c in project.circuits})!=len(project.circuits): raise ValidationError("project needs unique circuits")
    for c in project.circuits: validate_circuit(c)
    return {"valid":True,"circuits":len(project.circuits)}

def save_project(project,path):
    validate(project)
    data=canonical({"schema_version":1,"project_id":project.project_id,"title":project.title,
                    "circuits":[circuit_dict(c) for c in project.circuits],"runs":project.runs,"view":project.view})
    if len(data)>32*1024**2: raise ResourceLimit("project JSON exceeds 32 MiB")
    path=Path(path); tmp=None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
            tmp=Path(f.name); f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
    except OSError as e: raise StorageError(str(e)) from e
    finally:
        if tmp is not None and tmp.exists(): tmp.unlink()

def load_project(path):
    try:
        with Path(path).open("rb") as f: raw=f.read(32*1024**2+1)
        if len(raw)>32*1024**2: raise ResourceLimit("project JSON exceeds 32 MiB")
        d=json.loads(raw,object_pairs_hook=strict_object,parse_constant=reject_constant)
        keys(d,("schema_version","project_id","title","circuits","runs","view"),("schema_version","project_id","circuits"))
        if type(d["schema_version"]) is not int or d["schema_version"]!=1: raise ValidationError("unsupported schema version")
        p=Project(tuple(from_dict(c) for c in d["circuits"]),d.get("title","Quantum laboratory"),d["project_id"],tuple(d.get("runs",[])),d.get("view",{}))
        validate(p); return p
    except OSError as e: raise StorageError(str(e)) from e
    except (ValueError,TypeError,RecursionError) as e: raise ValidationError(str(e)) from e
