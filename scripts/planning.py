# Étape 29 du SaaS v1 : Sprint Planning, sujets 1 et 2 (pourquoi, quoi). Contrôle du sprint-backlog.md.
"""Usage : python -X utf8 scripts/planning.py S-nn   → code 0 si sprints/S-nn/sprint-backlog.md passe le bouton 29.
         python -X utf8 scripts/planning.py --prouver → code 0 si chaque règle refuse son cas piégé.
Règles : SP-1 un seul Sprint Goal (ligne « **SG-nn** : ») ; SP-2 relié à PG-001 (parent + empreinte à jour) ;
SP-3 uniquement des tickets ready ; SP-4 somme des tailles ≤ capacité (capacite.json) ; SP-5 au sprint 1 : tickets = charge d'essai ;
SP-6 dates = celles de capacite.json ; SP-7 budget du sprint fixé et ≤ reste du budget."""
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / "verrous"))
from commun import RACINE, entete, sha
from velocite import ready, tailles


def controler(r, sprint):
    f = r / f"sprints/{sprint}/sprint-backlog.md"
    t = f.read_text(encoding="utf-8")
    e = entete(t) or {}
    cap = json.loads((r / f"sprints/{sprint}/capacite.json").read_text(encoding="utf-8"))
    ta, rd = tailles(r), ready(r)
    sel = re.findall(r"^\| (T-\d+) \|", t, re.M)
    sg = re.findall(r"^\*\*SG-\d+\*\* : (.+)$", t, re.M)
    champ = lambda nom: (re.search(rf"^\| {nom} \| ([^|]+) \|", t, re.M) or [None, ""])[1].strip()
    err = []
    if len(sg) != 1:
        err.append(f"SP-1 : {len(sg)} Sprint Goal(s), il en faut un seul")
    if e.get("parent") != "PG-001" or e.get("parent_hash") != sha((r / "backlog/product-goal.md").read_bytes()):
        err.append("SP-2 : parent PG-001 absent ou empreinte périmée")
    err += [f"SP-3 : {x} n'est pas ready" for x in sel if x not in rd]
    somme = sum(int(ta[x]) for x in sel if x in ta and ta[x].strip().isdigit())
    if not sel or somme > cap["capacite_points"]:
        err.append(f"SP-4 : {somme} points sélectionnés pour une capacité de {cap['capacite_points']}")
    if cap.get("charge_essai") and sorted(sel) != sorted(cap["charge_essai"]["tickets"]):
        err.append("SP-5 : au sprint 1, la sélection doit être la charge d'essai de capacite.json")
    if champ("début") != cap["debut"] or champ("fin") != cap["fin"]:
        err.append("SP-6 : dates différentes de capacite.json")
    b = re.fullmatch(r"([\d.]+) \$", champ("budget"))
    if not b or float(b.group(1)) > cap["reste_usd"]:
        err.append(f"SP-7 : budget du sprint absent ou > reste ({cap['reste_usd']} $)")
    return sel, somme, cap, err


def prouver():
    pieges = {
        "SP-1": ("**SG-01** : ", "**SG-01** : a\n**SG-02** : "),
        "SP-2": ("parent: PG-001", "parent: E-01"),
        "SP-3": ("| T-003 |", "| T-998 |"),
        "SP-5": ("| T-003 |", "| T-006 |"),
        "SP-6": ("| début | 2026-12-11 |", "| début | 2026-12-12 |"),
        "SP-7": ("| budget | ", "| budget | 99"),
    }
    ok = True
    for regle, (avant, apres) in pieges.items():
        with tempfile.TemporaryDirectory() as d:
            r = Path(d) / "p"
            shutil.copytree(RACINE, r, ignore=shutil.ignore_patterns(".git", "__pycache__"))
            f = r / "sprints/S-01/sprint-backlog.md"
            t = f.read_text(encoding="utf-8")
            assert avant in t, f"piège {regle} : motif absent"
            f.write_text(t.replace(avant, apres, 1), encoding="utf-8")
            refuse = any(x.startswith(regle) for x in controler(r, "S-01")[3])
            print(("OK    " if refuse else "ÉCHEC ") + f"{regle} refuse son cas piégé"); ok &= refuse
    with tempfile.TemporaryDirectory() as d:  # SP-4 : capacité abaissée sous la charge
        r = Path(d) / "p"
        shutil.copytree(RACINE, r, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        c = r / "sprints/S-01/capacite.json"; j = json.loads(c.read_text(encoding="utf-8")); j["capacite_points"] = 5
        c.write_text(json.dumps(j), encoding="utf-8")
        refuse = any(x.startswith("SP-4") for x in controler(r, "S-01")[3])
        print(("OK    " if refuse else "ÉCHEC ") + "SP-4 refuse son cas piégé"); ok &= refuse
    return ok


if __name__ == "__main__":
    if sys.argv[1:] == ["--prouver"]:
        sys.exit(0 if prouver() else 1)
    sel, somme, cap, err = controler(RACINE, sys.argv[1])
    print("\n".join(err) or f"bouton 29 : OUI ({len(sel)} tickets, {somme} / {cap['capacite_points']} points)")
    sys.exit(1 if err else 0)
