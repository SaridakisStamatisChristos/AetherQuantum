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

## Qualification and distribution boundary

The four green baseline lanes at revision 26d0448 captured installed dependency inventory, resolved lock and component SBOM (run 47367220958). The enhanced qualification script also copies actual license/notice files, stores their SHA-256, records unresolved metadata and Qt module review, and captures the actual FFmpeg build's license output. A manifest is not a legal determination. No project license is present; master handoff D07 explicitly leaves it to the owner. Do not distribute bundled Qt or FFmpeg binaries until applicable notices, source/relinking obligations, codec/build terms and project license have been reviewed. The normal documented source install uses separately acquired dependencies and a user-provided encoder.
