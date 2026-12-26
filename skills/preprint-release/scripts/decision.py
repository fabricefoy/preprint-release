#!/usr/bin/env python3
"""Check a private decision log against frozen files. No execution capability."""
import argparse
from pathlib import Path
import re
import sys
from datetime import datetime, timezone
from preflight import check, read, require, local, digest

REVIEWS = {"identity", "bibliography", "statement_review", "visual", "provenance", "rebuild"}
SPECIFIC = {
    "zenodo": {"duplicate_search", "saved_draft", "doi_readback", "rights"},
    "hal": {"my_deposits", "zenodo_match", "hal_form", "rights"},
    "arxiv": {"dashboard", "license_and_category", "server_preview", "rendered_metadata"},
    "github": {"git_scope", "public_identity", "expected_parent"},
}


def decision(plan_path, lock_path, review_path, provider, operation):
    report = check(plan_path)
    require(report == read(lock_path), "freeze mismatch; inspect changes and re-review")
    plan = read(plan_path)
    note = read(review_path)
    require(provider in plan["providers"] or provider == "github", "unplanned destination")
    require(note["release_sha256"] == report["release_sha256"], "different release")
    require(provider not in note["holds"] and not note["global_hold"], "submission held")
    require(note["target"] == provider and note["operation"] == operation, "wrong destination or action")
    require(note["environment"] == "production", "wrong environment")
    require(note["authority"].strip() and note["operator"].strip(), "missing owner direction or executor")
    require(note["unresolved"] == [] and note["pending_writes"] == [], "unresolved issue or uncertain write")
    require(operation == {"hal":"submit", "arxiv":"submit", "zenodo":"publish", "github":"push"}[provider],
            "out of scope action")
    expires = datetime.fromisoformat(note["expires"].replace("Z", "+00:00"))
    now = datetime.now(timezone.utc)
    require(expires.tzinfo and expires > now, "expired decision")
    require(set(note["papers"]) == set(report["artifacts"]), "partial or extra authority set")
    seen = set()
    for doc in plan["papers"]:
        key = doc["key"]
        row = note["papers"][key]
        require(doc["action"] != "audit", key + ": read-only audit")
        if provider != "github":
            require(doc["action"] == "first", key + ": use separate correction/revision review")
        draft = row["target_id"].strip()
        require(draft and (provider == "github" or draft not in seen), "missing or reused target")
        seen.add(draft)
        if provider == "zenodo":
            require(draft == doc["draft"], key + ": draft mismatch")
        if provider == "github":
            require(re.fullmatch("[0-9a-f]{40}", draft) and len(seen) == 1, "need one reviewed commit")
        kind = "archive" if provider == "arxiv" else "pdf"
        expected = report["artifacts"][key]["sha256"][kind]
        require(row["selected_sha256"] == expected, key + ": provider choice drift")
        provider_checks = set(SPECIFIC[provider])
        if provider == "hal" and doc["doi"] is None:
            provider_checks = (provider_checks - {"zenodo_match"}) | {"no_doi_basis"}
        needed = REVIEWS | provider_checks
        if doc["proof"]:
            needed |= {"proof_map", "build_and_axioms", "live_pins"}
        evidence = row["checks"]
        for gate in sorted(needed):
            item = evidence[gate]
            require(item["outcome"] == "pass" and item["reviewer"].strip(), f"{key}: {gate} incomplete")
            data = local(review_path.parent, item["path"])
            require(data.strip() and item["sha256"] == digest(data), f"{key}: {gate} evidence mismatch")
    return f"{provider} {operation}: evidence consistent for {len(plan['papers'])} item(s). Independently confirm authority."


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("plan", "freeze", "decision"):
        parser.add_argument(name, type=Path)
    parser.add_argument("provider", choices=sorted(SPECIFIC))
    parser.add_argument("operation", choices=["submit", "publish", "push"])
    args = parser.parse_args()
    try:
        print(decision(args.plan.resolve(), args.freeze, args.decision.resolve(), args.provider, args.operation))
    except Exception as exc:
        print("BLOCKED:", exc, file=sys.stderr)
        sys.exit(1)
