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
