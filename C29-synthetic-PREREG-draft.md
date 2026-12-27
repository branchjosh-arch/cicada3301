# C29 G3 — standalone comparator pilot preregistration

DRAFT for review, 27 December 2026. Not posted; no tests have been run. This pilot addresses only the standalone histogram comparator, not the integrated verifier or a cross-platform fix.

## Question and rule
Can an explicitly selected comparator distinguish exact histograms from one adjacent one-count transfer and fixed negative controls? Exact comparison stays the default.
Valid inputs have canonical bin IDs, nonnegative integer counts, correct shape and equal totals. Bounded means exactly two adjacent deltas, +1 and -1. Invalid data must raise ValueError.

## Fixed controls and decision
The pinned test file specifies exact, adjacent in both directions, nonadjacent, two-count, multiple-transfer and malformed cases. Pass only if all tests and subtests pass as written.

## Execution
Before testing, finalize this document and post its SHA-256. Verify the pinned file hashes. In the file directory on Ubuntu WSL2 x86_64 with Python 3.14.4, run: python3 -m unittest -v test_c29_histogram_draft
Preserve output, exit status, environment and hashes. Report failures; do not tune the rule or expected outcomes after results. A revision needs a new preregistration.

## Limits
This pilot does not test duplicate JSON keys, candidate or static gates, or engine replay. Independent review and native aarch64 reproduction remain necessary; no ARM host is identified.
A bounded result is not an exact match or proof of ARM behavior. Raw duplicate  keys must be rejected by the eventual caller before normalization.

## Artifact SHA-256 fingerprints
c29_histogram_draft.py: 4253F1F46FF2EFF0B44315140F36BAAF065AC3E6CFD6821917BFDAA709AFFB45
test_c29_histogram_draft.py: DB251343210C8913323C20FCD45EC127B5126094306EBC379D1B0BD72593B6DD