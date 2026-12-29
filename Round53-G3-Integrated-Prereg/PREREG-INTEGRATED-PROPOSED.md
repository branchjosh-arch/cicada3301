# C29 / Round 53 G3 — Integrated mocked verifier preregistration (unrun)

Scope: integration of the reviewed experimental histogram classifier into the existing verifier, on a wholly synthetic ten-row fixture FAKE-001. This is not a real-shard or cryptanalytic engine test, native ARM result, nor evidence that the full cross-platform discrepancy is solved.

Coordinator record: https://github.com/Dukotah/cicada3301/issues/83#issuecomment-8165496615 independently confirms the corrected synthetic-pilot SHA-256 ending D504 at commit 9fa0af9 and accepts the already-run standalone pilot. That pilot is historical; do not rerun or merge its results into this test.

Base upstream commit f02b35ed8f35d56c67de2097e8c19bc5d84b312d; upstream verify_shard.py blob 3da0a83598622e971de1b37c9c5bb2bba79ff469; pinned _kit.py blob 789550a025c32dc6d52974ad9d8499b92946dd16.

Frozen source SHA-256 (hash exact bytes before executing; no edits after publication):
- verify_shard.py: 4474CCF29E3912985725C9FA8463344B0010C3EBE592DA99321DEA095A914C9C
- histogram_compare.py: F572CB1D7BEE01B77B38C8FB5AF457B4094C05F7C2D785FE47B19FF697E46CCC
- test_histogram_integration.py: C70EC87B5F5A5C1ACE73500D64C583E4A2BEB5BFF03AEA658A5F7DD315A8CAAA
- _kit.py: 76E54D886D84C00A6207B239A2E16A9774FA2A43C4B33126CA3DDE3A0B797229

Hypothesis: exact comparison remains the default. Explicit experimental full mode permits only one equal-total adjacent one-count transfer and reports bounded consistency, never exact proof. All candidate, rescore, window, static and gate checks remain strict in this fixture. No claim of complete schema validation or raw float-bit equality.

Environment: previously recorded Ubuntu 26.04.1 WSL2 x86_64 Python 3.14.4. Confirm and record actual OS, architecture, interpreter version and working file digests before publishing the binding plan and before execution; if any differs, revise and rehash before running. No engine or network access in the suite. Do not run real shard sweeps.

Command after approval, commit-pinned plan publication and public preregistration hash: python3 -m unittest -v test_histogram_integration

Predetermined outcome: all ten named unittest methods must pass, including all subtests; exit 0; preserve stdout/stderr, exact invocation, UTC timestamps, and environment. Tests:
- test_exact
- test_adjacent_only_explicit
- test_nonadjacent_or_large_or_multiple
- test_explicit_report_zero_remains_strict
- test_static_gates
- test_raw_duplicate_and_nonfinite
- test_candidate_and_score_fail_even_when_histogram_bounded
- test_bounded_does_not_override_other_replay_gates
- test_gate_failure
- test_flag_requires_full

Assertions include malformed/duplicate JSON, nonfinite numeric values, stale result hash, wrong parameters, counts, candidate uniqueness, missing/extra/changed candidate, rescore disagreement, empty-bin probe and window mismatch, explicit zeros, strict default, opt-in restrictions, and gate failure. The fake fixture and mocked loading/build/gate/sweep/score operations must be used unchanged. No actual engine, shard data, or external service is run by this suite. An independent source review was completed before freezing these four files; it highlighted stale-hash, duplicate-candidate, explicit-zero-plus-drift, empty-bin and window-mismatch controls, addressed in the frozen candidate.

Report any failure in full; no silent retry or tweaking. Any substantive revision requires a new preregistration. Native ARM validation is a separate prospective phase and requires its own published preregistration before execution. Round 53 results should distinguish standalone, integrated mocked, and native architecture evidence and obtain the round completion output only in a separately authorized verified scope.

AI assistance: ChatGPT source review, implementation and independent source review; report any other actual tools used.
