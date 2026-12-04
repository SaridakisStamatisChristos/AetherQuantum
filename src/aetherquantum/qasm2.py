"""Restricted, transactional QASM 2 interchange, no filesystem includes."""
import re
from dataclasses import dataclass
from math import remainder, pi
from .model import Circuit, Operation, resolve, validate_circuit
from .gates import REGISTRY
from .errors import ValidationError, ResourceLimit, UnsupportedOperation, DependencyUnavailable

@dataclass(frozen=True)
class ImportReport:
    circuit: Circuit
    registers: tuple
    warnings: tuple=()

def compile_qasm2(source):
    if not isinstance(source,str) or len(source.encode("utf-8"))>1024*1024:
        raise ResourceLimit("QASM source cap 1 MiB")
    text=re.sub(r"//[^\n]*","",source)
    if not re.match(r"\s*OPENQASM\s+2\.0\s*;",text):
        raise ValidationError("expected OPENQASM 2.0 header")
    includes=re.findall(r'\binclude\s+"([^"]+)"\s*;',text)
    if any(x!="qelib1.inc" for x in includes):
        raise UnsupportedOperation("only qelib1.inc is permitted")
    if len(re.findall(r"\binclude\b",text))!=len(includes):
        raise ValidationError("invalid include")
    if re.search(r"\b(gate|opaque|if)\b|[{}]",text):
        raise UnsupportedOperation("custom definitions and classical register conditions not supported")
    if text.count(";")>10000 or len(re.findall(r"\(",text))>30000:
        raise ResourceLimit("QASM statement/expression cap")
    # Reject large register declarations before upstream parser can allocate.
    regs=re.findall(r"\b(qreg|creg)\s+([A-Za-z_][A-Za-z_0-9]*)\s*\[\s*(\d+)\s*\]\s*;",text)
    widths={"qreg":0,"creg":0}
    for typ,_,size in regs:
        if len(size)>3: raise ResourceLimit("register width")
        widths[typ]+=int(size)
    if not 1<=widths["qreg"]<=24 or widths["creg"]>64:
        raise ResourceLimit("register widths exceed v1 limits")
    if text.count(";")*max(widths.values())>100000:
        raise ResourceLimit("potential broadcast expansion exceeds limit")
    depth=0
    for ch in text:
        if ch=="(": depth+=1
        if ch==")": depth-=1
        if depth<0 or depth>32: raise ValidationError("invalid expression nesting")
    try:
        from qiskit import qasm2
    except ImportError as e: raise DependencyUnavailable("Qiskit QASM parser required") from e
    try:
        qc=qasm2.loads(text,include_path=(),custom_instructions=qasm2.LEGACY_CUSTOM_INSTRUCTIONS)
    except Exception as e:
        raise ValidationError(f"QASM parse error: {e}") from e
    if len(qc.data)>100000: raise ResourceLimit("expanded QASM operation cap")
    ops=[]
    for inst in qc.data:
        name=inst.operation.name
        qs=tuple(qc.find_bit(q).index for q in inst.qubits)
        bs=tuple(qc.find_bit(b).index for b in inst.clbits)
        params=tuple(float(p) for p in inst.operation.params)
        if name=="measure": ops.append(Operation("measure",qs,cbits=bs))
        elif name=="reset": ops.append(Operation("reset",qs))
        elif name=="barrier": ops.append(Operation("barrier",qs))
        else:
            if name in ("u1","cu1"): name={"u1":"p","cu1":"cp"}[name]
            if name=="u2": name="u"; params=(pi/2,*params)
            if name=="u3": name="u"
            if name not in REGISTRY: raise UnsupportedOperation(f"QASM gate {name} is outside subset")
            ops.append(Operation("gate",qs,name,params))
    c=validate_circuit(Circuit(qc.num_qubits,qc.num_clbits,tuple(ops),float(qc.global_phase)))
    mapping=tuple((typ,reg.name,tuple(qc.find_bit(b).index for b in reg)) for typ,rs in (("qreg",qc.qregs),("creg",qc.cregs)) for reg in rs)
    return ImportReport(c,mapping,("registers flattened in canonical declaration order",))

def export_qasm2(c):
    validate_circuit(c)
    if type(c.initial_state) is not int or c.initial_state!=0 or abs(remainder(c.global_phase_rad,2*pi))>1e-12:
        raise UnsupportedOperation("QASM 2 subset cannot preserve initial state or global phase")
    lines=["OPENQASM 2.0;",'include "qelib1.inc";',f"qreg q[{c.qubits}];"]
    if c.classical_bits: lines.append(f"creg c[{c.classical_bits}];")
    for op in c.operations:
        args=",".join(f"q[{q}]" for q in op.qubits)
        if op.condition is not None or op.kind=="channel" or op.gate=="custom":
            raise UnsupportedOperation("operation not representable in QASM 2 subset")
        if op.kind=="measure": lines.extend(f"measure q[{q}] -> c[{b}];" for q,b in zip(op.qubits,op.cbits))
        elif op.kind in ("reset","barrier"): lines.append(f"{op.kind} {args};")
        else:
            name={"i":"id","p":"u1","cp":"cu1","u":"u3"}.get(op.gate,op.gate)
            params=resolve(c,op)
            p="("+",".join(format(x,".17g") for x in params)+")" if params else ""
            lines.append(f"{name}{p} {args};")
    return "\n".join(lines)+"\n"
