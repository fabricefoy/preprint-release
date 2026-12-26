#!/usr/bin/env python3
"""Resolve proof pins against a local Git object database without checking out files."""
import argparse
from functools import lru_cache
from pathlib import Path
import re
import subprocess
import sys

from preflight import PIN, read, relative, require


def audit(doc, checkout):
    proof = doc["proof"]
    if proof is None:
        return
    pin = proof["commit"]
    require(PIN.fullmatch(pin) and pin.startswith(proof["printed"])
            and len(proof["printed"]) >= 7, "invalid or stale hash")

    def git(*args):
        return subprocess.check_output(["git", "--no-replace-objects", "-C", str(checkout), *args],
                                       stderr=subprocess.PIPE).decode("utf-8")

    @lru_cache(maxsize=None)
    def blob(filename):
        return git("show", pin + ":" + str(relative(filename)))

    require(git("rev-parse", "--verify", proof["printed"] + "^{commit}").strip() == pin,
            "short commit not unique in checkout")
    index = blob("THEOREM-LEAN-INDEX.md")
    wanted = proof["anchor"]
    matches = [h for h in re.findall(r"^## (.+)$", index, re.M)
               if re.sub("[^a-z0-9 -]", "", h.lower()).replace(" ", "-") == wanted]
    require(len(matches) == 1 and matches[0] == doc["title"], "check exact H2 or its slug")
    body = index.split("## " + matches[0] + "\n", 1)[1].split("\n## ", 1)[0]
    count = 0
    for label, raw in re.findall(r"\[([^]\n]+)\]\(([^)]+)\)", body):
        if raw.startswith(("#", "https://")):
            require(".lean#L" not in raw, "use a relative Lean line link at the pin")
            continue
        path, _, fragment = raw.partition("#")
        if git("cat-file", "-t", pin + ":" + str(relative(path))).strip() == "tree":
            require(not fragment, "check directory fragment manually: " + raw)
            continue
        lines = blob(path).splitlines()
        if fragment:
            match = re.fullmatch(r"L([1-9]\d*)(?:-L([1-9]\d*))?", fragment)
            require(match and int(match[1]) <= int(match[2] or match[1]) <= len(lines),
                    "missing line or unsupported anchor: " + raw)
        if path.endswith(".lean") and label.startswith(chr(96)):
            name = label.strip(chr(96)).split(".")[-1]
            require(fragment and name in lines[int(match[1]) - 1], "wrong declaration: " + raw)
            count += 1
    require(count > 0, "no Lean declaration links found")
    print(doc["key"], pin, count, "declaration links resolved. Compare hypotheses separately.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("repository", type=Path)
    args = parser.parse_args()
    try:
        for paper in read(args.plan)["papers"]:
            audit(paper, args.repository)
    except Exception as err:
        print("BLOCKED:", err, file=sys.stderr)
        sys.exit(1)
