"""Exercise actual installed public paths; no network calls."""
import argparse,json,subprocess,sys,tempfile,shutil
from pathlib import Path
import numpy as np
from aetherquantum import Circuit,RunSpec,simulate,Project,save_project,load_project
from aetherquantum.project import simulation_hash

p=argparse.ArgumentParser()
p.add_argument("--video",action="store_true")
p.add_argument("--gui",action="store_true")
p.add_argument("--evidence-dir",type=Path)
a=p.parse_args()
with tempfile.TemporaryDirectory() as d:
    root=Path(d); c=Circuit.empty(2,2).h(0).cx(0,1).measure([0,1],[0,1])
    path=root/"Bell example.aqproj";save_project(Project((c,)),path)
    assert simulation_hash(load_project(path).circuits[0])==simulation_hash(c)
    assert abs(simulate(c).probability("11")-.5)<1e-10
    assert simulate(c,RunSpec(mode="terminal_shots",shots=128)).manifest["shots"]==128
    np.testing.assert_allclose(simulate(Circuit.empty(1).x(0).channel("amplitude_damping",0,.3),RunSpec(mode="density")).density,np.diag([.3,.7]),atol=1e-10)
    def cli(*args):
        return json.loads(subprocess.check_output([sys.executable,"-m","aetherquantum",*map(str,args)],text=True))
    cli("doctor","--json");cli("validate",path,"--json")
    cli("estimate",path,"--mode","statevector","--json")
    cli("run",path,"--mode","terminal_shots","--shots",128,"--out",root/"run")
    cli("qasm","export",path,"--out",root/"bell.qasm")
    cli("qasm","import",root/"bell.qasm","--out",root/"imported.aqproj")
    cli("experiment","list")
    cli("experiment","run","teleportation","--shots",16,"--out",root/"teleport")
    cli("experiment","save","bloch","--out",root/"sweep.aqproj")
    cli("sweep",root/"sweep.aqproj","--param","theta","--start",0,"--stop",6.283185307179586,"--count",101,"--observable","Z0","--out",root/"sweep")
    cli("exchange","export",root/"run"/"manifest.json","--kind","counts","--out",root/"exchange")
    assert cli("exchange","validate",root/"exchange"/"exchange.json")["valid"]
    for fmt in ("csv","npz","json"):cli("export",root/"run"/"manifest.json","--format",fmt,"--out",root/("data."+fmt))
    if a.video:
        cli("export",root/"run"/"manifest.json","--format","svg","--out",root/"bell.svg")
        cli("export",root/"run"/"manifest.json","--format","png","--out",root/"bell.png")
        cli("animate",path,"--mode","terminal_shots","--shots",128,"--out",root/"bell.mp4","--fps",30,"--duration",6)
        manifest=json.loads((root/"bell.frames.json").read_text())
        assert len(manifest["frames"])==180 and manifest["frames"][0]["boundary"]==0 and manifest["frames"][-1]["boundary"]==len(c.operations)
        assert abs(float(manifest["decoded"]["duration"])-6)<=1/30
        from PIL import Image
        assert Image.open(root/"bell.png").size==(1920,1080)
        import xml.etree.ElementTree as ET
        assert ET.parse(root/"bell.svg").getroot().tag.endswith("svg")
        if a.evidence_dir:
            a.evidence_dir.mkdir(parents=True,exist_ok=True)
            for name in ("bell.mp4","bell.png","bell.svg","bell.frames.json","bell.srt"):shutil.copyfile(root/name,a.evidence_dir/name)
            shutil.copytree(root/"run",a.evidence_dir/"bell-run",dirs_exist_ok=True)
            for b in sorted({x["boundary"] for x in manifest["frames"]}):
                frame=next(x for x in manifest["frames"] if x["boundary"]==b)
                subprocess.run([shutil.which("ffmpeg"),"-v","error","-ss",str(frame["video_seconds"]),"-i",str(root/"bell.mp4"),"-frames:v","1",str(a.evidence_dir/f"boundary-{b}.png")],check=True)
    if a.gui:
        from PySide6 import QtWidgets
        from aetherquantum.studio import Studio
        app=QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
        w=Studio(Project((c,)));w.show();app.processEvents();w.result=simulate(c);w.draw();w.canvas.draw();app.processEvents()
        if a.evidence_dir:
            a.evidence_dir.mkdir(parents=True,exist_ok=True)
            assert w.grab().save(str(a.evidence_dir/"studio-offscreen.png"))
        w.close()
print("AetherQuantum smoke passed")
