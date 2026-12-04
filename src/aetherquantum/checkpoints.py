"""Bounded in-memory timeline cache; never persists executable state."""
from collections import OrderedDict
from dataclasses import asdict,replace
import hashlib,pickle
import numpy as np
from .project import canonical,simulation_hash
from .admission import estimate
from .reference import RunResult
from .errors import ValidationError

def identity(c,s,forced):
    settings=asdict(s);settings.pop("boundary")
    return hashlib.sha256(canonical({"circuit":simulation_hash(c),"settings":settings,"forced":forced,"numpy":np.__version__,"cache_version":1})).hexdigest()

class CheckpointStore:
    def __init__(self,budget=16*1024**2):
        if type(budget) is not int or budget<0:raise ValidationError("invalid checkpoint budget")
        self.budget=budget;self.bytes=0;self.entries=OrderedDict()
    def clear(self):
        self.entries.clear();self.bytes=0
    def trim(self,limit):
        while self.entries and self.bytes>limit:
            _,(_,size)=self.entries.popitem(last=False);self.bytes-=size
    def put(self,key,boundary,payload,limit=None):
        # Serialized trusted internal payload only; byte accounting includes trace and metadata.
        limit=self.budget if limit is None else min(self.budget,max(0,limit))
        self.trim(limit)
        data=pickle.dumps(payload,protocol=5)
        size=len(data)+512
        k=(key,boundary)
        if k in self.entries:self.bytes-=self.entries.pop(k)[1]
        if size>limit:return
        self.trim(limit-size)
        self.entries[k]=(data,size);self.bytes+=size
    def nearest(self,key,boundary,*,exact=False):
        candidates=[k for k in self.entries if k[0]==key and (k[1]==boundary if exact else k[1]<=boundary)]
        if not candidates:return None
        k=max(candidates,key=lambda x:x[1]);data,_=self.entries[k];self.entries.move_to_end(k)
        return k[1],pickle.loads(data)
