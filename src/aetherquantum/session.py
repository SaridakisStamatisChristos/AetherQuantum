"""Spawn-safe worker, branch replay and stale-result publication fence."""
from dataclasses import replace
from types import MappingProxyType
from time import monotonic
import multiprocessing as mp
from .admission import estimate
from .reference import simulate, _simulate, trajectory, RunResult, readonly, check_cancel
from .checkpoints import CheckpointStore, identity
from .project import canonical
import hashlib
from .project import simulation_hash
from .errors import QuantumError, Cancelled, StorageError, ValidationError
from .experiments import sweep

def snapshot(c,s,boundary,cancel=None,forced=None,checkpoint=None):
    e=estimate(c,s)
    if boundary==len(c.operations) and forced is None: return _simulate(c,s,cancel=cancel,checkpoint=checkpoint)
    if e.effective_mode=="trajectory":
        # Replay the same indexed last-shot branch, without a new measurement.
        prefix=c.operations[:boundary]
        if forced is not None:forced=tuple(forced)[:sum(o.kind in ("measure","reset") for o in prefix)]
        a,reg,trace,p=trajectory(c,prefix,s,index=s.shots-1,forced=forced,cancel=cancel,trace=True)
        return RunResult("trajectory","conditional_selected_branch" if forced is not None else "conditional_replayed_branch",readonly(a),None,None,MappingProxyType({}),
                         c.classical_bits,reg,trace,MappingProxyType({"boundary":boundary,"circuit_hash":simulation_hash(c),
                         "seed":s.seed,"branch_probability":p,"shot_index":None if forced is not None else s.shots-1,"status":"snapshot_only"}))
    mode="density" if s.mode=="density" else "statevector"
    return _simulate(c,replace(s,mode=mode,boundary=boundary),cancel=cancel,checkpoint=checkpoint)

def encode_result(r):
    return {"mode":r.mode,"semantics":r.semantics,"statevector":r.statevector,"density":r.density,
            "probabilities":r.probabilities,"counts":dict(r.counts),"classical_width":r.classical_width,
            "classical_record":r.classical_record,"trace":r.trace,"manifest":dict(r.manifest)}

def decode_result(p):
    for k in ("statevector","density","probabilities"): p[k]=readonly(p[k])
    for k in ("counts","manifest"): p[k]=MappingProxyType(p[k])
    return RunResult(**p)

def worker(conn,token,c,s,boundary,job,checkpoint=None):
    try:
        if job[0]=="sweep": result=sweep(c,job[1],job[2],s,job[3],cancel=token)
        elif job[0]=="video":
            from .render import animate
            result=str(animate(c,s,job[1],fps=job[2],duration=job[3],cancel=token))
        else: result=encode_result(snapshot(c,s,boundary,token,job[1] if len(job)>1 else None,checkpoint))
        if token.is_set(): raise Cancelled("cancelled")
        conn.send(("success",result))
    except QuantumError as e: conn.send(("error",{"code":e.code,"message":str(e)}))
    except Exception as e: conn.send(("error",{"code":"worker_failure","message":f"{type(e).__name__}: {e}"}))
    finally: conn.close()

class WorkerSession:
    """One running job and one coalesced preview; no late result accepted."""
    def __init__(self,checkpoint_budget=16*1024**2):
        self.cache=CheckpointStore(checkpoint_budget);self.ready=None;self.cache_hits=0
        self.ctx=mp.get_context("spawn")
        self.generation=0; self.active=None; self.pending=None
    def invalidate(self,clear_cache=True):
        self.generation+=1; self.pending=None;self.ready=None
        if clear_cache:self.cache.clear()
        if self.active:
            self.active["token"].set()
            if self.active["cancel_at"] is None: self.active["cancel_at"]=monotonic()
    def submit(self,c,s,boundary,job=("snapshot",)):
        e=estimate(c,s)
        if type(boundary) is not int or not 0<=boundary<=len(c.operations): raise ValidationError("invalid boundary")
        if self.active and self.active["job"][0]=="video":
            raise StorageError("an export is running; cancel it explicitly")
        self.invalidate(clear_cache=False)
        # Reserve cache plus IPC copies outside the estimated simulation working set.
        limit=max(0,e.budget_bytes-e.peak_bytes-3*e.raw_bytes)
        self.cache.trim(min(self.cache.budget,limit))
        self.pending=(self.generation,c,s,boundary,job,limit,e.effective_mode)
        if not self.active: self._start()
        return self.generation
    def _start(self):
        if not self.pending: return
        generation,c,s,b,job,limit,mode=self.pending; self.pending=None
        key=None;checkpoint=None
        if job[0]=="snapshot" and s.boundary is None:
            key=identity(c,s,job[1] if len(job)>1 else None)
            exact=self.cache.nearest(key,b,exact=True)
            if exact:
                self.cache_hits+=1;self.ready=("success","snapshot",decode_result(exact[1]));return
            if s.backend=="reference_cpu" and mode!="trajectory":
                checkpoint=self.cache.nearest(key,b)
                if checkpoint:self.cache_hits+=1
        reader,writer=self.ctx.Pipe(duplex=False); token=self.ctx.Event()
        proc=self.ctx.Process(target=worker,args=(writer,token,c,s,b,job,checkpoint),daemon=True)
        try: proc.start()
        except BaseException: reader.close();writer.close();raise
        writer.close()
        self.active={"generation":generation,"proc":proc,"reader":reader,"token":token,"cancel_at":None,"job":job,"key":key,"boundary":b,"limit":limit}
    def poll(self):
        if self.ready is not None:
            result=self.ready;self.ready=None;return result
        a=self.active
        if not a:
            self._start();return None
        proc=a["proc"]; reader=a["reader"]
        message=None
        if reader.poll():
            try: message=reader.recv()
            except EOFError: message=("error",{"code":"worker_exit","message":"worker exited without result"})
        elif a["cancel_at"] is not None and monotonic()-a["cancel_at"]>=2:
            proc.terminate();message=("error",{"code":"cancelled","message":"cancelled"})
        elif not proc.is_alive():
            message=("error",{"code":"worker_exit","message":"worker exited without result"})
        if message is None: return None
        proc.join(timeout=.2)
        if proc.is_alive(): proc.terminate();proc.join(timeout=2)
        if proc.is_alive(): proc.kill();proc.join(timeout=2)
        reader.close();proc.close();self.active=None
        current=a["generation"]==self.generation and not a["token"].is_set()
        self._start()
        if current:
            status,payload=message
            if status=="success" and a["job"][0]=="snapshot":
                if a["key"] is not None:self.cache.put(a["key"],a["boundary"],payload,a["limit"])
                payload=decode_result(payload)
            return status,a["job"][0],payload
        return None
    def close(self):
        self.invalidate()
        if self.active:
            a=self.active;p=a["proc"];p.join(timeout=2)
            if p.is_alive(): p.terminate();p.join(timeout=2)
            if p.is_alive(): p.kill();p.join(timeout=2)
            a["reader"].close();p.close();self.active=None
