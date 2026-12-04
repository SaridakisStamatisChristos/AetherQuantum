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
    path=Path(path)
    if path.is_symlink():raise ValidationError("exchange manifest symlink")
    with path.open("rb") as f:raw=f.read(4*1024**2+1)
    if len(raw)>4*1024**2:raise ResourceLimit("exchange manifest cap")
    doc=json.loads(raw,object_pairs_hook=strict_object,parse_constant=reject_constant)
    if not isinstance(doc,dict):raise ValidationError("exchange must be an object")
    if doc.get("format")!="aether.exchange/1" or doc.get("schema_version")!=1:raise ValidationError("unknown exchange major version")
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
