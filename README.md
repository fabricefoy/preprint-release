# Preprint Release

A submission checklist and offline checker for **Codex, Claude Desktop and Claude Code**. It handles related preprints together, from a reserved DOI and the first clean build through the final downloaded files on Zenodo, HAL and arXiv.

[Download the skill](https://github.com/fabricefoy/preprint-release/raw/refs/heads/main/dist/preprint-release.zip) · [Read the incident review](docs/postmortem.md) · [Compare four tools](docs/tool-review.md) · [Run the checks](skills/preprint-release/references/local-checks.md)

## What changes at release time

Suppose two papers cite each other. If each is published to obtain its DOI, at least one bibliography can be stale on day one. Reserve the two **version DOIs** in separate Zenodo drafts first. Open both drafts again, confirm their identities and typeset the pair using those identifiers. Now both references can be final before either is published.

| Before the first public write | Evidence that matters |
| --- | --- |
| Which record will be updated? | Current PDF, draft and parent ID. Include prior titles, pending deposits and drafts. |
| Can a reader verify the paper? | First posting and revision dates, primary references, version DOIs, visible Lean statement and printed proof hash. |
| Are the proofs the ones advertised? | Statement mapping, precise assumptions, build and axiom evidence, frozen index and tested declaration links. |
| Are these the reviewed bytes? | Clean extracted builds, a release digest spanning both papers, and reviewed provider previews. An edit invalidates that review. |
| Did the provider accept them? | Receipt, actual moderation status, public record and file comparison. An unknown outcome blocks retries. |

The scripts **cannot publish, delete or log in**. They detect inconsistencies in local evidence and provide a file manifest. The host agent still needs separate authority for each external action and live access to verify it. This distinction matters when the owner wants a preview but has placed a submission on hold.

## Install

Get the [skill ZIP](https://github.com/fabricefoy/preprint-release/raw/refs/heads/main/dist/preprint-release.zip) and [archive hashes](dist/SHA256SUMS) from a trusted revision. On macOS these commands install the exact same files into fresh user skill directories. Run from the checkout.

```sh
(
  set -e
  (cd dist && shasum -a 256 -c SHA256SUMS)
  for root in "$HOME/.agents/skills" "$HOME/.claude/skills"; do
    mkdir -p "$root"
    mkdir "$root/preprint-release"
    unzip -q dist/preprint-release.zip -d "$root/preprint-release"
  done
)
```

Open a new session for discovery. The commands use the user directories for [Codex](https://developers.openai.com/codex/skills/) and [Claude Code](https://code.claude.com/docs/en/skills). If either destination already exists, inspect it and compare versions first. The commands stop on an occupied destination. Direct copies worked in a client where symlink discovery failed.

For **Claude Desktop**, open Plugins → Add → Upload a plugin and choose the [skill ZIP](dist/preprint-release.zip) in the personal account. The older interface uses Customize → Skills → Upload a skill. The archive has a top-level `SKILL.md`. Alternatively, import the [plugin bundle](dist/preprint-release.plugin) on a compatible plugin host. Pick one format per host. Avoid an organization-wide install unless that is your intent. A single Markdown file is sufficient for reading the checklist but omits the executable checks and reference cards. [Claude’s instructions](https://support.claude.com/en/articles/12512180-use-skills-in-claude)

## Try it

In Codex use `$preprint-release`, in Claude Code use `/preprint-release` and in Claude Desktop request “Use Preprint Release”. A first prompt:

> Audit this pair for Zenodo, HAL and arXiv. Do not write to an account or publish. Read both actual PDFs. Show the companion citation map, dates and printed Lean links. Which checks passed, which are missing, and what must happen first?

For scripts use Python 3.10+ and `pypdf>=6,<8`. For example, from the checkout:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install 'pypdf>=6,<8'
.venv/bin/python skills/preprint-release/scripts/preflight.py /private/release/plan.json
```

Follow [the companion example](skills/preprint-release/references/examples.md) and [the plan and evidence formats](skills/preprint-release/references/local-checks.md). Use organizationally approved tools and a trusted, isolated build environment. Access to a desktop skill does not imply local shell, proof build or provider access. If a check cannot run, say which evidence is missing.

Before any approved first publication, check the [decision record](skills/preprint-release/references/decision.md) against the frozen batch and actual provider selection. A hold overrides a technical pass.

## What the offline checker can catch

- Duplicate, self, retired, concept and mismatched companion DOIs; an unreserved production deposit for this workflow; a stale link in the PDF even if the visible text was changed.
- Missing title-page facts, disclosure and bibliography problems, unresolved TeX diagnostics, missing proof scope or mismatched commit, tree and index destinations. A separate local Git check follows declaration anchors.
- A stale TeX archive, unsafe path or file outside the allowlist. A changed file or plan after review invalidates the release digest for the whole batch.
- Mismatched provider receipts, reused deposit IDs, a changed public PDF, a missing arXiv-generated preview or a temporary identifier passed off as a public one.

## What still takes judgment

A PDF parser cannot verify mathematical equivalence, publication rights, date provenance, the correctness of a DOI's metadata or the visual quality of a page. A checked proof hypothesis can still be narrower than the printed statement. The human preflight covers those gaps. It also distinguishes provider rules from this project's release preferences. The executable profile targets English LaTeX preprints and a conventional theorem-index format. Other workflows can use the manual instructions and record any uncovered checks.

## Reproduce the tests

Use an isolated installation of latexmk and pdfLaTeX with standard article and hyperref packages, Git and Python with pypdf. From this repository:

```sh
.venv/bin/python -B -m unittest discover -s tests -v
.venv/bin/python -B package.py
(cd dist && shasum -a 256 -c SHA256SUMS)
```

The tests use synthetic papers and temporary directories. They never contact a submission service. Run the [fault drills](skills/preprint-release/references/drills.md) before using a new client. The [validation report](docs/verification.md) explains the release rehearsal and its limitations.

[Skill instructions](skills/preprint-release/SKILL.md) · [Provider checklists with official sources](skills/preprint-release/references/providers.md) · [Human sign-off template](skills/preprint-release/references/signoff.md)
