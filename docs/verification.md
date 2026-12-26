# Release checks and limits

## Local replay with two public papers

I replayed an audit on the two corrected companion manuscripts in a private staging directory. This was a read-only release rehearsal. It created no new version or external draft. The old identifiers were explicitly excluded. The manuscripts were treated as existing records, never as two new drafts. Each references the exact current companion DOI.

| Work | PDF pages | Printed formal verification page | Pinned declaration links resolved |
| --- | ---: | ---: | ---: |
| [Geodesic interpolation depth and stability of convex hulls](https://doi.org/10.5281/zenodo.25654042) | 23 | 2 | [45](https://github.com/fabricefoy/math/blob/fc07053afdf6cd3decdc011793a7e73ba7faafb2/THEOREM-LEAN-INDEX.md#geodesic-interpolation-depth-and-stability-of-convex-hulls) |
| [Supercubic lower bounds for geodesic interpolation with arbitrary reuse](https://doi.org/10.5281/zenodo.25653929) | 31 | 3 | [34](https://github.com/fabricefoy/math/blob/fc07053afdf6cd3decdc011793a7e73ba7faafb2/THEOREM-LEAN-INDEX.md#supercubic-lower-bounds-for-geodesic-interpolation-with-arbitrary-reuse) |

Both source archives were rebuilt in clean directories with shell escape disabled and a fixed timestamp. The rebuilds reproduced the approved PDFs byte for byte. I checked visible text, DOI targets, the visible proof paragraph and all three proof destinations per paper. The local Git check used the actual frozen commit, index section and source line content. A separate freeze and recheck succeeded with unchanged inputs.

Resolving a link cannot establish that an informal statement has the same hypotheses as a Lean theorem. This exercise did not rerun every Lean proof or conduct a new independent mathematical review. The review still requires evidence for the build, axioms, correspondence and actual hosted preview as applicable. The two historical records are a test of the audit path. They are not evidence of DOI reservation before their original publication.

## Reproducible offline tests

[The tests](../tests/test_release.py) use synthetic papers with real TeX compilations, isolated temporary directories and private mock evidence. Run them from the checkout using the [setup instructions](../README.md). The suite covers a valid pair, changing the files after review, a partial pair, a missing or retired identifier, a concept DOI in a bibliography, a new edition proposed for a cosmetic fix, missing dates or an incorrect byline, broken pins, unsafe archive entries, stale warnings, receipt mismatches, an expired decision, a hold, an uncertain write and changed evidence. No passwords, real submission, sandbox upload, provider credentials or private manuscripts are required.

The checks exercised Python 3.12.2, pypdf 7.4.2, Git, pdfLaTeX and latexmk. The archive builder checks every member against the skill source and rejects unresolved relative links inside the skill. The two distributables have [separate hashes](../dist/SHA256SUMS). The Claude plugin manifest and the Codex skill passed their local format validators. The optional centralized Claude plugin directory has separate submission criteria, including a license. This package uses direct personal installation.

I tested installation on macOS. Codex initially skipped a symlink. After extracting the ZIP into the actual user skills directory, the Codex application server listed the enabled skill. Claude Desktop acknowledged the personal ZIP import and displayed the installed skill with a new-session notice. The Claude Code user directory received the same skill files. No chat prompt was used to authorize an upload or prove a deposit.

## Client and service boundaries

A client can read the instructions without having Python, a compiler, a browser or a signed-in account. Installation verifies discovery. It does not exercise a production deposit. The service checklists require fresh readback each time. User authority, truthful declarations, mathematical judgment and host-specific preview comparison remain separate from automated file checks. The evidence checker does not intercept another agent's mouse or a human using a website.
