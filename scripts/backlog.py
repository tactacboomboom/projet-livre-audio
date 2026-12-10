# Étapes 19, 20 et 23 du SaaS v1 : squelette du backlog (prouve la forme et les liens, pas la justesse).
"""Usage : python -X utf8 scripts/backlog.py [--prouver] → code 0 si les boutons 19, 20 et 23 passent pour le script."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "verrous"))
from commun import RACINE, entete, sha

HORIZON = "horizon/2026-12-09-v1.md"
SRD_SANS_TICKET = {"S-1": "contexte C4, sans module", "S-19": "modèle de critères, repris par le gabarit",
                   "S-20": "dette, se voit à l'écoute", "S-22": "inconnu, aucune exigence"}


def lire(r, rel):
    t = (r / rel).read_text(encoding="utf-8")
    return t, entete(t) or {}


def frais(r, e, rel_parent):
    return e.get("parent_hash") == sha((r / rel_parent).read_bytes())


def ids(r, rel, prefixe):
    return re.findall(rf"^\| ({prefixe}-\d+) \|", (r / rel).read_text(encoding="utf-8"), re.M)


def verifier(r):
    f = {}
    # 19 — un seul PO, un seul PG actif, métrique héritée, parent frais
    eq, _ = lire(r, "scrum/equipe.md")
    po = re.findall(r"^\| Product Owner \| ([^|]*) \|", eq, re.M)
    if len(po) != 1 or re.search(r",| et ", po[0]):
        f["19-PO"] = po
    pgs = [p for p in (r / "backlog").glob("product-goal*.md") if lire(r, p.relative_to(r))[1].get("statut") == "actif"]
    if len(pgs) != 1:
        f["19-PG-actif"] = len(pgs)
    else:
        t, e = lire(r, pgs[0].relative_to(r))
        if e.get("parent") != "H-001@v1" or not frais(r, e, HORIZON):
            f["19-PG-parent"] = e.get("parent")
        for champ in ("métrique", "échéance", "budget"):
            if not re.search(rf"^\| {champ} \| [^|]+ \| H-001-contrat", t, re.M):
                f[f"19-PG-{champ}"] = "absent ou non hérité"
    # 20 — chaque F-xx de la V1 dans exactement une epic ; epics à parent frais
    prd_f = set(ids(r, "docs/prd/PRD.md", "F"))
    prd_e = set(ids(r, "docs/prd/PRD.md", "E"))
    couv = {}
    for ep in sorted((r / "backlog/epics").glob("E-*.md")):
        t, e = lire(r, ep.relative_to(r))
        if e.get("parent") != "PG-001" or not frais(r, e, "backlog/product-goal.md") \
                or e.get("parent_prd", "").replace("P-001/", "") not in prd_e:
            f[f"20-parent-{ep.stem}"] = e.get("parent")
        couv[ep.stem] = set(re.findall(r"^\| (F-\d+) \|", t, re.M))
    vus = [x for s in couv.values() for x in s]
    if set(vus) != prd_f or len(vus) != len(set(vus)):
        f["20-couverture"] = {"trous": sorted(prd_f - set(vus)), "en_trop": sorted(set(vus) - prd_f),
                              "doublons": sorted({x for x in vus if vus.count(x) > 1})}
    # 23 — tickets : parent frais, rien hors de l'epic, 100 % de l'epic, S-xx couverts, DoR (rédaction)
    srd = set(ids(r, "docs/srd/SRD.md", "S"))
    union, cites = {k: set() for k in couv}, set()
    tickets = sorted((r / "backlog/tickets").glob("T-*.md"))
    for tk in tickets:
        t, e = lire(r, tk.relative_to(r))
        ep = e.get("parent", "")
        if ep not in couv or not frais(r, e, f"backlog/epics/{ep}.md"):
            f[f"23-parent-{tk.stem}"] = ep
            continue
        fs = {x.strip() for x in e.get("prd", "").split(",") if x.strip()}
        if not fs or not fs <= couv[ep]:
            f[f"23-hors-epic-{tk.stem}"] = sorted(fs - couv[ep])
        union[ep] |= fs
        ss = {x.strip() for x in e.get("srd", "").split(",") if x.strip()}
        if not ss <= srd:
            f[f"23-srd-inconnu-{tk.stem}"] = sorted(ss - srd)
        cites |= ss
    for ep, s in couv.items():
        if union[ep] != s:
            f[f"23-couverture-{ep}"] = sorted(s - union[ep])
    perdus = sorted(srd - cites - set(SRD_SANS_TICKET))
    if perdus:
        f["23-srd-sans-ticket"] = perdus
    if tickets:
        d = subprocess.run([sys.executable, "-X", "utf8", str(r / "scripts/dor.py"), "--redaction", *map(str, tickets)],
                           capture_output=True, text=True, encoding="utf-8")
        if d.returncode:
            f["23-dor"] = d.stdout.strip().splitlines()
    return f


def prouver():
    """Chaque piège doit faire échouer le contrôle visé (d'autres peuvent tomber en cascade)."""
    pieges = {
        "19-PO": ("scrum/equipe.md", "| Product Owner | l'utilisateur (une seule personne)", "| Product Owner | l'utilisateur et Claude"),
        "19-PG-parent": ("backlog/product-goal.md", "parent_hash: ", "parent_hash: 0"),
        "19-PG-métrique": ("backlog/product-goal.md", "| métrique |", "| mesure |"),
        "20-couverture": ("backlog/epics/E-01.md", "| F-10 |", "| F-99 |"),
        "23-hors-epic-T-001": ("backlog/tickets/T-001.md", "prd: F-1", "prd: F-1, F-4"),
        "23-couverture-E-03": ("backlog/tickets/T-007.md", "prd: F-8, F-9", "prd: F-8"),
        "23-srd-sans-ticket": ("backlog/tickets/T-004.md", "srd: S-5, S-16", "srd: S-16"),
    }
    res = [("sain", verifier(RACINE) == {})]
    for k, (rel, a, b) in pieges.items():
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            for p in ("scrum", "backlog", "docs", "horizon", "scripts"):
                shutil.copytree(RACINE / p, r / p, ignore=shutil.ignore_patterns("__pycache__"))
            t = (r / rel).read_text(encoding="utf-8")
            assert a in t, (k, a)
            (r / rel).write_text(t.replace(a, b, 1), encoding="utf-8")
            res.append((k, k in verifier(r)))
    return res


if __name__ == "__main__":
    if "--prouver" in sys.argv:
        res = prouver()
        print(" · ".join(f"{k} {'✓' if ok else '✗'}" for k, ok in res))
        sys.exit(0 if all(ok for _, ok in res) else 1)
    f = verifier(RACINE)
    print(json.dumps(f or {"bouton": "OUI (squelette 19, 20, 23)"}, ensure_ascii=False))
    sys.exit(1 if f else 0)
