"""Lossless scientific result arrays plus checked file hashes."""
import csv, json, hashlib, os, tempfile
from pathlib import Path
import numpy as np
from .errors import StorageError, ValidationError, ResourceLimit
from .project import canonical,circuit_dict,from_dict
from .assets import writer,loader

def hash_file(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def write_run(c,result,path):
    path=Path(path)
    if path.exists(): raise StorageError("output directory exists")
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as d:
        root=Path(d)/"result"; root.mkdir()
        arrays={}
        for name in ("statevector","density","probabilities"):
            v=getattr(result,name)
            if v is not None: arrays[name]=v
        np.savez(root/"arrays.npz",**arrays)
        (root/"circuit.json").write_bytes(canonical(circuit_dict(c,writer(root/"circuit.assets"))))
        (root/"counts.json").write_bytes(canonical(dict(result.counts)))
        with (root/"counts.csv").open("w",newline="",encoding="utf-8") as f:
            w=csv.writer(f);w.writerow(["classical_bits","count"]);w.writerows(sorted(result.counts.items()))
        if result.probabilities is not None and len(result.probabilities)<=65536:
            with (root/"probabilities.csv").open("w",newline="",encoding="utf-8") as f:
                w=csv.writer(f);w.writerow(["basis","probability"])
                w.writerows((format(i,f"0{c.qubits}b"),format(p,".17g")) for i,p in enumerate(result.probabilities))
        manifest=dict(result.manifest)
        manifest["artifacts"]={p.relative_to(root).as_posix():{"sha256":hash_file(p),"bytes":p.stat().st_size} for p in root.rglob("*") if p.is_file()}
        manifest["trace"]=result.trace
        (root/"manifest.json").write_bytes(canonical(manifest))
        os.replace(root,path)
    return path/"manifest.json"

def load_run(path):
    from .reference import RunResult, readonly, probabilities, checked_state, checked_density
    from .project import strict_object,reject_constant
    from types import MappingProxyType
    import zipfile
    path=Path(path); root=path.parent
    def read_json(p,cap=32*1024**2):
        with p.open("rb") as f: data=f.read(cap+1)
        if len(data)>cap: raise ResourceLimit("JSON artifact too large")
        return json.loads(data,object_pairs_hook=strict_object,parse_constant=reject_constant)
    d=read_json(path)
    if d.get("schema_version")!=1 or d.get("status")!="complete": raise ValidationError("invalid run manifest")
    for name in ("arrays.npz","circuit.json","counts.json"):
        if name not in d.get("artifacts",{}): raise ValidationError("artifact missing")
        p=root/name; m=d["artifacts"][name]
        if p.is_symlink() or not p.is_file() or p.stat().st_size>512*1024**2 or p.stat().st_size!=m["bytes"] or hash_file(p)!=m["sha256"]:
            raise ValidationError("artifact integrity failure: "+name)
    c=from_dict(read_json(root/"circuit.json"),loader(root/"circuit.assets"))
    with zipfile.ZipFile(root/"arrays.npz") as z:
        names=z.namelist()
        if len(names)!=len(set(names)) or set(names)-{"statevector.npy","density.npy","probabilities.npy"} or sum(x.file_size for x in z.infolist())>512*1024**2:
            raise ValidationError("invalid or oversized NPZ")
        # Validate NPY headers before NumPy allocates their declared shape.
        for info in z.infolist():
            with z.open(info) as f:
                ver=np.lib.format.read_magic(f)
                if ver==(1,0): shape,_,dtype=np.lib.format.read_array_header_1_0(f)
                elif ver==(2,0): shape,_,dtype=np.lib.format.read_array_header_2_0(f)
                else: raise ValidationError("unsupported NPY header")
                expected=(1<<c.qubits,)* (2 if info.filename=="density.npy" else 1)
                dt=np.dtype("float64" if info.filename=="probabilities.npy" else "complex128")
                if shape!=expected or dtype!=dt or np.prod(shape,dtype=object)*dtype.itemsize>info.file_size:
                    raise ValidationError("invalid array header")
    with np.load(root/"arrays.npz",allow_pickle=False) as z:
        a={k:z[k] for k in z.files}
    if "statevector" in a: checked_state(a["statevector"])
    if "density" in a: checked_density(a["density"])
    p=a.get("probabilities")
    if p is not None and (not np.isfinite(p).all() or p.min()<0 or abs(p.sum()-1)>1e-10): raise ValidationError("invalid probability artifact")
    counts=read_json(root/"counts.json")
    if sum(counts.values())!=d["shots"]: raise ValidationError("count total mismatch")
    r=RunResult(d["mode"],d["semantics"],readonly(a.get("statevector")),readonly(a.get("density")),readonly(p),MappingProxyType(counts),d["classical_width"],None,tuple(d.get("trace",[])),MappingProxyType(d))
    return c,r

def export_result(result,path,format):
    path=Path(path)
    if path.exists(): raise StorageError("output exists")
    if format=="npz":
        with path.open("xb") as f: np.savez(f,**{k:getattr(result,k) for k in ("statevector","density","probabilities") if getattr(result,k) is not None})
    elif format=="json":
        path.write_bytes(canonical({"manifest":dict(result.manifest),"counts":dict(result.counts)}))
    elif format=="csv":
        with path.open("x",newline="",encoding="utf-8") as f:
            w=csv.writer(f)
            if result.counts: w.writerow(["classical_bits","count"]);w.writerows(sorted(result.counts.items()))
            elif result.probabilities is not None:
                w.writerow(["basis","probability"]);n=len(result.probabilities).bit_length()-1
                w.writerows((format_int(i,n),format_float(p)) for i,p in enumerate(result.probabilities))
            else: raise ValidationError("no CSV probability/count payload")
    else: raise ValidationError("unsupported result export")
    return path

def format_int(x,n): return f"{x:0{n}b}"
def format_float(x): return f"{x:.17g}"
