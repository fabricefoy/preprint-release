# Manuscript preflight

Use one signed-off base directory per release. Include the project’s instructions in each handoff, even in scratch worktrees. Determine whether a paper is an original, a revision, a split, a companion or a replacement. Explain overlap, title changes and which results are retained or new. Do not edit mathematical meaning to satisfy style checks.

## First page, prose and back matter

- Check the printed title, accents, author order, email, ORCID, affiliations and PDF properties against author-approved metadata. Preserve actual affiliations. A login address alone does not establish an institutional affiliation.
- Print First posted and, when applicable, Revised under the author before the abstract. Use the first public PDF associated with this work, counting the predecessor of a genuine revision. For new work use the approved release date and confirm it immediately against the actual public event in UTC. If the day changes, stop and rebuild before publication. Check both source and PDF history and the public push/deposit receipt. Commit author time, filesystem modification time and a split sibling's birth date are insufficient. Preserve the original date when an article is retitled. Distinguish original date from latest posting in the record.
- State the main advance with the hypotheses and any negative or partial answer. Check the original source, year, page and question number, and disclose prior resolutions. Separate sharper hypotheses from priority. Check title, abstract and conclusion against the final numbered results; render the deposit abstract independently.
- In the introduction after the main statements, use one short **Formal verification** paragraph. Keep a reviewed existing location unless the author requests moving it. Do not put long implementation details in the introduction. Follow the approved house style for references and disclosure. Suggested wording only when true: “AI tools assisted with proof review, Lean formalization, and manuscript editing. I take responsibility for the paper.” Preserve the actual extent of assistance, including drafting or idea generation where material. Obtain accurate disclosure from the author and follow the provider or journal's requirements. A shorter disclosure cannot conceal a contribution.

## Mathematical correspondence

Use a theorem table for each paper separately. Include every theorem, lemma, proposition, corollary, limit, quantitative assertion and load-bearing unnumbered claim. Map each to exact definitions, namespace, source line and statement. Check domain, regularity, order of quantifiers, uniformity of constants, minimizers, endpoint cases, reused witnesses, scaling and whether conclusions are strict. Check any translation between models and the complete statement. A scalar implication with an added geometric hypothesis does not discharge that hypothesis. A CI badge alone says nothing about theorem coverage.

1. Check the exact detached snapshot and all separate Lake projects and imports. Read `lean-toolchain`, resolved dependencies, Lake targets and exports. Verify the project's build instructions using clean project outputs. Keep projects with overlapping module names separate. Run the actual required targets plus any extra files outside defaults. Record exact commands, toolchains, SHA, environment, exit status and final logs. Caches of verified dependencies are different from stale project binaries.
2. Inspect every public declaration with `#check` or `#print` in the correct environment and run `#print axioms` on the exported results. Check the full transitive dependency evidence, the agreed standard allowlist (often `propext`, `Classical.choice` and `Quot.sound`), project axioms, unfilled proofs, local controls and exceptions. A grep for `sorry` is only a triage check. Stop on an unexpected axiom or extra condition. Store source hashes, coverage table, reviewer and audit logs.
3. Require independent review of meaning and exact theorem correspondence. Keep language edits separate. Re-map numbers and recheck any changed theorem. State partial coverage literally. “End to end” is reserved for proved claims from the stated assumptions through the final advertised consequences, in the specified model. Bibliography, external sources, editorial statements and unrelated optional proofs have separate evidence.
4. Pin a proof and index commit P **before** typesetting it into a later paper commit. Resolve the visible abbreviation uniquely in the full repository. Do not pin a manuscript to the future hash that would depend on its own bytes. Check the tree at P rather than assuming the latest branch contains the same declarations.

## Printed proof paragraph

Follow the short Bowditch style. Replace each token below from the statement ledger. The same full 40-character hash is used three times. The printed hash is a unique prefix of at least seven characters; prefer twelve. Do not leave the heading, statement of scope, index, repository or hash to a README, PDF properties or arXiv comments.

```tex
\paragraph{Formal verification.}
Lean~VERSION verifies RESULTS under HYPOTHESES.
ONE-SENTENCE-CONCRETE-RESULT.
See the \href{https://github.com/OWNER/REPO/blob/SHA/THEOREM-LEAN-INDEX.md#ANCHOR}{\underline{theorem-to-Lean index}}.
The proofs and build instructions are at
\href{https://github.com/OWNER/REPO/tree/SHA}{\texttt{github.com/OWNER/REPO}},
commit \href{https://github.com/OWNER/REPO/commit/SHA}{\texttt{SHORT}}.
```

Adapt the repository and source directory. Escape the fragment marker as needed by the actual TeX environment. Inspect the **resulting** URL for a real `#`. Include separate replay links for nested projects. In the public rendered index open the specific section by fragment, check every relative link, axiom log and line in that revision, verify declaration names and statement hypotheses, and build from that exact tree. A 200 response for the index without the right heading fails. Check short hash, readable address, tree and index both printed and clicked on each actual provider PDF.

## Reference audit

Resolve every source by its publisher, author manuscript, arXiv abstract, DOI registry or primary question page. Match author initials and diacritics, title, year, venue, volume, issue where needed, pages/article number, version, DOI, cited theorem and page. Validate every locator in the actual file. A metadata check cannot establish that a cited theorem says what the author needs. If a publisher blocks access use a verified author copy and label what remains unverified. Check duplicates, unused entries, reference order and text-to-bibliography mapping. Never expose local paths, placeholder “GitHub PDF”, vague “companion manuscript” or a naked note instead of a formal entry.

Use a consistent bibliography style. For example:

```tex
\bibitem{companion}
A.~B. Author, \emph{Title of the companion paper},
preprint, Zenodo, YEAR. \href{https://doi.org/EXACT-DOI}{doi:EXACT-DOI}.
```

Each own preprint with a DOI gets the exact version DOI in print and as a link. Include locator in the sentence using it. Use a clear historical note when a deposit covers an older file; never say “This version is archived at …” for a changed file. A proof tree or project URL complements a scholarly reference. Recheck the DOI in draft descriptions, GitHub, HAL and other forms. Provider-assigned metadata can silently restore an earlier abstract or citation.

## Final human review

Build without shell escape in a clean directory from the exact source archive. Inspect final engine log for undefined citations, references, font substitution, overflow, clipping, rerun requests and diagnostic failures. Compare every rendered page against the approved manuscript, especially title dates, mathematical signs and page breaks, theorem numbers, line breaks inside DOIs, figures, tables, acknowledgements, disclosure and references. Verify each linked destination and compare with the approved rendered PDF. Check all generated provider previews separately. Store only sanitized evidence.
