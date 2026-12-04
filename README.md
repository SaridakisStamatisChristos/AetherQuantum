# AetherQuantum

**Local quantum computing and quantum-information laboratory • CPU first • Offline by design**

Development candidate for the Aether scientific workstation ecosystem. The shared NumPy complex128 kernel is the foundation of the desktop, CLI and Python SDK. Qiskit is used locally for independent unitary execution and restricted QASM 2 interoperability. No credentials, hardware quantum service, GPU or Blender are required.

## Architecture

```mermaid
flowchart LR
    Q[Qt circuit editor] --> IR[Canonical circuit IR]
    C[CLI / Python SDK] --> IR
    IR --> A[Validation and resource admission]
    A --> S[NumPy statevector]
    A --> T[Seeded trajectory]
    A --> D[Density and Kraus channels]
    A --> K[Local Qiskit]
    S --> R[Immutable scientific result]
    T --> R
    D --> R
    K --> R
    R --> V[Scientific plots / Bloch]
    R --> X[NPZ / CSV / SVG / PNG / MP4]
```

Qubit 0 is the least-significant bit, but the first diagram row. Displayed basis strings are MSB-left. Exact premeasurement distributions, classical shot counts, conditional branches and density ensembles are deliberately separate.

## Install from source

Python 3.11 or 3.12 on Windows or Ubuntu. First install requires dependency wheels; runtime is local. For offline use, prepare a wheelhouse on the same OS/Python version with `python scripts/prepare_wheelhouse.py wheelhouse` then use the installer offline option. FFmpeg and ffprobe with libx264 are required only for MP4. On Ubuntu, native Qt may also need system xcb libraries (e.g. libxcb-cursor0).

Windows PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1
.\.venv\Scripts\python.exe -m aetherquantum studio
powershell -ExecutionPolicy Bypass -File .\scripts\smoke.ps1
```

Ubuntu:

```bash
bash scripts/install.sh
.venv/bin/python -m aetherquantum studio
bash scripts/smoke.sh
```

Offline: use `--offline --wheelhouse wheelhouse` or `-Offline -Wheelhouse wheelhouse`. Headless: `--headless` or `-Headless`. A project license has not yet been selected; no binary distribution is approved.

## Public SDK

```python
from aetherquantum import Circuit, RunSpec, simulate, analyze
c = Circuit.empty(2, 2).h(0).cx(0, 1)
r = simulate(c)
assert abs(r.probability("11") - 0.5) < 1e-10
print(analyze.reduced_density(r.statevector, [0]))
shots = simulate(c.measure([0,1],[0,1]), RunSpec(mode="terminal_shots", shots=1024, seed=42))
print(shots.counts)
```

## CLI

```bash
aetherquantum doctor --json
aetherquantum validate examples/bell.aqproj --json
aetherquantum estimate examples/bell.aqproj --mode statevector --json
aetherquantum run examples/bell.aqproj --mode terminal_shots --shots 1024 --seed 42 --out outputs/bell
aetherquantum experiment list
aetherquantum experiment run teleportation --seed 42 --out outputs/teleport
aetherquantum sweep examples/rabi.aqproj --param theta --start 0 --stop 6.283185307179586 --count 101 --observable Z0 --out outputs/sweep
aetherquantum qasm import examples/bell.qasm --out outputs/imported.aqproj
aetherquantum qasm export examples/bell.aqproj --out outputs/bell.qasm
aetherquantum export outputs/bell/manifest.json --format svg --out outputs/bell.svg
aetherquantum animate examples/bell.aqproj --mode terminal_shots --fps 30 --duration 6 --out outputs/bell.mp4
```

When running directly from the source checkout, use the venv interpreter with `-m aetherquantum`. Existing output paths are refused. To preserve reproducibility use an explicit seed and inspect the manifest.

## Scientific boundaries

- Exact dense simulation is exponential in qubit count. Admission checks memory and work before allocating; statevector supported cap 24 qubits and density cap 10, not unconditional runnable sizes.
- Density mode models unconditioned reset and explicit quantum channels, not a calibrated hardware noise model. Dynamic mid-circuit density branches and general classical logic are future G–H work.
- Mixed marginal entropy is not an entanglement test. Trajectory state describes one branch.
- QASM 2 restricted subset, with unsupported features rejected. No hardware service.
- Gate boundary is not physical time.
- Candidate status: implementation and scoped tests do not establish all 30 A–F acceptance gates; see evidence ledger and open-gate notes.

## Roadmap and engineering evidence

The complete [master handoff](docs/AetherQuantum-Master-Implementation-Handoff.md) preserves A1–F5 and G1–L5. The advanced scope covers dynamic control, Hamiltonian evolution, variational algorithms, stabilizer/QEC, tensors, and acceleration. See [requirements](evidence/requirements.json), [decisions](evidence/decisions.md) and [third-party notices](THIRD_PARTY_NOTICES.md). No merge or release until owner authorization.

### Ubuntu desktop prerequisites and locked offline profiles

On Ubuntu install the CPU desktop runtime libraries (including `libegl1`, `libgl1`, `libxcb-cursor0`, `libxkbcommon-x11-0`, `libdbus-1-3`, `libfontconfig1`) using the system package manager. These runtime libraries do not require a GPU. Install FFmpeg separately for video.

Prepare an offline bundle on the target OS and Python minor version with `python scripts/prepare_wheelhouse.py wheelhouse --profile studio` (or `--profile headless`). The installer verifies wheel hashes and platform/profile, and pip enforces the generated `requirements.lock` using `--no-index --require-hashes`. The bundle is machine-specific, not a universal lockfile. Verification dependencies are optional in a `verify` bundle. Distribution remains subject to the project license and third-party notice review.
