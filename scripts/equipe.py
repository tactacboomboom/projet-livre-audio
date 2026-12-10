# Étape 33 du SaaS v1 : former l'équipe du jour (projection du pool de rôles sur les risques du ticket).
"""Usage : python -X utf8 scripts/equipe.py --verifier     → code 0 si chaque contrats/T-xxx-n/equipe.yml passe le bouton 33 (partie script)
         python -X utf8 scripts/equipe.py --prouver      → code 0 si chaque règle refuse son cas piégé
Règles : EQ-1 chaque rôle (retenu ou écarté) existe dans le pool (roles/pool.md) ; EQ-2 version du pool notée = empreinte actuelle ;
EQ-3 chaque rôle retenu est lié à un risque déclaré et non vide ; EQ-4 effectif ≤ plafond ≤ 3 ; EQ-5 un producteur, un juge, un script ;
EQ-6 juge distinct du producteur, dans une autre séance ; EQ-7 chaque rôle écarté a une raison ; EQ-8 validé (champ « valide_par ») ;
EQ-9 le ticket en cours (etat.json) a son équipe.
Le format est un sous-ensemble de YAML (clé: valeur ; listes « - » de clé: valeur), lu sans bibliothèque."""
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "verrous"))
from commun import RACINE, sha


def lire(t):
    d, liste = {}, None
    for l in t.splitlines():
        if not l.strip() or l.lstrip().startswith("#"):
            continue
        m = re.match(r"^(\w+):\s*(.*)$", l)
        if m:
            d[m.group(1)] = m.group(2).strip() if m.group(2).strip() else []
            liste = m.group(1) if not m.group(2).strip() else None
            continue
        m = re.match(r"^\s+(-\s+)?(\w+):\s*(.*)$", l)
        if m and liste is not None:
            if m.group(1) or not d[liste]:
                d[liste].append({})
            d[liste][-1][m.group(2)] = m.group(3).strip()
    return d


def pool(r):
    return {l.split(" | ")[1].strip() for l in (r / "roles/pool.md").read_text(encoding="utf-8").splitlines() if l.startswith("| F")}


def controler(r, f):
    d, err, p = lire(f.read_text(encoding="utf-8")), [], pool(r)
    eq, ec = d.get("equipe") or [], d.get("ecartes") or []
    eq, ec = (eq if isinstance(eq, list) else []), (ec if isinstance(ec, list) else [])
    err += [f"EQ-1 : « {x.get('role')} » absent du pool" for x in eq + ec if x.get("role") not in p]
    if d.get("pool_sha256") != sha((r / "roles/pool.md").read_bytes()):
        err.append("EQ-2 : version du pool notée ≠ pool actuel")
    risques = {x.get("id"): x.get("texte", "") for x in (d.get("risques") or []) if isinstance(x, dict)}
    err += [f"EQ-3 : {x.get('role')} lié à un risque absent ou vide ({x.get('risque')})" for x in eq if not risques.get(x.get("risque"), "").strip()]
    plafond = int(d.get("plafond") or 0) if str(d.get("plafond", "")).isdigit() else 0
    if not 0 < len(eq) <= plafond <= 3:
        err.append(f"EQ-4 : effectif {len(eq)}, plafond {d.get('plafond')} (≤ 3)")
    types = sorted(x.get("type", "") for x in eq)
    if types != ["juge", "producteur", "script"]:
        err.append(f"EQ-5 : types {types}, il faut un producteur, un juge, un script")
    prod = next((x for x in eq if x.get("type") == "producteur"), {})
    juge = next((x for x in eq if x.get("type") == "juge"), {})
    if prod and juge and (prod.get("role") == juge.get("role") or prod.get("seance") == juge.get("seance")):
        err.append("EQ-6 : juge et producteur de même rôle ou dans la même séance")
    err += [f"EQ-7 : {x.get('role')} écarté sans raison" for x in ec if not x.get("raison", "").strip()]
    if not (d.get("valide_par") or []) or isinstance(d.get("valide_par"), list):
        err.append("EQ-8 : équipe non validée (valide_par vide)")
    return err


def verifier(r):
    err = []
    for f in sorted((r / "contrats").glob("T-*/equipe.yml")):
        err += [f"{f.parent.name} : {x}" for x in controler(r, f)]
    c = json.loads((r / "etat.json").read_text(encoding="utf-8")).get("en_cours") or {}
    if c and not (r / f"contrats/{c.get('ticket')}/equipe.yml").exists():
        err.append(f"EQ-9 : le ticket en cours {c.get('ticket')} n'a pas d'équipe")
    return err


def prouver():
    f0 = sorted((RACINE / "contrats").glob("T-*/equipe.yml"))[0]
    rel = f0.relative_to(RACINE).as_posix()
    pieges = {
        "EQ-1": ("  - role: Software Engineer", "  - role: Magicien"),
        "EQ-2": ("pool_sha256: ", "pool_sha256: 0"),
        "EQ-3": ("    risque: R2", "    risque: R9"),
        "EQ-4": ("plafond: 3", "plafond: 2"),
        "EQ-5": ("    type: script", "    type: producteur"),
        "EQ-6": ("    seance: jugement de T-001-1, distincte de la production", "    seance: production de T-001-1"),
        "EQ-7": ("    raison: aucun service ni couche application/ dans ce ticket", "    raison:"),
        "EQ-8": (re.compile(r"^valide_par: .*$", re.M), "valide_par:"),
        "EQ-9": None,
    }
    ok = True
    for regle, pg in pieges.items():
        d = Path(tempfile.mkdtemp()) / "p"
        shutil.copytree(RACINE, d, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        f = d / rel; t = f.read_text(encoding="utf-8")
        if pg is None:
            f.unlink()
        else:
            a, b = pg
            t2 = a.sub(b, t, count=1) if hasattr(a, "sub") else t.replace(a, b, 1)
            assert t2 != t, f"piège {regle} : motif absent"
            f.write_text(t2, encoding="utf-8")
        refuse = any(regle in x for x in verifier(d))
        print(("OK    " if refuse else "ÉCHEC ") + f"{regle} refuse son cas piégé"); ok &= refuse
    return ok


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--prouver"]:
        sys.exit(0 if prouver() else 1)
    if a == ["--verifier"]:
        err = verifier(RACINE)
        print("\n".join(err) or "bouton 33 (script) : OUI")
        sys.exit(1 if err else 0)
    print(__doc__); sys.exit(2)
