# Third-party dependency provenance (candidate)
Direct versions are pinned in pyproject.toml; transitive lock and wheel-license qualification are release gates, not assumed complete.

| Component | Source | Expected license (verify wheel notices) |
|---|---|---|
| NumPy | https://github.com/numpy/numpy | BSD-3-Clause; bundled numerical library notices |
| SciPy | https://github.com/scipy/scipy | BSD-3-Clause; bundled numerical library notices |
| Qiskit | https://github.com/Qiskit/qiskit | Apache-2.0 |
| psutil | https://github.com/giampaolo/psutil | BSD-3-Clause |
| jsonschema | https://github.com/python-jsonschema/jsonschema | MIT |
| PySide6 / Qt | https://doc.qt.io/qtforpython-6/ | module-specific LGPL/GPL/commercial terms |
| Matplotlib | https://github.com/matplotlib/matplotlib | Matplotlib license |
| Cirq (verify only) | https://github.com/quantumlib/Cirq | Apache-2.0 |
| pytest (verify only) | https://github.com/pytest-dev/pytest | MIT |
| FFmpeg/ffprobe (user installed) | https://ffmpeg.org/legal.html | depends on actual build and enabled codecs |

No upstream source or assets are copied. Do not distribute wheels/Qt/FFmpeg binaries until actual license inventory is qualified. Project license is still an owner decision.
