# Offline checks

These scripts read trusted local files. No browser, account, external upload, token, network call or shell execution is required. They do not install dependencies. Run in a reviewed skill folder with an isolated Python environment. For an approved temporary Python environment, one option is `uv run --no-project --with 'pypdf>=6,<8' python scripts/preflight.py /path/to/plan.json`. The package manager may need network access. Without a Python host or trustworthy input, use manual inspection and report **unverified** on anything you cannot inspect.

## Plan

Copy [the example](example.json) to `plan.json` beside the paper folders. Its identifiers are synthetic. Replace every value, including titles and proof anchors, with verified facts. Never use its values as deposit metadata. Use UTF-8 JSON. Use relative, visible, non-symlink paths. Keep account credentials outside the bundle.

- `providers` contains intended audit targets, not a grant of permission. Use a separate batch for differing scopes or keep a provider explicitly held in the human report. For arXiv/HAL without Zenodo, set `doi` and `doi_kind` null, `concept_doi` empty, `print_own_doi` false, and explain why in `doi_evidence`. Do not cite an unidentified companion.
- `retired_dois` lists superseded, withdrawn or wrongly copied identifiers prohibited in this release. This is a local exclusion list, never a deletion list. Intentional historical citations must be reviewed against the specific earlier PDF and described as such; resolve any conflict in the brief before proceeding.
- `action` is `first`, `audit` (existing evidence only), `correction` (same DOI), or `revision` (new version). For the last two include `previous_doi` and `change_note`. Include record and date evidence from an actual readback, not merely a typed number. New production Zenodo work uses the exact production `draft` identifier as a string and prints the reserved version DOI. For migrated or legacy drafts where the DOI and its record ID differ, stop and verify manually. Never change the DOI to satisfy a pattern.
- `references` is the complete set of bibliographic DOI strings, without prefixes like `doi:`. Include all works with DOIs and independently verify the others. `companions` is a list of other paper keys that this paper cites. An empty list is correct for a standalone paper. A printed self-DOI goes outside the references. The two printed companion references must be read against the approval ledger.
- `posted` and optional `revised` are ISO calendar dates. The English title block uses “First posted 2 January 2025” and, if applicable, “Revised 3 January 2025”. The scanner also accepts ISO and English month-first text. Verify the actual public date independently. `author` is the expected visible byline. `disclosure` holds the truthful approved wording, not a generic substring.
- `proof` gives repository without scheme, full commit, visible short text, slug, optional subdirectory (empty for repository root), actual Lean version and a distinctive verbatim excerpt of the coverage sentence. Non-Lean papers use `proof: null` plus a specific `proof_exemption` explaining the absence of a formal claim. Never use this to skip a Lean paper.
- Each `tex` is the release root TeX. `extras` maps each other permitted archive member name to its local path, e.g. `{"main.bbl":"alpha/main.bbl","fig/plot.pdf":"alpha/fig/plot.pdf"}`. Build the root from that actual extracted set. The local profile expects one tar.gz per paper, English date labels, UTF-8, readable PDF text, a final TeX engine log and an explicit allowlist. Use a sandbox for untrusted inputs; in-memory inspection is not a security boundary.

Run from this skill's root:

```sh
python scripts/preflight.py /work/plan.json
python scripts/proof_links.py /work/plan.json /clean/clone
python scripts/preflight.py /work/plan.json --freeze /work/review.json
python scripts/preflight.py /work/plan.json --verify /work/review.json
python scripts/receipts.py /work/plan.json /work/review.json /work/outcomes.json
```

The first two commands diagnose problems. Run the third only after the hand review. A freeze is created exclusively, never overwritten. The fourth rehashes both papers and the plan before any write. A changed input fails against the original. Do not regenerate a receipt to bypass the difference. Each new release needs new evidence. Do not put draft credentials, unpublished materials or protected metadata into Git.

See [the decision format](decision.md) after freezing and before final action. Use a new decision for each destination.

## Receipts

Each key needs one entry for each planned provider. Use the matching freeze digest, actual upload hashes, timestamps in UTC and evidence locators. Keep downloads and hosted preview paths relative to the outcomes file in a separate protected directory. An example shape for a paper with three destinations follows. Each placeholder must be replaced. The keys must match your plan. For two papers use two separate rows and real receipt IDs.

```json
{
  "release_sha256": "replace-with-report-value",
  "records": {
    "alpha": {
      "zenodo": {
        "id": "12345678", "state": "published", "version_doi": "10.5281/zenodo.12345678",
        "uploaded_sha256": "actual-hash", "download": "public/alpha.pdf",
        "observed_at": "2026-01-20T11:00:00Z", "evidence": "public record readback"
      },
      "hal": {
        "id": "hal-00000001v1", "state": "awaiting-moderation",
        "version_doi": "10.5281/zenodo.12345678", "uploaded_sha256": "actual-hash",
        "observed_at": "2026-01-20T11:12:00Z", "evidence": "private deposit receipt"
      },
      "arxiv": {
        "id": "submit/1234567", "state": "submitted", "source_sha256": "actual-archive-hash",
        "preview": "server/alpha.pdf", "preview_review": "compared every page and outgoing link",
        "observed_at": "2026-01-20T11:23:00Z", "evidence": "dashboard row with title and category"
      }
    }
  }
}
```

Allowed evidence states: Zenodo `published`; HAL `submitted`, `awaiting-moderation`, `changes-requested` or `public` (requires `download`); arXiv `submitted`, `on-hold`, `processing` or `announced` (requires `public_id`). Use `null` for a HAL `version_doi` where this is a documented no-DOI deposit. A public HAL file with differing bytes needs an explicit `cover_check` after actual manual inspection. Signed-in public visibility and all checksum claims still need independent evidence. No response, a draft, an editorial return or a missing evidence field cannot be treated as a completed public release. This comparison cannot authenticate a receipt. No second attempt on an unknown outcome.

## Limits

The code targets a conservative manuscript format. It cannot resolve DOI redirects, infer an unlisted missing work, prove that an ORCID belongs to an author, understand arbitrary TeX, perform an axiom audit, decide a license or judge typography. It handles simple inline bibliographies, literal DOI targets and ASCII theorem-index H2 slugs. Split the bibliography ledger out for Biber and other richer formats. TeX commands, font encodings and discretionary breaks can require rendered inspection. The local proof checker checks line existence and names, not proof meaning or the hosting site's anchor algorithm. Independently open live links. The checksums detect drift against trusted receipts, not malicious replacement of both the files and ledger. A green report cannot grant permission.
