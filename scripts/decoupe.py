# Étape 30 du SaaS v1 : Sprint Planning, sujet 3 (comment) : découpe des tickets sélectionnés en tickets du jour.
"""Usage : python -X utf8 scripts/decoupe.py S-nn    → code 0 si les tickets du jour du sprint passent le bouton 30 (partie script).
         python -X utf8 scripts/decoupe.py --prouver → code 0 si chaque règle refuse son cas piégé.
Un ticket du jour = tickets/<parent>-<n>.md : en-tête (id, parent, parent_hash, sprint, ordre, taille),
sections « ## Critères » (questions oui/non), « ## Couvre » (numéros des critères du parent : « C1 »…), « ## Périmètre » (fichiers).
Règles : TJ-1 parent = ticket sélectionné du sprint, empreinte à jour ; TJ-2 couverture : l'union des « Couvre » = tous les critères
du parent (règle des 100 %), aucun numéro inventé ; TJ-3 taille ≤ 3 points (une journée) ; TJ-4 périmètre ⊆ fichiers autorisés du parent ;
TJ-5 périmètres disjoints entre tous les tickets du jour du sprint ; TJ-6 au moins un critère oui/non ; TJ-7 ordres uniques ;
TJ-8 chaîne T-jour → T-xxx → E-xx → PG-001 → H-001 de bout en bout (empreintes à jour)."""
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "verrous"))
from commun import RACINE, entete, sha


def section(t, nom):
    m = re.search(rf"^## {nom}\n(.*?)(?=^## |\Z)", t, re.S | re.M)
    return [l[2:].strip().strip("`") for l in (m.group(1) if m else "").splitlines() if l.startswith("- ")]


def couvre(f):
    return {x.split()[0] for x in section(f.read_text(encoding="utf-8"), "Couvre")}


def chaine(r, tid):
    """TJ-8 : chaque maillon a un parent existant et une empreinte à jour, jusqu'à H-001."""
    fichiers = {"PG-001": r / "backlog/product-goal.md"}
    fichiers.update({f.stem: f for f in (r / "backlog/tickets").glob("T-*.md")})
    fichiers.update({entete(f.read_text(encoding="utf-8")).get("id"): f for f in (r / "backlog/epics").glob("*.md")})
    vus, cur = [], tid
    while cur in fichiers and len(vus) < 10:
        e = entete(fichiers[cur].read_text(encoding="utf-8"))
        vus.append(cur)
        p = e.get("parent", "")
        if p.startswith("H-001"):
            return vus + [p], None
        if p not in fichiers or e.get("parent_hash") != sha(fichiers[p].read_bytes()):
            return vus, f"maillon {cur} → {p} absent ou périmé"
        cur = p
    return vus, f"chaîne interrompue à {cur}"


def controler(r, sprint):
    sel = re.findall(r"^\| (T-\d+) \|", (r / f"sprints/{sprint}/sprint-backlog.md").read_text(encoding="utf-8"), re.M)
    err, proprio, ordres, par_parent = [], {}, {}, {p: set() for p in sel}
    jours = sorted((r / "tickets").glob("T-*-*.md"))
    for f in jours:
        t = f.read_text(encoding="utf-8"); e = entete(t) or {}; tid = f.stem; p = e.get("parent")
        if e.get("sprint") != sprint:
            continue
        if p not in sel or e.get("parent_hash") != sha((r / f"backlog/tickets/{p}.md").read_bytes()):
            err.append(f"TJ-1 : {tid} : parent {p} hors sélection ou empreinte périmée"); continue
        tp = (r / f"backlog/tickets/{p}.md").read_text(encoding="utf-8")
        n = len(section(tp, "Critères")); c = couvre(f)
        if not c <= {f"C{i}" for i in range(1, n + 1)}:
            err.append(f"TJ-2 : {tid} couvre {sorted(c - {f'C{i}' for i in range(1, n + 1)})}, absent du parent")
        par_parent[p] |= c
        if not re.fullmatch(r"[123]", e.get("taille", "")):
            err.append(f"TJ-3 : {tid} taille {e.get('taille')!r}, il faut 1, 2 ou 3 points")
        autorises = section(tp, "Fichiers autorisés")
        for x in section(t, "Périmètre"):
            if not any(x == a or (a.endswith("/") and x.startswith(a)) for a in autorises):
                err.append(f"TJ-4 : {tid} touche {x}, hors des fichiers autorisés de {p}")
            for y, autre in proprio.items():
                if x == y or x.startswith(y.rstrip("/") + "/") or y.startswith(x.rstrip("/") + "/"):
                    # Accepté par l'utilisateur (séance AP, « faut juste le tracer ») : partage toléré s'il est déclaré par les deux tickets (« partage: » dans l'en-tête)
                    # et que leurs ordres diffèrent (exécution l'un après l'autre, jamais en parallèle). Noté au registre des fuites.
                    declare = lambda f_: x in [s.strip() for s in (entete(f_.read_text(encoding="utf-8")) or {}).get("partage", "").split(",") if s.strip()]
                    if not (declare(f) and declare(r / f"tickets/{autre}.md")):
                        err.append(f"TJ-5 : {tid} et {autre} partagent {x}")
            proprio[x] = tid
        if not [q for q in section(t, "Critères") if q.endswith("?")]:
            err.append(f"TJ-6 : {tid} sans critère oui/non")
        o = e.get("ordre")
        if o in ordres:
            err.append(f"TJ-7 : ordre {o} pris par {ordres[o]} et {tid}")
        ordres[o] = tid
        _, ch = chaine(r, p)
        if ch:
            err.append(f"TJ-8 : {tid} : {ch}")
    for p, c in par_parent.items():
        n = len(section((r / f"backlog/tickets/{p}.md").read_text(encoding="utf-8"), "Critères"))
        manque = sorted({f"C{i}" for i in range(1, n + 1)} - c, key=lambda s: int(s[1:]))
        if manque:
            err.append(f"TJ-2 : {p} : critères non couverts {manque}")
    return len([f for f in jours if (entete(f.read_text(encoding='utf-8')) or {}).get("sprint") == sprint]), err


def prouver():
    premier = sorted((RACINE / "tickets").glob("T-*-*.md"))[0].name
    pieges = {
        "TJ-1": ("parent_hash: ", "parent_hash: 0"),
        "TJ-2": ("## Couvre\n- C", "## Couvre\n- C99\n- C"),
        "TJ-3": ("taille: ", "taille: 5"),
        "TJ-4": ("## Périmètre\n", "## Périmètre\n- outil/ailleurs.py\n"),
        "TJ-6": ("?", "."),
        "TJ-7": ("ordre: ", "ordre: 1"),
    }
    ok = True
    for regle, (avant, apres) in list(pieges.items()) + [("TJ-2", (None, None)), ("TJ-5", (None, None)), ("TJ-8", (None, None))]:
        with tempfile.TemporaryDirectory() as d:
            r = Path(d) / "p"
            shutil.copytree(RACINE, r, ignore=shutil.ignore_patterns(".git", "__pycache__"))
            jours = sorted((r / "tickets").glob("T-*-*.md")); f = jours[0]; t = f.read_text(encoding="utf-8")
            if avant is not None:
                if regle == "TJ-6":
                    t = re.sub(r"(## Critères\n.*?)(?=^## )", lambda m: m.group(1).replace("?", "."), t, flags=re.S | re.M)
                elif regle == "TJ-7":
                    t = re.sub(r"^ordre: .*$", "ordre: " + (entete(jours[1].read_text(encoding="utf-8")) or {})["ordre"], t, flags=re.M)
                else:
                    t = t.replace(avant, apres, 1)
                f.write_text(t, encoding="utf-8")
            elif regle == "TJ-2":  # trou de couverture : le critère C1 du premier parent n'est plus couvert par aucun ticket du jour
                p0 = entete(t)["parent"]
                for j in jours:
                    if entete(j.read_text(encoding="utf-8"))["parent"] == p0:
                        j.write_text(j.read_text(encoding="utf-8").replace("- C1\n", ""), encoding="utf-8")
            elif regle == "TJ-5":  # deux tickets du jour sur le même fichier
                autre = jours[1]; x = section(autre.read_text(encoding="utf-8"), "Périmètre")[0]
                cible = next(j for j in jours if entete(j.read_text(encoding="utf-8"))["parent"] == entete(autre.read_text(encoding="utf-8"))["parent"] and j != autre)
                tc = cible.read_text(encoding="utf-8"); cible.write_text(tc.replace("## Périmètre\n", f"## Périmètre\n- {x}\n", 1), encoding="utf-8")
            else:  # TJ-8 : epic parent périmé
                ep = next((r / "backlog/epics").glob("*.md")); ep.write_text(ep.read_text(encoding="utf-8").replace("parent_hash: ", "parent_hash: 0", 1), encoding="utf-8")
            refuse = any(x.startswith(regle) for x in controler(r, "S-01")[1])
            print(("OK    " if refuse else "ÉCHEC ") + f"{regle} refuse son cas piégé"); ok &= refuse
    return ok


if __name__ == "__main__":
    if sys.argv[1:] == ["--prouver"]:
        sys.exit(0 if prouver() else 1)
    n, err = controler(RACINE, sys.argv[1])
    print("\n".join(err) or f"bouton 30 (script) : OUI ({n} tickets du jour)")
    sys.exit(1 if err or not n else 0)
