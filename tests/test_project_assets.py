from dataclasses import replace
import numpy as np
import pytest
from aetherquantum import Circuit,RunSpec,Parameter,ParameterDecl,ProductState,ArrayState,Project,save_project,load_project,simulate,simulation_hash
from aetherquantum.errors import ValidationError,UnsupportedOperation
from aetherquantum.export import write_run,load_run

def test_product_and_density_assets(tmp_path):
    c=replace(Circuit.empty(2),initial_state=ProductState(((0j,1+0j),(1+0j,0j))))
    assert simulate(c).probability("01")==1
    rho=np.diag([.5,0,0,.5]).astype(complex)
    d=replace(Circuit.empty(2),initial_state=ArrayState.from_array("density",rho))
    p=tmp_path/"lab.aqproj";save_project(Project((c,d)),p)
    a,b=load_project(p).circuits
    assert simulation_hash(a)==simulation_hash(c) and simulation_hash(b)==simulation_hash(d)
    np.testing.assert_array_equal(simulate(b,RunSpec(mode="density")).density,rho)
    with pytest.raises(UnsupportedOperation):simulate(b)
    r=simulate(b,RunSpec(mode="density")); manifest=write_run(b,r,tmp_path/"run")
    _,rr=load_run(manifest);np.testing.assert_array_equal(rr.density,rho)
    asset=next((tmp_path/"lab.assets").glob("*.npy"));asset.write_bytes(b"corrupt")
    with pytest.raises(ValidationError):load_project(p)

def test_parameter_bounds_and_roundtrip(tmp_path):
    c=replace(Circuit.empty(1),parameters=(("theta",ParameterDecl(.2,0,1,"rad","rotation")),)).ry(0,Parameter("theta"))
    with pytest.raises(ValidationError):simulate(c,RunSpec(bindings={"theta":2}))
    p=tmp_path/"parameters.aqproj";save_project(Project((c,)),p)
    assert simulation_hash(load_project(p).circuits[0])==simulation_hash(c)

def test_large_asset_and_atomic_failure(tmp_path,monkeypatch):
    a=np.zeros(128,complex);a[7]=1
    c=replace(Circuit.empty(7),initial_state=ArrayState.from_array("statevector",a))
    p=tmp_path/"test.aqproj";save_project(Project((c,)),p)
    old=p.read_bytes()
    assert simulate(load_project(p).circuits[0]).probability(7)==1
    def fail(*args):raise OSError("fault injected")
    monkeypatch.setattr("aetherquantum.project.os.replace",fail)
    from aetherquantum.errors import StorageError
    with pytest.raises(StorageError):save_project(Project((c.x(0),)),p)
    assert p.read_bytes()==old
