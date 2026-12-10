# Étape 21 du SaaS v1 : Definition of Done, partie A (prouvée par script). Une ligne DD-n = une fonction.
"""Usage : python -X utf8 scripts/dod.py <T-xxx>   → code 0 si l'Increment du ticket passe la partie A.
         python -X utf8 scripts/dod.py --prouver → code 0 si chaque ligne refuse son cas piégé."""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "verrous"))
from commun import RACINE, entete, sha

VERROUS_ETAT = ["v_lineage", "v_figes", "v_registres", "v_budget"]


def lancer(r, *args):
    return subprocess.run([sys.executable, "-X", "utf8", *args], cwd=r, capture_output=True, text=True,
                          encoding="utf-8").returncode == 0


def ticket(r, tid):
    return (r / f"backlog/tickets/{tid}.md").read_text(encoding="utf-8")


def dd1(r, tid):  # verrous d'état
    return all(lancer(r, f"scripts/verrous/{v}.py") for v in VERROUS_ETAT)


def dd2(r, tid):  # linéage de la chaîne et du backlog
    return lancer(r, "scripts/lineage.py") and lancer(r, "scripts/backlog.py")


def dd3(r, tid):  # tests du ticket
    s = re.search(r"^## Fichiers autorisés\n(.*?)(?=^## )", ticket(r, tid), re.S | re.M).group(1)
    tests = re.findall(r"^- (outil/tests/test_\w+\.py)$", s, re.M)
    return bool(tests) and all((r / x).exists() for x in tests) and lancer(r, "-m", "unittest", *tests)


def dd4(r, tid):  # grille jugée : un « oui » par critère, par un juge, avec la DoD appliquée
    g = r / f"juges/{tid}.md"
    if not g.exists():
        return False
    t = g.read_text(encoding="utf-8")
    n = len(re.findall(r"^- ", re.search(r"^## Critères\n(.*?)(?=^## )", ticket(r, tid), re.S | re.M).group(1), re.M))
    v = re.findall(r"^- C(\d+) : (oui|non)", t, re.M)
    return len(v) == n and all(x == "oui" for _, x in v)


def dd5(r, tid):  # version de DoD appliquée, citée par la grille
    g = r / f"juges/{tid}.md"
    e = entete(g.read_text(encoding="utf-8")) if g.exists() else {}
    return (e or {}).get("dod") == sha((r / "backlog/DoD.md").read_bytes())[:12]


LIGNES = {"DD-1": dd1, "DD-2": dd2, "DD-3": dd3, "DD-4": dd4, "DD-5": dd5}


def verifier(r, tid):
    return [k for k, fn in LIGNES.items() if not fn(r, tid)]


def prouver():
    tid = "T-001"
    with tempfile.TemporaryDirectory() as d:
        base = Path(d) / "p"
        shutil.copytree(RACINE, base, ignore=shutil.ignore_patterns("__pycache__"))
        (base / "outil/tests").mkdir(parents=True, exist_ok=True)
        n = len(re.findall(r"^- ", re.search(r"^## Critères\n(.*?)(?=^## )", ticket(base, tid), re.S | re.M).group(1), re.M))
        dod = sha((base / "backlog/DoD.md").read_bytes())[:12]
        tk = sha((base / f"backlog/tickets/{tid}.md").read_bytes())
        sain = {
            "outil/tests/test_licence.py": "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self):\n        self.assertTrue(True)\n",
            f"juges/{tid}.md": f"---\nid: J-{tid}\nparent: {tid}\nparent_hash: {tk}\ndod: {dod}\nprovenance: piege\n---\n"
                               + "".join(f"- C{i} : oui\n" for i in range(1, n + 1)),
        }
        pieges = {"DD-1": ("backlog/sans-entete.md", None, "pas d'en-tête\n"),
                  "DD-2": ("backlog/product-goal.md", "parent_hash: ", "parent_hash: 0"),
                  "DD-3": ("outil/tests/test_licence.py", "assertTrue(True)", "assertTrue(False)"),
                  "DD-4": (f"juges/{tid}.md", "- C1 : oui", "- C1 : non"),
                  "DD-5": (f"juges/{tid}.md", f"dod: {dod}", "dod: 000000000000")}
        res = []
        for k in ["sain", *pieges]:
            r = Path(d) / k
            shutil.copytree(base, r)
            for rel, t in sain.items():
                (r / rel).write_text(t, encoding="utf-8")
            if k != "sain":
                rel, a, b = pieges[k]
                f = r / rel
                f.write_text(b if a is None else f.read_text(encoding="utf-8").replace(a, b, 1), encoding="utf-8")
            ko = verifier(r, tid)
            res.append((k, ko == [] if k == "sain" else k in ko))
    return res


if __name__ == "__main__":
    if "--prouver" in sys.argv:
        res = prouver()
        print(" · ".join(f"{k} {'✓' if ok else '✗'}" for k, ok in res))
        sys.exit(0 if all(ok for _, ok in res) else 1)
    ko = verifier(RACINE, sys.argv[1])
    print(f"{sys.argv[1]} : partie A {'OUI' if not ko else 'NON ' + str(ko)}")
    sys.exit(1 if ko else 0)
