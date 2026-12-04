import os
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
from PySide6 import QtWidgets as W
from aetherquantum.studio import Studio
from aetherquantum import simulate
from aetherquantum.project import simulation_hash

def test_editor_bell_undo_redo_and_real_figure():
    app=W.QApplication.instance() or W.QApplication([])
    w=Studio()
    w.kind.setCurrentText("h");w.operands.setText("0");w.edit("insert")
    w.kind.setCurrentText("cx");w.operands.setText("0,1");w.edit("insert")
    h=simulation_hash(w.circuit)
    w.undo_edit();assert len(w.circuit.operations)==1
    w.redo_edit();assert simulation_hash(w.circuit)==h
    r=simulate(w.circuit);assert abs(r.probability("11")-.5)<1e-10
    w.result=r;w.draw();w.canvas.draw()
    assert len(w.canvas.figure.axes)>=5
    w.dirty=False;w.close();app.processEvents()

def test_multi_circuit_and_linked_scene(tmp_path):
    from aetherquantum import Circuit,Project,RunSpec,save_project,load_project
    from aetherquantum.render import figure
    from aetherquantum.session import snapshot
    import numpy as np
    app=W.QApplication.instance() or W.QApplication([])
    c=Circuit.empty(2).h(0).cx(0,1);d=Circuit.empty(1).x(0)
    w=Studio(Project((c,d),view={"selected_circuit":d.id}))
    assert w.circuit.id==d.id and w.canvas is not None
    w.circuit_picker.setCurrentIndex(0)
    assert w.circuit.id==c.id
    w.commit(c.x(0));w.circuit_picker.setCurrentIndex(1)
    p=tmp_path/"multi.aqproj";save_project(w.current_project(),p)
    q=load_project(p);assert len(q.circuits[0].operations)==3 and q.circuits[1].id==d.id
    for b in range(3):
        result=snapshot(c,RunSpec(),b);fig=figure(c,result)
        hist=fig.axes[1]
        np.testing.assert_allclose([x.get_height() for x in hist.patches],sorted(result.probabilities,reverse=True),atol=1e-10)
    w.dirty=False;w.close();w.deleteLater();app.processEvents()
