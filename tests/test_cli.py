import json,sys,subprocess
from pathlib import Path
from aetherquantum.cli import main

def test_cli_end_to_end(tmp_path,capsys):
    path=Path(__file__).resolve().parents[1]/"examples"/"bell.aqproj"
    assert main(["doctor","--json"])==0
    assert json.loads(capsys.readouterr().out)["ready"]["core"]
    assert main(["validate",str(path),"--json"])==0
    capsys.readouterr()
    out=tmp_path/"bell"
    assert main(["run",str(path),"--mode","terminal_shots","--shots","128","--out",str(out)])==0
    data=json.loads((out/"manifest.json").read_text())
    assert data["shots"]==128
    assert main(["run",str(path),"--out",str(out)])==6
    assert main(["run",str(path),"--shots","0","--out",str(tmp_path/"invalid")])==2
    assert not (tmp_path/"invalid").exists()

def test_headless_import():
    subprocess.run([sys.executable,"-c","import aetherquantum,sys; assert not any(x.startswith('PySide6') for x in sys.modules)"],check=True)
