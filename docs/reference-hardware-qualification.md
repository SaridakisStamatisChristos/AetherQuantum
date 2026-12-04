# Owner-run reference hardware qualification

The master handoff §11 is authoritative. Hosted CI measurements are smoke, not reference hardware certification. No physical reference system has been accessed by this campaign.

Run from repository root with the installed studio environment. Set thread counts before starting Python; choose an accurate hardware label.

Windows PowerShell:

    $env:OPENBLAS_NUM_THREADS="1"
    $env:OMP_NUM_THREADS="1"
    .\.venv\Scripts\python.exe scripts/reference_benchmark.py evidence-local.json --reference-machine "CPU model / RAM / Windows" --include-video

Ubuntu:

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python scripts/reference_benchmark.py evidence-local.json --reference-machine "CPU model / RAM / Ubuntu" --include-video

The harness records actual timings, two warmups, ten measured runs, failures, workload hashes, seed, versions, BLAS, sampled process-tree RSS and explicit target comparison. A 5 ms sampled RSS maximum is not an exact allocator high-water mark. Video requires FFmpeg. Existing outputs are refused. Native launch and editor/event-loop latency still require a physical GUI measurement; do not mark them passed from offscreen smoke. Keep the report with the tested SHA and hardware details. Do not copy target numbers into observed fields.

## Distribution review

The qualification workflow captures installed transitive metadata, actual notice file copies and digests, lock hashes, SBOM, and the actual FFmpeg/ffprobe version/license outputs. See THIRD_PARTY_NOTICES.md. Owner license and approval of the concrete binary distribution configuration remain external decisions. Source operation is not a blanket redistribution approval.
