"""Local file exchange envelope, version 1. No peer service or execution."""
import hashlib,json,os,tempfile
from pathlib import Path
import numpy as np
from .errors import ValidationError,ResourceLimit,StorageError
from .project import canonical,strict_object,reject_constant
import re
from .initial_states import ArrayState
from .assets import writer,loader,encode
from .reference import checked_state,checked_density,readonly

def export_exchange(result,path,kind=None):
    if kind=="counts":return export_counts(result,path)
    state=result.statevector if result.statevector is not None else result.density
    if result.manifest.get("status")!="complete":raise ValidationError("complete run required for exchange")
    if state is None:raise ValidationError("no state payload available")
    actual="statevector" if state.ndim==1 else "density"
    if kind is not None and kind!=actual:raise ValidationError("exchange kind does not match state")
    path=Path(path)
    if path.exists():raise StorageError("exchange output exists")
    path.parent.mkdir(parents=True,exist_ok=True)
    asset=ArrayState.from_array(actual,state)
    meta,data=encode(asset)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        root=Path(tmp)/"exchange";root.mkdir()
        writer(root)(meta,data)
        doc={"format":"aether.exchange/1","schema_version":1,
             "producer":{"name":"AetherQuantum","version":"1.0.0.dev0","revision":result.manifest.get("revision","unrecorded")},
             "kind":"quantum."+actual,"artifact_id":meta["sha256"],"source_hash":result.manifest["scientific_hash"],
             "payload":{**meta,"encoding":"npy"},
             "axes":[{"name":"basis_index","order":"qubit0_lsb","units":"dimensionless"}] if actual=="statevector" else [{"name":x,"order":"qubit0_lsb","units":"dimensionless"} for x in ("row_basis","column_basis")],
             "metadata":{"basis_order":"qubit0_lsb","precision":"complex128","state_semantics":result.semantics,"approximation":"none_intentional"},
             "provenance":{"input_ids":[result.manifest["circuit_hash"]],"transformations":["lossless_npy"],"run_manifest":dict(result.manifest)}}
        (root/"exchange.json").write_bytes(canonical(doc))
        os.replace(root,path)
    return path/"exchange.json"

def load_exchange(path):
    try:return _load_exchange(path)
    except (KeyError,TypeError,AttributeError,ValueError,RecursionError) as e:raise ValidationError("malformed exchange artifact: "+str(e)) from e
    except OSError as e:raise StorageError(str(e)) from e

def _load_exchange(path):
    path=Path(path)
    if path.is_symlink():raise ValidationError("exchange manifest symlink")
    with path.open("rb") as f:raw=f.read(4*1024**2+1)
    if len(raw)>4*1024**2:raise ResourceLimit("exchange manifest cap")
    doc=json.loads(raw,object_pairs_hook=strict_object,parse_constant=reject_constant)
    if not isinstance(doc,dict):raise ValidationError("exchange must be an object")
    if doc.get("format")!="aether.exchange/1" or doc.get("schema_version")!=1:raise ValidationError("unknown exchange major version")
    if doc.get("kind")=="quantum.counts":return load_counts(path,doc)
    kind={"quantum.statevector":"statevector","quantum.density":"density"}.get(doc.get("kind"))
    if kind is None:raise ValidationError("unsupported exchange kind")
    if not isinstance(doc.get("source_hash"),str) or not re.fullmatch("[0-9a-f]{64}",doc["source_hash"]):raise ValidationError("invalid source hash")
    meta=doc.get("metadata",{})
    if not isinstance(meta,dict):raise ValidationError("invalid exchange metadata")
    if meta.get("basis_order")!="qubit0_lsb" or meta.get("precision")!="complex128" or meta.get("approximation")!="none_intentional":raise ValidationError("incompatible basis/precision/approximation")
    axes=doc.get("axes",[])
    required=["basis_index"] if kind=="statevector" else ["row_basis","column_basis"]
    if not isinstance(axes,list) or any(not isinstance(a,dict) for a in axes):raise ValidationError("invalid exchange axes")
    if [a.get("name") for a in axes]!=required or any(a.get("units")!="dimensionless" or a.get("order")!="qubit0_lsb" for a in axes):raise ValidationError("incompatible axes")
    if not isinstance(doc.get("payload"),dict):raise ValidationError("invalid exchange payload")
    payload=dict(doc["payload"])
    if payload.pop("encoding",None)!="npy":raise ValidationError("unsupported payload encoding")
    if doc.get("artifact_id")!=payload.get("sha256"):raise ValidationError("artifact identity mismatch")
    shape=payload.get("shape",[])
    if not isinstance(shape,list) or not shape or type(shape[0]) is not int or shape[0]<2 or shape[0]&(shape[0]-1):raise ValidationError("basis shape")
    state=loader(path.parent)(payload,kind,shape[0].bit_length()-1).array()
    if kind=="statevector":checked_state(state)
    else:
        checked_density(state)
        if np.linalg.eigvalsh(state)[0]<-1e-10:raise ValidationError("nonpositive density")
    provenance=doc.get("provenance")
    if not isinstance(provenance,dict) or not isinstance(provenance.get("run_manifest"),dict):raise ValidationError("missing run provenance")
    run=provenance["run_manifest"]
    if run.get("scientific_hash")!=doc["source_hash"] or run.get("semantics")!=meta.get("state_semantics") or run.get("basis_order")!="qubit0_lsb":raise ValidationError("source provenance inconsistent")
    if run.get("array_hashes",{}).get(kind)!=hashlib.sha256(state.astype("<c16",copy=False).tobytes()).hexdigest():raise ValidationError("source array digest mismatch")
    return readonly(state),doc

def export_counts(result,path):
    if result.manifest.get("status")!="complete" or not result.counts:raise ValidationError("complete sampled run required")
    counts=dict(result.counts);data=canonical(counts);digest=hashlib.sha256(data).hexdigest()
    if digest!=result.manifest.get("counts_hash"):raise ValidationError("counts digest mismatch")
    path=Path(path)
    if path.exists():raise StorageError("exchange output exists")
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        root=Path(tmp)/"exchange";root.mkdir();name=digest+".json";(root/name).write_bytes(data)
        doc={"format":"aether.exchange/1","schema_version":1,
             "producer":{"name":"AetherQuantum","version":"1.0.0.dev0","revision":result.manifest.get("revision","unrecorded")},
             "kind":"quantum.counts","artifact_id":digest,"source_hash":result.manifest["scientific_hash"],
             "payload":{"file":name,"sha256":digest,"bytes":len(data),"encoding":"json","dtype":"uint64","shape":[len(counts)]},
             "axes":[{"name":"classical_bitstring","order":"cbit0_lsb","units":"dimensionless"}],
             "metadata":{"classical_width":result.classical_width,"measurement_map":result.manifest["measurement_map"],"shots":result.manifest["shots"],"seed":result.manifest["seed"],"sampler_version":result.manifest["seed_derivation"],"state_semantics":result.semantics},
             "provenance":{"input_ids":[result.manifest["circuit_hash"]],"transformations":["lossless_counts_json"],"run_manifest":dict(result.manifest)}}
        (root/"exchange.json").write_bytes(canonical(doc));os.replace(root,path)
    return path/"exchange.json"

def load_counts(path,doc):
    from types import MappingProxyType
    try:
        payload=doc["payload"];meta=doc["metadata"];run=doc["provenance"]["run_manifest"]
        digest=payload["sha256"];size=payload["bytes"]
        if not isinstance(digest,str) or not re.fullmatch("[0-9a-f]{64}",digest) or payload["file"]!=digest+".json" or doc["artifact_id"]!=digest:raise ValidationError("unsafe counts artifact")
        if type(size) is not int or not 1<=size<=32*1024**2:raise ResourceLimit("counts file cap")
        if payload["encoding"]!="json" or payload["dtype"]!="uint64" or doc["axes"]!=[{"name":"classical_bitstring","order":"cbit0_lsb","units":"dimensionless"}]:raise ValidationError("counts encoding or axes mismatch")
        if doc["source_hash"]!=run["scientific_hash"] or digest!=run["counts_hash"]:raise ValidationError("counts provenance mismatch")
        for key in ("classical_width","measurement_map","shots","seed"):
            if meta[key]!=run[key]:raise ValidationError("counts metadata mismatch: "+key)
        if meta["sampler_version"]!=run["seed_derivation"] or meta["state_semantics"]!=run["semantics"]:raise ValidationError("counts sampler/semantics mismatch")
        width=meta["classical_width"];shots=meta["shots"]
        if type(width) is not int or not 1<=width<=64 or type(shots) is not int or not 1<=shots<=1000000:raise ValidationError("counts width or shots")
        p=path.parent/payload["file"]
        if p.is_symlink() or not p.is_file() or p.stat().st_size!=size:raise ValidationError("counts asset missing or unsafe")
        with p.open("rb") as stream:data=stream.read(size+1)
        if len(data)!=size or hashlib.sha256(data).hexdigest()!=digest:raise ValidationError("counts artifact hash mismatch")
        counts=json.loads(data,object_pairs_hook=strict_object,parse_constant=reject_constant)
        if not isinstance(counts,dict) or payload["shape"]!=[len(counts)] or any(len(k)!=width or set(k)-{"0","1"} or type(v) is not int or v<1 for k,v in counts.items()) or sum(counts.values())!=shots:raise ValidationError("invalid counts payload")
        return MappingProxyType(counts),doc
    except (KeyError,TypeError,AttributeError,ValueError) as e:raise ValidationError("invalid counts envelope") from e
