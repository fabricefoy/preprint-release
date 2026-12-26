# Check authority and evidence for a frozen release

Use this after [the local freeze](local-checks.md) and [human review](signoff.md), just before a first deposit or scoped GitHub push. Files go in private storage. The decision is a record of real owner direction. Only the owner can supply that direction. A service response is never the authority. An empty checklist or an invented approval must stop the release.

```sh
python scripts/decision.py plan.json review.json decision.json zenodo publish
```

Allowed command endings are `zenodo publish`, `hal submit`, `arxiv submit` and `github push`. There is no publishing client here. The script rereads and rehashes the evidence. It cannot authenticate a signature or determine whether factual claims in the evidence are true. An independent operator must examine the underlying review.

## JSON fields

Create one JSON object per destination. Use UTF-8 and the following exact field names.

- Root fields: `authority`, `environment`, `expires`, `global_hold`, `holds`, `operation`, `operator`, `papers`, `pending_writes`, `release_sha256`, `target`, `unresolved`. Match the frozen release SHA-256, target and operation. Set the environment to `production` only for the real service. Cite the exact instruction and executor. Record an expiry with an explicit time zone, e.g. an actual approved UTC deadline ending in Z. Record any global hold as a Boolean and held services as an array. Outstanding issues and uncertain writes must each be empty arrays to proceed.
- The papers object maps **every** planned manuscript key to a row with `checks`, `selected_sha256`, `target_id`. Use the observed draft or deposit identifier for each work and the selected lowercase SHA-256 (arXiv source archive, otherwise PDF). For GitHub use the same full reviewed commit for all rows, verify every file blob and destination including the reviewed parent. Never invent a missing remote identifier.
- The checks object in each row maps each required check below to an object with `outcome`, `path`, `reviewer`, `sha256`. Record `pass` only for a completed review, identify the reviewer, and supply a relative nonempty evidence file path and its SHA-256. A review report can contain several checks if it names their evidence separately. Never store a token.

Common checks: `bibliography`, `identity`, `provenance`, `rebuild`, `statement_review`, `visual`.

For a Lean paper add `build_and_axioms`, `live_pins`, `proof_map`. For the chosen service add these checks:

- zenodo: `doi_readback`, `duplicate_search`, `rights`, `saved_draft`
- hal: `hal_form`, `my_deposits`, `rights`, `zenodo_match`
- arxiv: `dashboard`, `license_and_category`, `rendered_metadata`, `server_preview`
- github: `expected_parent`, `git_scope`, `public_identity`

For a documented HAL deposit without a DOI replace `zenodo_match` with `no_doi_basis`. A HAL receipt includes the exact Zenodo version DOI whenever one exists. An earlier upload authorization cannot release an arXiv preview hold.

This first-release check deliberately stops on audit mode or a provider correction or revision. Run the separate [decision procedure](decision-record.md) for these. For a correction, identify the exact existing object and authorized type of correction, preserve the original, compare the delta and record the provider rule and readback. Never choose a new edition merely to get through a gate. Timeouts require reconciliation before another operation. The operator records each receipt and marks the authorization spent to prevent replay.
