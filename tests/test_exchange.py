import json
import numpy as np
import pytest
from aetherquantum import Circuit,RunSpec,simulate
from aetherquantum.exchange import export_exchange,load_exchange
from aetherquantum.errors import ValidationError

@pytest.mark.parametrize("mode",["statevector","density"])
def test_exchange(mode,tmp_path):
    r=simulate(Circuit.empty(2).h(0).cx(0,1),RunSpec(mode=mode))
    p=export_exchange(r,tmp_path/"exchange");a,d=load_exchange(p)
    np.testing.assert_array_equal(a,r.statevector if mode=="statevector" else r.density)
    d["metadata"]["basis_order"]="wrong";p.write_text(json.dumps(d))
    with pytest.raises(ValidationError):load_exchange(p)
