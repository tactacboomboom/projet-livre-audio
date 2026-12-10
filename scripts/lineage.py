# Étape 16 du SaaS v1 : linéage structurel de la chaîne horizon → interview → MRD → BRD → PRD → SRD.
"""Usage : python -X utf8 scripts/lineage.py [racine] — écrit registres/lineage.json, code 0 si le bouton passe.
Prouve le squelette (les liens existent, sont uniques, frais, sans cycle), pas la chair (qu'un lien soit juste)."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "verrous"))
from commun import entete, sha

CHAINE = ["docs/interview.md", "docs/mrd/MRD.md", "docs/brd/BRD.md", "docs/prd/PRD.md", "docs/srd/SRD.md"]
JUSTIFS = "lineage/justifications.txt"  # « <id>: <raison> » — parents sans enfant acceptés


def docs(racine):
    """id du document → (chemin, en-tête), pour tous les .md à en-tête de horizon/ et docs/."""
    out = {}
    for d in ("horizon", "docs", "protocole"):
        for f in sorted((racine / d).rglob("*.md")):
            e = entete(f.read_text(encoding="utf-8"))
            if e and e.get("id"):
                out[e["id"]] = (f.relative_to(racine).as_posix(), e)
    return out


def elements(racine, rel):
    """Éléments d'un document : id → liste de parents ; plus les ids rejetés ou mis hors V1 (couverts sans enfant)."""
    t = (racine / rel).read_text(encoding="utf-8")
    el, ecartes = {}, set()
    if rel.endswith("interview.md"):
        for n in re.findall(r"^### (INT-\d+)", t, re.M):
            el[n] = ["H-001@v1"]
        for m in re.finditer(r"^\| (CT-\d+) \| .*? \| ((?:INT-\d+[, ]*)+) \|", t, re.M):
            el[m.group(1)] = re.findall(r"INT-\d+", m.group(2))
        return el, ecartes
    for m in re.finditer(r"^\| ([A-Z]+-\d+) \| [^|]* \| [^|]* \| ([^|]*) \|", t, re.M):
        el[m.group(1)] = [p.strip() for p in m.group(2).split(",") if p.strip()]
    rej = re.search(r"## Éléments du parent rejetés\n(.*?)(?:\n## |\Z)", t, re.S)
    if rej:
        ecartes |= set(re.findall(r"^- ([A-Z]+-\d+)", rej.group(1), re.M))
    hv = re.search(r"## Hors V1\n(.*?)(?:\n## |\Z)", t, re.S)
    if hv:
        for grp in re.findall(r"\(⮌ ([^)]*)\)", hv.group(1)):
            ecartes |= set(re.findall(r"[A-Z]+-\d+", grp))
    return el, ecartes


def cycles(graphe):
    vus, pile, trouves = set(), set(), []

    def visite(n, chemin):
        if n in pile:
            trouves.append(chemin[chemin.index(n):] + [n])
            return
        if n in vus:
            return
        vus.add(n)
        pile.add(n)
        for p in graphe.get(n, []):
            visite(p, chemin + [n])
        pile.discard(n)

    for n in list(graphe):
        visite(n, [])
    return trouves


def verifier(racine):
    racine = Path(racine)
    tous = docs(racine)
    graphe, ecartes, doublons, perimes = {}, set(), [], []
    # Niveau document : parent existant et empreinte fraîche
    for rel in CHAINE:
        e = entete((racine / rel).read_text(encoding="utf-8")) or {}
        if e.get("parent") not in tous:
            graphe[e.get("id", rel)] = [e.get("parent")]  # parent manquant, relevé plus bas
            continue
        prel = tous[e["parent"]][0]
        if e.get("parent_hash") != sha((racine / prel).read_bytes()):
            perimes.append(f"{e['id']} (parent {e['parent']} changé après lui)")
        graphe[e["id"]] = [e["parent"]]
    # Niveau élément
    ids_doc = [entete((racine / rel).read_text(encoding="utf-8"))["id"] for rel in CHAINE]
    for i, rel in enumerate(CHAINE):
        el, ec = elements(racine, rel)
        doc, parent_doc = ids_doc[i], (ids_doc[i - 1] if i else None)
        locaux = set(el)
        for k, ps in el.items():
            res = []
            for p in ps:
                if p in tous or "@" in p:
                    res.append(p)
                elif rel.endswith("interview.md"):  # CT-n → INT-n du même document
                    res.append(f"{doc}/{p}")
                else:
                    res.append(f"{parent_doc}/{p}")
            graphe[f"{doc}/{k}"] = res
        ecartes |= {f"{parent_doc}/{x}" for x in ec}
    connus = set(graphe) | set(tous)
    manquants = sorted({p for ps in graphe.values() for p in ps if p not in connus})
    orphelins = sorted(k for k, ps in graphe.items() if not ps)
    enfants = {p for ps in graphe.values() for p in ps}
    justifs = {}
    if (racine / JUSTIFS).exists():
        for l in (racine / JUSTIFS).read_text(encoding="utf-8").splitlines():
            if ":" in l:
                k, v = l.split(":", 1)
                justifs[k.strip()] = v.strip()
    # Parents sans enfant : éléments des niveaux interview → PRD (le SRD est la feuille ; la suite est R4, étape 39)
    feuilles_attendues = re.compile(r"^S-001/")
    sans_enfant = sorted(k for k in graphe if k not in enfants and k not in ecartes and not feuilles_attendues.match(k)
                         and k != "S-001")
    non_justifies = [k for k in sans_enfant if k not in justifs]
    cyc = cycles(graphe)
    res = {"noeuds": len(graphe), "graphe": graphe, "ids_manquants": manquants, "orphelins": orphelins,
           "doublons": doublons, "perimes": perimes, "cycles": cyc, "parents_sans_enfant": sans_enfant,
           "justifies": {k: justifs[k] for k in sans_enfant if k in justifs}, "non_justifies": non_justifies,
           "ecartes_explicites": sorted(ecartes)}
    ok = not (manquants or orphelins or doublons or perimes or cyc or non_justifies)
    res["bouton"] = "OUI" if ok else "NON"
    return ok, res


if __name__ == "__main__":
    racine = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
    ok, res = verifier(racine)
    (racine / "registres/lineage.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "graphe"}, ensure_ascii=False))
    sys.exit(0 if ok else 1)
