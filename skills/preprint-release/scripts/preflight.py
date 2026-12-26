#!/usr/bin/env python3
"""Local checks only. No network client, upload, deletion or manuscript execution."""
import argparse
from datetime import date
from hashlib import sha256
import io
import json
from pathlib import Path, PurePosixPath
import re
import sys
import tarfile
import unicodedata

from pypdf import PdfReader

DOI = re.compile(r"10\.\d{4,9}/[-._;()/:A-Z0-9]+", re.I)
PIN = re.compile(r"[0-9a-f]{40}")
PROVIDERS = {"zenodo", "hal", "arxiv"}
LIMIT = 50 * 1024**2  # conservative local arXiv review threshold, not a server guarantee


def digest(data):
    return sha256(data).hexdigest()


def flat(value):
    return "".join(unicodedata.normalize("NFKC", value).split()).casefold()


def dois(value):
    return {item.rstrip(".,;)").lower() for item in DOI.findall(value)}


def pairs(items):
    d = dict(items)
    if len(d) != len(items):
        raise ValueError("duplicate JSON key")
    return d


def read(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def relative(name):
    path = PurePosixPath(name)
    require(bool(path.parts) and not path.is_absolute() and ".." not in path.parts
            and str(path) == name and "\\" not in name and not any(
                part.startswith(".") for part in path.parts), f"unsafe path: {name!r}")
    return path


def local(root, name):
    child = root / relative(name)
    require(child.is_file() and child.resolve().is_relative_to(root)
            and not child.is_symlink(), f"missing or linked file: {name}")
    return child.read_bytes()


def archive(data, main, tex, extras):
    expected = {main: tex, **extras}
    require(main not in extras and "/" not in main and main.endswith(".tex"),
            "top-level .tex must be unique and at root")
    seen = set()
    total = 0
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as package:
        for member in package:
            name = str(relative(member.name))
            if member.isdir():
                continue
            require(member.isfile() and name not in seen and name in expected,
                    f"duplicate, unlisted or special archive member: {name}")
            total += member.size
            require(total <= LIMIT, "archive exceeds local 50 MiB review threshold")
            require(Path(name).suffix.lower() in {
                ".tex", ".cls", ".sty", ".bbl", ".bib", ".bst", ".def", ".cfg", ".tikz",
                ".png", ".jpg", ".jpeg", ".pdf", ".eps", ".txt", ".csv", ".dat", ".clo"
            }, f"review unrecognized source type: {name}")
            require(package.extractfile(member).read() == expected[name], f"stale archive: {name}")
            seen.add(name)
    require(seen == set(expected), "archive missing: " + str(sorted(set(expected) - seen)))
    return total


def proof_info(proof, source, pages, links):
    sha = proof["commit"]
    repo = proof["repository"]
    require(PIN.fullmatch(sha) and re.fullmatch(
        r"github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo), "invalid proof commit or host")
    short = proof["printed"]
    require(7 <= len(short) <= 40 and sha.startswith(short), "printed proof pin mismatch")
    anchor = proof["anchor"]
    require(re.fullmatch("[a-z0-9-]+", anchor) and proof["scope"].strip(), "index/scope missing")
    tree = "/" + str(relative(proof["tree"])) if proof["tree"] else ""
    base = "https://" + repo
    targets = [base + "/blob/" + sha + "/THEOREM-LEAN-INDEX.md#" + anchor,
               base + "/tree/" + sha + tree, base + "/commit/" + sha]
    for url in targets:
        require(url in links and url in source.replace(r"\#", "#"), "missing source/PDF link " + url)
    for uri in links:
        if uri.startswith(base + "/") and ("/tree/" in uri or "/commit/" in uri
                                          or "/THEOREM-LEAN-INDEX.md" in uri):
            require("/" + sha in uri and re.match(
                re.escape(base) + "/(?:blob|tree|commit)/" + sha + r"(/|$)", uri),
                "mixed or floating proof URL: " + uri)
    for n, pg in enumerate(pages, 1):
        if all(flat(t) in flat(pg) for t in ("Formal verification", repo, short,
               "theorem-to-Lean index", proof["lean"], proof["scope"])):
            return n
    raise ValueError("formal verification, exact scope, version, printed repository and hash must share a page")


def review(paper, root, planned, obsolete):
    key = paper["key"]
    pdf = local(root, paper["pdf"])
    tex = local(root, paper["tex"])
    source = tex.decode("utf-8")
    require(paper["pdf"].endswith(".pdf") and pdf.startswith(b"%PDF-"), "not a PDF")
    parsed = PdfReader(io.BytesIO(pdf), strict=True)
    require(not parsed.is_encrypted and len(parsed.pages), "unreadable PDF")
    pages = [pg.extract_text() for pg in parsed.pages]
    rendered = "\n".join(pages)
    links = set()
    for page in parsed.pages:
        for annotation in page.get("/Annots", []).get_object() if "/Annots" in page else []:
            action = annotation.get_object().get("/A")
            if action:
                uri = action.get_object().get("/URI")
                if uri:
                    links.add(str(uri))
    for label in ("title", "author", "disclosure"):
        require(paper[label].strip() and flat(paper[label]) in flat(rendered if label == "disclosure"
                                                                    else pages[0]), "missing visible " + label)
    for label in ["posted", "revised"]:
        if label == "revised" and paper[label] is None:
            continue
        when = date.fromisoformat(paper[label])
        prefix = "firstposted" if label == "posted" else "revised"
        require(when <= date.today() and (label == "posted" or when >= date.fromisoformat(paper["posted"])),
                "check date provenance/order: " + label)
        for stamp in (when.isoformat(), f"{when.day} {when:%B %Y}", f"{when:%B} {when.day}, {when.year}"):
            if prefix + flat(stamp) in flat(pages[0]).replace(":", ""):
                break
        else:
            raise ValueError("missing visible first-page date: " + label)
    require(not re.search(r"\b(TODO|FIXME|TBD|XXXX|working note|insert DOI|citation needed)\b|"
                          r"\?\?|10\.5281/zenodo\.(?:0+|X+)\b", source + "\n" + rendered, re.I),
            "unfinished marker or unresolved reference")
    raw_log = local(root, paper["log"])
    log = raw_log.decode(errors="replace")
    require("Output written on" in log and Path(paper["pdf"]).name in log and not re.search(
        r"(^!|undefined (?:references|citations)|(?:reference|citation).*undefined|"
        r"overfull \\[hv]box|multiply defined|rerun to get|please .?re.?run|latex error|fatal error)",
        log, re.I | re.M), "build log is incomplete or dirty")
    all_dois = {d.lower() for d in paper["references"]}
    require(len(all_dois) == len(paper["references"]) and all(DOI.fullmatch(d) for d in all_dois),
            "duplicate or malformed DOI in reference list")
    input_dois = dois(source)
    annotations = set()
    for uri in links:
        if uri.lower().startswith("https://doi.org/"):
            annotations.add(uri[len("https://doi.org/"):].lower())
    require(not obsolete.intersection(input_dois | annotations | dois("".join(rendered.split()))),
            "obsolete DOI present")
    for companion in paper["companions"]:
        require(companion != key and companion in planned, "unknown or self companion")
        require(planned[companion] and planned[companion] in all_dois, f"missing companion DOI for {companion}")
    own = planned[key]
    expected = set(all_dois)
    require(own not in expected, "self-reference in bibliography")
    if paper["print_own_doi"] and own:
        require(own in "".join(pages[0].split()).lower(), "own DOI missing from first page")
        expected.add(own)
    require({d for d in planned.values() if d and d in expected and d != own} ==
            {planned[n] for n in paper["companions"]}, "cross-reference not declared as companion")
    require(expected == input_dois == annotations, "DOI mismatch between plan, TeX and clickable PDF links")
    for doi in expected:
        require(doi in "".join(rendered.split()).lower(), "DOI not readable in PDF: " + doi)
    require("github.com/" not in source.split(r"\begin{thebibliography}")[-1].split(
        r"\end{thebibliography}")[0] or r"\begin{thebibliography}" not in source,
        "inspect GitHub bibliography link; replace companion placeholders with exact DOIs")
    if r"\begin{thebibliography}" in source:
        items = re.findall(r"\\bibitem(?:\[[^]]*\])?\{([^}]+)\}", source)
        cites = {k.strip() for block in re.findall(r"\\cite\w*(?:\[[^]]*\])*\{([^}]+)\}", source)
                 for k in block.split(",")}
        require(len(items) == len(set(items)) and set(items) == cites, "missing, duplicate or unused bibitem")
    elif not paper["extras"] and all_dois:
        raise ValueError("no bibliography found; supply all reviewed input files")
    pp = proof_info(paper["proof"], source, pages, links) if paper["proof"] else None
    if pp is None:
        require(paper["proof"] is None and paper["proof_exemption"].strip() and
                not re.search(r"\bLean(?:\s*4)?\b", rendered), "missing Lean scope or non-Lean rationale")
    parts = {n: local(root, path) for n, path in paper["extras"].items()}
    package = local(root, paper["archive"])
    size = archive(package, Path(paper["tex"]).name, tex, parts)
    return {"pages": len(pages), "proof_page": pp, "source_bytes": size,
            "sha256": {k: digest(v) for k,v in {"pdf":pdf, "tex":tex, "log":raw_log,
                                                 "archive":package, **{"input:"+n:x for n,x in parts.items()}}.items()}}


def check(path):
    path = path.resolve(strict=True)
    plan = read(path)
    docs = plan["papers"]
    require(plan["schema"] == 1 and docs and isinstance(docs, list), "need schema 1 and papers")
    assigned = {}
    providers = plan["providers"]
    require(providers and set(providers) <= PROVIDERS and len(set(providers)) == len(providers),
            "unknown or duplicate provider")
    stale = {s.lower() for s in plan["retired_dois"]}
    drafts = set()
    concepts = {row["concept_doi"].casefold() for row in docs if row["concept_doi"]}
    require(all(DOI.fullmatch(d) for d in stale | concepts), "invalid family or retired DOI")
    require(len(concepts) == sum(bool(d["concept_doi"]) for d in docs), "two papers in one concept")
    for doc in docs:
        require(not any("EXAMPLE ONLY" in doc[field].upper() for field in ("doi_evidence", "date_evidence")),
                "example evidence is not a reservation or posting receipt")
        require(len(set(doc["companions"])) == len(doc["companions"]), "duplicate companion")
        require(isinstance(doc["references"], list) and isinstance(doc["companions"], list)
                and isinstance(doc["print_own_doi"], bool), "invalid DOI plan types")
        k = doc["key"]
        require(re.fullmatch("[a-z][a-z0-9-]*", k) and k not in assigned, "invalid or duplicate paper key")
        kind = doc["action"]
        require(kind in {"first", "correction", "revision", "audit"}, "unrecognized action")
        if doc["doi"] is None:
            require("zenodo" not in providers and kind in {"first", "audit"} and
                    doc["print_own_doi"] is False and doc["doi_kind"] is None and
                    not doc["concept_doi"] and doc["doi_evidence"].strip() and doc["date_evidence"].strip(),
                    f"{k}: document DOI-free route or provide a version DOI")
            assigned[k] = None
            continue
        require(doc["doi_kind"] == "version", f"{k}: exact version DOI required")
        doi = doc["doi"].lower()
        require(DOI.fullmatch(doi) and doi not in stale | concepts and doi not in assigned.values(),
                f"{k}: invalid, retired or duplicate DOI")
        require(doi != doc["concept_doi"].lower(), f"{k}: concept DOI in version slot")
        if doi.startswith("10.5281/zenodo."):
            require(re.fullmatch(r"10\.5281/zenodo\.[1-9]\d+", doi), f"{k}: invalid Zenodo identifier")
        require(doc["doi_evidence"].strip() and doc["date_evidence"].strip(), f"{k}: missing provenance")
        if kind in {"first", "revision"} and "zenodo" in providers:
            draft = doc["draft"]
            require(re.fullmatch(r"[1-9]\d*", draft) and draft not in drafts and
                    doi == "10.5281/zenodo." + draft, f"{k}: verify Zenodo reservation in production draft")
            drafts.add(draft)
            require(doc["print_own_doi"] is True, f"{k}: print reserved version DOI")
        if kind in {"correction", "revision"}:
            require(doc["change_note"].strip() and doc["previous_doi"] and
                    DOI.fullmatch(doc["previous_doi"]), f"{k}: missing prior record or change note")
            require((doc["previous_doi"].lower() == doi) == (kind == "correction"),
                    f"{k}: in-place correction keeps DOI; revision must have distinct DOI")
        require(isinstance(doc["print_own_doi"], bool) and isinstance(doc["companions"], list)
                and isinstance(doc["references"], list), "check plan types")
        assigned[k] = doi
    results = {}
    for doc in docs:
        try:
            results[doc["key"]] = review(doc, path.parent, assigned, stale | concepts)
        except Exception as exc:
            raise ValueError(doc["key"] + ": " + str(exc)) from exc
    data = {"release": plan, "artifacts": results}
    token = digest(json.dumps(data, sort_keys=True, ensure_ascii=False).encode())
    return {"release_sha256": token, "artifacts": results, "state": "local_checks_only"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--freeze", type=Path, help="create a new local receipt, never overwrite")
    options.add_argument("--verify", type=Path, help="compare a previous receipt before acting")
    args = parser.parse_args()
    try:
        result = check(args.plan.resolve(strict=True))
        if args.verify:
            require(read(args.verify) == result, "release changed; invalidate previews and approval")
        report = json.dumps(result, indent=2, sort_keys=True)
        if args.freeze:
            with args.freeze.open("x", encoding="utf-8") as stream:
                stream.write(report + "\n")
        print(report)
    except Exception as exc:
        print(f"BLOCKED: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
