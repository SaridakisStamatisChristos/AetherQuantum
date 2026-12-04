"""Qt Widgets desktop workspace; numerical work runs in a spawned process."""
from dataclasses import replace
from pathlib import Path
import sys
import numpy as np
from PySide6 import QtCore, QtGui, QtWidgets as W
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg, NavigationToolbar2QT
from matplotlib.figure import Figure
from .model import Circuit, Operation, Parameter, uid, validate_circuit, default_value
from .project import Project, save_project, load_project, simulation_hash
from .admission import RunSpec
from .gates import REGISTRY
from .experiments import list_experiments,load_experiment
from .session import WorkerSession,decode_result
from .render import figure,save_figure,build_figure
from .export import write_run
from .errors import QuantumError, ValidationError
from .reference import simulate
from .recovery import RecoveryStore
from .qasm2 import compile_qasm2,export_qasm2

class Studio(W.QMainWindow):
    def __init__(self,project=None):
        super().__init__()
        self.setWindowTitle("AetherQuantum • Scientific laboratory")
        self.resize(1280,800)
        self.project=project or Project((Circuit.empty(2,2),))
        self.selected_index=next((i for i,c in enumerate(self.project.circuits) if c.id==self.project.view.get('selected_circuit')),0)
        self.circuit=self.project.circuits[self.selected_index];self.inspected=None;self.sweep_spec=None
        self.path=None;self.recovery=RecoveryStore(Path(QtCore.QStandardPaths.writableLocation(QtCore.QStandardPaths.StandardLocation.AppLocalDataLocation))/ 'recovery');self.result=None;self.undo=[];self.redo=[];self.dirty=False
        self.session=WorkerSession();self.boundary=0;self.dark=True
        self.canvas=None;self.nav=None;self.playing=False;self.request_boundary=0
        self._build()
        self._refresh()
        self.restore_view()
        self.recovery_timer=QtCore.QTimer(self);self.recovery_timer.setSingleShot(True);self.recovery_timer.timeout.connect(self.autosave)
        self.timer=QtCore.QTimer(self);self.timer.timeout.connect(self.poll);self.timer.start(35)
        self.statusBar().showMessage("Local CPU • edit a circuit or choose an experiment")

    def _button(self,text,fn,layout):
        b=W.QPushButton(text);b.setAccessibleName(text);b.clicked.connect(fn);layout.addWidget(b);return b
    def _line(self,default,description):
        x=W.QLineEdit(default);x.setAccessibleName(description);return x
    def _combo(self,values,name):
        x=W.QComboBox();x.addItems(values);x.setAccessibleName(name);return x
    def _spin(self,lo,hi,value,name):
        x=W.QSpinBox();x.setRange(lo,hi);x.setValue(value);x.setAccessibleName(name);return x
    def _build(self):
        menu=self.menuBar().addMenu('Project');menu.addAction('Recent projects',self.open_recent);menu.addAction('Recover unsaved work',self.recover_project)
        root=W.QWidget();self.setCentralWidget(root);main=W.QVBoxLayout(root)
        tb=W.QHBoxLayout();main.addLayout(tb)
        for label,fn in [("New",self.new),("Open",self.open),("Save",self.save),("Undo",self.undo_edit),("Redo",self.redo_edit),("Run",self.run),("Stop",self.stop),("Back",lambda:self.step(-1)),("Step",lambda:self.step(1)),("Play",self.play),("Pause",self.pause),("Export",self.export)]:
            self._button(label,fn,tb)
        self.mode=self._combo(["statevector","terminal_shots","trajectory","density"],"Execution mode")
        self.backend=self._combo(["reference_cpu","qiskit_cpu"],"Backend")
        self.seed=self._line("42","Root random seed");self.seed.setMaximumWidth(105)
        self.shots=self._spin(1,1000000,1024,"Shot count")
        self.branch=self._line("","Selected measurement outcomes as integers, comma separated; blank = seeded branch")
        self.implicit=W.QCheckBox("Implicit all");self.implicit.setAccessibleName("Explicit opt-in to measure all qubits")
        for w in (self.mode,self.backend,self.seed,self.shots,self.implicit):tb.addWidget(w)
        splitter=W.QSplitter();main.addWidget(splitter,1)
        sidebar=W.QWidget();left=W.QVBoxLayout(sidebar);splitter.addWidget(sidebar)
        left.addWidget(W.QLabel("EXPERIMENT LIBRARY"))
        self.catalog=self._combo(list(list_experiments()),"Experiment template");left.addWidget(self.catalog)
        self._button("Load experiment",self.load_template,left)
        self.theory=W.QLabel();self.theory.setWordWrap(True);left.addWidget(self.theory)
        left.addWidget(W.QLabel("CIRCUIT INSPECTOR"))
        self.circuit_picker=self._combo([c.name for c in self.project.circuits],"Project circuit");self.circuit_picker.setCurrentIndex(self.selected_index);left.addWidget(self.circuit_picker)
        self.circuit_picker.currentIndexChanged.connect(self.select_circuit)
        form=W.QFormLayout();left.addLayout(form)
        self.qwidth=self._spin(1,24,self.circuit.qubits,"Qubit width")
        self.cwidth=self._spin(0,64,self.circuit.classical_bits,"Classical bit width")
        self.name=self._line(self.circuit.name,"Circuit title")
        self.kind=self._combo(sorted(set(REGISTRY)-{"i"})+["measure","reset","barrier","bit_flip","phase_flip","depolarizing","amplitude_damping"],"Gate or operation")
        self.operands=self._line("0","Ordered operands")
        self.params=self._line("","Parameters or $name")
        self.cbits=self._line("0","Classical destinations")
        self.condition=self._line("","Classical condition bit=value")
        self.bindings=self._line("","Parameter bindings name=value")
        for label,w in [("Title",self.name),("Qubits",self.qwidth),("Classical bits",self.cwidth),("Operation",self.kind),("Ordered qubits",self.operands),("Angles / p",self.params),("Classical bits",self.cbits),("Condition",self.condition),("Bindings",self.bindings),("Branch outcomes",self.branch)]:form.addRow(label,w)
        self._button("Apply title / widths",self.apply_width,left)
        edit=W.QHBoxLayout();left.addLayout(edit)
        self._button("Insert",lambda:self.edit("insert"),edit);self._button("Replace",lambda:self.edit("replace"),edit)
        edit2=W.QHBoxLayout();left.addLayout(edit2)
        for label,kind in [("Delete","delete"),("Copy","copy"),("↑","up"),("↓","down")]:self._button(label,lambda _checked=False,k=kind:self.edit(k),edit2)
        self.table=W.QTableWidget(0,5);self.table.setHorizontalHeaderLabels(["#","Operation","Qubits","Parameters","Classical"])
        self.table.setSelectionBehavior(W.QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(W.QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(W.QHeaderView.ResizeMode.ResizeToContents)
        self.table.itemSelectionChanged.connect(self.inspect);left.addWidget(self.table,1)
        self._button("Import QASM 2",self.import_qasm,left);self._button("Export QASM 2",self.export_qasm,left)
        right=W.QWidget();self.right=W.QVBoxLayout(right);splitter.addWidget(right)
        options=W.QHBoxLayout();self.right.addLayout(options)
        self.qubit=self._spin(0,self.circuit.qubits-1,0,"Reduced qubit")
        self.wire=self._spin(0,self.circuit.qubits-1,0,"First visible wire")
        self.gate_offset=self._spin(0,0,0,"First visible gate")
        self.theme=self._combo(["Dark","Light"],"Theme")
        for label,w in [("Reduced q",self.qubit),("Wire offset",self.wire),("Gate offset",self.gate_offset),("Theme",self.theme)]:
            options.addWidget(W.QLabel(label));options.addWidget(w)
        for w in (self.qubit,self.wire,self.gate_offset):w.valueChanged.connect(self.draw)
        self.theme.currentIndexChanged.connect(self.draw)
        self.figure_host=W.QVBoxLayout();self.right.addLayout(self.figure_host,1)
        self.bound=W.QSlider(QtCore.Qt.Orientation.Horizontal);self.bound.setAccessibleName("Operation boundary");self.bound.sliderReleased.connect(lambda:self.preview(self.bound.value()))
        self.right.addWidget(self.bound)
        sweep_row=W.QHBoxLayout();self.right.addLayout(sweep_row)
        self.sweep_parameter=self._line("theta","Sweep parameter")
        self.sweep_start=self._line("0","Sweep start");self.sweep_end=self._line("6.283185307179586","Sweep end")
        self.sweep_count=self._spin(1,10000,101,"Sweep points");self.sweep_obs=self._line("Z0","Sweep observable")
        for w in (self.sweep_parameter,self.sweep_start,self.sweep_end,self.sweep_count,self.sweep_obs):sweep_row.addWidget(w)
        self._button("Sweep",self.run_sweep,sweep_row)
        self.sweep_data=None
        self.sweep_point=self._spin(0,0,0,"Sweep point index")
        sweep_row.addWidget(self.sweep_point);self._button("Inspect point",self.inspect_sweep_point,sweep_row)
        splitter.setSizes([390,890])
        for shortcut,fn in [("Ctrl+N",self.new),("Ctrl+O",self.open),("Ctrl+S",self.save),("Ctrl+Z",self.undo_edit),("Ctrl+Y",self.redo_edit),("Delete",lambda:self.edit("delete")),("F5",self.run)]:
            sc=QtGui.QShortcut(QtGui.QKeySequence(shortcut),self);sc.activated.connect(fn)
        for w in (self.mode,self.backend):w.currentIndexChanged.connect(self.invalidate_result)
        self.branch.editingFinished.connect(self.invalidate_result);self.implicit.toggled.connect(self.invalidate_result);self.seed.editingFinished.connect(self.invalidate_result);self.shots.valueChanged.connect(self.invalidate_result);self.bindings.editingFinished.connect(self.invalidate_result)

    def current_project(self):
        circuits=list(self.project.circuits);circuits[self.selected_index]=self.circuit
        view={**self.project.view,"selected_circuit":self.circuit.id,"selected_boundary":self.boundary,"theme":self.theme.currentText().lower()}
        runs=self.project.runs
        try:
            s=self.spec()
            row={"circuit_id":self.circuit.id,"mode":s.mode,"backend":s.backend,"shots":s.shots,"seed":s.seed,"bindings":s.bindings,"precision":s.precision}
            runs=tuple(r for r in runs if r["circuit_id"]!=self.circuit.id)+(row,)
        except (ValueError,QuantumError):pass
        return replace(self.project,circuits=tuple(circuits),view=view,runs=runs)
    def restore_view(self):
        theme=self.project.view.get("theme")
        if theme in ("light","dark"):self.theme.setCurrentText(theme.title())
        bound=self.project.view.get("selected_boundary",0)
        if type(bound) is int:self.boundary=max(0,min(bound,len(self.circuit.operations)));self.bound.setValue(self.boundary)
        self.restore_run()
    def restore_run(self):
        row=next((r for r in self.project.runs if r["circuit_id"]==self.circuit.id),{})
        self.mode.setCurrentText(row.get("mode","statevector"))
        self.backend.setCurrentText(row.get("backend","reference_cpu"))
        self.seed.setText(str(row.get("seed",42)));self.shots.setValue(row.get("shots",1024))
        self.bindings.setText(",".join(f"{k}={v}" for k,v in row.get("bindings",{}).items()))
        self.branch.clear();self.implicit.setChecked(False)
    def select_circuit(self,index):
        if not 0<=index<len(self.project.circuits) or index==self.selected_index:return
        self.project=self.current_project();self.selected_index=index;self.circuit=self.project.circuits[index]
        self.undo.clear();self.redo.clear();self.boundary=0;self.invalidate_result();self.restore_run();self._refresh()

    def autosave(self):
        if self.dirty:
            try:self.recovery.save(self.current_project())
            except (QuantumError,OSError,ValueError) as e:self.statusBar().showMessage("Recovery save failed: "+str(e))
    def schedule_recovery(self):
        self.recovery_timer.start(500)
    def recover_project(self):
        if not self.confirm_discard():return
        try:
            paths=self.recovery.list()
            if not paths:self.statusBar().showMessage("No recovery snapshots");return
            selected,ok=W.QInputDialog.getItem(self,"Recover unsaved work","Recovery manifest",[str(p) for p in paths],0,False)
            if ok:
                project=self.recovery.recover(Path(selected));self.install_project(project);self.path=None;self.dirty=True;self.schedule_recovery()
                self.statusBar().showMessage("Recovered copy • Save As to a new file")
        except (QuantumError,OSError,ValueError) as e:self.error(e)
    def remember_recent(self,path):
        settings=QtCore.QSettings("AetherQuantum","Studio")
        old=settings.value("recent",[],type=list)
        paths=[str(path)]+[p for p in old if isinstance(p,str) and p!=str(path)]
        settings.setValue("recent",paths[:10])
    def open_recent(self):
        if not self.confirm_discard():return
        paths=[p for p in QtCore.QSettings("AetherQuantum","Studio").value("recent",[],type=list) if isinstance(p,str) and Path(p).is_file()][:10]
        if not paths:self.statusBar().showMessage("No recent projects");return
        selected,ok=W.QInputDialog.getItem(self,"Recent projects","Project",paths,0,False)
        if ok:
            try:self.install_project(load_project(selected));self.path=selected;self.remember_recent(selected)
            except (QuantumError,OSError,ValueError) as e:self.error(e)
    def error(self,e):
        self.statusBar().showMessage(str(e));W.QMessageBox.warning(self,"AetherQuantum",str(e))
    def invalidate_result(self,*_):
        self.session.invalidate();self.result=None;self.playing=False;self.sweep_data=None;self.inspected=None;self.sweep_spec=None
        self.statusBar().showMessage("Settings changed • previous observation is stale")
        if self.canvas:self.canvas.setEnabled(False)
    def commit(self,c):
        validate_circuit(c)
        self.undo.append(self.circuit);self.redo.clear()
        if len(self.undo)>100:self.undo.pop(0)
        self.circuit=c;self.dirty=True;self.invalidate_result();self._refresh();self.schedule_recovery()
    def _refresh(self):
        self.qwidth.setValue(self.circuit.qubits);self.cwidth.setValue(self.circuit.classical_bits)
        self.name.setText(self.circuit.name);self.qubit.setMaximum(self.circuit.qubits-1);self.wire.setMaximum(self.circuit.qubits-1)
        self.gate_offset.setMaximum(max(0,len(self.circuit.operations)-1))
        self.bound.setRange(0,len(self.circuit.operations));self.bound.setValue(min(self.boundary,len(self.circuit.operations)))
        self.table.blockSignals(True);self.table.setRowCount(len(self.circuit.operations))
        for i,op in enumerate(self.circuit.operations):
            values=(str(i+1),op.gate or op.kind,",".join(map(str,op.qubits)),",".join("$"+p.name if isinstance(p,Parameter) else str(p) for p in op.params),",".join(map(str,op.cbits)))
            for j,v in enumerate(values):self.table.setItem(i,j,W.QTableWidgetItem(v))
        self.table.blockSignals(False)
        self.circuit_picker.setItemText(self.selected_index,self.circuit.name)
        self.draw()
    def inspect(self):
        row=self.table.currentRow()
        if not 0<=row<len(self.circuit.operations):return
        op=self.circuit.operations[row];self.kind.setCurrentText(op.gate or op.kind)
        self.operands.setText(",".join(map(str,op.qubits)));self.params.setText(",".join("$"+p.name if isinstance(p,Parameter) else str(p) for p in op.params))
        self.cbits.setText(",".join(map(str,op.cbits)));self.condition.setText("" if op.condition is None else f"{op.condition[0]}={op.condition[1]}")
    def apply_width(self):
        try:self.commit(replace(self.circuit,name=self.name.text(),qubits=self.qwidth.value(),classical_bits=self.cwidth.value()))
        except (QuantumError,ValueError) as e:self.error(e)
    def _op(self,id=None):
        kind=self.kind.currentText();q=tuple(int(x.strip()) for x in self.operands.text().split(","))
        ps=tuple(Parameter(x[1:]) if x.startswith("$") else float(x) for x in self.params.text().split(",") if x.strip())
        cs=tuple(int(x) for x in self.cbits.text().split(",") if x.strip()) if kind=="measure" else ()
        condition=tuple(map(int,self.condition.text().split("="))) if self.condition.text().strip() else None
        typ="gate" if kind in REGISTRY else kind if kind in ("measure","reset","barrier") else "channel"
        return Operation(typ,q,kind if typ in ("gate","channel") else "",ps,cs,condition,id=id or uid())
    def edit(self,kind):
        try:
            row=self.table.currentRow();ops=list(self.circuit.operations)
            if kind=="insert":ops.insert(row+1 if row>=0 else len(ops),self._op())
            elif not 0<=row<len(ops):raise ValidationError("select an operation")
            elif kind=="replace":ops[row]=self._op(ops[row].id)
            elif kind=="delete":ops.pop(row)
            elif kind=="copy":ops.insert(row+1,replace(ops[row],id=uid()))
            else:
                nxt=row+(-1 if kind=="up" else 1)
                if not 0<=nxt<len(ops):return
                ops[row],ops[nxt]=ops[nxt],ops[row];row=nxt
            self.commit(replace(self.circuit,operations=tuple(ops)))
            if ops:self.table.selectRow(min(max(0,row),len(ops)-1))
        except (QuantumError,ValueError,TypeError) as e:self.error(e)
    def undo_edit(self):
        if self.undo:
            self.redo.append(self.circuit);self.circuit=self.undo.pop();self.dirty=True;self.invalidate_result();self._refresh();self.schedule_recovery()
    def redo_edit(self):
        if self.redo:
            self.undo.append(self.circuit);self.circuit=self.redo.pop();self.dirty=True;self.invalidate_result();self._refresh();self.schedule_recovery()
    def confirm_discard(self):
        return not self.dirty or W.QMessageBox.question(self,"Unsaved project","Discard unsaved edits?",W.QMessageBox.StandardButton.Yes|W.QMessageBox.StandardButton.No)==W.QMessageBox.StandardButton.Yes
    def install_project(self,p):
        self.recovery_timer.stop();self.autosave();self.project=p
        self.selected_index=next((i for i,c in enumerate(p.circuits) if c.id==p.view.get("selected_circuit")),0)
        self.circuit=p.circuits[self.selected_index]
        self.circuit_picker.blockSignals(True);self.circuit_picker.clear();self.circuit_picker.addItems([c.name for c in p.circuits]);self.circuit_picker.setCurrentIndex(self.selected_index);self.circuit_picker.blockSignals(False)
        self.undo.clear();self.redo.clear();self.boundary=0;self.dirty=False;self.invalidate_result();self._refresh();self.restore_view()
    def new(self):
        if self.confirm_discard():self.install_project(Project((Circuit.empty(2,2),)));self.path=None
    def open(self):
        if not self.confirm_discard():return
        p,_=W.QFileDialog.getOpenFileName(self,"Open project","","AetherQuantum (*.aqproj)")
        if not p:return
        try:self.install_project(load_project(p));self.path=p;self.remember_recent(p)
        except (QuantumError,ValueError) as e:self.error(e)
    def save(self):
        p=self.path
        if not p:p,_=W.QFileDialog.getSaveFileName(self,"Save project","","AetherQuantum (*.aqproj)")
        if not p:return
        try:
            self.project=self.current_project()
            save_project(self.project,p);self.path=p;self.dirty=False;self.recovery_timer.stop();self.remember_recent(p);self.recovery.discard(self.project.project_id);self.statusBar().showMessage("Project saved")
        except (QuantumError,ValueError) as e:self.error(e)
    def load_template(self):
        if not self.confirm_discard():return
        try:
            e=load_experiment(self.catalog.currentText());self.install_project(Project((e.circuit,),e.title));self.path=None;self.dirty=True;self.schedule_recovery()
            self.mode.setCurrentText(e.spec.mode);self.theory.setText(e.theory)
            self.bindings.setText(",".join(f"{k}={default_value(v)}" for k,v in e.circuit.parameters))
            self.run()
        except (QuantumError,ValueError) as e:self.error(e)
    def import_qasm(self):
        if not self.confirm_discard():return
        p,_=W.QFileDialog.getOpenFileName(self,"Import QASM 2","","QASM (*.qasm)")
        if not p:return
        try:
            with open(p,"rb") as f:raw=f.read(1024*1024+1)
            report=compile_qasm2(raw.decode("utf-8"));self.install_project(Project((report.circuit,)));self.path=None;self.dirty=True;self.schedule_recovery()
        except (QuantumError,ValueError,OSError) as e:self.error(e)
    def export_qasm(self):
        p,_=W.QFileDialog.getSaveFileName(self,"Export QASM 2","","QASM (*.qasm)")
        if p:
            try:
                content=export_qasm2(self.circuit)
                with open(p,"x",encoding="utf-8") as f:f.write(content)
            except (QuantumError,OSError) as e:self.error(e)
    def spec(self):
        bindings={}
        for part in self.bindings.text().split(","):
            if part.strip():k,v=part.split("=");bindings[k.strip()]=float(v)
        return RunSpec(mode=self.mode.currentText(),backend=self.backend.currentText(),seed=int(self.seed.text()),shots=self.shots.value(),bindings=bindings,memory_budget=128*1024**2,implicit_all=self.implicit.isChecked())
    def preview(self,b):
        try:
            self.request_boundary=b;s=self.spec();self.inspected=None
            forced=tuple(int(x) for x in self.branch.text().split(",")) if self.branch.text().strip() else None
            if forced is not None and s.mode!="trajectory":raise ValidationError("select trajectory mode for a conditioned branch")
            self.session.submit(self.circuit,s,b,("snapshot",forced));self.result=None
            if self.canvas:self.canvas.setEnabled(False)
            self.statusBar().showMessage(f"Computing boundary {b} • local CPU")
        except (QuantumError,ValueError) as e:self.playing=False;self.error(e)
    def run(self):self.playing=False;self.preview(len(self.circuit.operations))
    def stop(self):self.playing=False;self.invalidate_result();self.statusBar().showMessage("Cancellation requested")
    def step(self,delta):self.playing=False;self.preview(max(0,min(len(self.circuit.operations),self.boundary+delta)))
    def play(self):
        self.playing=True;self.preview(0 if self.boundary==len(self.circuit.operations) else self.boundary)
    def pause(self):self.playing=False
    def poll(self):
        outcome=self.session.poll()
        if not outcome:
            if self.session.active and self.session.progress:
                done,total=self.session.progress;self.statusBar().showMessage(f'Computing locally • {done}/{total}')
            return
        status,kind,payload=outcome
        if status=="error":self.playing=False;self.error(payload["message"]);return
        if kind=="video":self.statusBar().showMessage(f"Exported {payload}");return
        if kind=="sweep":self.sweep_data=payload;self.draw_sweep();return
        if kind=="sweep_point":
            self.inspected=(payload["circuit"],decode_result(payload["result"]));self.result=None;self.draw()
            row=payload["row"];self.statusBar().showMessage(f'Point {row["index"]} • {row["observable"]}={row["estimate"]:.8g} • verified original run hash');return
        if payload.manifest.get("circuit_hash")!=simulation_hash(self.circuit):return
        self.result=payload;self.boundary=payload.manifest["boundary"];self.bound.setValue(self.boundary)
        self.draw();self.statusBar().showMessage(f"{payload.semantics} • boundary {self.boundary}")
        if self.playing and self.boundary<len(self.circuit.operations):
            QtCore.QTimer.singleShot(500,lambda:self.preview(self.boundary+1) if self.playing else None)
        else:self.playing=False
    def mount_figure(self,f):
        if self.nav:self.figure_host.removeWidget(self.nav);self.nav.deleteLater()
        if self.canvas:self.figure_host.removeWidget(self.canvas);self.canvas.deleteLater()
        self.canvas=FigureCanvasQTAgg(f);self.nav=NavigationToolbar2QT(self.canvas,self)
        self.figure_host.addWidget(self.nav);self.figure_host.addWidget(self.canvas,1);self.canvas.draw_idle()
    def draw(self,*_):
        try:
            settings={"qubit":self.qubit.value(),"dark":self.theme.currentText()=="Dark","wire_start":self.wire.value(),"gate_start":self.gate_offset.value()}
            if self.inspected:
                c,r=self.inspected;self.mount_figure(figure(c,r,**settings))
            elif self.result:self.mount_figure(figure(self.circuit,self.result,**settings))
            else:self.mount_figure(build_figure(self.circuit,None,None,{},"unexecuted • no scientific observation",boundary=0,**settings))
        except (QuantumError,ValueError) as e:self.error(e)
    def run_sweep(self):
        try:
            xs=np.linspace(float(self.sweep_start.text()),float(self.sweep_end.text()),self.sweep_count.value()).tolist()
            self.sweep_spec=self.spec();self.inspected=None
            self.session.submit(self.circuit,self.sweep_spec,len(self.circuit.operations),("sweep",self.sweep_parameter.text(),xs,[self.sweep_obs.text()]))
            self.result=None;self.sweep_data=None;self.statusBar().showMessage("Computing sweep")
        except (QuantumError,ValueError) as e:self.error(e)
    def draw_sweep(self):
        rows=self.sweep_data["rows"];self.sweep_point.setMaximum(len(rows)-1);f=Figure(figsize=(10,6));ax=f.add_subplot()
        ax.plot([x["value"] for x in rows],[x["estimate"] for x in rows],marker=".")
        sampled=rows[0]["shots"]>0
        if sampled:ax.fill_between([x["value"] for x in rows],[x["ci_low"] for x in rows],[x["ci_high"] for x in rows],alpha=.2,label="95% Wilson interval")
        ax.set(xlabel=rows[0]["parameter"],ylabel=rows[0]["observable"],title="Sampled parameter sweep" if sampled else "Exact parameter sweep");ax.grid(True);self.mount_figure(f)
        self.statusBar().showMessage(f"Completed {len(rows)} sweep observations")
    def inspect_sweep_point(self):
        if not self.sweep_data:return
        row=self.sweep_data["rows"][self.sweep_point.value()]
        try:
            self.session.submit(self.circuit,self.sweep_spec,len(self.circuit.operations),("sweep_point",row))
            self.statusBar().showMessage("Reconstructing original indexed observation")
        except (QuantumError,ValueError) as e:self.error(e)
    def export(self):
        p,_=W.QFileDialog.getSaveFileName(self,"Export scientific output","","PNG (*.png);;SVG (*.svg);;MP4 (*.mp4);;Run manifest directory (*.aqrun)")
        if not p:return
        try:
            if p.endswith(".mp4"):
                self.session.submit(self.circuit,self.spec(),len(self.circuit.operations),("video",p,30,6.));self.statusBar().showMessage("Encoding offline video")
            else:
                c,r=self.inspected or (self.circuit,self.result)
                if not r:raise ValidationError("run a circuit before export")
                if p.endswith((".png",".svg")):save_figure(c,r,p,dark=self.theme.currentText()=="Dark")
                else:write_run(c,r,p)
        except (QuantumError,OSError,ValueError) as e:self.error(e)
    def closeEvent(self,event):
        if not self.confirm_discard():event.ignore();return
        self.recovery_timer.stop();self.autosave();self.timer.stop();self.session.close();event.accept()

def main(path=None):
    app=W.QApplication.instance() or W.QApplication(sys.argv[:1])
    app.setApplicationName("AetherQuantum")
    w=Studio(load_project(path) if path else None);w.path=path;w.show()
    return app.exec()
