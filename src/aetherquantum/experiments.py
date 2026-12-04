from dataclasses import dataclass, replace
from math import sqrt
import hashlib
import numpy as np
from .model import Circuit, Parameter, integer, number
from .admission import RunSpec, estimate
from .reference import simulate, check_cancel
from .errors import ValidationError, ResourceLimit
from .project import canonical
from . import algorithms as a
from . import analysis as analyze

@dataclass(frozen=True)
class Experiment:
    id: str
    title: str
    theory: str
    circuit: Circuit
    spec: RunSpec
    observable: str

def list_experiments():
    return tuple(CATALOG)

def load_experiment(name):
    if name not in CATALOG: raise ValidationError("unknown experiment")
    title,theory,build,mode,obs=CATALOG[name]
    return Experiment(name,title,theory,replace(build(),name=title),RunSpec(mode=mode,seed=42,shots=1024),obs)

CATALOG={
"bloch":("Bloch rotation","Ry rotates |0>; Z=cos(theta).",a.rotation,"statevector","Z0"),
"ramsey":("Ramsey interference","H Rz H yields Z=cos(theta).",a.ramsey,"statevector","Z0"),
"bell":("Bell pair","Ideal Phi+; only 00 and 11.",a.bell,"statevector","Z0"),
"ghz":("GHZ","Coherent |000> + |111>.",a.ghz,"statevector","Z0"),
"chsh":("CHSH settings 00","Full CHSH uses four setting circuits; ideal S=2 sqrt(2), not a physical Bell test.",a.chsh_circuit,"statevector","Z0 Z1"),
"superdense":("Superdense coding","Two encoded bits decoded by Bell measurement.",a.superdense,"terminal_shots",""),
"qft":("Quantum Fourier transform","Positive-sign DFT with terminal swaps.",lambda:a.qft(Circuit.empty(3),range(3)),"statevector","Z0"),
"qft_inverse":("QFT reconstruction","Inverse transform restores basis state.",lambda:a.qft(a.qft(Circuit.empty(3).x(1),range(3)),range(3),True),"statevector","Z1"),
"phase_estimation":("Phase estimation","Known phase 3/8 resolves to integer 3.",a.phase_estimation,"terminal_shots",""),
"grover":("Grover search","Synthetic marked state 5 of 8; ideal rotation probability.",a.grover,"terminal_shots",""),
"deutsch_jozsa":("Deutsch–Jozsa","Synthetic balanced linear oracle, nonzero output.",a.deutsch_jozsa,"terminal_shots",""),
"bernstein_vazirani":("Bernstein–Vazirani","Synthetic mask 5 exactly recovered.",a.bernstein_vazirani,"terminal_shots",""),
"teleportation":("Teleportation","Conditional X/Z correction of arbitrary input; simulated information protocol.",a.teleportation,"trajectory","Z2"),
"damping":("Amplitude damping","Excited-state probability 1-gamma.",lambda:replace(Circuit.empty(1),parameters=(("gamma",.3),)).x(0).channel("amplitude_damping",0,Parameter("gamma")),"density","Z0"),
"dephasing":("Phase flip","X expectation 1-2p.",lambda:replace(Circuit.empty(1),parameters=(("p",.25),)).h(0).channel("phase_flip",0,Parameter("p")),"density","X0"),
"noisy_bell":("Noisy Bell pair","Local depolarization, explicit mixture convention.",lambda:replace(a.bell(),parameters=(("p",.2),)).channel("depolarizing",0,Parameter("p")),"density","Z0 Z1")
}

def parse_observable(text):
    if not isinstance(text,str) or not text.strip(): raise ValidationError("observable required")
    result={}
    for token in text.split():
        if len(token)<2 or token[0].upper() not in "IXYZ" or not token[1:].isdigit():
            raise ValidationError("observable format e.g. Z0 X2")
        q=int(token[1:])
        if q in result: raise ValidationError("duplicate observable qubit")
        result[q]=token[0]
    return result

def wilson(successes,shots,z=1.959963984540054):
    integer(shots,1,1_000_000,"shots"); integer(successes,0,shots,"successes")
    p=successes/shots; d=1+z*z/shots
    mid=(p+z*z/(2*shots))/d
    half=z*sqrt(p*(1-p)/shots+z*z/(4*shots*shots))/d
    return (0.0 if successes==0 else max(0,mid-half)), (1.0 if successes==shots else min(1,mid+half))

def sweep(c,parameter,values,spec,observables,*,cancel=None,progress=None):
    if parameter not in dict(c.parameters): raise ValidationError("unknown sweep parameter")
    if not hasattr(values,"__len__") or not 1<=len(values)<=10000: raise ResourceLimit("sweep point cap 10000")
    if spec.mode=="trajectory": raise ValidationError("trajectory branch is not an ensemble observable")
    values=tuple(number(float(x),"sweep value") for x in values)
    obs=tuple((o,parse_observable(o)) for o in observables)
    if not obs or len(obs)>64: raise ValidationError("1..64 observables required")
    work=estimate(c,spec).work*len(values)
    if work>spec.work_budget: raise ResourceLimit("sweep aggregate work exceeds budget")
    rows=[]
    for i,x in enumerate(values):
        check_cancel(cancel)
        seed=int(np.random.SeedSequence(spec.seed,spawn_key=(i,)).generate_state(1,dtype=np.uint64)[0])
        r=simulate(c,replace(spec,bindings={**spec.bindings,parameter:x},seed=seed),cancel=cancel)
        state=r.statevector if r.statevector is not None else r.density
        for name,pauli in obs:
            rows.append({"index":i,"parameter":parameter,"value":x,"observable":name,
                         "estimate":analyze.expectation(state,pauli),"shots":0,"ci_low":None,"ci_high":None,
                         "semantics":"exact_model","run_hash":r.manifest["scientific_hash"]})
        if progress: progress(i+1,len(values))
    return {"schema_version":1,"rows":rows,"scientific_hash":hashlib.sha256(canonical(rows)).hexdigest()}
