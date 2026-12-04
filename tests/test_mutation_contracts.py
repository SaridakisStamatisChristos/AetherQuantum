"""Concrete falsifiers for the specified scientific and lifecycle defects."""
from dataclasses import replace
import json
import numpy as np
import pytest
from aetherquantum import Circuit,RunSpec,simulate,postselect,analyze
from aetherquantum.algorithms import teleportation
from aetherquantum.export import write_run,load_run
from aetherquantum.exchange import export_exchange,load_exchange
from aetherquantum.errors import ValidationError

def test_bit_order_mutant_is_detectable():
    # Use asymmetric fixture, not 101 which is invariant under reversal.
    c=Circuit.empty(3).x(0);mutated=Circuit.empty(3).x(2)
    assert simulate(c).probability(1)==1 and simulate(mutated).probability(1)==0

def test_missing_correction_mutant():
    c=teleportation(.8,.4);s=RunSpec(mode="trajectory",shots=1)
    target=simulate(Circuit.empty(1).ry(0,.8).gate("p",[0],.4)).statevector
    bad=replace(c,operations=c.operations[:-1])
    good=postselect(c,s,[1])["statevector"];wrong=postselect(bad,s,[1])["statevector"]
    assert analyze.fidelity(target,analyze.reduced_density(good,[2]))>1-1e-10
    assert analyze.fidelity(target,analyze.reduced_density(wrong,[2]))<.99

def test_depolarization_convention_mutant():
    p=.4
    actual=simulate(Circuit.empty(1).channel("depolarizing",0,p),RunSpec(mode="density")).density
    wrong=np.diag([1-2*p/3,2*p/3])
    assert abs(analyze.expectation(actual,{0:"z"})-.6)<1e-10
    assert not np.allclose(actual,wrong,atol=1e-10,rtol=0)

def test_record_tamper(tmp_path):
    c=teleportation();r=simulate(c,RunSpec(mode="trajectory",shots=8));p=write_run(c,r,tmp_path/"run")
    _,restored=load_run(p)
    assert restored.classical_record==r.classical_record and restored.trace==r.trace
    d=json.loads(p.read_text());d["classical_record"]^=1;p.write_text(json.dumps(d))
    with pytest.raises(ValidationError,match="record hash"):load_run(p)

@pytest.mark.parametrize("field,value",[("source_hash","0"*64),("axes",[{"name":"basis_index","order":"qubit0_lsb","units":"seconds"}]),("payload",[]),("metadata",[]),("schema_version",2)])
def test_exchange_mutation(tmp_path,field,value):
    r=simulate(Circuit.empty(2).h(0));p=export_exchange(r,tmp_path/"exchange")
    d=json.loads(p.read_text());d[field]=value;p.write_text(json.dumps(d))
    with pytest.raises(ValidationError):load_exchange(p)
