# Windows qualification encoding incident

Candidate 2e9b1d7acb32c3436f3378bd758cd1277e4ea800, [release qualification run 47366719018](https://github.com/SaridakisStamatisChristos/AetherQuantum/actions/runs/47366719018).

Both Windows 3.11 and 3.12 lanes failed during the installed dependency inventory: pip inspect tried to encode Unicode metadata using the Windows console code page (UnicodeEncodeError, U+2192). This is an evidence-capture failure, not a numerical test outcome. Headless wheelhouse acquisition and installation proceeded to the inventory stage. Fix: force UTF-8 for subprocesses and capture/emit logs with explicit UTF-8. Requalification is necessary at the new SHA. Do not treat either failed lane as passed.
