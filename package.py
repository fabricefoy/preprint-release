"""Make reproducible client archives. Nothing outside the allowed skill files goes in."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json
import re

ROOT = Path(__file__).resolve().parent
NAME = "preprint-release"
SKILL = ROOT / "skills" / NAME
OUT = ROOT / "dist"


def bundle(path, members):
    with ZipFile(path, "w") as dest:
        for name, buf in sorted(members.items()):
            item = ZipInfo(name, (2025, 1, 1, 0, 0, 0))
            item.external_attr = 0o100644 << 16
            dest.writestr(item, buf, compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(path) as check:
        assert check.testzip() is None and sorted(check.namelist()) == sorted(members)
        assert all(check.read(n) == b for n,b in members.items())
    return sha256(path.read_bytes()).hexdigest() + "  " + path.name


def main():
    OUT.mkdir(exist_ok=True)
    files = [SKILL / "SKILL.md", SKILL / "agents/openai.yaml", SKILL / "references/example.json"]
    files += sorted((SKILL / "references").glob("*.md"))
    files += [SKILL/"scripts"/file for file in ("preflight.py","proof_links.py","receipts.py","decision.py")]
    assert all(path.is_file() and not path.is_symlink() for path in files)
    assert {p for p in SKILL.rglob("*") if p.is_file() and "__pycache__" not in p.parts
            and not p.name.startswith(".")} == set(files)
    parts = {f.relative_to(SKILL).as_posix():f.read_bytes() for f in files}
    for f in files:
        if f.suffix == ".md":
            for dest in re.findall(r"\]\(([^)]+)\)", f.read_text()):
                if not dest.startswith(("https://", "#")):
                    assert (f.parent / dest.split("#")[0]).resolve() in files, dest
    plugin = {f"skills/{NAME}/{name}":payload for name,payload in parts.items()}
    manifest = ROOT / ".claude-plugin/plugin.json"
    assert json.loads(manifest.read_text())["name"] == NAME
    plugin[".claude-plugin/plugin.json"] = manifest.read_bytes()
    sums = [bundle(OUT/(NAME+".zip"), parts), bundle(OUT/(NAME+".plugin"), plugin)]
    (OUT/"SHA256SUMS").write_text("\n".join(sums)+"\n")
    print("\n".join(sums))


if __name__ == "__main__":
    main()
