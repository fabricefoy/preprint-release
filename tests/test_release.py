"""Offline failure cases. The only TeX compiled is this synthetic fixture."""
import copy
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "preprint-release"
sys.path.insert(0, str(SKILL / "scripts"))
from preflight import archive, check, proof_info
from receipts import reconcile

TEX = r"""\documentclass{article}
\usepackage[hidelinks]{hyperref}
\title{Synthetic example}
\author{Example Researcher}
\date{First posted 2 January 2020}
\begin{document}
\maketitle
Only a fixture. \cite{other}
\section*{Disclosure on AI Use}
The author verified the formulas.
\begin{thebibliography}{9}
\bibitem{other} Example, \emph{Sample}, 2020.
\href{https://doi.org/10.5281/zenodo.TARGET}{doi:10.5281/zenodo.TARGET}.
\end{thebibliography}
\end{document}
"""


def pack(tex, extra=None):
    result = io.BytesIO()
    with tarfile.open(fileobj=result, mode="w:gz") as tar:
        for n, content in [("main.tex",tex)] + (extra or []):
            entry = tarfile.TarInfo(n)
            entry.size = len(content)
            tar.addfile(entry, io.BytesIO(content))
    return result.getvalue()


class Preflight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scratch = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.scratch.cleanup)
        cls.root = Path(cls.scratch.name).resolve()
        cls.manifest = {"schema":1, "providers":["zenodo","hal","arxiv"],
                        "retired_dois":["10.5281/zenodo.80000"], "papers":[]}
        for k, num, other in [("one", "80001","80002"),("two","80002","80001")]:
            # Synthetic strings only. Never look these up or upload the fixture.
            dest = cls.root/k
            dest.mkdir()
            buf = TEX.replace("TARGET",other).replace("example}",k+"}").encode()
            (dest/"main.tex").write_bytes(buf)
            (dest/"source.tar.gz").write_bytes(pack(buf))
            subprocess.run(["latexmk","-pdf","-halt-on-error","-interaction=nonstopmode",
                            "-pdflatex=pdflatex -no-shell-escape %O %S","main.tex"],
                           check=True,stdout=subprocess.DEVNULL,cwd=dest,timeout=65)
            cls.manifest["papers"].append(dict(
                key=k,title="Synthetic "+k,author="Example Researcher",posted="2020-01-02",revised=None,
                disclosure="The author verified the formulas.",date_evidence="mock ledger",
                doi="10.5281/zenodo."+num,concept_doi="10.5281/zenodo.7000"+num[-1],
                doi_kind="version",doi_evidence="simulated record",print_own_doi=False,action="audit",
                references=["10.5281/zenodo."+other],companions=["one" if k=="two" else "two"],
                proof=None,proof_exemption="no Lean claims",tex=k+"/main.tex",pdf=k+"/main.pdf",
                extras={},log=k+"/main.log",archive=k+"/source.tar.gz"))
        cls.plan=cls.root/"plan.json"
        cls.script=SKILL/"scripts"/"preflight.py"

    def setUp(self):
        self.data=copy.deepcopy(self.manifest)
        self.write()

    def write(self):
        self.plan.write_text(json.dumps(self.data))

    def test_local_pair(self):
        self.assertEqual(set(check(self.plan)["artifacts"]),{"one","two"})

    def test_wrong_fields(self):
        for k,v in {"posted":"2020-01-03","author":"Wrong Author","title":"Other title",
                    "disclosure":"Made up text","doi_kind":"concept","concept_doi":"10.5281/zenodo.80001",
                    "references":[],"companions":["unknown"],"date_evidence":"","proof_exemption":"",
                    "action":"revision","doi":"10.5281/zenodo.80002","pdf":"../x.pdf"}.items():
            with self.subTest(key=k):
                self.data=copy.deepcopy(self.manifest)
                self.data["papers"][0][k]=v
                self.write()
                with self.assertRaises((ValueError, KeyError)):
                    check(self.plan)

    def test_retired_or_unreserved(self):
        self.data["retired_dois"].append(self.data["papers"][1]["doi"])
        self.write()
        with self.assertRaises(ValueError):
            check(self.plan)
        self.data=copy.deepcopy(self.manifest)
        self.data["papers"][0].update(action="first",draft="80002",print_own_doi=True)
        self.write()
        with self.assertRaisesRegex(ValueError,"reservation"):
            check(self.plan)

    def test_version_sprawl(self):
        self.data["papers"][0].update(action="correction",change_note="metadata",
                                     previous_doi="10.5281/zenodo.70001")
        self.write()
        with self.assertRaisesRegex(ValueError,"correction"):
            check(self.plan)

    def test_archive(self):
        for n in ["main.tex","../escape","/root.tex",".env","log.txt","main.pdf"]:
            with self.subTest(path=n), self.assertRaises(ValueError):
                archive(pack(b"a",[(n,b"s")]),"main.tex",b"a",{})
        with self.assertRaises(ValueError):
            archive(pack(b"x"),"main.tex",b"y",{})

    def test_pins(self):
        sha="a"*40
        repo="github.com/example/proofs"
        obj=dict(repository=repo,commit=sha,printed=sha[:12],scope="Lemma 1",anchor="one",
                 lean="4.19.0",tree="lean")
        links={"https://"+repo+"/"+x for x in ["tree/"+sha+"/lean","commit/"+sha,
                                                "blob/"+sha+"/THEOREM-LEAN-INDEX.md#one"]}
        pg=["Formal verification. Lean 4.19.0 verifies Lemma 1. theorem-to-Lean index "+repo+" "+sha[:12]]
        src=" ".join(links)
        self.assertEqual(proof_info(obj,src,pg,links),1)
        for change in [{"commit":"main"},{"printed":"ffff000"},{"anchor":"two"},{"scope":"Theorem 8"}]:
            with self.assertRaises(ValueError):
                proof_info({**obj,**change},src,pg,links)
        with self.assertRaises(ValueError):
            proof_info(obj,src,pg,links | {"https://"+repo+"/tree/main"})
        with self.assertRaises(ValueError):
            proof_info(obj,src,pg,{"https://"+repo+"/tree/"+sha+"/lean"})

    def test_freeze_and_reverify(self):
        self.addCleanup(self.setUp)
        lock=self.root/"locked.json"
        def invoke(flag):
            return subprocess.run([sys.executable,str(self.script),str(self.plan),flag,str(lock)],
                                  capture_output=True,timeout=22).returncode
        self.assertEqual(invoke("--freeze"),0)
        self.assertEqual(invoke("--freeze"),1)
        self.assertEqual(invoke("--verify"),0)
        self.data["papers"][1]["doi_evidence"]="modified"
        self.write()
        self.assertEqual(invoke("--verify"),1)
        self.setUp()
        pdf=self.root/"one/main.pdf"
        raw=pdf.read_bytes()
        try:
            pdf.write_bytes(raw+b"\n")
            self.assertEqual(invoke("--verify"),1)
        finally:
            pdf.write_bytes(raw)

    def test_real_pair_drafts(self):
        for i, row in enumerate(self.data["papers"]):
            row.update(action="first",draft=row["doi"].split(".")[-1],print_own_doi=True)
            title="Synthetic "+row["key"]
            row["title"]=title
            root=self.root/row["key"]
            tex=(root/"main.tex").read_text()
            text=r"\href{https://doi.org/"+row["doi"]+"}{doi:"+row["doi"]+"}"
            variant=tex.replace(r"\maketitle",r"\maketitle"+"\n"+text+"\n\n")
            for f in ("main.tex","main.pdf","main.log","source.tar.gz"):
                p=root/f
                self.addCleanup(p.write_bytes,p.read_bytes())
            (root/"main.tex").write_text(variant)
            (root/"source.tar.gz").write_bytes(pack(variant.encode()))
            subprocess.run(["latexmk","-pdf","-halt-on-error","-interaction=nonstopmode",
                             "-pdflatex=pdflatex -no-shell-escape %O %S","main.tex"],
                            check=True,cwd=root,stdout=subprocess.DEVNULL,timeout=65)
        self.write()
        report=check(self.plan)
        from decision import decision, REVIEWS, SPECIFIC
        from preflight import digest
        lock=self.root/"check.json"
        lock.write_text(json.dumps(report))
        record=dict(release_sha256=report["release_sha256"],operator="fixture",
                    environment="production",target="zenodo",operation="publish",
                    expires="2099-05-01T10:00:00Z",authority="test only",holds=["hal","arxiv"],
                    global_hold=False,pending_writes=[],unresolved=[],papers={})
        proof=self.root/"mock.md"
        proof.write_text("test evidence only")
        for doc in self.data["papers"]:
            key=doc["key"]
            proof_details={test:dict(outcome="pass",reviewer="offline",path="mock.md",
                                     sha256=digest(proof.read_bytes())) for test in REVIEWS|SPECIFIC["zenodo"]}
            record["papers"][key]=dict(checks=proof_details,target_id=doc["draft"],
                                         selected_sha256=report["artifacts"][key]["sha256"]["pdf"])
        def audit_evidence():
            form=self.root/"decision.json"
            form.write_text(json.dumps(record))
            return decision(self.plan,lock,form,"zenodo","publish")
        self.assertIn("consistent",audit_evidence())
        for attr,value in [("holds",["zenodo"]),("pending_writes",["lost acknowledgement"]),
                           ("environment","sandbox"),("expires","2020-01-01T00:00:00Z"),
                           ("target","arxiv"),("authority","")]:
            old=record[attr]
            record[attr]=value
            with self.subTest(attr=attr),self.assertRaises(ValueError):
                audit_evidence()
            record[attr]=old
        proof.write_text("changed evidence")
        with self.assertRaisesRegex(ValueError,"evidence"):
            audit_evidence()

    def test_reject_half_a_pair(self):
        self.data["papers"].pop()
        self.write()
        with self.assertRaisesRegex(ValueError,"companion"):
            check(self.plan)

    def test_concept_in_references(self):
        self.data["papers"][0]["concept_doi"]=self.data["papers"][1]["doi"]
        self.write()
        with self.assertRaises(ValueError):
            check(self.plan)

    def test_reject_reference_warnings_and_missing_upload(self):
        for name in ["one/main.log","one/source.tar.gz"]:
            q=self.root/name
            before=q.read_bytes()
            try:
                q.write_bytes(before+b"\nLaTeX Warning: Reference abc undefined\n" if name.endswith(".log") else b"")
                with self.assertRaises(Exception):
                    check(self.plan)
            finally:
                q.write_bytes(before)


    def test_hold_and_download(self):
        report=check(self.plan)
        rec={"release_sha256":report["release_sha256"],"records":{}}
        lock=self.root/"locked2.json"
        lock.write_text(json.dumps(report))
        loc=self.root/"outcomes.json"
        def result():
            loc.write_text(json.dumps(rec))
            return reconcile(self.plan,lock,loc)
        for i,row in enumerate(self.data["papers"]):
            key=row["key"]
            sums=report["artifacts"][key]["sha256"]
            common=dict(observed_at="2025-01-10T00:00:00Z",evidence="synthetic")
            payload=dict(version_doi=row["doi"],uploaded_sha256=sums["pdf"])
            rec["records"][key]=dict(
                zenodo=dict(id=str(80001+i),state="published",download=row["pdf"],**common,**payload),
                hal=dict(id=f"hal-0000000{i+1}v1",state="awaiting-moderation",**common,**payload),
                arxiv=dict(id="submit/"+str(i+1),source_sha256=sums["archive"],state="processing",
                           preview=row["pdf"],preview_review="fixture",**common))
        self.assertEqual(len(result()),6)
        for target,attr,x in [("zenodo","id","80002"),("zenodo","download","two/main.pdf"),
                              ("hal","state","timeout"),("arxiv","preview_review",""),
                              ("hal","id","hal-00000002v1"),("arxiv","state","announced")]:
            with self.subTest(attr=attr,target=target):
                item=rec["records"]["one"][target]
                old=item[attr]; item[attr]=x
                with self.assertRaises((ValueError,KeyError)):
                    result()
                item[attr]=old


if __name__ == "__main__":
    unittest.main()
