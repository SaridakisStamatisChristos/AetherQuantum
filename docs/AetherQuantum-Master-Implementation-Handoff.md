# AetherQuantum — Master Implementation Handoff v1.0

**Wave II / Project 6 of 7 | 2026-12-03 | Specification, not implementation**

Target repository: https://github.com/SaridakisStamatisChristos/AetherQuantum

Initial release: A1–F5. Advanced release program: G1–L5. Each numbered subcampaign is a hard acceptance unit for its own release. All are specified here; none is declared implemented. Trillion Protocol is the requested reasoning workflow; UCS-Pro R7 supplies evidence closure, Trillion Developer++ supplies engineering decomposition, Algorithm Foundry supplies algorithm contracts, Cognitive Expansion Operator supplies alternative exploration, OmO supplies dependency orchestration, and Aether Synthesis, Adversarial Reviewer and Assurance Kernel supply role-separated review. OmO native planning fallback is used; no external OmO runtime was discovered, no independent executing agents or capability uplift are claimed. No repository inspection, commit, implementation, CI or release is performed by this document. Inspect actual repository in the next session. All test targets are prospective unless explicitly identified as observed reference calculations.

## 1. Product vision and release boundary

AetherQuantum is a local, scientifically transparent quantum computation and quantum-information workbench. Its purpose is to let students, researchers, educators and algorithm developers build a circuit, inspect exactly what a simulator does, test a claim, repeat an experiment, and produce a publication-quality figure or teaching animation. It is not a quantum-hardware service, an imitation of a hardware dashboard, a cryptanalysis appliance, a claim of quantum advantage, or an unlimited quantum computer. It must remain useful without internet access after installation, without credentials, without a GPU, without Blender and without a paid dependency. Classical simulation costs are displayed rather than hidden behind impressive-looking circuit sizes.

The central experience is a single project containing one or more circuits, parameter bindings, initial states, run specifications and derived observations. The same canonical representation drives a desktop circuit editor, deterministic reference execution, an optional high-throughput backend, the CLI, the Python SDK and exports. A user can pause at a gate boundary, compare a coherent state with measured distributions, inspect reduced density matrices, explore an algorithm, change a parameter and reproduce every displayed number. The studio does not infer a single Bloch sphere for an arbitrary entangled multi-qubit pure state; it computes reduced single-qubit states and shows correlations separately. Distinguish ideal probabilities, sample frequencies, conditional states, ensemble density matrices, and approximations in every interface.

### 1.1 Release tiers and priority

- **A–F (v1.0, ambitious two-day sprint):** validated circuit IR; NumPy exact small-state reference and Qiskit local integration; ordered gates, computational-basis measurement, terminal exact probabilities, shot sampling, mid-circuit measurement and reset in trajectory mode; exact small density matrices with standard channels; marginal and joint measurements, Bloch vectors, entanglement entropy for pure bipartitions; canonical algorithms; parameter sweeps; QASM 2 restricted interoperability; interactive desktop; reproducible experiment files; CLI/SDK; SVG, PNG, CSV/NPZ/JSON and offline MP4. CPU is the baseline. Use vertical slices and scoped checks; do not lower accuracy or substitute screenshots for actual execution to meet time.
- **G–L:** general classical control and QASM 3 subset; richer quantum channels and Hamiltonian/open-system dynamics; variational algorithms and compilation; stabilizer and error correction; tensor networks, large-circuit admission and ecosystem interoperability; optional acceleration and research assurance. These are individually specified, not implicitly delivered in v1.0. No automatic import of remote circuits, hardware noise calibrations or service credentials.
- No physical predictions of laboratory performance without a calibrated model and data; no extrapolation of small simulation benchmarks into practical quantum speedup; no arbitrary Python embedded in project files. Classical cryptographic attack workflows and real hardware operation are outside the product boundary. Educational phase estimation and small synthetic search problems are sufficient.

### 1.2 Core product journeys

1. Open Bell pair template; single-step H and CX; inspect amplitudes, marginals and reduced states; sample 1,024 shots; compare histogram with exact probabilities; save and rerun.
2. Open teleportation; change initial state with two angles; inspect conditional branch and corrected output; verify output fidelity instead of judging a picture.
3. Insert bit-flip/amplitude damping; switch to density-matrix execution; observe purity decay and compare analytic expectation; export channel parameters and results.
4. Construct 3-qubit QFT, inverse it, and display reconstruction error; edit gates by selecting ordered operands rather than relying on an ambiguous picture.
5. Sweep a rotation or algorithm parameter; inspect uncertainty and provenance; export a synchronized circuit/Bloch/histogram video plus data and caption file.
6. Run a saved circuit headlessly on a second machine; reproduce probabilities to declared tolerance and, where environment/version/seed match, reproduce reference sampler counts. Import an unsupported QASM statement and receive a precise diagnostic with no partially interpreted circuit committed.

### 1.3 Requirement ledger and design choices

| Requirement | Severity | Acceptance surface |
|---|---|---|
| R01 offline CPU operation; Windows and Ubuntu | hard | A1, F4–F5 clean installs, disconnected run |
| R02 canonical ordering, schema and typed validation | hard | A2–A3, B1–B5, QASM round trips |
| R03 scientific unitary evolution, measurement, noise and entanglement | hard | B, C, independent fixtures |
| R04 realistic resource bounds and deterministic modes | hard | A4–A5, D5, F5 |
| R05 functional editor and visual/animation fidelity | hard | E1–E5, F2 |
| R06 CLI, SDK, project preservation and export | hard | A2, D, F1–F3 |
| R07 external reuse with provenance | hard | A1, F4, L5 |
| R08 runnable experiments and independent verification | hard | D1–D5, F5 |
| R09 ecosystem contracts and forward compatibility | hard | F3, K5 |
| R10 advanced functionality only when corresponding campaign verified | hard for G–L release | G1–L5 |
| R11 bounded local input, no arbitrary code or hidden network | hard | A2, A4, F4, L4 |
| R12 honest performance and evidence claims | hard | F5, L1–L5 |

Assumptions/ADRs: D01 Python 3.11/3.12 and Qt Widgets desktop, rather than a web-server stack; reversible if repository already has a sound equivalent. D02 little-endian flat statevector and explicit adapter conversion. D03 default complex128 and CPU, exact up to floating-point rounding; no mixed precision unless user selects it in a qualified advanced backend. D04 local JSON project plus separate binary array artifacts instead of a database. D05 dense exact limits governed by resource admission and supported cap, not by arbitrary marketing qubit numbers. D06 QASM 2 subset in v1.0, no claim of full language compliance. D07 project license is owner decision: preserve existing repository license, do not invent or change it; qualify third-party terms before distribution. D08 no real hardware integration, including in G–L. D09 baseline simulation is gate-indexed, not physical-time evolution; physical time only for explicit Hamiltonian model. D10 if the repo contains existing working features, preserve them and map to requirements; no rewrite without concrete defect or justification. All choices are prospective, not observed facts. Auth, multitenancy, Kubernetes, payments, remote observability and cloud storage are inapplicable because this is a local process. Local file security and dependency integrity remain applicable.

## 2. Open-source assessment and acquisition policy

Use libraries as engines, not as the user-facing project format. Confirm exact compatible versions, platform wheels, APIs and licenses in A1; pin per-platform locks including transitive dependencies. Do not copy upstream examples or assets without checking rights. Source URLs below were chosen from upstream documentation or known project entry points; detailed license expressions must be independently checked at the pinned revision before packaging. The shortlist is an engineering decision, not a claim that every optional library was installed or tested here.

| Project / source | Use decision | Boundary / qualification |
|---|---|---|
| [NumPy](https://numpy.org/doc/) and [SciPy](https://docs.scipy.org/doc/scipy/) | Mandatory numerical base; tensor reshape, contraction, eigensolvers, optimization and sparse/exponential operations where applicable | BSD-family expected; verify actual notices and BLAS runtime. Own only small reference orchestration, not linear algebra kernels. |
| [Qiskit SDK](https://quantum.cloud.ibm.com/docs/en/guides/bit-ordering), [QASM 2 API](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qasm2) | Mandatory local adapter and QASM 2 parser/exporter, local Statevector/DensityMatrix cross-checks | Apache-2.0 expected; pin wheel and verify gate order, global phase, include behavior and result decoding. No Runtime/cloud package. |
| [Qiskit Aer](https://qiskit.github.io/qiskit-aer/stubs/qiskit_aer.AerSimulator.html) | Optional performance adapter in initial release if compatible; qualified CPU methods mandatory in L as appropriate | Method capability is not interchangeable: density, stabilizer, MPS and statevector have different supported operations. Never silently choose approximate method. |
| [Cirq](https://quantumai.google/cirq/start/intro) | Independent test adapter in verification extra, not a second production IR | Explicit ordered qubit list and complex128; tensor convention differs from canonical order, compare reversed list mapping. Apache-2.0 expected. |
| [QuTiP](https://qutip.org/docs/latest/) | H open-system dynamics and Lindblad solvers; reference reduced-state calculations | BSD-family expected; avoid new solver when a verified mature one covers the model; check version-specific solver option API. |
| [Stim](https://github.com/quantumlib/Stim) | J Clifford circuits, syndrome generation and detector experiments | Apache-2.0 expected. Non-Clifford admission rejection; measurement records/detectors not conflated with computational-basis register ordering. |
| [PyMatching](https://pymatching.readthedocs.io/) | J graphlike syndrome decoding | Verify license, wheel and graphlike error-model assumptions. Decode logical observables; do not imply arbitrary optimal decoder. |
| [quimb](https://quimb.readthedocs.io/) | K CPU tensor-network candidate | Verify license and contraction path memory; compare MPS results with exact statevector. Aer MPS may suffice; do not force both into base. |
| [PennyLane](https://docs.pennylane.ai/en/stable/introduction/interfaces.html) | I variational/gradient differential candidate | Apache-2.0 expected; optional. Use analytic parameter shift only where generator assumptions hold. Avoid introducing all ML frameworks. |
| [OpenQASM 3 specification](https://openqasm.com/language/) and [Qiskit QASM 3](https://qiskit.qotlabs.org/docs/api/qiskit/qasm3) | G restricted dynamic-circuit import/export; optional parser extra | Import support is evolving and parser support does not establish semantic support. Reject unsupported timing, calibration, classical types and control constructs. |
| [PySide6](https://doc.qt.io/qtforpython-6/), [PyQtGraph](https://pyqtgraph.readthedocs.io/), [Matplotlib](https://matplotlib.org/) | Desktop UI, fast scientific charts, portable CPU publication rendering | Qt LGPL/GPL/commercial terms depending on modules/distribution; confirm dynamic linking, license notices, user replacement rights and plugin selection. No reliance on OpenGL. |
| [FFmpeg](https://ffmpeg.org/legal.html) / ffprobe | Offline video encoding via explicit executable, not shell injection | Choose lawful build and verify codecs/licenses; user-supplied binary acceptable with clear diagnostics, documented local install route on both OSes. |

Reject building a complete compiler, arbitrary symbolic parser, quantum hardware client or custom general tensor solver in the first sprint. Compare using native Qiskit alone versus Aether-owned IR plus thin adapters: native-only is shorter but leaks backend-specific schema and ordering, so choose the latter. Keep reference kernel deliberately simple and bounded; verify using full-matrix multiplication for tiny circuits and a different simulator in CI. Qiskit-backed production and Qiskit-based tests are not independent; analytic fixtures and Cirq cross-checks cover common-mode defects. Do not rely on vendor docs alone as execution evidence. Source notes were consulted 2026-12-03 for Aer methods, Cirq ordering, Qiskit ordering and QASM APIs, OpenQASM syntax, Stim and PennyLane gradient options; exact installed version checks are deferred to A1.

## 3. Mathematical specification

### 3.1 Hilbert space, indexing and local operators

For n qubits, dimension D=2^n, canonical state ψ∈C^D. Basis label |b_(n-1)…b_0⟩ has index j=Σ_q b_q 2^q; q0 is the least-significant bit, but row q0 appears first in diagrams. Use little-endian flat indexing consistently in saved arrays, histograms, APIs and labels; make explicit that displayed bitstrings are MSB left. Ordered operands list [q_a,q_b,…] uses local index l=Σ_i b_(q_i)2^i. For a k-qubit unitary U, update each disjoint block of 2^k amplitudes at fixed spectator bits as Uψ_block. Use reshape/transpose/matmul or indexed blocks; no full 2^n by 2^n gate allocation in production. Gate cost O(2^(n+k)) for dense k-qubit multiplication, O(2^n) for fixed k and storage O(2^n) plus bounded scratch. Apply gates in operation-list order: U_m…U_1ψ. A user-defined local unitary is validated before use (v1 k≤2, advanced ≤4 subject to policy). Explicit operand order matters even for matrices with symmetric-looking drawings.

Reference test: n=3, X(q0)|000⟩=|001⟩; X(q2)=|100⟩; CX(control=0,target=2) after X(q0) yields |101⟩, reversing control and target does not. For a local two-qubit matrix with first operand control (bit0), CX maps 1↔3 while 0 and 2 stay fixed. For Qiskit adapter, use append with qargs in canonical operand order and check with asymmetric custom matrix; for Cirq use `qubit_order=[q_(n-1),...,q0]` and adapt local matrix target order explicitly. Never infer mapping from histogram shape. Classical registers c0…c_(m-1) use the same integer convention; return fixed-width binary strings and counts with explicit width and mapping, no spaces unless imported register boundaries are separately annotated.

### 3.2 Gate registry

I=[[1,0],[0,1]], X=[[0,1],[1,0]], Y=[[0,-i],[i,0]], Z=diag(1,-1), H=(1/√2)[[1,1],[1,-1]], S=diag(1,i), T=diag(1,exp(iπ/4)); adjoints Sdg,Tdg. Rx(θ)=cos(θ/2)I−i sin(θ/2)X; Ry and Rz analogous. P(θ)=diag(1,exp(iθ)). U(θ,φ,λ)=[[cos(θ/2),−exp(iλ)sin(θ/2)],[exp(iφ)sin(θ/2),exp(i(φ+λ))cos(θ/2)] for QASM adapter. Rz and P differ by global phase; do not conflate inside a controlled operation. CX, CZ, SWAP, CCX use explicit bit mapping; CP phase exp(iθ) only when both bits 1. Controlled gates preserve the controlled base gate's complete phase. Barrier has no physical action, but is a scheduling/layout constraint; measurement/reset are nonunitary instructions, not gates. Custom matrices finite, correct shape, ||U†U−I||₂≤1e−10 for k≤2; reject failures rather than project onto nearest unitary silently. A circuit may have a global phase; preserve it in project and equivalent exports where representable. It is physically irrelevant for isolated pure state measurements, not for coherent control of subcircuits.

### 3.3 Floating-point policy

Reference complex128, probability float64. Norm squared Σ|ψ_j|² must differ from 1 by ≤1e−10 for standard fixture circuits ≤1,000 gates; larger work requires diagnostics and documented threshold model, not automatic tolerance relaxation. Reject nonfinite or malformed states, explicit normalize operation allowed only with original norm and user consent; no hidden normalization to conceal a kernel defect. For same vector representation use infinity norm ≤1e−10 on small gate fixtures; for physically equivalent pure states report fidelity F=|ψ†φ|² (normalized inputs) and phase-aligned L2 distance; phase-align only for comparisons declared phase-insensitive. Compare near-zero elements using absolute tolerances and larger ones with relative tolerance; error policy `atol + rtol*abs(reference)`. Use 1e−10 absolute for probability sums and bounded small pure states, 1e−9 for density comparisons and 1e−8 for eigensolver-derived entropy on nondegenerate fixtures, with stricter or analytically justified case-specific criteria. No rounding scientific data to display precision. Clamp only residual negative probabilities in [−1e−12,0] after explicit diagnostics; material negative values or large trace drift fail. No hiding NaN in plot.

### 3.4 Measurements, trajectories and reset

For measuring ordered subset Q, marginal p(l)=Σ_{j:bits_Q(j)=l}|ψ_j|². Exact distribution mode for terminal measurements is a readout of premeasurement state, not a postmeasurement state. Define a measurement plan mapping qubit outcomes to classical bits in circuit order. For final-only readout with distinct measured qubits, sample joint distribution once per shot; repeated same-qubit terminal measurements return same outcome unless an intervening operation changes it. Sequential measurement of qubits without intervening quantum operations has consistent joint distribution; repeated writes to same classical bit follow last-write semantics. Simpler v1 terminal fast path may restrict to unique qubit and cbit mappings and send other valid circuits through trajectory mode. Empty measurement plan: exact computational-basis probability over all qubits is available as analysis, but shot mode requires explicit readout or an explicit implicit-all flag recorded in manifest. Unmeasured classical bits initialize zero. For outcome l, projector P_l; conditional ψ'=P_lψ/√p(l). Reject attempts to postselect impossible or numerically unresolved outcome; expose p and an explicit success flag. Reset uses measurement then X if 1 in pure trajectory mode, and channel with Kraus |0⟩⟨0|, |0⟩⟨1| in ensemble density mode. Reset entangled qubit produces mixture on others in ensemble; do not replace global state with a product pure vector. A single shot is one branch, not the ensemble. Mid-circuit classical condition in v1 limited to `cbit == 0/1` for unitary operations; no loops or arbitrary expressions. Density mode v1 supports unconditioned reset and channels, terminal measurement; reject mid-circuit classical branches for density until G. Trajectory shot execution restarts from same initial state every shot and fresh register. PRNG NumPy Generator PCG64 seeded by recorded root integer and deterministic child streams (derive by shot index for parallel compatibility). Reproducibility guarantee is same reference algorithm, dependency versions, platform/precision and seed; cross-platform distributions numerically equivalent, not guaranteed exact counts across simulator algorithms. Counts sum exactly to shots. Statistical checks pre-register bins and familywise error: for fixed 2-outcome test N≥8192, |f−p|≤5√(p(1−p)/N)+1/N, impossible outcomes zero; for >2 use exact multinomial or simultaneous Hoeffding ε=√(log(2k/α)/(2N)), α=1e−6, plus deterministic analytic probabilities. Confidence intervals report binomial Wilson at stated level, not uncertainty in exact ideal model.

### 3.5 Density operators and noise

ρ∈C^(D×D), Hermitian positive semidefinite, trρ=1. Pure ρ=ψψ†. Unitary map UρU†; local left and right contractions respect canonical ordering. Trace distance T=0.5||ρ−σ||₁ for Hermitian difference; pure target fidelity F=⟨ψ|ρ|ψ⟩. General squared Uhlmann fidelity only if implemented and qualified in H. For Kraus set {K_i}, local channel E(ρ)=ΣK_iρK_i†; require ΣK_i†K_i≈I (operator norm ≤1e−10), bounded k and count. PSD minimum eigenvalue≥−1e−10 on small fixtures, trace drift≤1e−10, Hermiticity infinity norm≤1e−10. For large dense objects avoid full eigendecomposition unless requested/admitted; rely on valid input and CPTP construction plus trace/hermiticity diagnostics. Noise is an explicit ordered operation or deterministic expanded gate-noise policy; do not imply hardware calibration. Bit flip with p: (√(1−p)I,√pX); phase flip analogous Z. Depolarization convention `E(ρ)=(1−p)ρ+p I/2` for a single qubit, Kraus weights 1−3p/4 and p/4 each for X,Y,Z (p∈[0,1]); label convention because some APIs use total Pauli-error probability. Amplitude damping γ: K0=diag(1,√(1−γ)), K1=[[0,√γ],[0,0]]. Dephasing by phase-flip p differs from damping; label exactly. All probability parameters finite in [0,1]. For pure trajectory noise optional Kraus sampling p_i=||K_iψ||² then normalized branch; statistical equivalence to density is checked. v1 may use density for noisy distributions and reserve trajectory channel sampling for H; reject unsupported combinations before allocation. Readout flip is a classical channel after measurement, not a quantum channel before measurement (H extension).

### 3.6 Reduced states, entanglement and observables

For ordered bipartition A,B, reshape ψ into matrix M indexed by A rows and B columns with A local little-endian convention. ρ_A=MM†, singular values s_i; eigenvalues λ_i=s_i², entropy S_A=−Σλ_i log₂λ_i with 0 log0=0. For a mixed full state reduce via partial trace over spectator basis, not by tracing arbitrary contiguous blocks; use tensor permutation. S_A equals S_B for a pure full state, but nonzero reduced entropy alone does not establish entanglement of a mixed state. Purity trρ²; reduced single-qubit Bloch (x,y,z)=(trρX,trρY,trρZ) real, norm≤1; y=−2 Imρ_01. |+i⟩ gives y=+1. For Bell state Φ+ each reduced state I/2, entropy 1 bit, ZZ=XX=1, YY=−1. For mixed separable mixture 0.5|00⟩⟨00|+0.5|11⟩⟨11| reduced entropy also 1, XX=0; report classical correlation, no entanglement claim. For pure-state entanglement display bipartition entropy and Schmidt spectrum, not a universal scalar. Pauli strings explicit ordered maps q→I/X/Y/Z; expectation ψ†Pψ or trρP, Hermitian real within tolerance, variance 1−⟨P⟩² for Pauli products. Complex amplitudes use magnitude and cyclic phase, phase undefined at |a|≤1e−12; global phase toggle labeled. Never use amplitude magnitude as probability. Mixed state heatmap shows separate real/imag or magnitude/phase with consistent scaling.

### 3.7 Algorithms and reference truth

QFT on m ordered operands defined F_{jk}=exp(2πijk/2^m)/√(2^m). Circuit includes terminal swaps to match logical output convention; if swaps omitted must be named and mapping recorded. Inverse is F†. Phase estimation uses eigenstate of U with eigenvalue exp(2πiφ), m ancilla bits, controlled U^(2^k) associated with logical ancilla weight, inverse QFT. For exact φ=a/2^m, measured integer a with probability 1. For non-grid φ, analytic p(y)=|Σ_{k=0}^{2^m−1} exp(2πik(φ−y/2^m))/2^m|²; evaluate robustly near removable singularities. Grover with N=2^m, M marked items, θ=arcsin√(M/N), ideal success sin²((2r+1)θ); select nearest nonnegative integer to π/(4θ)−1/2 for first peak, bounded M∈[1,N], explicitly handle M=N and no marked item diagnostic. Use educational synthetic marked strings, not external secrets. Deutsch–Jozsa constant/balanced oracle for small n with known truth table; phase kickback and output bitstring must match analytic case. Bernstein–Vazirani synthetic bit mask: exact recovery after oracle in ideal model. Teleportation arbitrary pure single-qubit input, Bell pair, CX/H, two measurements and conditional X/Z corrections; compare corrected conditional output with initial input for all four branches, and ensemble output fidelity. CHSH using A0=Z,A1=X,B0=(Z+X)/√2,B1=(Z−X)/√2 on Φ+, S=E00+E01+E10−E11=2√2; classical bound 2 for local hidden-variable models under assumptions, simulation is not an experimental Bell test. Superdense coding maps 2 classical bits to X/Z on one half of Bell state; define mapping and verify all four outcomes. No claims of useful computational advantage from tiny examples.

## 4. Architecture, ownership and execution

Single-process desktop plus cancellable worker subprocess for large work; headless core imports no Qt. Python modules form a directed acyclic dependency graph: `model` → validation; `gates` depends on model; `reference` and `adapters` consume validated IR; `analysis` consumes state/distribution objects; `experiments` builds circuit/run specifications; `services` orchestrates cancellation, admission, cache and manifest; `io` serializes typed artifacts; `render` consumes view model; `studio` calls services; `cli` and SDK call same core services. No renderer changes amplitudes, no backend writes project files, no worker touches UI widgets. No hidden global RNG. A backend advertises supported operations, mode, precision, maximum admitted state and cancellation granularity; no fallback across numerical semantics unless explicit opt-in and recorded. Service admission before execution validates expanded count, tensor sizes and memory estimate, chooses explicit mode, checks compatibility, obtains snapshot hash and job ID; publish only matching immutable result. Qt UI remains responsive while worker runs. In-process small synchronous SDK calls are supported; large jobs use subprocess and a bounded queue. Process spawn on Windows protected by entrypoint guard. Worker cancellation cooperative at gate/shot boundaries, then bounded terminate after 2 seconds if necessary; no partial result presented as completed. Queue capacity default 2 pending jobs, latest preview coalesced, export job not silently superseded. Shutdown cancels and joins; recover temp artifacts only when manifest explicitly complete.

### 4.1 Resource admission

Complex128 statevector bytes 16*2^n, density matrix 16*4^n, unitary 16*4^n. Illustrative raw arrays: n=20 state 16 MiB, n=24 256 MiB, n=28 4 GiB; n=10 density 16 MiB, n=12 256 MiB, n=14 4 GiB. These exclude work arrays, snapshots, backend and OS. Default working budget min(512 MiB, 25% of observed available RAM) with explicit configurable cap and preflight; if RAM probe unavailable use conservative 256 MiB. v1 supported maximum 24 statevector qubits, 10 density qubits, 100,000 expanded gates, 1,000,000 shots for terminal sampling and 10,000 trajectory shots subject to work cap; default UX 20 statevector/8 density, 10,000 gates, 4096 shots. Admit based on estimated peak bytes (minimum factor 4 statevector, 5 density; calibrate backend-specific estimates; additional arrays and snapshots itemized). Reject before allocating when over budget; integer overflow/huge shift prevented by n cap first. Terminal sampling stores counts by observed keys, no unnecessary shot × D array. Snapshot policy initial/final plus user-selected checkpoints bounded by byte budget; timeline recomputes from nearest validated checkpoint or start. Full-matrix reference oracles n≤6 only, explicit size. Gate-work and shot-work estimate must be computed before running; use initial default 5e8 amplitude updates for preview and 2e9 batch, user may increase within supported caps, count k-local cost and density workload; wall-clock timeout opt-in. Show cost and reason for rejection, never reduce requested precision or qubits silently. No guarantee that arbitrary valid n=24 circuit runs under default budget; distinction between representation cap and admission is intentional.

### 4.2 Repository structure (target; reconcile existing code)

```text
AetherQuantum/
  AGENTS.md CLAUDE.md README.md LICENSE (preserve owner decision)
  pyproject.toml constraints/ requirements-lock/ THIRD_PARTY_NOTICES.md
  src/aetherquantum/
    __init__.py __main__.py api.py errors.py capabilities.py
    model/{circuit,operations,parameters,project,run,results,validation}.py
    gates/{registry,matrices,local_index}.py
    reference/{statevector,measurement,density,channels,trajectory}.py
    adapters/{qiskit_adapter,qasm2,aer_adapter}.py
    analysis/{probabilities,reductions,observables,diagnostics,metrics}.py
    algorithms/{bell,ghz,qft,phase_estimation,grover,teleportation,oracles,chsh}.py
    experiments/{catalog,runner,sweep,statistics}.py
    services/{admission,jobs,cache,manifest,session}.py
    io/{project_store,array_store,schema,interop,export_data}.py
    render/{scene,circuit,plots,bloch,timeline,video}.py
    studio/{app,workspace,circuit_editor,inspector,results,workers,dialogs}.py
    cli/{main,commands}.py
  schemas/{project-v1,run-v1,result-v1,exchange-v1}.schema.json
  examples/{circuits,experiments,expected}/
  tests/{unit,math,property,adapters,integration,gui,security,regression,fixtures}/
  benchmarks/{run,workloads,baseline,README.md}
  scripts/{install.ps1,install.sh,doctor.ps1,doctor.sh,smoke.ps1,smoke.sh}
  docs/{architecture,contracts,algorithms,api,formats,operations,limitations,verification}/
  evidence/{requirements.json,claims.json,decisions.md,campaigns/}
  .github/workflows/{scoped.yml,release-gates.yml}
```

Advanced modules add `compiler`, `dynamic`, `dynamics`, `variational`, `qec`, `tensor`, `accelerators` and adapters only during corresponding campaign. Do not create empty packages to imply features. Maintain typed public API with versioned schemas, stable errors and adapters registered through explicit built-in registry. No plugin discovery that executes arbitrary code from project directories. Test-only external oracle adapters live in tests/ or optional verification extras.

## 5. Data, APIs and scientific interaction contracts

### 5.1 Canonical document format

A `.aqproj` is UTF-8 JSON, schema version 1, with a sibling directory `<stem>.assets/` for optional numeric arrays. It is not executable code. Project ID and circuit IDs are stable UUIDs (examples may use reproducibly generated UUIDs); operation IDs remain stable across moves; ordered operations are the authoritative circuit, with layout moment hints stored separately. In v1 a moment is a display grouping only; disjoint unitary gates may be grouped, but measurement and classical dependencies may not be reordered. Define JSON Schema draft 2020-12 and validate semantic constraints separately. Representative concrete document (all IDs and numbers are illustrative valid fixture inputs, no results implied):

```json
{
  "schema_version": 1,
  "project_id": "315a0dc4-1c73-4e51-8dd1-2db0eed1ac10",
  "title": "Bell laboratory",
  "circuits": [{
    "id": "f75b2e06-25b5-48a6-8884-2bc032880fea",
    "name": "Bell pair",
    "qubits": 2, "classical_bits": 2,
    "global_phase_rad": 0.0,
    "initial_state": {"kind": "basis", "index": 0},
    "parameters": {},
    "operations": [
      {"id":"b8864e31-3afa-4ab1-90c3-66e35b248fb0","kind":"gate","gate":"h","qubits":[0],"params":[]},
      {"id":"708a0b9a-3cae-4e16-9dc8-6206cf8dbaff","kind":"gate","gate":"cx","qubits":[0,1],"params":[]},
      {"id":"df0be546-ae42-4fc7-a6ad-c77ea6e76783","kind":"measure","qubits":[0,1],"cbits":[0,1]}
    ]
  }],
  "runs": [{"circuit_id":"f75b2e06-25b5-48a6-8884-2bc032880fea","mode":"terminal_shots","backend":"reference_cpu","shots":1024,"seed":42,"bindings":{},"precision":"complex128"}],
  "view": {"selected_circuit":"f75b2e06-25b5-48a6-8884-2bc032880fea","selected_boundary":2,"theme":"dark"}
}
```

Parameter references are tagged `{"parameter":"theta"}`; declarations specify default, optional lower/upper, unit (rad for angles, dimensionless for probabilities), description; numeric constants are finite. No eval, symbolic expression expansion or arbitrary code in v1. A custom unitary is stored as array of `[real,imag]` pairs or validated asset reference; gate parameters and custom matrix cannot coexist unless explicitly defined in later schema. Initial states `basis`, `product` (per-qubit normalized 2-vectors), `statevector` (typed array reference or inline ≤64 entries); density mode may accept `density` asset with full validation, not silently convert mixture to pure state. Operations tagged union: gate, measure, reset, barrier, channel. Condition optional only on gate, `{"cbit":0,"equals":1}`. All indices integers nonnegative and < respective width, no duplicates within operands, measurement qubit/cbit list equal lengths with no duplicates, per-operation IDs unique. Reject unexpected keys outside defined `extensions` namespace; non-execution metadata retained only as inert values. Unknown major schema rejected; migrations copy rather than overwrite original and provide backup. Save through temp file on same filesystem then atomic replace; referenced assets content-addressed, write before manifest; failure leaves previous manifest intact, garbage collection explicit. No arbitrary absolute path, symlink escape, device path or parent traversal; size bounds validated before reading. JSON parser reject duplicate keys, NaN and Infinity. Default JSON max 32 MiB, max nesting 64, asset caps tied to admission; NPZ reader verifies headers/shapes/dtypes/uncompressed size, forbids pickle and object dtype. Avoid archive extraction unless specifically implemented in K. Hashes SHA-256 on exact bytes; canonical simulation identity computed from normalized model and bindings with explicitly versioned canonicalizer; UI view changes do not invalidate simulation identity. Never claim universal cross-language canonical JSON without conformance tests.

### 5.2 API shape and lifecycle

Expose typed dataclasses/frozen Pydantic models or equivalent immutable structures. Public objects never expose mutable backend buffers without explicit copy semantics. A small public `aetherquantum.api` surface is mandatory; internal modules are not public ABI. Example intended usage:

```python
from aetherquantum import Circuit, RunSpec, simulate, analyze, load_project
c = Circuit.empty(qubits=2, classical_bits=2).h(0).cx(0, 1)
r = simulate(c, RunSpec(mode="statevector", backend="reference_cpu"))
assert abs(r.probability("11") - 0.5) < 1e-10
rho0 = analyze.reduced_density(r.statevector, qubits=[0])
counts = simulate(c.measure([0,1],[0,1]),
                  RunSpec(mode="terminal_shots", shots=1024, seed=42)).counts
```

`simulate(circuit, spec, *, cancel=None, progress=None) -> RunResult`; `validate(project) -> ValidationReport`; `estimate(circuit,spec) -> ResourceEstimate`; `compile_qasm2(text) -> ImportReport`; `export_qasm2(circuit) -> str` or error; `sweep(circuit, parameter, values, spec, observables) -> SweepResult`; `load_project(path)`, `save_project(project,path)`, `export_result(result,path,format)`; `list_experiments()`, `load_experiment(id)`; `capabilities()` enumerates actual backend status and missing dependency reasons. Fluent immutable builder returns new circuit; use efficient mutable internal construction for large templates rather than quadratic copy, but public contract stable. `RunResult` includes mode, status, snapshot semantics, statevector/density optional, exact probabilities optional, counts optional, classical record optional, diagnostics, manifest; incompatible payloads absent with reason, not zero array. Terminal state labeled premeasurement; conditional trajectory state labeled with branch and record; mixed ensemble state labeled unconditioned. `RunResult` not returned as success when cancellation, numerical failure or admission failure. Error types `ValidationError`, `UnsupportedOperation`, `ResourceLimit`, `DependencyUnavailable`, `NumericalError`, `Cancelled`, `IOError` with stable machine codes and path context. CLI exit codes 0 success, 2 invalid input, 3 unsupported/dependency, 4 resource limit, 5 numerical error, 6 I/O, 130 cancellation. No traceback by default, verbose opt-in. Do not mix diagnostics with JSON stdout.

Manifest fields: `schema_version`, canonical circuit hash, run ID, source project ID, engine and version, method, precision, seed and derivation scheme, actual shots, bindings, resolved operations, warnings, software versions, platform, numerical diagnostics, timing, input/output SHA-256, result status and approximation metadata. Runtime duration and timestamps are excluded from deterministic scientific content hash. Cache key includes canonical IR, bindings, mode, backend version, precision, numerical options and seed where relevant; cache only complete result, never use old seed results. Store exact mode and sampled mode distinctly. Partial trace accepts ordered subsystem list, including empty (1×1 trace) and full (permutation) if explicitly supported; document output dimensions and subsystem order. Expected values are computed on requested checkpoint, not silently last state.

### 5.3 CLI command contract

```sh
aetherquantum doctor --json
aetherquantum studio examples/bell.aqproj
aetherquantum validate examples/bell.aqproj --json
aetherquantum estimate examples/bell.aqproj --mode statevector --json
aetherquantum run examples/bell.aqproj --mode terminal_shots --shots 1024 --seed 42 --out outputs/bell
aetherquantum experiment list
aetherquantum experiment run teleportation --seed 42 --out outputs/teleport
aetherquantum sweep examples/rabi.aqproj --param theta --start 0 --stop 6.283185307179586 --count 101 --observable Z0 --out outputs/sweep
aetherquantum qasm import examples/bell.qasm --out outputs/imported.aqproj
aetherquantum qasm export examples/bell.aqproj --out outputs/bell.qasm
aetherquantum export outputs/bell/manifest.json --format svg --out outputs/bell.svg
aetherquantum animate examples/bell.aqproj --fps 30 --duration 6 --out outputs/bell.mp4
```

Use consistent run selection when project has multiple circuits: `--circuit ID` mandatory if ambiguous. CLI mode override explicit, not implicit changes to saved project. `--out` existing path refused unless `--overwrite` or content-addressed new run directory; never erase unrelated files. No server required. Machine JSON emitted with `--json`; exact arrays use `.npz` plus metadata, counts CSV sorted lexicographically fixed-width, probability CSV `basis,probability`, complex amplitudes `basis,real,imag,probability`, sweeps `parameter,value,observable,estimate,shots,ci_low,ci_high`. For mixed states use NPZ matrix and CSV long form only for admitted small matrix. Schema stores subsystem ordering, units and mask. Round-trip arrays exact bytes where dtype and endianness unchanged; CSV 17 significant digits for float64 round-trip. No Excel formula execution from user-provided labels: escape formula-leading text cells or provide safe numeric-only labels and JSON mapping.

## 6. Desktop scientific visualization specification

Desktop is a responsive Qt Widgets application, not a series of disconnected plots. Main window uses central scrollable circuit canvas, left searchable gate/experiment palette, right inspector and bottom dock of linked observations; dock layout persisted separately from scientific state. Toolbar New/Open/Save, undo/redo, run/pause at boundary/stop, step/back, exact/shot/density mode, backend choice with actual availability, seed/shots, export. QGraphicsScene or equivalent vector circuit layout; gates in rows q0 first, classical wires separately dashed, controlled gates connector, explicit control dot/target glyph, labels for angle and measurement destination; crossing wire not mistaken for join. Gate insertion click or drag; multiqubit insertion asks ordered target list, preview highlights control versus target. Change parameter through validated inline fields, delete, duplicate, move, wire add/remove (removal with referenced operations blocked or explicit cascade preview). Keyboard-only edits via selection and inspector; accessible names and tooltips; undo stack atomic for circuit-level commands and failed edits leave document unchanged. Support at least 8 visible wires at 1280×800 via scrolling and zoom, no requirement to fit every circuit at once. Large circuits render visible range; don't create one chart or widget per amplitude. Search/filter selected basis or subsystem. User chooses operation boundary 0..m; step index labels and circuit highlight exact operation order, even when display groups disjoint operations. If a trajectory is selected, keep branch seed and replay path stable while stepping backward; do not resample each click.

Observations: amplitude chart (real/imag or magnitude and phase, probabilities separately); full histogram exact vs observed with count/shot labels and optional intervals; Bloch sphere CPU projection with axis labels, unit sphere mesh and reduced-state vector, mixed length visible; 2D density matrix heatmap with zero-centered diverging palette for real/imag, magnitude with nonnegative scale; entanglement panel showing bipartition selection, Schmidt coefficients, entropy units bits and pure-state applicability; Pauli expectations, fidelity and norm/trace diagnostics; sweep line plot with labeled parameter and uncertainty. Separate complex phase wheel legend, cyclic color map and phase undefined at zeros; avoid rainbow magnitude maps. Color cannot be only channel distinguishing exact from sampled: solid line vs outline bars, explicit legend and tooltip. For n>10, top-k probabilities with explicit residual mass and deterministic tie-break by basis index, never renormalize displayed subset. Compute exact marginal without deriving from decimated data. Provide fixed color limits across timeline by default; optional auto scale labeled. Use common theme typography, light/dark, consistent scales and axis units. Bloch axes right-handed and renderer projection not confused with physical dynamics. User can rotate camera without changing state. Numerical work not coupled to animation frame rate; interpolation only camera/layout or analytically parameterized rotation; otherwise discrete gate snapshots with hold/transition clearly labeled as illustrative. Physical time only in H with declared Hamiltonian/time units.

Scientific scene model carries circuit geometry, snapshot ID, series, annotations, axis scale, color map, layout and theme. Render same scene to screen and export using pure CPU QPainter/Matplotlib Agg; no screenshot-only export. SVG vector wires/gates/text/axes; heatmaps may embed raster with resolution declared. PNG default 1920×1080 at export, figures allow 300 DPI physical size; no clipped labels, appropriate legends. MP4 default 1080p 30 fps, deterministic frame count `round(duration*fps)` (reject nonintegral duration×fps or explicitly report effective duration); use CPU encoding through FFmpeg/ffprobe with bounded temporary frames or pipe, argument vector without shell; preserve frame timestamp mapping in JSON and optional SRT captions. Encoder capability probe, no fake output on failure. Use H.264/yuv420p when available and lawful; if unavailable report dependency, allow explicit alternative MP4 codec only when player compatibility checked. Even frame dimensions, no audio by default. A 6-second Bell film: 0–1s initial state and title, 1–2s H boundary, 2–3s CX boundary and correlations, 3–5s premeasurement histogram and separately computed sampled frequencies, 5–6s result/provenance; all numbers computed from actual run. Publication export can include caption and source hash but not intrusive branding. UI render validation includes structural geometry assertions and manually review screenshot artifacts on both OSes when available; pixel equality across OS/font stacks not required. Report manual review unverified if not performed.

## 7. Campaign execution graph

Initial dependency order A → B → C → D → E → F. Within a campaign follow numeric order unless dependencies below permit a safe independent branch. A1–A5 establish contract/admission; B delivers ideal circuit/measurement; C adds mixed states and analysis; D packages reproducible experiments; E binds live core; F exports and qualifies actual release. Each subcampaign has a concrete deliverable, implementation behavior, acceptance and adversarial check. Each is a hard gate, not a task label. Common gate for every item: scoped tests execute against actual public production path, requirement/evidence ledger updated at exact commit, no skips for mandatory dependencies. Every numerical criterion below is a target until execution. If invalidated repair earliest contract, rerun dependents; do not weaken thresholds post hoc. First day target A–D and one thin desktop slice; second day E–F and final CI, schedule ambitious not guarantee. Do not skip anything to fit. Advanced G–L depends on verified F; G adds dynamic branches, H physical models, I variational/compilation, J stabilizer/QEC, K tensor/interoperability, L acceleration and assurance. Independent branches possible only with shared contract compatibility and final combined matrix.

## Campaign A — Foundations and deterministic numerical kernel

### A1 — Bootstrap, dependency qualification and packaging

**Requires:** current repository inspection. Create or reconcile package, dependency extras `studio`, `video` (external tool probe), `verify`, and future feature extras, with Python 3.11/3.12 matrix and Windows/Ubuntu wheels. Make NumPy, SciPy, Qiskit core dependencies, Qt for desktop installation profile; no cloud dependency. Record pinned version and license per transitive dependency, lock resolved versions with platform markers/hashes where supported. Establish CLI entrypoint and headless import before UI. **Acceptance:** fresh venv installs base and studio on both target OSes; `python -m aetherquantum --help`, `aetherquantum doctor --json` and SDK import succeed; headless import does not load Qt, and disconnected local sample run once B is ready. `pip check` passes. **Adversarial:** missing optional Aer, FFmpeg or display must not break headless doctor; unsupported Python produces actionable message; compare actual wheel licenses to notices, do not claim a license from package name.

### A2 — Typed circuit IR and durable project storage

**Requires:** A1. Implement schema in §5, stable identities, immutable operation list, parameter declarations, initial-state descriptor and layout separation. Define semantic errors with JSON pointer paths. Persist project atomically, maintain original on failed migration. Implement canonical hash excluding view but including order, phase and source arrays. **Acceptance:** round-trip at least 20 fixtures including Unicode names, empty circuit, custom state and multi-circuit projects; byte-equivalent canonical simulation identity after save/load; different gate order or angle changes hash; view change does not. Schema and Python validator agree on supported structure; shape constraints tested separately. **Adversarial:** duplicate keys, nonfinite params, invalid UUID, missing asset, symlink/traversal, invalid dtype, oversized JSON, failed atomic replace; previous valid project remains readable. No automatic execution on load.

### A3 — Gate registry and ordered operand algebra

**Requires:** A2. Define matrices in §3.2 and typed operand/parameter contracts for I,X,Y,Z,H,S,Sdg,T,Tdg,Rx,Ry,Rz,P,U,CX,CZ,SWAP,CP,CCX, custom ≤2. Add inverse where valid, preserve control/global phase, validate finite angles and no repeated target. Implement local bit index helpers and independent tiny full-matrix oracle in tests. **Acceptance:** every gate U†U=I within 1e−12 for standard finite angles; analytic Pauli/phase identities, asymmetric CX placement and non-adjacent order fixture pass; gate+inverse identity up to 1e−10 including exact phase where defined. Test all placements n=1..5 for available arities. **Adversarial:** reversed controls, invalid arity, angle NaN, duplicate operands, nonunitary custom, controlled P vs Rz phase distinction; reject invalid definitions without mutating registry.

### A4 — Resource admission and numerical error policy

**Requires:** A2–A3. Implement mode compatibility and preflight using §4.1 formulas, array allocations, scratch, checkpoint budget, gate/shot cost, bounded max widths and path-specific estimate. Validate before exponentiation/allocate, expose warnings and reasons. Provide numerical diagnostic policy separate from display formatting. **Acceptance:** expected raw memory bytes for n=20 state and n=10 density equal 16,777,216; cap boundary tests with mock budget prove accepted/rejected paths, rejected requests never reach allocation spy; shape/finite checks and cancellation token covered. **Adversarial:** n=10^9, huge shot count, multiplication overflow path, over-budget custom array, complex64 request not supported in reference, unavailable RAM telemetry; deterministic error, no fallback to reduced precision. Measure actual peak in F5 and revise conservative estimate upward if needed.

### A5 — Reference infrastructure and evidence ledger

**Requires:** A1–A4. Build `tests/math` independent matrix construction using basis enumeration (not production reshape helper), seed and tolerance fixtures, property-based generator for small legal circuits, provenance manifest and requirement ledger. Use fixed reference cases and randomized cases with retained failing seed. Implement no-op empty circuit execution skeleton through real validated service (actual initial state, not placeholder). **Acceptance:** test oracle maps X(q0), X(q2), asymmetric CX correctly; property generator produces 100 legal fixtures and independently checks shape, norm and inverse for supported gates as B lands; initial |0…0⟩ result and resource manifest valid. **Adversarial:** intentionally bit-reverse reference candidate and confirm oracle fails; test false-success status detection. Every criterion links to command, commit and result, default state OPEN, not automatically verified.

## Campaign B — Ideal circuits, readout and trajectory simulation

### B1 — Dense local statevector engine

**Requires:** A. Implement small local contraction without D² production allocation; handle basis/product/custom normalized states and ordered operations. Expose read-only snapshot and optional gate boundary hook; global phase applied once. **Acceptance:** compare 200 seeded random circuits n≤6, depth≤100 against independently enumerated full matrices, raw vector error≤1e−10; 1,000-gate norm drift≤1e−10; empty circuit exact. Nonadjacent and reversed operand placements tested. Allocation instrumentation confirms no full-system matrix in production n≥8. **Adversarial:** zero vector, nonfinite input, wrong shape, phase-sensitive custom operation, strided array, norm drift injection; typed failure, no hidden renormalization. Check caller arrays unchanged.

### B2 — Local Qiskit adapter and semantic equivalence

**Requires:** B1. Convert IR to QuantumCircuit with explicit qargs/cargs, initial state and phase semantics; use local quantum_info Statevector for unitary path and optional Aer explicit CPU statevector method for supported cases. Backend capability table rejects unsupported reset/noise/readout combinations instead of dropping operations. **Acceptance:** 100 asymmetric circuits including custom local matrices and CP/CCX compared against reference, vector ≤1e−10 (or phase-aligned only for declared phase-insensitive path); q0/q2 and classical output tests; mandatory SDK installed in A1. **Adversarial:** reverse qargs, inadvertently drop global phase or unsupported operation; differential test catches; absent Aer disables only Aer. No cloud package or API token required.

### B3 — Exact probabilities, marginalization and terminal sampling

**Requires:** B1–B2. Compute probabilities/marginals in explicit subset order; create terminal measurement mapping; seeded fast sampler; histogram keys fixed width and unmeasured cbits zero. Store premeasurement state separately from counts. **Acceptance:** Bell exact [0.5,0,0,0.5], ordered subset [2,0] on basis |100⟩ gives local index 1; counts sum to shots, deterministic basis outcome always correct; fixed N=8192 Bell frequency meets §3.4 bound, same seed repeat exact counts in same environment. **Adversarial:** empty readout without opt-in, repeated writes routed correctly, zero-probability branch never sampled, marginal permutation bug, shots=0 or >cap, negative/NaN probabilities. Expose exact vs sampled distinct payloads.

### B4 — Mid-circuit measurement, reset and classical condition

**Requires:** B3. Implement state collapse and pure trajectory with cbit==0/1 gates, reset measurement+X, fresh register per shot, deterministic indexed RNG. Store selected branch trace for playback. Terminal fast path only if compatibility proven. **Acceptance:** Bell measured q0 then conditioned X(q1) produces q1=0 every shot; reset entangled q0 yields q0=0 and q1 balanced over shots; postselection normalized correct and impossible branch rejected. Test all four teleportation measurement branches with explicit conditioned execution in D. **Adversarial:** repeated measurement yields same bit, after X yields complement; overwrite cbit semantics, skipped conditional gate does not alter quantum state; cancellation during shots returns cancelled, no fake complete counts. Branch trace replays identically under same seed.

### B5 — Circuit boundary playback and cancellation

**Requires:** B1–B4, A4. Implement immutable snapshot IDs, bounded checkpoint store, step forward/back, branch replay, invalidation on gate edit/seed change. Worker protocol returns progress monotonic in completed work with total or indeterminate; cancel and stale-result handling. **Acceptance:** replay 30-boundary circuit from checkpoint and from initial agrees ≤1e−10; branch back/forward reproduces record; memory budget limits number of checkpoints; cancelled large job cannot publish success; small job through SDK synchronous path and worker path equivalent. **Adversarial:** edit while running, rapid cancel/restart, worker exception, process exit without manifest, over-budget snapshot request. Old results remain clearly marked stale, not current scientific truth.

## Campaign C — Mixed states, observables and entanglement

### C1 — Dense density-matrix engine

**Requires:** B, A4. Implement preparation from pure/mixed validated states, local left/right unitary contractions and ensemble reset; avoid constructing full-system matrices in production. Terminal exact distribution from diagonal, optionally shot sampling from this distribution. Mid-circuit conditional density rejected until G. **Acceptance:** 100 random ideal n≤4 circuits match ψψ† ≤1e−9; Bell reset yields diag(0.5,0,0.5,0) in canonical basis (q0 reset); trace/Hermiticity/PSD fixtures meet §3.5. **Adversarial:** negative eigenvalue, unnormalized trace, non-Hermitian complex matrix, wrong axis order, mixed initial state in pure mode; reject or fail as appropriate, no projection to PSD without explicit operation.

### C2 — Standard quantum channels and noise semantics

**Requires:** C1. Implement bit/phase flip, depolarizing (specified mixture convention), amplitude damping and ensemble reset using Kraus local application; optional explicit validated custom single-qubit Kraus set. Parameters in [0,1]; distinguish noise operation from gate and from readout. **Acceptance:** X state under damping γ=.3 gives diag(.3,.7); |+⟩ phase flip p=.25 gives X expectation .5; depolarized |0⟩ p=.4 gives Z=.6; all p=0 identity, p=1 endpoints analytic. Bell local noise compare full-matrix Kraus oracle, trace≤1e−10. **Adversarial:** Kraus sum≠I, invalid probability, two channels noncommute, different depolarization convention in adapter; require explicit conversion and tests. Noise model absent is ideal, never implied calibrated.

### C3 — Partial trace, Bloch vectors and entropy

**Requires:** C1. Compute reduced state from ψ without materializing full ρ; from density by trace; preserve ordered subsystem; calculate Bloch vectors, purity and von Neumann entropy. Pure bipartition via SVD. **Acceptance:** Bell single-qubit I/2 and entropy 1, GHZ one-vs-rest entropy 1, product entropy 0, |+i⟩ y=+1; 100 permuted subsystem reductions compared with independent index-loop oracle; full subsystem permutation and empty trace if supported correct. **Adversarial:** mixed classically correlated state has reduced entropy 1 but entanglement label unavailable; invalid duplicate subsystem, phase sign, zero eigenvalue log, Bloch norm>1; no false pure-state entanglement claim.

### C4 — Pauli observables, fidelity and diagnostics

**Requires:** C3. Implement Pauli expectation via local bit operations/contractions, pure overlap, pure-target fidelity, trace distance small density, variance and diagnostics. Output real result with imaginary residual check. **Acceptance:** Bell XX=ZZ=1, YY=−1, single Z=0; orthogonal pure fidelity 0, global-phase shifted 1, identical density distance 0, orthogonal density distance 1; compare explicit matrices on random small circuits ≤1e−9. **Adversarial:** mismatch dimension, non-Hermitian operator labeled observable, invalid Pauli index, near-zero expectation; reject errors, don't use relative-only tolerance. Phase equivalence separate from controlled subcircuit equivalence.

### C5 — Scientific analysis service and backend cross-checks

**Requires:** C1–C4. Integrate exact/pure/ensemble analysis into run result, explicit state type and checkpoint, resource-admitted matrix plots and top-k probabilities. Cross-check Qiskit DensityMatrix and independent Cirq where supported, with ordering and precision adapters; preserve separate provenance. **Acceptance:** all analytic fixtures and ≥50 mixed/unitary random tests pass; no conversion of large state into full density for single-qubit analysis; result schema distinguishes absent/not applicable, exact vs estimated, conditional vs ensemble. **Adversarial:** request entropy of sampled counts as entanglement, unmeasured mixed state as vector, phase at zero amplitude, top-k ties/residual; reject misuse or show explicit non-applicability. C campaign evidence includes comparison source roots and common-mode caveat.

## Campaign D — Algorithms, experiments and reproducible sweeps

### D1 — Foundational quantum information experiments

**Requires:** B–C. Build editable fixtures for Bloch rotations, Bell, GHZ, CHSH and superdense coding with theory, parameters, initial conditions, observations and expected checks. Experiments create actual IR, no hardcoded plot data. **Acceptance:** Bell/GHZ amplitudes match theory, CHSH S=2√2 to 1e−9, all four dense-coding inputs decode exactly, Ry(θ) gives Z=cosθ over 21 points. Each saved template runs via SDK and CLI. **Adversarial:** change phase to generate different Bell correlations; incorrect CHSH sign or axis detected; distinguish ideal simulation from real experimental Bell claim. Invalid sweep angle rejected.

### D2 — QFT, inverse QFT and phase estimation

**Requires:** B, C4. Implement standard circuit decompositions with canonical ordered subset, final swaps and inverse; phase estimation controlled P/unitary powers for a small known eigenstate. **Acceptance:** compare QFT matrix on 1..5 qubits all basis inputs with analytic DFT ≤1e−10; inverse recovers 50 random normalized states; φ=3/8 with m=3 yields integer3 probability≥1−1e−10; off-grid φ=.3 compare analytic distribution ≤1e−9. **Adversarial:** omitted swaps, reversed powers, negative phase, φ=0/1 periodicity, inverse sign; tests must fail incorrect variants. Resource limit before exponential gate expansion.

### D3 — Grover, Deutsch–Jozsa and Bernstein–Vazirani

**Requires:** B, C. Implement bounded educational synthetic oracles with specified masks, one/multiple marked states, diffuser, iteration count; small constant/balanced Deutsch–Jozsa, BV mask. **Acceptance:** Grover N=8,M=1,r=0..4 matches analytic success ≤1e−9; N=4,M=1,r=1 success 1; constant/balanced distinguish exactly in fixtures, BV all masks n≤4 recovered exactly. **Adversarial:** M=0 invalid, M=N no iteration needed, duplicate marked item, out-of-range mask, overshoot iteration displays reduced success, oracle phase not classical truth table confusion. No claims of practical speedup, no external cryptographic target inputs.

### D4 — Teleportation, noise and conditional-state laboratory

**Requires:** B4,C2–C4. Editable arbitrary input angles, teleportation branch corrections and noisy Bell experiment, channel comparison with predicted metrics. Provide branch-select exact analytic/postselection reference (not a hidden shortcut). **Acceptance:** all four branches for at least 12 input states including complex phase have corrected target fidelity≥1−1e−10, branch probability 1/4; removing correction fails chosen fixture; damping and dephasing sweep matches analytic one-qubit expectation; pure-vs-mixed diagnostics displayed correctly. **Adversarial:** classical bits swapped, no correction, selected branch zero probability, reset non-target, conditional state mislabeled ensemble; regression detects. Explicitly label teleportation as simulated information protocol, not matter transfer.

### D5 — Experiment catalog, parameter sweeps and statistics

**Requires:** D1–D4, A4. Deliver ≥12 named templates (Bloch rotation, interference/Ramsey H-Rz-H, Bell, GHZ, CHSH, superdense, QFT/inverse, phase estimation, Grover, Deutsch–Jozsa, BV, teleportation, channel damping/dephasing may exceed twelve). Each includes hypothesis, editable variables, run options, expected observable, source/model limits and deterministic seed. Sweep grid inclusive endpoints, exact count, ordered results, optional independent indexed random stream per point, progress/cancel. **Acceptance:** all templates load/run without network, 101-point Ry sweep agrees with cosθ ≤1e−10, repeat same manifest scientific hash; counts with confidence intervals valid and endpoints preserved; sweep CSV/NPZ round-trip. **Adversarial:** huge grid×shots rejected before work, duplicate values retain index, failed point marked failure and sweep not successful, parameter referenced twice bound consistently; no reuse of incompatible cached run.

## Campaign E — Interactive quantum desktop laboratory

### E1 — Workspace and circuit editing

**Requires:** A2–A3, B1. Implement desktop workspace described in §6, scrollable circuit canvas, gate palette, typed inspector, insertion/removal/reordering, parameter binding, classical wire editing and undo/redo. Keep operation IDs stable; make compound edits transactional. **Acceptance:** GUI automation creates Bell circuit from empty project, edits CX target, undoes/redoes, saves/reopens identical semantic hash and runs actual simulation; eight wires navigable at 1280×800. Keyboard-based insertion and edit work. **Adversarial:** overlapping layout, invalid wire deletion, invalid gate operand, accidental reordering across measurement, save failure, high-DPI scaling; no invalid circuit committed. Editor and headless validators agree.

### E2 — Linked state, probability and density visualizations

**Requires:** B5, C5, E1. Build synchronized amplitude chart, exact/observed histograms, density heatmap and selected-state inspector; render from immutable result and checkpoint ID. Top-k display with residual and fixed probability axes. **Acceptance:** Bell at boundary0 shows |00⟩, after H shows |00⟩/|01⟩, after CX shows |00⟩/|11⟩; plot model equals numeric data within 1e−10; histogram counts and exact probability use separate axis units. Density panel matches numerical matrix. **Adversarial:** stale result during edit, huge histogram, NaN diagnostics, unavailable state after shot-only run, color scaling that conceals zero; show explicit unavailable/invalid state. Plotting never changes stored data.

### E3 — Bloch, correlations and entanglement studio

**Requires:** C3–C5, E2. Provide interactive CPU Bloch projection, reduced-qubit picker, multi-qubit correlation grid, Schmidt spectrum and entropy panel. Link to selected circuit boundary; use right-handed coordinate system and labeled axes. **Acceptance:** |0⟩→+Z, |1⟩→−Z, |+i⟩→+Y, Bell reduced vector zero; camera rotation leaves numerical vector unchanged; entropy panels accurately label pure vs mixed. Screenshot and scene geometry assertions verify axes, legends and center origin. **Adversarial:** mixed classically correlated state not called entangled from entropy alone; phase undefined at zeros, swapped qubit IDs, projection foreshortening; tooltips show true coordinates. No OpenGL dependency for required render path.

### E4 — Experiment dashboard and timeline

**Requires:** B5,D5,E1–E3. Embed editable experiments, theory notes, parameter controls and synchronized playback; user selects exact, shot or density modes with compatibility indicators. Sweep plot supports point selection, run cancellation and repeat. **Acceptance:** open teleportation template, change input angle, select branch and step; change seed creates new sampled result without altering exact theory; run 101-point sweep and select point returns corresponding circuit result. Playback boundary order deterministic; pause and resume do not resample. **Adversarial:** editing during playback, multiple rapid preview requests, invalid run option, cancel sweep, unavailable backend. No UI freeze longer than 250 ms on qualified reference machine for normal editing while worker runs; measure actual event loop delays.

### E5 — Usability, accessibility and desktop integration

**Requires:** E1–E4. Light/dark themes, accessible labels, keyboard navigation, error dialogs with remediation, file recovery, recent projects and clean shutdown. Use bundled licensed fonts or system fallback; no external asset fetch. **Acceptance:** complete scripted workflows for Bell, noise and QFT on Windows and Ubuntu, with actual plots and saved project; open/run/export navigation works at 1280×800 and high DPI; 100 repeated open/close operations do not accumulate unbounded workers or handles. Manual screenshot checklist covers clipping, contrast, legend, layout, scientific identity. **Adversarial:** paths with spaces/Unicode, missing optional dependency, closed window while worker active, unsaved changes, malformed settings; safe recoverable behavior. GUI offscreen tests supplement but do not replace native desktop smoke evidence.

## Campaign F — Export, interoperability and initial release

### F1 — Public CLI, SDK and documentation parity

**Requires:** A–D. Implement every command in §5.3, docs and typed API examples; output structured errors and actual result manifests. Provide reusable examples not coupled to GUI. **Acceptance:** execute documented commands from fresh checkout/install on both OSes, `run` and SDK agree on Bell exact probabilities and count sum; validate/estimate JSON parses; command failures match documented exit codes. Generate API docs from actual public symbols and examples pass in CI. **Adversarial:** ambiguous circuit selection, output collision, malformed path, unknown backend, invalid seed/parameter, interrupted run; no success JSON on failure, no writes outside output root.

### F2 — Scientific figures, data and MP4 production

**Requires:** E, F1. Implement SVG/PNG from real scene, CSV/NPZ/JSON scientific export, deterministic timeline and FFmpeg encoding, SRT and frame mapping. **Acceptance:** Bell 6s at 30fps produces 180 decoded frames, 1920×1080, duration 6s within one frame, via ffprobe; sampled histogram numbers agree with manifest; parse SVG and PNG dimensions, verify no missing labels, round-trip arrays and counts; repeat deterministic scene data hash. Inspect representative frame at each boundary. **Adversarial:** missing encoder, invalid frame dimensions, subprocess failure, cancel export, huge frame request, path injection; no invalid MP4 marked complete, clean temp files. Pixel/MP4 byte identity across codecs is not required.

### F3 — QASM 2 and Aether exchange adapters

**Requires:** A2,B2,F1. Use pinned Qiskit parser with restricted include and operation policy, translate only admitted semantics; support documented qelib1 standard gates, qreg/creg flattening and measurement; preserve register mapping annotation, warn or reject unrepresentable global phase/custom gate rather than silently drop. Export explicit supported subset, transactional import. Implement exchange envelope §9. **Acceptance:** round-trip 30 circuits (nonadjacent operands, multiple registers, measurement), compare ideal vectors up to explicitly allowed global phase and readout mappings; unsupported conditions/includes report line/column when available; Aether exchange self-fixtures validate and preserve hashes. **Adversarial:** arbitrary include path, unknown custom gate, hidden expansion explosion, QASM3 in QASM2 path, duplicate IDs, missing artifact; no partial circuit committed. Actual live interoperability remains unverified until real peer exists.

### F4 — Installation, offline qualification and distribution

**Requires:** A1,F1–F3,E5. Build install/doctor/smoke scripts §10; produce wheel and offline wheelhouse instructions with hash verification; studio install includes necessary Qt plugins, no cloud services. Document optional FFmpeg install, licenses and legal distribution choices. **Acceptance:** clean Windows and Ubuntu install using documented scripts, disconnected smoke runs SDK, CLI, GUI and exports with locally installed encoder; `pip check`, wheel import, version/notice audit; base core works without GUI. **Adversarial:** no admin privileges, existing venv with different Python, no network in offline mode, damaged wheel, path spaces, unavailable FFmpeg. Scripts fail clearly and do not change unrelated global environment. No claim of installer distribution if only source install tested.

### F5 — Initial release integration and independent assurance

**Requires:** A1–F4. Freeze requirements and fixture tolerances, run complete release matrix §11 at candidate SHA, independent oracle tests, security/resource adversaries, performance qualification and GUI/video evidence. Generate manifest of commands, versions, outcomes, test counts and known limitations. **Acceptance:** all 30 A–F gates verified or explicitly user-approved deviation; no mandatory skips, all actual Windows/Ubuntu matrix jobs pass at exact SHA, clean install, 12+ experiments and documented end-to-end workflows work. Performance budgets measured on reference machine or marked unverified; no unsupported readiness claim. **Adversarial:** mutate bit order, remove conditional correction, change noise convention, corrupt artifact hash and make stale job race; test suite catches each controlled fault and reverts mutation. Verify evidence from actual candidate, not an earlier green branch. Prepare PR only under user authority, never auto-merge.

## Campaign G — Dynamic circuits, compiler and OpenQASM 3 subset

### G1 — Versioned dynamic IR and safe classical expressions

**Requires:** F5. Add explicit classical bit vectors, typed Boolean/limited integer expressions, nested `if/else` and bounded static `repeat` with operation IDs and expanded work limits. No Python eval; define deterministic evaluation, bit width, overflow and branch scope. Schema v2 migration preserves v1 behavior. **Acceptance:** 50 v1 fixtures migrate with equivalent results; exhaustive 3-bit expression truth tables; branch nesting ≤16, static repeat cap preflight before expansion. **Adversarial:** cyclic structure, unbounded loop, division by zero, ambiguous integer cast, undeclared cbit, overflow and malformed migration; typed rejection and original preserved.

### G2 — Dynamic trajectory and classical memory semantics

**Requires:** G1,B4. Execute selected branch with classical register snapshots and per-shot branch trace; conditional reset/measurement and deterministic control flow. Track gate execution count independently of static circuit length. **Acceptance:** exhaustive 2–3-bit conditional fixtures against direct enumeration, repeat-X parity, conditional measurement overwrite, teleportation branches unchanged. Trace replay yields same seed and register. **Adversarial:** nested skipped block, measurement before read, stale cbit, invalid loop expansion and cancellation inside branch; no skipped-operation side effect. Work estimate uses worst-case bounded execution, not optimistic branch.

### G3 — Exact branch-ensemble density execution

**Requires:** G2,C1–C2. Represent classical histories by subnormalized positive density blocks indexed by classical state, merge equal register keys only when future semantics identical. Measurement applies projectors and routes traces; aggregate tr=1, branches carry weight. Bound branch count and total memory; never silently prune exact mode. **Acceptance:** Bell measurement+conditional correction yields expected ensemble, teleportation output fidelity≥1−1e−9; compare exact branch probabilities with exhaustive tiny trajectory enumeration; zero-weight branches removed only exactly or with explicit numerical diagnostic. **Adversarial:** merging distinct registers too early, double normalization, branch explosion, zero trace; fail resource gate and preserve no false ensemble result.

### G4 — Restricted OpenQASM 3 import/export

**Requires:** G1–G3. Qualify upstream parser, support declared subset of qubit/bit declarations, standard unitary gates, measurement/reset, constant angles, Boolean conditions and statically bounded loops. Reject timing, pulse calibration, external includes, dynamic allocation and unsupported classical arithmetic. Preserve source location and register mapping; export only representable IR. **Acceptance:** 40 supported programs round-trip with equivalent dynamic distributions and exact states where applicable; malformed/unsupported examples produce precise diagnostics. Compare source execution to independently constructed IR. **Adversarial:** nested expansion abuse, path traversal includes, unit mismatch, expression overflow, unsupported constructs accepted by parser but not runtime; reject before execution. Document subset, never claim full standard compliance.

### G5 — Dynamic debugging and semantic regression release

**Requires:** G1–G4,E4. Add branch tree, register inspector, dynamic executed-operation timeline and source mapping, exact branch weights and sampled paths visibly separate. **Acceptance:** step through nested conditional fixture, inspect selected branch state and aggregate result; compare branch traces against SDK, export branch probability table and video; G tests and full v1 regression green. **Adversarial:** branch display exceeding limit, missing source location, replay different branch, imported program mutation after run; show truncation only in view, not exact numerical result. Update schema and capability documentation.

## Campaign H — Hamiltonian simulation and open quantum systems

### H1 — Hamiltonian representation and physical-time contract

**Requires:** F5,C4. Add Hermitian Pauli-sum and small dense/sparse Hamiltonian, with explicit units (angular frequency rad/s with ħ=1 convention or joules with ħ conversion), times seconds, coefficient signs and ordered qubits. Model constant and piecewise-constant segments. **Acceptance:** validate Hermiticity, coefficient finiteness and units; H=ℏωZ/2 produces phase difference ωt, H=ℏωX/2 produces Bloch rotation; zero time identity. **Adversarial:** Hz mistaken for rad/s, non-Hermitian H, overlapping segments, negative duration, huge matrix; no silent unit conversion or resource overrun.

### H2 — Exact and sparse unitary dynamics

**Requires:** H1. Use SciPy eigendecomposition/expm or expm_multiply for admitted constant H; piecewise segment composition; compute requested samples without dense U for sparse method. Distinguish exact model from numerical approximation. **Acceptance:** Rabi oscillations p1=sin²(ωt/2), static expectation conservation ≤1e−9, dense and sparse agree ≤1e−8 on 100 small fixtures, norm drift ≤1e−9. **Adversarial:** stiff/high-frequency sampling, nearly degenerate eigenvalues, time order swap, requested physical interpolation between samples; show undersampling diagnostic and preserve model. Store solver/tolerance and times.

### H3 — Product formulas and convergence diagnostics

**Requires:** H2. Implement first-order Lie–Trotter and symmetric second-order Strang for Pauli-sum terms via exact local Pauli exponentials; explicit term order and step count; compare with exact small benchmark. **Acceptance:** noncommuting X+Z fixture errors decrease with slopes near 1 and 2 over preselected asymptotic range (0.8–1.2 and 1.7–2.3); commuting case exact to 1e−10; resource estimate includes all expanded terms. **Adversarial:** commuting fixture cannot demonstrate order, step count zero, sign/reversed product, cancel midway; report observed error/convergence not proof of global error bound. No claim arbitrary-time accuracy from one sample.

### H4 — Lindblad dynamics and channel trajectories

**Requires:** H1–H3,C2. Use QuTiP qualified `mesolve`/trajectory tools or SciPy reference for bounded cases; equation dρ/dt=−i[H/ħ,ρ]+Σ(LρL†−{L†L,ρ}/2), collapse operator units s^−1/2. Add Kraus pure trajectory sampling and readout error model, distinguish quantum noise from classical flips. **Acceptance:** excited amplitude damping p1=e^(−γt), pure dephasing with declared L yields expected coherence, trace/Hermiticity ≤1e−8 and PSD within numerical tolerance; tighten tolerances and compare solutions, trajectory ensemble confidence covers analytic result. **Adversarial:** negative rates, stiff solver nonconvergence, incompatible time grid, mislabeled readout noise, zero probability Kraus branch. No hidden clipping/trace renormalization for solver failure.

### H5 — Open-system metrics and dynamics laboratory

**Requires:** H1–H4. Implement squared Uhlmann fidelity using PSD square-root convention, negativity for partial transpose with declared subsystem, trace distance, purity, entropy and time-series plotting; qualified small general mixed-state metrics only. **Acceptance:** Bell negativity .5, separable mixture 0, identical density fidelity 1, orthogonal 0, pure-state overlap consistent; compare QuTiP with squared-vs-root conversion. Dynamics animation physical seconds mapped explicitly to video time; export actual time arrays. **Adversarial:** nearly singular density, non-PSD input, wrong partial-transpose axes, mixed reduced entropy used as entanglement proof; reject or label limitations. Negativity zero is not a universal separability proof. All H outputs reproduce from manifest.

## Campaign I — Variational algorithms, optimization and circuit compilation

### I1 — Parameter expressions and differentiation

**Requires:** G1,D5. Add bounded expression AST for constants, parameters and supported arithmetic/trig; symbolic evaluation via explicit nodes, no general code execution. Differentiate expectations with finite differences and parameter shift for single Pauli rotation occurrence f'(θ)=[f(θ+π/2)−f(θ−π/2)]/2; shared parameters require per-occurrence chain rule or qualified equivalent. **Acceptance:** Ry expectation cosθ gradient −sinθ ≤1e−9 for exact shift, finite differences converge; two occurrences test catches naive global shift. **Adversarial:** nondifferentiable/unsupported expression, division by zero, parameter appearing in controlled rotations with different generator spectrum; reject unsupported shift rather than claim exact gradient. Cross-check optional PennyLane independently.

### I2 — Variational eigensolver laboratory

**Requires:** I1,H1,C4. Implement small VQE with explicit Hermitian Pauli Hamiltonian, parameterized ansatz, exact and shot expectation modes, SciPy optimization, multi-start seed and iteration budget. Store all objective evaluations, not just best result. **Acceptance:** H=Z one-qubit Ry finds energy −1 within 1e−6; two-qubit bounded Hamiltonian compare exact eigenspectrum, report actual gap and convergence, no universal guarantee; exact energy never below ground by >1e−9. **Adversarial:** ansatz incapable of ground state, local minima, shot-noise value below true bound, optimizer failure, invalid objective. Distinguish success status from convergence and simulated energy from material prediction.

### I3 — Educational QAOA and optimization experiments

**Requires:** I1–I2. Implement small synthetic MaxCut graph cost H_C=Σ w(1−Z_iZ_j)/2 (nonnegative weights), mixer ΣX, p≤3 default, explicit sign convention, exact classical optimum by exhaustive n≤12 oracle. Reuse circuit/optimizer pipeline. **Acceptance:** single-edge and triangle costs enumerated exactly; expected objective within classical min/max; compare sampled distribution to exact, report approximation ratio only when optimum>0. **Adversarial:** empty graph, negative weights outside model, duplicate edges policy, all-zero optimum, optimizer stagnation. No quantum advantage or general approximation guarantee claim.

### I4 — Circuit transformations and equivalence

**Requires:** B2,G4. Implement conservative cancellation/fusion of adjacent gates, inverse pairs, commuting disjoint operations, Qiskit local transpiler adapter with explicit basis and synthetic connectivity graph, preserve measurement/classical order. Record global phase and mapping, no transformation across barrier unless explicitly permitted. **Acceptance:** 200 small random circuits before/after compare full unitary up to declared global phase (controlled context demands phase preservation); dynamic circuits compare exact distributions; topology constraints respected and final logical/physical mapping applied. **Adversarial:** cancellation across measurement, noncommuting gate reorder, control phase lost, layout permutation not undone, unsupported target gate; reject or leave unchanged. Benchmark gate count and depth under same gate basis.

### I5 — Optimization and compilation comparison studio

**Requires:** I1–I4,E. Add objective history, parameter landscape for 1–2 dimensions, circuit diff, gate counts by type, depth definition, mapping inspector and side-by-side exact/sample outputs. **Acceptance:** replay VQE/QAOA runs from seed/config, export objective series and transformed QASM when representable; changed optimizer options invalidate cache; compare circuit equivalence report with independent matrix oracle. **Adversarial:** failed optimization mislabeled converged, postselection bias, different basis counts compared as equivalent performance, changed precision; annotate and block invalid comparison. No performance claim without recorded baselines.

## Campaign J — Stabilizer simulation and quantum error correction

### J1 — Clifford admission and stabilizer backend

**Requires:** F5,B2. Qualify Stim or Aer stabilizer CPU; explicit gate whitelist and angle classification (exact Clifford parameters or validated symbolic multiples, not arbitrary rounding). Provide tableau/stabilizer generators and sampled measurements without allocating dense state; map wire order and signs. **Acceptance:** 200 Clifford circuits n≤8 compare exact small reference distributions/Pauli expectations; 100-qubit GHZ sampled only all-zero/all-one, tableau generation bounded. **Adversarial:** T gate, non-Clifford rotation, arbitrary custom unitary, unsupported channel; reject method or explicit alternative chosen by user, no silent approximation. Verify backend capability/version.

### J2 — Pauli error models and repetition code

**Requires:** J1,C2. Implement 3-qubit bit-flip and phase-flip repetition code fixtures, encoding/decoding, syndrome table and independent Pauli injection; label code's limited protected error class. Exact small simulation and stabilizer sampling. **Acceptance:** all single X errors corrected by bit-flip code, all single Z by phase-flip code under declared ideal correction, two errors fail expected logical case; independent bit flips logical failure 3p²−2p³ for ideal majority. **Adversarial:** X/Z protection confused, correlated noise, faulty syndrome measurement, postselection hiding logical failures; report model and denominator. No implication arbitrary quantum error correction by repetition alone.

### J3 — Small quantum codes and syndrome verification

**Requires:** J2. Implement five-qubit or Steane code (choose one qualified complete implementation; default Steane), explicit stabilizer generators, logical X/Z, syndrome measurement and correction lookup for every single Pauli error. Use independent symplectic check of commutation and rank. **Acceptance:** for Steane [[7,1,3]], six independent commuting generators, logical operators commute with stabilizers and anticommute with each other; all 21 single Pauli errors correct for logical |0⟩, |1⟩, |+⟩ and |+i⟩ in qualified ideal model. **Adversarial:** wrong syndrome sign, degenerate mapping, double errors, noisy correction; verify expected failure cases, do not claim fault tolerance from ideal correction.

### J4 — Detector circuits and graphlike decoding

**Requires:** J1–J3. Qualify Stim detector-error-model and PyMatching graphlike decoder for a small repeated syndrome or surface-code memory experiment, record distance, rounds, noise model, detector and logical observable mapping. No automatic decomposition of unsupported hyperedges without explicit method. **Acceptance:** zero-noise logical failure zero; injected single fault fixture maps to expected detectors/observable; independent tiny exhaustive graphlike decoder agrees on minimum-weight objective (ties may differ in correction but compare logical output where unique); report logical failure confidence intervals over prespecified shots/seeds. **Adversarial:** detector indexing, boundary convention, correlated errors unsupported, zero failures presented as exact zero rate; show upper interval. No threshold claim from a few finite points.

### J5 — Error correction research studio

**Requires:** J1–J4,E. Visualize syndrome timeline, stabilizer table, logical vs physical failure, code parameters, decoding diagnostics and detector graphs. Experiment sweeps fixed p grid and shot budget; persist raw aggregate counts and seed. **Acceptance:** repetition curve agrees with analytic ideal majority within simultaneous confidence bound, export graph and numeric data, replay selected injected fault; n>dense cap uses stabilizer view without fake statevector. **Adversarial:** log axis zero points, changing denominator, conditioning only success shots, unknown decoder status; explicit censoring/interval and failure labels. J gate includes independent verification and v1 regression.

## Campaign K — Tensor simulation and ecosystem integration

### K1 — Matrix product state backend and exact qualification

**Requires:** F5,B2. Qualify CPU Aer MPS or quimb, explicit qubit order, canonicalization, gate locality and swap strategy, maximum bond/memory budget. Distinguish no intentional truncation from approximate mode; even no-truncation floating point is not symbolic exact. **Acceptance:** 100 small random circuits compare exact state/probabilities ≤1e−8, GHZ 50 qubits with bond dimension 2 within backend resource limit and correct sampled correlations; report actual max bond. **Adversarial:** long-range gates, high-entanglement random circuit, exceeded bond budget, backend default truncation threshold; fail or explicit approximation, no unqualified exact label. Do not materialize full vector for large MPS.

### K2 — Truncation, error and tensor contraction diagnostics

**Requires:** K1. Add explicit truncation policy, singular-value discarded weight and bond growth logs; state error metric only when justified (per-step discarded weights are not automatically a global fidelity guarantee). Support local expectations and reduced states without dense conversion. **Acceptance:** controlled two-qubit Schmidt truncation with known discarded weight, normalized approximate result and actual fidelity comparison; benchmark depth/entanglement regimes against exact small simulator and compare error as bond cap increases. **Adversarial:** claim error bound from sum without proof, non-monotone observable errors, unstable normalization, unsupported channel; report diagnostics and actual measured differences. Never silently substitute approximate backend for exact request.

### K3 — Scientific exchange and experiment composition

**Requires:** F3,H5,I5,J5. Implement file-based typed exchange with AetherMathStudio, AetherGrid, AetherSignal, AetherOptics, AetherPhysics and AetherScholar as in §9, capability negotiation and optional real peer adapters if available. **Acceptance:** fixtures round-trip complex matrices, typed time-series and provenance, and reject incompatible units/basis/missing hash; actual peer conformance if repositories expose documented contracts. **Adversarial:** foreign arbitrary code, unknown major schema, ambiguous complex encoding, artifact missing, cyclic provenance. No hard dependency on peer apps; synthetic contract tests cannot establish actual integration readiness.

### K4 — Scientific storytelling and batch rendering

**Requires:** F2,H5,J5. Add multi-scene experiment storyboard, annotations, linked charts and circuit timeline, reusable render scene descriptor for AetherCartoonStudio/MotionStudio if compatible. Support deterministic batch export of sweeps with bounded queue and actual numerical snapshots. **Acceptance:** produce 30s 1080p film with at least three real experiment scenes and provenance mapping, exact decoded frame count, no lost axis units or hidden branch changes; scientific data in accompanying manifest. **Adversarial:** cancelled batch, missing frame, mismatched snapshots, invalid title paths, encoder failure; clean temp files and retain earlier completed outputs. No Blender, cloud renderer or generative asset dependency.

### K5 — Large-circuit workspace and portable research bundles

**Requires:** K1–K4,J1. Virtualize circuit and measurement views, capability-aware panels, bounded archive or directory bundle containing project, immutable results, hashes, environment lock and license notices. Optional archive extraction only after size/path checks. **Acceptance:** open 10,000-gate layout with bounded visible elements, run admitted 100-qubit Clifford fixture, export/import bundle on both OSes with identical scientific hash; unknown backend result inspectable without recomputation but rerun disabled with reason. **Adversarial:** zip bomb, path traversal, duplicate normalized path, symlink, hash mismatch, unavailable backend, huge layout; reject safely. Real peer version compatibility recorded, never infer from same naming.

## Campaign L — Acceleration, numerical assurance and research release

### L1 — Baseline profiling and fair workload suite

**Requires:** F5,K1,J1. Establish workload families in §11, compare reference CPU, Qiskit/Aer CPU, stabilizer and MPS only under equivalent semantics; isolate compile, simulation, sampling, IO and render time. **Acceptance:** machine-readable results with ≥10 measured repeats after warmup, hardware/versions/threads, correctness gate before timing, median/p95/range and peak RSS; include losses and failures. **Adversarial:** compare approximate MPS to exact without error disclosure, omit conversion or preparation, cherry-pick easy circuits, thread oversubscription. No speedup claim unless evidence supports specific workload and configuration.

### L2 — CPU optimization and bounded parallel execution

**Requires:** L1. Profile local tensor contractions, gate fusion and cache locality; reuse mature vectorized/C++ backend, optional NumPy/SciPy thread control; batch independent sweeps or shots with deterministic child seeds and bounded workers. **Acceptance:** compare all reference math fixtures before/after; same reference RNG scheme yields same results across supported worker counts, peak memory within admission; improvement claim requires measured distribution and no semantic drift. **Adversarial:** thread race, mutation of shared snapshots, nondeterministic reduction, worker failure, cancellation, oversubscription; no weakening precision. Preserve old backend until new one qualified.

### L3 — Optional GPU acceleration

**Requires:** L1–L2. Qualify supported Aer GPU or optional CuPy/CUDA backend only where platform wheels/toolchain actually available; explicit precision, device memory admission, transfer costs and capability probe. CPU always installs and runs without GPU package. **Acceptance:** if GPU available, compare complex128 small vectors/density and probabilities with CPU within prospective tolerance 1e−8, measure total wall including transfers, report device and memory; GPU absent returns capability unavailable and CPU path passes. **Adversarial:** out-of-memory, unsupported OS/driver, device lost, precision downgrade, fallback changing semantics; report failure or user-authorized compatible fallback. GPU evidence unverified if no actual hardware; do not make GPU mandatory.

### L4 — Reproducibility, fuzzing and failure recovery

**Requires:** G–K,L2. Extend property tests over dynamic IR, channels, transforms, MPS mode, imports and bundles. Fuzz parsers with bounded input and time, preserve minimized counterexamples; process fault injection, stale cache and migration rollback. **Acceptance:** ≥10,000 bounded generated legal/illegal cases with deterministic corpus and no unhandled crash, all known regression corpus green; restore previous project after simulated write failures; scientific hash repeat on same backend/version, cross-OS numerical comparisons. **Adversarial:** malicious archives, parameter resource multiplication, invalid density and Kraus, unsupported operations in backend, clock/order races, stale artifacts. Coverage is evidence of exercised cases, not proof of total safety.

### L5 — Advanced integration, release and assurance

**Requires:** G1–L4. Re-run combined full matrix, requirement/claim/decision ledgers, scientific review, independent oracle comparisons, license/SBOM, installation and end-to-end exports. Publish advanced capability table with exact/approximate/backend conditions. **Acceptance:** all mandatory G–L gates verified at exact candidate revision and A–F regressions pass; optional GPU state honestly scoped, real interoperability evidence separately tracked; benchmark claims bounded to results, scientific claims match model. Prepare PR and handoff with rollback and known limitations. **Adversarial:** attempt readiness promotion from stale green CI, tests skipped when dependency absent, unsupported hardware claimed, exact vs approximate labels collapsed, fabricated benchmark artifact. Assurance vetoes unverified hard gates; no merge/release without authority.

## 8. Independent scientific verification and falsification

The release verifier must start from the original contracts, not the implementation narrative. Build an independent basis-index matrix oracle for n≤6 using explicit enumeration of input/output basis states, not the same transpose logic used by production. Compare complex128 Cirq statevector with explicit reversed qubit order; compare Qiskit Statevector/DensityMatrix with reference, but do not count Qiskit and Aer as fully independent evidence for mapping bugs. Use analytic cases as separate roots; record source dependencies. Tests must exercise actual production API and adapter conversion rather than evaluating an unrelated notebook. Reference derivations: X(q) flips index j xor 2^q; Bell after H(q0),CX(0,1) has amplitudes ψ0=ψ3=1/√2; trace out q0 by summing j values with matching bit0; Bell reset of q0 yields mixture |00⟩,|10⟩ (indices 0,2). The reduced state of |+i⟩ is [[.5,−.5i],[.5i,.5]], y=1. These independent hand-computed cases expose common sign and indexing errors. QFT direct dense Fourier matrix uses integer indices rather than gate builder; Grover probability uses analytic rotation angle; teleportation reference uses projected branch matrices and Pauli corrections. For randomized tests choose fixed seeds 7, 42, 20261203, and retain actual minimal counterexamples. Test fixture tolerances fixed before candidate execution. Mutation checks require test failure on intentionally reversed operand mapping, sign-flipped Y, wrong density partial trace, missing teleport correction, depolarization-convention mismatch, silently dropped QASM measurement and stale run publication. Revert mutations and rerun baseline. Mutation testing cannot establish universal correctness; it is a sensitivity test.

| Verification family | Primary oracle | Minimum test regime | Failure consequence |
|---|---|---|---|
| Order, gates and local algebra | explicit basis enumeration; analytical gates | all legal placements n≤5, 200 random circuits n≤6 | B1–B2 blocked |
| Born rule and sampling | analytic distribution and prespecified statistical bounds | Bell, basis, GHZ, repeated measurement, N≥8192 | B3–B4 blocked |
| Density and channels | explicit full Kraus; analytic decay | 100 ideal, 50 mixed cases | C1–C2 blocked |
| Reduced state/observables | partial trace index loops and Pauli matrices | all subsets n≤4; random ordered subset | C3–C5 blocked |
| Algorithms | closed-form DFT, phase, Grover, teleportation | D1–D4 individual thresholds | D blocked |
| Dynamic circuits | independent small branch enumeration | all classical histories bounded n≤3 | G blocked |
| Dynamics and gradients | analytic Rabi, decay, cos derivative, convergence | H/I fixture families | H/I blocked |
| Error correction | independent binary symplectic algebra and exhaustive error injection | all single errors in selected codes | J blocked |
| Approximate simulation | exact small reference and explicit truncation logs | ≥100 small cases plus high-entanglement stress | K blocked |
| Renderer and export | scene data comparisons, ffprobe and actual frames | Bell, QFT, noisy/dynamic experiment | E/F/K blocked |

Adversarial attack inventory: nonfinite angles or density, malformed matrix dimensions, huge qubit count before shift, negative indices and duplicate operands, missing cbit, unsupported QASM include, parser resource exhaustion, archive traversal, stale caches across seeds/backend versions, wrong phase alignment in controlled context, statistical cherry-picking, degenerate eigenvalues, density trace drift, skipped incompatible backend ops, negative discarded weight, mislabeled approximation, event-loop race, worker cancellation and file overwrite. Every failure records reproducible input, violated ID, revision, earliest invalidated contract, repair and all rerun dependent gates. After three same-cause failed repair attempts without changed evidence path, mark blocked and report. Do not remove tests or change limits to green CI. Independent verification here means alternate oracle/implementation/evidence path, not merely a differently named reasoning role; actual independent external execution remains to be demonstrated in implementation.

## 9. Aether ecosystem interoperability

No sibling repository is a mandatory import for A–F. Each adapter is optional, local, file-based and version-negotiated. Use a proposed `aether.exchange/1` envelope as an AetherQuantum-owned contract, not an assertion that sibling projects already implement it. If actual peer formats differ, implement a narrow conversion layer and record loss/unsupported fields. Avoid requiring network endpoints. The envelope contains `format`, `schema_version`, `producer` (name, version, revision), `kind`, `artifact_id`, `source_hash`, `payload` (relative file, encoding, byte length, SHA-256, dtype, shape), `axes` (names, order, units), `metadata` (basis order, precision, time scale where applicable, exact/approximate status), and `provenance` (input IDs/hashes, transformations, run manifest). A peer may consume only supported `kind` and major version; unknown fields retained as inert metadata, required unknown semantics rejected. Numeric arrays little-endian float64/complex128, NPZ without object data, or CSV/JSON for tiny data, with explicit order. Use content hash verification before reading and bounds checks before allocation. Include synthetic contract fixtures in F3 and real cross-repo integration in K3 only when peer capability verified.

| Peer | Proposed export/import | Scientific restriction |
|---|---|---|
| AetherMathStudio | complex matrices, eigenvalues, Pauli Hamiltonian, parameter sweeps; import validated Hermitian/linear-algebra arrays | no arbitrary symbolic expression execution; preserve basis and complex convention |
| AetherGrid | independent parameter-sweep work packets, seed indices, results, resource budgets | local execution only; no hidden cloud dispatcher; no merging incompatible backend modes |
| AetherScholar | experiment manifest, method/model, figures, CSV/NPZ, citations and limitation text | report actual observations, no automatic inference of publishable novelty |
| AetherSignal | time-series of physical-time expectation values and sampled signals for spectrum analysis | gate boundary index is not physical time; export physical time only with H model |
| AetherOptics | Jones vectors or two-mode linear optical unitary mapping when explicitly qualified | classical Jones polarization is not proof of quantum entanglement; identify mathematical correspondence and normalization |
| AetherPhysics | synthetic Hamiltonian parameters, time series, potential-model educational fixtures | units, model scope and approximation recorded; no generic conversion of classical trajectories into quantum states |
| AetherCircuit | classical gate/control mapping and measurement register traces | classical bits are not coherent qubits; no silent Boolean-to-quantum gate translation |
| AetherMotionStudio / AetherCartoonStudio | immutable render scene, timeline, annotations, figures, captions | scene consumes computed observations; no fabricated physical motion or gate-time inference |

Example exchange metadata for Bell state: `kind=quantum.statevector`, shape `[4]`, dtype `complex128`, axes `[basis_index]`, `basis_order=qubit0_lsb`, `state_semantics=premeasurement`, `precision=complex128`, `approximation=none_intentional`, `units=dimensionless`; payload SHA computed when written. For density use axes row_basis,column_basis; for shot counts use `classical_width`, `measurement_map`, `shots`, `seed`, `sampler_version`; for dynamics `time_seconds`, `hamiltonian_units`, `solver`. AetherGrid task defines input circuit hash, run settings, parameter index and derived seed; result includes same task ID and input hash; reject duplicate mismatched task results, stable order by index, no averaging distinct physical observables. AetherScholar packet contains figure caption, method, model assumptions, raw data paths, and explicit status (observed/simulated/analytic). If peer unavailable, export local packet and mark real integration UNVERIFIED, not a fake successful remote action.

## 10. Installation and operational requirements

Target Windows 10/11 x64 where Python/Qt versions supported, Ubuntu 22.04/24.04 x86_64 subject to actual compatible wheels; CI qualification at least Windows and Ubuntu 24.04 plus Python 3.11 and 3.12. Record actual tested versions, no claim of every version. Reference hardware for targets: 4-core x86_64, 8 GiB RAM, SSD, CPU only, Python release build, single backend thread unless workload specifies. Lower-end machines supported within measured admission limits, not promised same responsiveness. Python distribution, FFmpeg and offline wheels may need initial acquisition; after installation no runtime network. Installer not admin, no global PATH edits unless explicit user opt-in. Support project paths with spaces and non-ASCII. Use `.venv` and interpreter-specific invocation, no activation requirement. Scripts resolve repo root from script location, error on failed subprocess and preserve existing venv unless explicit rebuild. Installation lock generated from actual resolved versions, do not handwrite fake hashes. `--offline` requires local wheelhouse and `--no-index --find-links`; verify hash manifest. Qt platform plugin system dependencies documented for Ubuntu (e.g. actual xcb library required by qualified wheel) and optional offscreen mode for tests; actual native display needed for native desktop acceptance.

Expected natural commands from repo root (scripts must actually implement corresponding options):

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1
.\.venv\Scripts\python.exe -m aetherquantum doctor --json
.\.venv\Scripts\python.exe -m aetherquantum studio
.\.venv\Scripts\python.exe -m aetherquantum run examples/bell.aqproj --mode terminal_shots --shots 1024 --seed 42 --out outputs/bell
powershell -ExecutionPolicy Bypass -File .\scripts\smoke.ps1
```

```bash
bash scripts/install.sh
.venv/bin/python -m aetherquantum doctor --json
.venv/bin/python -m aetherquantum studio
.venv/bin/python -m aetherquantum run examples/bell.aqproj --mode terminal_shots --shots 1024 --seed 42 --out outputs/bell
bash scripts/smoke.sh
```

Windows installer chooses `py -3.12`/`py -3.11` or explicit `-PythonPath`, Linux `python3.12`/`python3.11` or `--python`; check actual interpreter version and venv support before install. Base `--headless`/`-Headless` omits studio extras; default desktop install uses `studio` extra. `--offline`/`-Offline` with wheelhouse path skips network and verifies files. `doctor` checks Python/version, NumPy/SciPy/Qiskit, installed optional backend capability, Qt availability/display, FFmpeg/ffprobe version and selected codec, free disk/available memory, filesystem writeability in requested output path, and locale; reports core ready vs desktop ready vs video ready separately. Exit nonzero only for requested profile missing requirement; missing optional acceleration not a core error. FFmpeg path configured explicitly or discovered on PATH; no runtime automatic download. Release docs explain legal build choice and installation from local package manager or trusted binary with checksum; test real encode/decode. `smoke` runs package import, Bell exact, terminal shots, noise, project round-trip, sample export and, if requested, GUI/video profile; full F5 requires all. Logging to local stderr/file, no telemetry or secrets; rotation and retention bounded. User project data never uploaded. Output directory clean-up only generated temporary artifacts owned by process. License inventory SPDX identifiers where verified, third-party notices, SBOM (e.g. CycloneDX), source URLs/version/hash, optional dependencies separately listed. Preserve user-selected repo license; if absent ask only at actual distribution decision, development may continue.

## 11. Performance methodology, CI and release evidence

Targets are engineering budgets, not observed benchmark claims. Measure wall-clock with monotonic clock, peak RSS for process plus workers, environment metadata (OS, CPU, cores, RAM, Python, BLAS, backend, threads, precision, build flags), actual workload hash and seed. Separate loading/compile, execution, sampling, analysis, rendering, encoding and total. Warmup 2 runs, ≥10 measured repeats for performance qualification; report median, p95 (state estimator and sample size), min/max, failures, memory. No best-only number. For microbench use isolated process and same semantics; set thread counts consistently, disclose overhead. No compare exact vs approximate unless accuracy error measured and claim explicitly tradeoff. Compare reference local contraction to Qiskit Statevector and Aer if qualified; exact Clifford vs stabilizer only on common supported circuit and observable, not dense state creation for one side but sampling for other. MPS benchmark includes bond limit/truncation/observables and worst-case entanglement. Time cap workloads must record timeout, not disappear. No performance threshold calibrated from CI shared runners as hard hardware guarantee.

| Workload | Prospective target on reference machine | Correctness gate |
|---|---|---|
| Studio launch after installed environment warm | ≤5 s median, ≤10 s cold informational | actual ready window, no hidden dependency fetch |
| Bell exact + 4096 terminal shots | ≤250 ms median in warm core excluding import | correct p and count sum |
| 12-qubit 200 standard gates | ≤2 s median reference CPU | independent small equivalent fixture and norm |
| 18-qubit 100 local gates | ≤10 s median qualified CPU path | norm and selected analytic reversible fixture |
| 8-qubit density 30 local operations | ≤5 s median qualified CPU path | trace/hermiticity and small analytic channel |
| 101-point one-qubit sweep | ≤3 s median warm SDK | analytic cos and complete points |
| 8 visible wires and 1000 gates editor | input feedback p95≤100 ms, worker event-loop gap≤250 ms | correct operation order and edits |
| 1080p 180-frame Bell MP4 | ≤90 s median CPU | decode frames, labels, correct snapshot mapping |
| Large resource denial | ≤100 ms core preflight for width-only invalid case | allocation spy proves no huge allocation |

Benchmark targets may be missed; record observed result and optimize or request explicit acceptance of deviation. Do not turn target into an assertion of measured performance. F5 full release requires either performance evidence for applicable hard budgets or scoped honest unverified/blocked release gate; exploratory targets not hard readiness claims without qualification. L additionally measures 100-qubit Clifford GHZ, 50-qubit GHZ MPS, varying random circuit depths and entanglement, dynamic branching, noise trajectories and large bundle import. Evaluate resource-estimate conservatism: measured peak attributable working buffers ≤ estimate under tested cases; where total RSS includes baseline interpreter/Qt, account separately, and increase estimate if violated. No guarantee for arbitrary OS memory pressure; handle allocation failure explicitly.

CI strategy: scoped during campaign, final complete matrix at F5 and L5. Pin actions by verified SHA where feasible and minimal read permissions; no secrets, no cloud access, no downloading in offline smoke except preparation job. Per-PR/scoped workflow runs format/lint, typecheck public surface, focused unit/math/property tests based on affected dependency closure, schema consistency, dependency checks and targeted GUI tests. Changes to numeric kernel require B/C/D math regression, not just changed module test. Full release matrix Windows and Ubuntu × Python 3.11/3.12, base install and studio install smoke, full numerical and adapter tests, native platform integration (virtual display where necessary, disclose if offscreen only), CLI examples, wheel build/import, offline smoke with prepared wheelhouse and blocked network, actual FFmpeg export/ffprobe on each OS, project corruption/security tests, docs examples, SBOM/license inventory and benchmark smoke (not shared-runner SLA). Advanced optional extras have separate required lanes for claimed capabilities, GPU conditional real hardware lane; unavailable GPU does not fail CPU release but GPU claim remains UNVERIFIED. Native GUI smoke on real desktop may need owner-run evidence if CI cannot exercise it. No skipped required test disguised as pass; record count, failures and reason. Release evidence bound to exact candidate SHA and matrix artifacts. If CI not observable, report unverified instead of assuming green.

R7 requirement ledger: `id, source, severity, applicability, owner, acceptance, evidence_refs, status`; status OPEN initially then VERIFIED/PARTIAL/UNVERIFIED/FAILED/N/A with rationale. Claim ledger separate from requirement ledger: precise claim, comparator, scope, revision, evidence, uncertainty, state. Gate report per subcampaign includes commit/parents, changed files, commands, actual exit code, outputs/artifact hashes, environment and counterexamples. Strong claim requires independent review; a role name is not an independent source. Handoff checkpoint has campaign ID, predecessor, current branch and HEAD, parent SHAs, open failures, evidence validity, decisions and rejected approaches, next action. Re-read actual branch/head and CI at continuation; do not resurrect superseded assumptions or treat older green result as current. Evidence cannot transfer across changed numerical contract unless rerun or justified explicit equivalence. No automatic merge, tag/release, permission change or deployment; request authority when consequential action not already granted.

## 12. Complete AGENTS.md (copy as repository file)

```markdown
# AetherQuantum engineering instructions

## Scope and authority
Implement the current authorized campaign in the AetherQuantum Master Implementation Handoff. Read the actual repo, branch, history, instructions, dependencies and CI before editing. Preserve working code and unrelated user changes. No automatic merge, release, deploy, deletion of user projects, license change or secret handling. Prepare branch/PR only when explicitly authorized. Never claim inaccessible CI is green. The handoff is a specification; it is not implementation evidence.

## Engineering priorities
Core-code-first: typed circuit IR, mathematical kernel, independent numerical tests, CLI/SDK, then studio and exports. Keep desktop independent from headless core. CPU, offline, Windows and Ubuntu are hard requirements. No paid API, mandatory cloud/GPU/Blender, runtime telemetry or hidden network. Use NumPy/SciPy/Qiskit and mature qualified libraries; preserve provenance and licenses, pin actual dependencies. Do not add a database/service/auth system without demonstrated requirement. Do not invent placeholders for future campaigns.

## Mathematical invariants
Canonical qubit 0 least-significant bit, displayed basis string MSB left; operation operands ordered local bit index sum b(q_i)*2^i. Diagram q0 first. Preserve control/target, phase and classical register mapping. Statevector complex128 reference, finite normalized state, probabilities sum to one; density Hermitian PSD trace one; Kraus completeness; no silent clipping/renormalization to conceal failure. Distinguish exact premeasurement distributions, sampled counts, conditional pure trajectories and unconditioned ensembles. Mixed reduced entropy alone does not prove entanglement. Do not silently change numerical method, precision, model or approximation. Use resource admission before allocation; explicit caps and diagnostics. Gate-boundary time is not physical time. Seed streams and provenance versioned.

## Work procedure
Use UCS-Pro R7 CONTRACT→PLAN→SPEC→SCAFFOLD→GENERATE→INTEGRATE→VERIFY→FALSIFY→REPAIR/REVERIFY→PACKAGE→EVIDENCE. Apply Trillion Developer++, Algorithm Foundry, Cognitive Expansion Operator, OmO, Aether Synthesis and Assurance as explicitly requested, without claiming external agents unless actually available. Reconcile branch/head and evidence at every resume. Map each requirement to owner, test and observed result. Work in small coherent commits. Run scoped tests and dependent gates during implementation; full release matrix only at F5/L5 or when authorized. Never skip mandatory tests, weaken tolerances, manipulate benchmarks or report unobserved evidence. If gate fails, preserve reproducer, diagnose earliest invalidated premise, repair and independently reverify all affected dependents. Three same-cause failed cycles with unchanged premise: report blocked. Stop on real blockers, not fictional completion.

## Tests and operational contract
Use independent full-matrix/index-loop analytic fixtures and alternate simulator where meaningful. Include asymmetrical ordering, controlled global phase, measurement overwrite/reset, mixed-state entropy, channel conventions, QFT endianness, teleportation branches, oversized resource rejection, malicious input, stale worker results, cancellation and atomic persistence. Use exact candidate SHA for evidence. Commands from root: install via scripts/install.ps1 or scripts/install.sh, python -m aetherquantum doctor, run documented examples, pytest scoped tests, full CI release workflow at final gate. CLI and SDK share production core. Test actual wheel, disconnected local run, desktop workflows and ffprobe decoded video; artifacts not screenshots or test mocks alone. Document unavailable environments explicitly.

## Completion and handoff
Each numbered subcampaign is a gate. Record VERIFIED/PARTIAL/UNVERIFIED/FAILED/N/A with evidence and rationale; no N/A to evade a required user feature. No final release claim until all mandatory gates verified or explicitly accepted deviation. Preserve G–L for later unless authorized. End with candidate branch/head, summary, requirement coverage, observed commands and results, blockers, residual risks, next action and PR link if actually created. Never fabricate commits, hashes, CI, metrics or scientific conclusions.
```

## 13. Complete CLAUDE.md (copy as repository file)

```markdown
# AetherQuantum implementation guide for Claude

Read AGENTS.md and the Master Implementation Handoff before code changes. Current user authorization determines campaign and external actions. Continue forward from verified branch/head; inspect changed files, campaign ledger and failing test logs rather than rereading unrelated repository history. Do not resurrect old branches or overwrite unrelated work. If the handoff is newer than code, treat it as target specification, not proof.

Implement core first, using actual NumPy/SciPy/Qiskit APIs and pinned versions. Keep one canonical little-endian circuit IR, explicit ordered operands and backend mappings. Reference complex128, exact/shot/trajectory/density semantics distinct, validate state/channel invariants, reject unsupported combinations and resource limits before allocation. No hidden approximation, precision downgrade, fabricated data, placeholder output or hardcoded experiment plots. A backend adapter cannot discard an instruction it cannot execute. Preserve controlled global phase, bit/classical register mappings and project schema compatibility.

Work in dependency order for the authorized A1–F5 or G1–L5 gates. Each change includes functional production behavior and tests. Use scoped verification during work; full matrix at final authorized release gate. Run independent analytic/full-matrix oracle and alternate backend when applicable, test ordering, phase, collapse/reset, noise, entanglement, parser and lifecycle boundaries. Falsify strongest claims; record failures and rerun affected tests after repair. No weakened checks or broad speculative refactors. Report exact commands/outcomes, not imagined success. Benchmark only equivalent semantics, fixed seeds and actual measured configurations. Never claim SOTA, quantum advantage or hardware calibration without evidence.

Desktop Qt is CPU-capable and local; no cloud, paid API, mandatory GPU or Blender. CLI and SDK call same core. Save atomically, treat project files as untrusted data, no eval or arbitrary imports. Render real scientific state with explicit units and snapshot IDs. MP4 requires actual encode/decode verification. Document both Windows and Ubuntu installation; absence of optional acceleration must not prevent CPU execution.

Maintain evidence/requirements.json and campaign checkpoints with branch/head, parents, decisions, open gates, actual test evidence and next action. Do not merge/release/deploy or change license without authority. If blocked by missing tool/CI/runtime, mark unverified and continue unaffected work; report blocker rather than faking completion. Keep chat concise: result, evidence, remaining gates and next action. The attached handoff is source of detailed acceptance criteria, AGENTS.md is durable engineering policy.
```

## 14. Copy-ready execution prompts

### Initial implementation (A–F)

```text
Execute the attached AetherQuantum Master Implementation Handoff end to end.

Activate Trillion Protocol.

Use UCS-Pro R7, Trillion Developer++, Algorithm Foundry, Cognitive Expansion Operator v2.0, OmO Controller, Aether Synthesis, Adversarial Reviewer, Assurance Kernel and any other relevant available skills.

Target repository:
https://github.com/SaridakisStamatisChristos/AetherQuantum

Inspect the actual repository, current branch, CI, existing code and instructions. Read the attached specification in full. Implement Campaigns A–F, all 30 subcampaigns A1–F5, in their specified dependency order.

Follow our core-code-first philosophy. Build a genuinely usable local-first, offline, CPU-capable quantum computing and quantum-information studio for Windows and Ubuntu, with editable quantum circuits, exact statevector simulation, measurement and reset, classical conditional operations, density matrices, standard quantum noise channels, entanglement and Bloch visualization, quantum algorithms, reproducible experiments and parameter sweeps.

Reuse established open-source computational libraries where justified, preserving licenses and provenance. Preserve all mathematical contracts, qubit and classical-bit ordering, global phase, measurement semantics, numerical accuracy, deterministic execution, resource admission and scientific reproducibility.

Make autonomous engineering decisions. Use scoped verification during development and reserve the complete CI matrix for F5. No placeholders, superficial functionality, fabricated benchmarks, weakened verification gates, paid APIs, mandatory cloud services, mandatory GPU or Blender.

Deliver a genuinely functional AetherQuantum v1.0, including interactive desktop studio, CLI, Python SDK, scientific experiments, QASM 2 subset, SVG/PNG/MP4 and scientific data exports, installation scripts and complete documentation. Prepare implementation branch and pull request. Do not merge until authorized. Execute the initial release in full. Preserve Campaigns G–L for subsequent expansion.
```

### Subsequent expansion (G–L)

```text
Continue AetherQuantum from the verified A–F release and execute the attached Master Implementation Handoff advanced expansion program G1–L5 end to end. Activate Trillion Protocol. Use UCS-Pro R7, Trillion Developer++, Algorithm Foundry, Cognitive Expansion Operator v2.0, OmO Controller, Aether Synthesis, Adversarial Reviewer, Assurance Kernel and other relevant available skills.

Target repository: https://github.com/SaridakisStamatisChristos/AetherQuantum

Inspect actual repository, branch, HEAD, PR and CI evidence. Verify A–F closure; repair real regressions before relying on earlier evidence. Do not restart or rewrite working core unnecessarily. Implement all 30 advanced subcampaigns, preserving existing project compatibility, CPU-first/offline operation, mathematical contracts and independent scientific oracles. Execute G dynamic circuits/QASM3 subset, H Hamiltonian/open-system dynamics, I variational/compilation, J stabilizer/QEC, K tensor simulation and ecosystem integration, L acceleration and assurance in dependency order. Explicitly label approximate methods, resource limits and unavailable optional hardware. Do not claim real peer interoperability or GPU performance without evidence.

Use scoped tests during implementation, complete combined CI matrix at L5. No placeholders, fake metrics, weakened gates, mandatory cloud/GPU or Blender. Prepare branch/PR and evidence-bound handoff; do not merge without authorization. Report actual verification results, residual blockers and next action.
```

## 15. Specification-preparation evidence and remaining obligations

This handoff is a specification artifact, not a repository implementation. It contains all 60 individually identified subcampaigns, future scope, prospective thresholds, source URLs and verification contracts. The final structural check and selected standalone numerical reference calculations are recorded below. No target repository state, CI, actual desktop, backend integration or performance claim has been verified in this conversation. OmO operated in native planning fallback; no actual external agents or runtime benchmarks are claimed. Initial two-day sprint is a target, not guaranteed schedule. The chosen default Qt/Python stack, bounded exact simulation, QASM2 subset and optional Aer are reversible design decisions; reconcile existing code before changing. Exact dependency license and platform qualification remain A1/F4 duties. Real peer formats remain unverified. No external mutations performed.

### Observed preparation checks

- Structural audit: 60 ordered unique subcampaign IDs; each includes Requires, Acceptance and Adversarial fields.
- Standalone direct-matrix Bell fixture: probabilities [0.5, 0.0, 0.0, 0.5], reduced density I/2 verified.
- CHSH reference: 2.828427124746; expected 2√2.
- Amplitude damping γ=0.3: diagonal [0.29999999999999993, 0.7000000000000001].
- Phase estimation Fourier-sum reference φ=3/8: p(3)=1.000000000000.
- Grover N=8, M=1, r=0…4: maximum absolute analytic-vs-matrix discrepancy 9.99e-16.

These calculations ran in the preparation environment with NumPy 2.3.5; they validate selected reference values, not the future simulator, adapters, CI or performance.
