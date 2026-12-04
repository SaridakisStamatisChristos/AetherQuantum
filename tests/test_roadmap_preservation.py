import hashlib,re
from pathlib import Path

def test_full_master_handoff_preserved():
    p=Path(__file__).resolve().parents[1]/"docs/AetherQuantum-Master-Implementation-Handoff.md"
    data=p.read_bytes()
    # Git blob identity is independent of file name. Normalize Windows checkout CRLF.
    data=data.replace(b"\r\n",b"\n")
    assert hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()=="59bec82acfc437bb3ae091a434049eb8340a2ebc"
    ids=re.findall(r"^### ([A-L][1-5]) — ",data.decode("utf-8"),re.M)
    assert ids==[f"{a}{i}" for a in "ABCDEFGHIJKL" for i in range(1,6)]
