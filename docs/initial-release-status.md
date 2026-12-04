# Initial release candidate — acceptance status

A–F contain functioning implementation slices, not placeholder directories. The full 60-gate master handoff remains the governing contract. All initial gate rows remain OPEN until the exact acceptance evidence is established. G–L remain deferred, with the original handoff preserved byte-for-byte.

Observed prior CI: numerical job at b630eca passed 57 tests; the desktop job failed importing Qt due to missing libEGL.so.1. Linux runtime packages were corrected in a later commit. Newer revisions are not certified by older green tests.

The release qualification workflow produces per-OS/Python artifacts: exact SHA, command logs, clean wheel installs with hash-enforced local locks, installed package notices, CycloneDX component inventory, JUnit XML, real Bell exports, Qt offscreen screenshot, and observed benchmark smoke. It intentionally does not assert a physical native display, physical disconnected networking or reference-machine performance. Actual results must be inspected.

Open acceptance: see evidence/requirements.json. In particular, bounded checkpoint acceleration, full native visual/accessibility/high-DPI/recovery and event-loop stress, full schema/interchange envelope variants and adversarial mutation coverage need further closure. User license selection and actual third-party distribution review are not implied by this development PR. Do not merge without explicit owner authorization.
