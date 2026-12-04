# Closure incidents

At 0918692, scoped run 47368491333: 69 passed, 3 failed. Worker pending tuple changed from 5 to 7 members, but dispatch still unpacked 5; fix dispatch and initialize checkpoint metadata. Multi-register QASM fixture used reserved gate identifiers x/y as classical registers; correct fixture names to ca/cb, keep comparisons unchanged. GUI/video smoke passed. Reverification required at repaired SHA.

At d49f4b6, run 47410584270: 89 tests per lane; Windows both fully passed. Linux both failed Qt xcb initialization (exit 134) after offline network-namespace smoke. Add complete XCB runtime packages and an explicit ldd diagnostic, preserve mandatory platform GUI gate. Windows hosted event-loop gap around 0.484s and some timing samples rounded to zero; use perf_counter and report host scope, do not claim physical SLA. Reverify final revision.
