"""Lossless scientific result arrays plus checked file hashes."""
import csv, json, hashlib, os, tempfile
from pathlib import Path
import numpy as np
from .errors import StorageError, ValidationError, ResourceLimit
from .project import canonical,circuit_dict,from_dict,simulation_hash
from .assets import writer,loader

def hash_file(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def write_run(c,result,path):
    path=Path(path)
    if result.manifest.get("status")!="complete" or result.manifest.get("circuit_hash")!=simulation_hash(c):raise ValidationError("run export requires a complete matching result, not a replay snapshot")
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
        if result.statevector is not None and len(result.statevector)<=65536:
            with (root/"amplitudes.csv").open("w",newline="",encoding="utf-8") as f:
                w=csv.writer(f);w.writerow(["basis","real","imag","probability"])
                w.writerows((format(i,f"0{c.qubits}b"),format_float(a.real),format_float(a.imag),format_float(abs(a)**2)) for i,a in enumerate(result.statevector))
        if result.density is not None and len(result.density)<=64:
            with (root/"density.csv").open("w",newline="",encoding="utf-8") as f:
                w=csv.writer(f);w.writerow(["row","column","real","imag"])
                w.writerows((i,j,format_float(a.real),format_float(a.imag)) for (i,j),a in np.ndenumerate(result.density))
        manifest=dict(result.manifest)
        manifest["artifacts"]={p.relative_to(root).as_posix():{"sha256":hash_file(p),"bytes":p.stat().st_size} for p in root.rglob("*") if p.is_file()}
        manifest["trace"]=result.trace
        manifest["classical_record"]=result.classical_record
        (root/"manifest.json").write_bytes(canonical(manifest))
        os.replace(root,path)
    return path/"manifest.json"

def load_run(path):
    import zipfile
    try:return _load_run(path)
    except (KeyError,TypeError,AttributeError,ValueError,RecursionError,zipfile.BadZipFile) as e:
        raise ValidationError("malformed run artifact: "+str(e)) from e
    except OSError as e:raise StorageError(str(e)) from e

def _load_run(path):
    from .reference import RunResult, readonly, probabilities, checked_state, checked_density
    from .project import strict_object,reject_constant
    from types import MappingProxyType
    import zipfile
    path=Path(path); root=path.parent
    if path.is_symlink():raise ValidationError("run manifest symlink")
    def read_json(p,cap=32*1024**2):
        with p.open("rb") as f: data=f.read(cap+1)
        if len(data)>cap: raise ResourceLimit("JSON artifact too large")
        return json.loads(data,object_pairs_hook=strict_object,parse_constant=reject_constant)
    d=read_json(path)
    if d.get("schema_version")!=1 or d.get("status")!="complete": raise ValidationError("invalid run manifest")
    artifacts=d.get("artifacts",{})
    if not isinstance(artifacts,dict) or not {"arrays.npz","circuit.json","counts.json"}<=set(artifacts):raise ValidationError("artifact missing")
    for name,m in artifacts.items():
        rel=Path(name)
        if rel.is_absolute() or ".." in rel.parts or "\\" in name or ":" in name or len(rel.parts)>2:raise ValidationError("unsafe artifact path")
        p=root/rel
        if len(rel.parts)>1 and (root/rel.parts[0]).is_symlink():raise ValidationError("symlink artifact directory")
        if p.is_symlink() or not p.is_file() or p.stat().st_size>512*1024**2 or p.stat().st_size!=m["bytes"] or hash_file(p)!=m["sha256"]:
            raise ValidationError("artifact integrity failure: "+name)
    c=from_dict(read_json(root/"circuit.json"),loader(root/"circuit.assets"))
    if simulation_hash(c)!=d.get("circuit_hash"):raise ValidationError("circuit hash mismatch")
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
    if "density" in a:
        checked_density(a["density"])
        if np.linalg.eigvalsh(a["density"])[0]<-1e-10:raise ValidationError("nonpositive density")
    p=a.get("probabilities")
    if p is not None and (not np.isfinite(p).all() or p.min()<0 or abs(p.sum()-1)>1e-10): raise ValidationError("invalid probability artifact")
    counts=read_json(root/"counts.json")
    width=d.get("classical_width")
    if type(width) is not int or not 0<=width<=64 or not isinstance(counts,dict) or any(len(k)!=width or set(k)-{"0","1"} or type(v) is not int or v<1 for k,v in counts.items()):raise ValidationError("invalid classical counts")
    if sum(counts.values())!=d["shots"]: raise ValidationError("count total mismatch")
    for name,arr in a.items():
        if d.get("array_hashes",{}).get(name)!=hashlib.sha256(arr.astype(arr.dtype.newbyteorder("<"),copy=False).tobytes()).hexdigest():raise ValidationError("scientific array hash mismatch")
    if p is not None:
        state=a.get("statevector",a.get("density"))
        if state is None or not np.allclose(p,probabilities(state),rtol=0,atol=1e-10):raise ValidationError("probabilities inconsistent with state")
    mode=d.get("mode")
    expected={"statevector":{"statevector","probabilities"},"terminal_shots":{"statevector","probabilities"},"trajectory":{"statevector"},"density":{"density","probabilities"}}
    if mode not in expected or set(a)!=expected[mode] or set(d.get("array_hashes",{}))!=set(a):raise ValidationError("mode/payload mismatch")
    if mode in ("statevector","density") and counts:raise ValidationError("unexpected sampled counts")
    if "record_hash" in d and d["record_hash"]!=hashlib.sha256(canonical({"classical_record":d.get("classical_record"),"trace":d.get("trace",[])})).hexdigest():raise ValidationError("classical record hash mismatch")
    scientific={k:v for k,v in d.items() if k not in ("scientific_hash","duration_seconds","artifacts","trace","classical_record")}
    digest=hashlib.sha256(canonical(scientific))
    for k in ("statevector","density","probabilities"):
        if k in a:digest.update(a[k].astype(a[k].dtype.newbyteorder("<"),copy=False).tobytes())
    digest.update(canonical(counts))
    if digest.hexdigest()!=d.get("scientific_hash"):raise ValidationError("scientific manifest hash mismatch")
    r=RunResult(d["mode"],d["semantics"],readonly(a.get("statevector")),readonly(a.get("density")),readonly(p),MappingProxyType(counts),d["classical_width"],d.get("classical_record"),tuple(tuple(x) for x in d.get("trace",[])),MappingProxyType(d))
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
