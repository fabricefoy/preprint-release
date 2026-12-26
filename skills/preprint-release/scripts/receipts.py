#!/usr/bin/env python3
"""Compare local evidence to a frozen bundle. Never connects to a provider."""
import argparse
from pathlib import Path
import sys
import re

from preflight import check, digest, local, read, require


def reconcile(plan_path, lock, outcomes):
    outcomes = outcomes.resolve(strict=True)
    report = check(plan_path)
    require(read(lock) == report, "release changed since review")
    manifest, ledger = read(plan_path), read(outcomes)
    require(ledger["release_sha256"] == report["release_sha256"], "wrong bundle in evidence")
    root = outcomes.parent
    seen = set()
    messages = []
    for paper in manifest["papers"]:
        key = paper["key"]
        hashes = report["artifacts"][key]["sha256"]
        for target in manifest["providers"]:
            entry = ledger["records"][key][target]
            rid = entry["id"].strip()
            require(rid and (target, rid) not in seen, "missing or reused provider ID")
            seen.add((target, rid))
            state = entry["state"]
            label = f"{key} / {target} / {rid}"
            require(entry["observed_at"].strip() and entry["evidence"].strip(), label + ": no receipt")
            if target in ("zenodo", "hal"):
                require(entry["version_doi"] == paper["doi"], label + ": wrong DOI")
                if target == "zenodo":
                    require(paper["doi"].lower() == "10.5281/zenodo." + rid, label + ": wrong Zenodo ID")
                    require(state == "published", label + ": check authenticated drafts, do not resubmit")
                else:
                    require(re.fullmatch(r"hal-\d+v[1-9]\d*", rid), label + ": exact HAL ID required")
                    require(state in {"submitted", "awaiting-moderation", "public", "changes-requested"},
                            label + ": reconcile deposit state before retry")
                require(entry["uploaded_sha256"] == hashes["pdf"], label + ": wrong upload")
                if state in {"published", "public"}:
                    data = local(root, entry["download"])
                    if target == "hal" and digest(data) != hashes["pdf"]:
                        require(entry.get("cover_check", "").strip() and data.startswith(b"%PDF-"),
                                label + ": investigate different HAL file")
                        messages.append(label + ": transformed PDF, manual comparison only")
                    else:
                        require(digest(data) == hashes["pdf"], label + ": public PDF drift")
            else:
                require(entry["source_sha256"] == hashes["archive"], label + ": wrong source package")
                require(state in {"submitted", "processing", "on-hold", "announced"},
                        label + ": check signed-in status")
                require(local(root, entry["preview"]).startswith(b"%PDF-") and
                        entry["preview_review"].strip(), label + ": missing hosted preview evidence")
                if state == "announced":
                    require(entry["public_id"].strip() and "submit/" not in entry["public_id"],
                            label + ": temporary ID is not public")
            messages.append(label + " " + state)
    return messages


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("plan", "freeze", "receipts"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        for line in reconcile(args.plan.resolve(), args.freeze, args.receipts.resolve()):
            print(line)
    except Exception as err:
        print(f"BLOCKED: {err}", file=sys.stderr)
        sys.exit(1)
