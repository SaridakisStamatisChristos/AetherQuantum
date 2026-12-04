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

The qualification workflow captures installed transitive metadata, actual notice file copies and digests, lock hashes, SBOM, and the actual FFmpeg/ffprobe version/license outputs. See THIRD_PARTY_NOTICES.md. MIT applies to original project source. Approval of a concrete bundled binary distribution remains a separate external decision. Source operation is not a blanket redistribution approval.

## One-command physical acceptance

From the repository root, after installing the studio profile and FFmpeg, disconnect the network manually if performing the disconnected qualification. The script does not modify adapters or firewall rules.

Windows:

    .\.venv\Scripts\python.exe scripts/qualify_reference.py qualification-local --hardware "CPU / RAM / Windows" --offline-confirmed

Ubuntu:

    .venv/bin/python scripts/qualify_reference.py qualification-local --hardware "CPU / RAM / Ubuntu" --offline-confirmed

Omit the confirmation flag if the machine remains connected. Results include native-window screenshots, 100 lifecycle checks with process and handle counts, warm-start measurements, editor selection and event-loop timing, core benchmark medians and p95, 180-frame video, dependency notices and SHA-256 manifest. The program fails nonzero if a measured physical target or correctness check fails. It never substitutes CI for physical measurements. Review screenshots for complete labels, legends, clipping, contrast, keyboard focus, and verify the Bell, noise and QFT figures against their numerical data. Record manual findings in the local report; manual acceptance is not generated automatically.
