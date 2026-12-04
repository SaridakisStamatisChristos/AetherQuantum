"""Content-addressed, bounded NPY assets. No caller-supplied path is followed."""
import hashlib,io,os,re,tempfile
from pathlib import Path
import numpy as np
from .initial_states import ArrayState
from .errors import ValidationError,ResourceLimit,StorageError

CAP=256*1024**2
def encode(state):
    if len(state.data)>CAP:raise ResourceLimit("asset cap")
    f=io.BytesIO()
    np.save(f,state.array(),allow_pickle=False)
    data=f.getvalue(); digest=hashlib.sha256(data).hexdigest()
    return {"file":digest+".npy","sha256":digest,"bytes":len(data),"dtype":"complex128","shape":list(state.shape)},data

def atomic_write(path,data):
    path=Path(path); tmp=None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
            tmp=Path(f.name);f.write(data);f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
    except OSError as e:raise StorageError(str(e)) from e
    finally:
        if tmp is not None and tmp.exists():tmp.unlink()

def writer(root):
    root=Path(root)
    def write(meta,data):
        if root.is_symlink():raise ValidationError("asset directory symlink")
        root.mkdir(exist_ok=True)
        p=root/meta["file"]
        if p.is_symlink():raise ValidationError("asset symlink")
        if p.exists():
            if p.stat().st_size!=len(data):raise ValidationError("existing asset size mismatch")
            with p.open("rb") as f:actual=hashlib.file_digest(f,"sha256").hexdigest()
            if actual!=meta["sha256"]:raise ValidationError("existing asset hash mismatch")
        else:atomic_write(p,data)
    return write

def loader(root):
    root=Path(root)
    def load(meta,kind,n):
        if root.is_symlink() or not isinstance(meta,dict) or set(meta)!={"file","sha256","bytes","dtype","shape"}:
            raise ValidationError("invalid asset descriptor")
        h=meta["sha256"]; name=meta["file"]; length=meta["bytes"]
        if not isinstance(h,str) or not re.fullmatch("[0-9a-f]{64}",h) or name!=h+".npy":
            raise ValidationError("invalid asset name or hash")
        if type(n) is not int or not 1<=n<=24 or kind not in ("density","statevector") or (kind=="density" and n>10):
            raise ResourceLimit("initial asset width cap")
        shape=(1<<n,)*(2 if kind=="density" else 1);size=16*int(np.prod(shape,dtype=object))
        if meta["shape"]!=list(shape) or meta["dtype"]!="complex128" or type(length) is not int or not size<=length<=size+65536 or size>CAP:
            raise ValidationError("asset shape, dtype or size invalid")
        try:
            import psutil
            budget=min(CAP,psutil.virtual_memory().available//8)
        except (ImportError,OSError):budget=128*1024**2
        if size>budget:raise ResourceLimit("initial asset memory budget")
        p=root/name
        if p.is_symlink() or not p.is_file() or p.stat().st_size!=length:raise ValidationError("missing or unsafe asset")
        with p.open("rb") as f:
            if hashlib.file_digest(f,"sha256").hexdigest()!=h:raise ValidationError("asset hash mismatch")
            f.seek(0)
            ver=np.lib.format.read_magic(f)
            if ver==(1,0):actual,order,dtype=np.lib.format.read_array_header_1_0(f)
            elif ver==(2,0):actual,order,dtype=np.lib.format.read_array_header_2_0(f)
            else:raise ValidationError("unsupported NPY header")
            if actual!=shape or order or dtype!=np.dtype("<c16") or f.tell()+size!=length:
                raise ValidationError("asset header mismatch")
            data=f.read(size+1)
        if len(data)!=size:raise ValidationError("asset truncated")
        return ArrayState(kind,shape,data)
    return load
