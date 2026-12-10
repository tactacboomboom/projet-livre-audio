# Étape 25 du SaaS v1 : contrôle de l'ordre du Product Backlog (backlog/ordre.md). Le PO tranche ; le script signale.
"""Usage : python -X utf8 scripts/ordre.py            → code 0 si le bouton 25 passe (provenance humaine comprise).
         python -X utf8 scripts/ordre.py --prouver   → code 0 si chaque contrôle refuse son cas piégé.
Ordre proposé = tri par dépendances, à égalité le meilleur score d'abord ; score = (valeur + risque) / taille,
ou valeur + risque tant que la taille est vide. Identité totale entre proposé et choisi = signal de relecture."""
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "verrous"))
from commun import RACINE, entete, sha

PREMIERS = 3  # rangs dont la raison est obligatoire
TAILLES = {"1": 1, "2": 2, "3": 3, "5": 5}


def lire(r):
    t = (r / "backlog/ordre.md").read_text(encoding="utf-8")
    lignes = []
    for m in re.finditer(r"^\| (\d+) \| (T-\d+) \| (\d) \| (\d) \| ([^|]*)\| ([^|]*)\| ([^|]*)\| ([^|]*)\|$", t, re.M):
        rang, k, v, ri, ta, raison, d, prov = m.groups()
        lignes.append({"rang": int(rang), "id": k, "v": int(v), "r": int(ri), "taille": ta.strip(),
                       "raison": raison.strip(), "deps": re.findall(r"T-\d+", d), "prov": prov.strip()})
    return t, entete(t) or {}, lignes


def score(l):
    s = l["v"] + l["r"]
    return s / TAILLES[l["taille"]] if l["taille"] in TAILLES else s


def propose(lignes):
    reste, fait, out = {l["id"]: l for l in lignes}, set(), []
    while reste:
        libres = [l for l in reste.values() if set(l["deps"]) & set(reste) == set()]
        if not libres:
            return out + sorted(reste)  # boucle : signalée ailleurs (étape 24)
        best = max(libres, key=lambda l: (score(l), -int(l["id"][2:])))
        out.append(best["id"])
        del reste[best["id"]]
    return out


def verifier(r):
    t, e, lignes = lire(r)
    f, signaux = {}, {}
    tickets = sorted(p.stem for p in (r / "backlog/tickets").glob("T-*.md"))
    if e.get("parent") != "PG-001" or e.get("parent_hash") != sha((r / "backlog/product-goal.md").read_bytes()):
        f["parent"] = "PG-001 absent ou périmé"
    rangs, ids = [l["rang"] for l in lignes], [l["id"] for l in lignes]
    if sorted(rangs) != list(range(1, len(lignes) + 1)):
        f["ordre total"] = f"rangs {sorted(rangs)} : ex æquo ou trou"
    if sorted(ids) != tickets:
        f["tickets"] = {"absents": sorted(set(tickets) - set(ids)), "en trop": sorted(set(ids) - set(tickets))}
    pos = {l["id"]: l["rang"] for l in lignes}
    for l in lignes:
        vraies = [x.split()[0] for x in re.findall(r"^- (T-\d+)", (r / f"backlog/tickets/{l['id']}.md").read_text(
            encoding="utf-8") if (r / f"backlog/tickets/{l['id']}.md").exists() else "", re.M)]
        if sorted(vraies) != sorted(l["deps"]):
            f[f"dépendances recopiées {l['id']}"] = f"ordre.md {l['deps']} ≠ ticket {vraies}"
        inv = [d for d in vraies if pos.get(d, 0) > l["rang"]]
        if inv:
            f[f"dépendance inversée {l['id']}"] = inv
    choisi = [l["id"] for l in sorted(lignes, key=lambda l: l["rang"])]
    prop = propose(lignes)
    ecarts = [k for i, k in enumerate(choisi) if i >= len(prop) or prop[i] != k]
    for l in lignes:
        if (l["rang"] <= PREMIERS or l["id"] in ecarts) and not l["raison"]:
            f[f"raison manquante {l['id']}"] = "premier rang" if l["rang"] <= PREMIERS else "écart au score"
    if any(l["prov"] != "humain" for l in lignes):
        f["provenance"] = sorted({l["prov"] for l in lignes})
    signaux["proposé"] = " ".join(prop)
    signaux["identité proposé = choisi"] = f"{100 * (len(choisi) - len(ecarts)) // max(len(choisi), 1)} %"
    if not ecarts:
        signaux["alerte"] = "identité totale : l'ordre proposé a été accepté tel quel, à relire"
    signaux["tailles vides"] = sum(1 for l in lignes if l["taille"] not in TAILLES)
    return f, signaux


def prouver():
    t0 = (RACINE / "backlog/ordre.md").read_text(encoding="utf-8")
    pieges = {
        "parent": ("parent_hash: ", "parent_hash: 0"),
        "ordre total": ("| 2 | T-002 |", "| 1 | T-002 |"),
        "tickets": ("| 12 | T-012 |", "| 12 | T-099 |"),
        # inversion : échanger les rangs 1 et 2
        "dépendance inversée T-002": ("| 1 | T-001 |", "| 2 | T-001 |", "| 2 | T-002 |", "| 1 | T-002 |"),
        "raison manquante T-001": ("porte légale : sans attestation, aucune étape ne démarre (premier rang)", ""),
        "dépendances recopiées T-007": ("| T-006, T-011 |", "| T-006 |"),
        "provenance": None,
    }
    res = []
    with tempfile.TemporaryDirectory() as d:
        r = Path(d)
        for p in ("backlog",):
            shutil.copytree(RACINE / p, r / p)
        o = r / "backlog/ordre.md"
        sain = re.sub(r"\| Claude \(mandat\) \|$", "| humain |", t0, flags=re.M)
        o.write_text(sain, encoding="utf-8")
        res.append(("sain", verifier(r)[0] == {}))
        for k, p in pieges.items():
            if p is None:
                t = sain.replace("| humain |", "| Claude |", 1)
            elif len(p) == 4:
                t = sain.replace(p[0], "@@", 1).replace(p[2], p[3], 1).replace("@@", p[1], 1)
            else:
                assert p[0] in sain, k
                t = sain.replace(p[0], p[1], 1)
            o.write_text(t, encoding="utf-8")
            res.append((k, k in verifier(r)[0]))
    return res


if __name__ == "__main__":
    if "--prouver" in sys.argv:
        res = prouver()
        print(" · ".join(f"{k} {'✓' if ok else '✗'}" for k, ok in res))
        sys.exit(0 if all(ok for _, ok in res) else 1)
    f, s = verifier(RACINE)
    for k, v in s.items():
        print(f"🟦 {k} : {v}")
    for k, v in f.items():
        print(f"🟥 {k} : {v}")
    print(f"bouton 25 : {'OUI' if not f else 'NON'}")
    sys.exit(1 if f else 0)
