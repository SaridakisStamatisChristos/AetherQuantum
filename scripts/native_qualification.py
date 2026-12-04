"""Platform GUI qualification and owner-run latency measurements.
Run on physical desktop without --hosted; CI is a platform/virtual-display test.
"""
import argparse,json,os,statistics,time
from pathlib import Path
from dataclasses import replace
import psutil
from PySide6 import QtCore,QtWidgets as W
from PySide6.QtTest import QTest
from aetherquantum import Circuit,RunSpec,simulate,Project,save_project,load_project,simulation_hash
from aetherquantum.model import Operation
from aetherquantum.studio import Studio
from aetherquantum.experiments import load_experiment
from aetherquantum.recovery import RecoveryStore

def main():
    p=argparse.ArgumentParser();p.add_argument("out",type=Path);p.add_argument("--hosted",action="store_true");a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    app=W.QApplication.instance() or W.QApplication([])
    app.setApplicationName("AetherQuantumQualification")
    app.setQuitOnLastWindowClosed(False)
    backend=app.platformName()
    if backend in ("offscreen","minimal"):raise RuntimeError("platform GUI test requires a window-system backend")
    def fresh(project=None):
        w=Studio(project);w.recovery=RecoveryStore(a.out/"recovery");w.error=lambda e: (_ for _ in ()).throw(RuntimeError(str(e)));w.show();app.processEvents();return w
    def close(w):
        w.dirty=False;w.close();w.deleteLater();QtCore.QCoreApplication.sendPostedEvents(None,QtCore.QEvent.Type.DeferredDelete);app.processEvents()
    start=time.perf_counter();w=fresh();startup=time.perf_counter()-start
    assert w.isVisible()
    w.kind.setCurrentText("h");w.operands.setText("0");w.edit("insert")
    w.kind.setCurrentText("cx");w.operands.setText("0,1");w.edit("insert")
    h=simulation_hash(w.circuit);w.undo_edit();w.redo_edit();assert simulation_hash(w.circuit)==h
    path=a.out/"Bell project Δ.aqproj";save_project(w.current_project(),path)
    w.install_project(load_project(path));assert simulation_hash(w.circuit)==h
    w.result=simulate(w.circuit);w.draw();w.canvas.draw();app.processEvents()
    assert abs(w.result.probability("11")-.5)<1e-10
    assert w.grab().save(str(a.out/"bell.png"))
    save_project(w.current_project(),a.out/"bell.aqproj")
    for name in ("noisy_bell","qft"):
        # Catalog IDs differ across revisions; use known available name via lookup below.
        from aetherquantum.experiments import list_experiments
        if name not in list_experiments():name=next(x for x in list_experiments() if "noise" in x or "damping" in x)
        ex=load_experiment(name);w.install_project(Project((ex.circuit,),ex.title));w.result=simulate(ex.circuit,ex.spec);w.draw();w.canvas.draw();app.processEvents()
        assert w.grab().save(str(a.out/(name+".png")))
        save_project(w.current_project(),a.out/(name+".aqproj"))
    c=replace(Circuit.empty(8),operations=tuple(Operation("gate",(i%8,),"h") for i in range(1000)))
    w.install_project(Project((c,)));w.result=simulate(c);w.draw();w.canvas.draw();app.processEvents()
    assert w.wire.maximum()==7 and w.gate_offset.maximum()==999
    latency=[]
    for i in range(20):
        t=time.perf_counter();w.table.selectRow(i);app.processEvents();latency.append(time.perf_counter()-t)
    gaps=[];last=[time.perf_counter()]
    timer=QtCore.QTimer();timer.setInterval(10)
    def tick():
        now=time.perf_counter();gaps.append(now-last[0]);last[0]=now
    timer.timeout.connect(tick);timer.start()
    w.run();deadline=time.perf_counter()+30
    while w.session.active or w.session.pending:
        if time.perf_counter()>deadline:raise RuntimeError("GUI worker timeout")
        app.processEvents();QTest.qWait(5)
    timer.stop();assert w.result is not None
    scale=w.devicePixelRatioF();assert w.grab().save(str(a.out/"large-editor.png"))
    close(w)
    proc=psutil.Process();before=len(proc.children(recursive=True))
    handle_count=proc.num_handles if os.name=="nt" else proc.num_fds
    handles_before=handle_count();starts=[]
    for i in range(100):
        t=time.perf_counter();w=fresh();elapsed=time.perf_counter()-t
        if 2<=i<12:starts.append(elapsed)
        close(w)
    after=len(proc.children(recursive=True));handles_after=handle_count()
    assert after<=before and handles_after-handles_before<=32, "unbounded worker/handle growth"
    assert len(starts)==10 and gaps
    startup_median=statistics.median(starts);selection_p95=sorted(latency)[18];gap=max(gaps)
    targets={"warm_startup":startup_median<=5,"selection_p95":selection_p95<=.1,"event_loop_gap":gap<=.25}
    report={"scope":"hosted platform or virtual desktop" if a.hosted else "owner-run desktop","platform_plugin":backend,"device_pixel_ratio":scale,"startup_first_seconds":startup,"warm_startup_samples_seconds":starts,"warm_startup_median_seconds":startup_median,"selection_seconds":latency,"selection_p95_seconds":selection_p95,"event_loop_gap_max_seconds":gap,"targets":targets,"event_loop_samples":len(gaps),"lifecycle_cycles":100,"child_processes_before":before,"child_processes_after":after,"handles_before":handles_before,"handles_after":handles_after,"manual_visual_review":"UNVERIFIED","physical_display_attested":False}
    (a.out/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report,indent=2))
    return 0 if a.hosted or all(targets.values()) else 1

if __name__=="__main__":raise SystemExit(main())
