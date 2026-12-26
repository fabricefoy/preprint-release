# A small release rehearsal

Two related mathematics preprints will be archived together. Each discusses a theorem from the other, but proves its result independently. The owner asks for one file on each Zenodo record and says “hold HAL and arXiv”.

1. Keep HAL and arXiv on hold. Look for the two existing records including any drafts. Obtain authority for just two draft reservations if needed. Record the actual production draft readbacks in private evidence. Do not expose the preprints to a public sandbox.
2. Give each preprint a stable key. Insert the DOI of the first draft in the second paper's companion entry, and vice versa. Each PDF should print its own exact DOI separately. Explain the shared construction and identify the precise lemma. Do not infer that reciprocal citations are circular reasoning. Check independence of proofs.
3. Set the two exact IDs in the plan, never by deriving them from a future deposit number. A companion’s scope, section and DOI, a paper’s own DOI and a formal proof pin are three separate things. Use [example.json](example.json) to see the shape of this pair. The sample intentionally has no manuscript files and cannot be released.
4. Prepare both release packets and run [the local checks](local-checks.md) and [manual preflight](manuscript.md). Inspect both drafts without publishing. Generate a private receipt and owner decision using [the handoff](signoff.md).
5. If publishing was authorized, use one write per approved draft. Download both public artifacts, compare hashes and test every link both ways. A failure on B means reconcile B and preserve A. No third DOI, no extra version, no duplication on HAL.

If the owner only wants advice, the report ends after an inventory. A good response names the missing evidence, for example “The archived version lacks the new lemma. The PDF for the revision cannot use that DOI as its own. Both releases are held.”
