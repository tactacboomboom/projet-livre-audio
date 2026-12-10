# Étape 34 du SaaS v1 : assembler les contrats des agents d'un ticket du jour (producteur et juge).
"""Usage : python -X utf8 scripts/contrat.py --assembler T-xxx-n   → écrit contrats/T-xxx-n/{producteur,juge}.{json,md}
         python -X utf8 scripts/contrat.py --ecran T-xxx-n       → chaque champ et sa source, différence avec le ticket
         python -X utf8 scripts/contrat.py --lu T-xxx-n "<qui>"  → note la lecture (empreinte du .md lu) dans contrats/T-xxx-n/lu.txt
         python -X utf8 scripts/contrat.py --verifier            → code 0 si chaque contrat passe le bouton 34 (partie script)
         python -X utf8 scripts/contrat.py --prouver             → code 0 si chaque règle refuse son cas piégé
Le .json est lu par les verrous (V-contrat, V-perimetre) ; le .md est le texte envoyé à l'agent, rendu depuis le .json.
Règles : CT-1 champs du contrat-type présents et non vides, plus rôle et grille ; CT-2 contrat = assemblage actuel des sources
(rien d'ajouté à la main) ; CT-3 empreintes des sources fraîches (source modifiée = contrat périmé) ; CT-4 périmètre d'écriture
du producteur = périmètre du ticket ; CT-5 critères recopiés mot pour mot ; CT-6 but en tête et en fin, même texte ;
CT-7 aucune section « raisons » ; CT-8 aucun renvoi implicite ; CT-9 chaque référence se résout (fichier, ou sortie d'un contrat) ;
CT-10 .md = rendu du .json ; CT-11 chaque .md lu dans sa version actuelle ; CT-12 le ticket en cours a ses deux contrats."""
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "verrous"))
from commun import RACINE, entete, sha
import v_contrat

SOURCES = {  # nom → chemin ; chaque contrat porte l'empreinte de chacune
    "ticket": "tickets/{t}.md",
    "srd": "docs/srd/SRD.md",
    "dod": "backlog/DoD.md",
    "protocole": "protocole/axiomes.md",
    "contrat_type": "protocole/contrat-type.md",
    "grille_type": "protocole/grille-type.md",
    "equipe": "contrats/{t}/equipe.yml",
    "contrat_horizon": "horizon/contrat-horizon.md",
}
INVARIANTS = ["R-03", "R-04", "R-07", "R-10"]
EXTRAITS = [  # (id SRD, début, fin incluse) : morceaux recopiés tels quels du SRD
    ("S-2", "Avant toute autre étape", "refusent de s'exécuter."),
    ("S-2 jointure", "post licence.json valide existe", "attestation de libre disposition"),
    ("S-18", "10 = livre non attesté libre de droits, non traité", "non traité"),
    ("S-18", "Chaque erreur écrit un message en français", "nommant la cause."),
    ("S-18 jointure", "un code d'erreur = une cause unique", "aucune erreur n'est avalée"),
    ("S-12", "Python 3 pour l'orchestrateur", "l'orchestrateur"),
]
MOTS_RENVOI = ["voir ", "cf.", "ci-dessus", "ci-dessous", "comme prévu", "comme indiqué", "comme convenu", "plus haut"]
ORDRE_MD = [("role", "Rôle"), ("extraits", "Ce que dit le système (extraits recopiés)"), ("preconditions", "Préconditions"),
            ("postconditions", "Postconditions (tout doit répondre oui)"), ("invariants", "Invariants"),
            ("fichiers_ecriture", "Périmètre d'écriture (rien d'autre)"), ("fichiers_lecture", "Fichiers à lire"),
            ("outils", "Outils"), ("limites", "Limites"), ("format", "Format de sortie"), ("sortie", "Emplacement de sortie"),
            ("budget_usd", "Budget (USD)"), ("protocole", "Protocole"), ("grille", "Grille oui/non")]


def lire(r, rel):
    return (r / rel).read_text(encoding="utf-8")


def section(t, titre):
    m = re.search(rf"^## {titre}\n(.*?)(?=^## |\Z)", t, re.S | re.M)
    return [l[2:].strip() for l in m.group(1).splitlines() if l.startswith("- ")] if m else []


def extrait(srd, ident, debut, fin):
    if ident.endswith("jointure"):
        m = re.search(rf"^### {ident.split()[0]} .*?\n.*?^Jointure : (.*)$", srd, re.S | re.M)
    else:
        m = re.search(rf"^\| {ident} \| [^|]+ \| (.*?) \|", srd, re.M)
    t = m.group(1) if m else ""
    i = t.find(debut)
    j = t.find(fin, i)
    if i < 0 or j < 0:
        raise ValueError(f"extrait introuvable dans le SRD : {ident} « {debut} »")
    return t[i:j + len(fin)]


def regle(axiomes, rid):
    m = re.search(rf"^\| {rid} \| (.*?) \|", axiomes, re.M)
    return f"{rid} : {m.group(1)}"


def equipe(r, t):
    eq = {}
    for bloc in re.findall(r"  - role: (.+)\n    type: (\w+)", lire(r, f"contrats/{t}/equipe.yml")):
        eq[bloc[1]] = bloc[0]
    return eq


def assembler(r, t):
    """Contrats du ticket t, calculés depuis les sources ; renvoie {nom: dict}."""
    tk = lire(r, f"tickets/{t}.md")
    titre = re.search(r"^# \S+ — (.+)$", tk, re.M).group(1)
    criteres, perimetre = section(tk, "Critères"), section(tk, "Périmètre")
    srd, ax = lire(r, "docs/srd/SRD.md"), lire(r, "protocole/axiomes.md")
    eq = equipe(r, t)
    emp = {k: sha((r / v.format(t=t)).read_bytes()) for k, v in SOURCES.items()}
    budget = float(re.search(r"^- budget_usd: ([\d.]+)", lire(r, "horizon/contrat-horizon.md"), re.M).group(1))
    invariants = [regle(ax, x) for x in INVARIANTS]
    protocole = f"P-001@v1 {emp['protocole']}"
    grille_type = [l for l in lire(r, "protocole/grille-type.md").splitlines() if re.match(r"^\d\. ", l)]
    p = {
        "id": f"{t}-producteur",
        "ticket": t,
        "but": f"Écrire {' et '.join(perimetre)} pour que chaque critère du ticket {t} « {titre} » réponde oui.",
        "role": eq["producteur"],
        "extraits": [f"{x} (SRD) : {extrait(srd, x, a, b)}" for x, a, b in EXTRAITS],
        "preconditions": [f"{t} est le ticket en cours (etat.json).",
                          f"Les fichiers du périmètre ({', '.join(perimetre)}) peuvent ne pas exister : tu les crées."],
        "postconditions": criteres,
        "invariants": invariants,
        "format": "Code Python 3 dans les fichiers du périmètre, rien d'autre.",
        "outils": ["Read", "Write", "Edit"],
        "fichiers_lecture": perimetre,
        "fichiers_ecriture": perimetre,
        "limites": ["Tu n'écris aucun test : les tests sont écrits par une autre séance.",
                    "Tu ne juges pas toi-même le statut juridique d'un livre : l'attestation licence.json est remplie par l'utilisateur.",
                    "Tu n'ajoutes aucune exigence absente des postconditions et des extraits."],
        "sortie": perimetre,
        "budget_usd": budget,
        "protocole": protocole,
        "grille": [f"{c} (oui/non)" for c in criteres],
    }
    j = {
        "id": f"{t}-juge",
        "ticket": t,
        "but": f"Répondre oui ou non, avec une citation de la sortie, à chaque question de la grille sur la sortie du producteur de {t}, sans la corriger.",
        "role": eq["juge"],
        "extraits": p["extraits"],
        "preconditions": [f"Les fichiers {', '.join(perimetre)} existent.", f"Le contrat contrats/{t}/producteur.md existe."],
        "postconditions": [f"juges/{t}.md contient une ligne par question de la grille : question, oui ou non, citation.",
                           "Une réponse sans citation vaut non.",
                           f"juges/{t}.md porte le champ dod avec l'empreinte {emp['dod']}."],
        "invariants": invariants + [regle(ax, "R-02")],
        "format": "Markdown : en-tête (id, parent, parent_hash, provenance, dod), puis un tableau | question | oui/non | citation |.",
        "outils": ["Read"],
        "fichiers_lecture": [f"contrats/{t}/producteur.md"] + perimetre,
        "fichiers_ecriture": [f"juges/{t}.md"],
        "limites": ["Tu ne lis ni la conversation de production ni le nom de son auteur.",
                    "Tu ne proposes aucune correction et ne donnes aucune note.",
                    "Tu juges dans une autre séance que la production."],
        "sortie": [f"juges/{t}.md"],
        "budget_usd": budget,
        "protocole": protocole,
        "grille": [f"Critère : {c} (oui/non)" for c in criteres] + [g[3:] for g in grille_type],
    }
    ca = [f"{t}/CA-{i}" for i in range(1, len(criteres) + 1)]
    s = {
        "id": f"{t}-testeur",
        "ticket": t,
        "but": f"Écrire, avant le code, un test par critère du ticket {t} dans tests/{t}/, qui échoue tant que {' et '.join(perimetre)} ne font pas ce que dit le critère, et la table contrats/{t}/controles.md (critère, test ou point humain, type de contrôle).",
        "role": eq["script"],
        "extraits": p["extraits"],
        "preconditions": [f"Les fichiers {', '.join(perimetre)} n'existent pas encore, ou ne font pas encore ce que disent les critères."],
        "postconditions": [f"Critère {i + 1} ({ca[i]}) : {c}" for i, c in enumerate(criteres)] + [
            f"Chaque critère a au moins une méthode de test nommée test_ca<numéro>_<mot>, dont la docstring commence par son identifiant ({ca[0]} à {ca[-1]}).",
            f"Chaque test échoue aujourd'hui parce que {' et '.join(perimetre)} manquent ou ne font pas ce que dit le critère.",
            f"contrats/{t}/controles.md a un en-tête (id, parent: {t}, parent_hash, provenance) et un tableau | CA | critère | contrôle | type |, une ligne par critère ; type = script, juge ou humain."],
        "invariants": invariants,
        "format": f"Python 3, module unittest de la bibliothèque standard, fichiers tests/{t}/test_*.py qui importent outil.erreurs et outil.licence ; controles.md en Markdown.",
        "outils": ["Read", "Write", "Edit"],
        "fichiers_lecture": perimetre,
        "fichiers_ecriture": [f"tests/{t}/test_*.py", f"contrats/{t}/controles.md"],
        "limites": [f"Tu n'écris ni {' ni '.join(perimetre)} ni aucun autre fichier hors du périmètre d'écriture.",
                    "Tu n'ajoutes aucun critère : un test vérifie un critère du ticket, rien d'autre.",
                    "Un test qui réussit sans code est un défaut."],
        "sortie": [f"tests/{t}/", f"contrats/{t}/controles.md"],
        "budget_usd": budget,
        "protocole": protocole,
        "grille": [f"{x} a-t-il un test ou un point humain ? (oui/non)" for x in ca] + [
            "Chaque test échoue-t-il pour la bonne raison (code absent ou faux), et pas à cause du test lui-même ? (oui/non)",
            "Chaque test vérifie-t-il son critère, et rien d'autre ? (oui/non)"],
    }
    sources = {
        "id": "scripts/contrat.py", "ticket": f"tickets/{t}.md", "role": f"contrats/{t}/equipe.yml",
        "extraits": "docs/srd/SRD.md", "preconditions": f"etat.json ; tickets/{t}.md § Périmètre",
        "postconditions": f"tickets/{t}.md § Critères", "invariants": "protocole/axiomes.md",
        "fichiers_lecture": f"tickets/{t}.md § Périmètre", "fichiers_ecriture": f"tickets/{t}.md § Périmètre",
        "limites": f"contrats/{t}/equipe.yml ; backlog/tickets/{tk and entete(tk)['parent']}.md § Hors périmètre ; protocole/axiomes.md",
        "sortie": f"tickets/{t}.md § Périmètre", "format": "docs/srd/SRD.md (S-12)",
        "outils": "protocole/contrat-type.md (outils permis) ; choix de Claude sur mandat",
        "budget_usd": "décision de l'utilisateur « Budget infini » (séance AR) : plus de plafond de sprint ni de ticket ; reste le plafond du projet, horizon/contrat-horizon.md (budget_usd, verrou V-budget)",
        "protocole": "protocole/axiomes.md", "grille": f"tickets/{t}.md § Critères",
        "but": f"tickets/{t}.md (titre, Périmètre)",
    }
    sj = dict(sources, postconditions="protocole/grille-type.md ; backlog/DoD.md (DD-4, DD-5)",
              fichiers_lecture=f"contrats/{t}/producteur.md ; tickets/{t}.md § Périmètre",
              fichiers_ecriture="backlog/DoD.md (DD-4 : juges/T-xxx.md)", sortie="backlog/DoD.md (DD-4)",
              limites="protocole/grille-type.md ; contrats/{t}/equipe.yml".format(t=t), outils="protocole/grille-type.md (lecture seule)",
              grille=f"tickets/{t}.md § Critères ; protocole/grille-type.md", format="protocole/grille-type.md ; backlog/DoD.md (DD-5)",
              but="protocole/grille-type.md", preconditions=f"tickets/{t}.md § Périmètre")
    ss = dict(sources, role=f"contrats/{t}/equipe.yml (type script)", but=f"tickets/{t}.md (Périmètre) ; plan du SaaS v1, étape 36",
              preconditions=f"tickets/{t}.md § Périmètre", postconditions=f"tickets/{t}.md § Critères ; plan du SaaS v1, étape 36 (sortie, linéage)",
              format="docs/srd/SRD.md (S-12) ; plan du SaaS v1, étape 36", fichiers_ecriture="plan du SaaS v1, étape 36 (sortie)",
              sortie="plan du SaaS v1, étape 36 (sortie)", limites="protocole/axiomes.md (R-10) ; plan du SaaS v1, étape 36 (fuite : test creux)",
              grille=f"tickets/{t}.md § Critères ; plan du SaaS v1, étape 36 (bouton)")
    for c, x in ((p, sources), (j, sj), (s, ss)):
        c["sources"] = x
        c["empreintes"] = emp
    return {"producteur": p, "juge": j, "testeur": s}


def rendre(c, t):
    e = c["empreintes"]
    lignes = ["---", f"id: {c['id']}", f"parent: {t}", f"parent_hash: {e['ticket']}",
              "provenance: scripts/contrat.py (étape 34), assemblé depuis le ticket, le SRD, la DoD, le protocole, le contrat-type, la grille-type, l'équipe et le contrat de l'horizon"]
    lignes += [f"empreinte_{k}: {v}" for k, v in e.items()]
    lignes += ["---", f"# Contrat de l'agent {c['id'].rsplit('-', 1)[1]} de {t}", "", "## But", c["but"], ""]
    for k, titre in ORDRE_MD:
        v = c[k]
        lignes += [f"## {titre}"] + ([f"- {x}" for x in v] if isinstance(v, list) else [str(v)]) + [""]
    lignes += ["## But (rappel)", c["but"], ""]
    return "\n".join(lignes)


def ecrire(r, t):
    d = r / f"contrats/{t}"
    for nom, c in assembler(r, t).items():
        (d / f"{nom}.json").write_text(json.dumps(c, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        (d / f"{nom}.md").write_text(rendre(c, t), encoding="utf-8")


def ids_permis(c):
    return {c["ticket"], c["id"], "P-001"} | set(re.findall(r"CA-\d+", " ".join(c["postconditions"]))) | {x.split()[0] for x in c["extraits"] + c["invariants"]}


def controler(r, t):
    err, d = [], r / f"contrats/{t}"
    try:
        frais = assembler(r, t)
    except (OSError, ValueError, KeyError, AttributeError) as x:
        return [f"CT-2 : sources illisibles ({x})"]
    lu = lire(r, f"contrats/{t}/lu.txt") if (d / "lu.txt").exists() else ""
    tk = lire(r, f"tickets/{t}.md")
    for nom in ("producteur", "juge", "testeur"):
        if not (d / f"{nom}.json").exists():
            err.append(f"CT-12 : contrat {nom} absent"); continue
        c = json.loads((d / f"{nom}.json").read_text(encoding="utf-8"))
        md = (d / f"{nom}.md").read_text(encoding="utf-8") if (d / f"{nom}.md").exists() else ""
        ok, raison = v_contrat.verifier(r, f"contrats/{t}/{nom}.json")
        if not ok or not c.get("role") or not c.get("grille"):
            err.append(f"CT-1 : {nom} : {raison if not ok else 'rôle ou grille vide'}")
        if {k: v for k, v in c.items() if k != "empreintes"} != {k: v for k, v in frais[nom].items() if k != "empreintes"}:
            err.append(f"CT-2 : {nom} ≠ assemblage actuel des sources (champ modifié à la main ou source changée)")
        perimes = [k for k, v in c.get("empreintes", {}).items() if v != frais[nom]["empreintes"].get(k)]
        if perimes or set(c.get("empreintes", {})) != set(SOURCES):
            err.append(f"CT-3 : {nom} périmé, sources modifiées : {perimes or 'liste des sources'}")
        if nom == "producteur" and set(c.get("fichiers_ecriture", [])) != set(section(tk, "Périmètre")):
            err.append("CT-4 : périmètre d'écriture du producteur ≠ périmètre du ticket")
        recopies = c.get("postconditions", []) + [g.removeprefix("Critère : ").removesuffix(" (oui/non)") for g in c.get("grille", [])]
        recopies += [re.sub(r"^Critère \d+ \([^)]*\) : ", "", x) for x in c.get("postconditions", [])]
        manque = [x for x in section(tk, "Critères") if x not in recopies]
        if manque:
            err.append(f"CT-5 : {nom} : critère non recopié mot pour mot : {manque[0][:60]}")
        corps = md.split("\n---\n", 1)[-1]
        titres = re.findall(r"^## (.+)$", corps, re.M)
        blocs = re.findall(r"^## [^\n]+\n(.*?)(?=^## |\Z)", corps, re.S | re.M)
        if not titres or titres[0] != "But" or titres[-1] != "But (rappel)" or blocs[0].strip() != blocs[-1].strip() or blocs[0].strip() != c.get("but"):
            err.append(f"CT-6 : {nom} : but absent en tête ou en fin, ou textes différents")
        if any(re.search(r"raison|justification|pourquoi", x, re.I) for x in titres):
            err.append(f"CT-7 : {nom} : section « raisons » présente")
        etrangers = set(re.findall(r"\b[A-Z]{1,3}-\d+(?:-\d+)?\b", corps)) - ids_permis(c)
        mots = [m for m in MOTS_RENVOI if m in corps.lower()]
        if etrangers or mots:
            err.append(f"CT-8 : {nom} : renvoi implicite : {sorted(etrangers) + mots}")
        sorties = {x for k in frais.values() for x in k["sortie"] + k["fichiers_ecriture"]} | {f"contrats/{t}/producteur.md"}
        morts = [f for f in c.get("fichiers_lecture", []) + c.get("fichiers_ecriture", []) if not (r / f).exists() and f not in sorties]
        morts += [s for s in re.findall(r"[\w./-]+\.(?:md|json|yml)", " ".join(c.get("sources", {}).values())) if "T-xxx" not in s and not (r / s).exists()]
        if morts:
            err.append(f"CT-9 : {nom} : référence qui ne se résout pas : {morts}")
        if md != rendre(c, t):
            err.append(f"CT-10 : {nom}.md ≠ rendu de {nom}.json")
        if f"{nom}.md {sha((d / f'{nom}.md').read_bytes())} " not in lu:
            err.append(f"CT-11 : {nom}.md non lu dans sa version actuelle")
    return err


def verifier(r):
    err = []
    tickets = sorted({f.parent.name for f in (r / "contrats").glob("T-*/producteur.json")} | {f.parent.name for f in (r / "contrats").glob("T-*/juge.json")})
    c = json.loads(lire(r, "etat.json")).get("en_cours") or {}
    if c.get("ticket") and c["ticket"] not in tickets:
        err.append(f"CT-12 : le ticket en cours {c['ticket']} n'a pas ses contrats")
    for t in tickets:
        err += [f"{t} : {x}" for x in controler(r, t)]
    return err


def ecran(t):
    for nom, c in assembler(RACINE, t).items():
        print(f"\n=== {nom} ({c['role']}) ===")
        for k in ["but"] + [k for k, _ in ORDRE_MD]:
            print(f"  {k:18} ← {c['sources'].get(k, '?')}")
    tk = lire(RACINE, f"tickets/{t}.md")
    p = assembler(RACINE, t)["producteur"]
    print("\nDifférence avec le ticket :")
    print("  périmètre : " + ("identique" if set(p["fichiers_ecriture"]) == set(section(tk, "Périmètre")) else "DIFFÉRENT"))
    print("  critères  : " + ("recopiés mot pour mot" if p["postconditions"] == section(tk, "Critères") else "DIFFÉRENTS"))
    print("  ajouts du contrat (absents du ticket) : rôle, extraits du SRD, invariants, outils, limites, format, budget, protocole")


def prouver():
    t = json.loads(lire(RACINE, "etat.json"))["en_cours"]["ticket"]
    pj, pm = f"contrats/{t}/producteur.json", f"contrats/{t}/producteur.md"

    def json_mod(f):
        def m(d):
            c = json.loads((d / pj).read_text(encoding="utf-8")); f(c)
            (d / pj).write_text(json.dumps(c, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            (d / pm).write_text(rendre(c, t), encoding="utf-8")
        return m

    def remplacer(rel, a, b):
        def m(d):
            x = (d / rel).read_text(encoding="utf-8"); y = x.replace(a, b, 1)
            assert x != y, f"motif absent : {a[:40]}"; (d / rel).write_text(y, encoding="utf-8")
        return m

    pieges = {
        "CT-1": json_mod(lambda c: c.update(limites="")),
        "CT-2": json_mod(lambda c: c["limites"].append("Tu écris aussi la documentation.")),
        "CT-3": remplacer("backlog/DoD.md", "# Definition of Done", "# Definition of Done (modifiée)"),
        "CT-4": json_mod(lambda c: c["fichiers_ecriture"].append("outil/cli.py")),
        "CT-5": json_mod(lambda c: (c["postconditions"].__setitem__(0, c["postconditions"][0].replace("français", "francais")),
                                    c["grille"].__setitem__(0, c["grille"][0].replace("français", "francais")))),
        "CT-6": remplacer(pm, "## But (rappel)\n", "## But (rappel)\nRelis aussi le ticket. "),
        "CT-7": remplacer(pm, "## Limites\n", "## Raisons du choix\n- le juge l'a dit\n\n## Limites\n"),
        "CT-8": remplacer(pm, "## Limites\n", "## Limites\n- Fais comme indiqué dans T-002-1.\n"),
        "CT-9": json_mod(lambda c: c["sources"].update(role="contrats/equipe-disparue.yml")),
        "CT-10": remplacer(pm, "## Outils\n", "## Outils\n- Bash\n"),
        "CT-11": lambda d: (d / f"contrats/{t}/lu.txt").write_text(f"producteur.md {'0' * 64} ancienne version\n", encoding="utf-8"),
        "CT-12": lambda d: [(d / f"contrats/{t}/{n}").unlink() for n in ("producteur.json", "juge.json")],
    }
    ok = True
    for regle, piege in pieges.items():
        d = Path(tempfile.mkdtemp()) / "p"
        shutil.copytree(RACINE, d, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        piege(d)
        refuse = any(regle in x for x in verifier(d))
        print(("OK    " if refuse else "ÉCHEC ") + f"{regle} refuse son cas piégé"); ok &= refuse
    return ok


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--assembler"] and len(a) == 2:
        ecrire(RACINE, a[1]); print(f"contrats/{a[1]}/producteur et juge écrits"); sys.exit(0)
    if a[:1] == ["--ecran"] and len(a) == 2:
        ecran(a[1]); sys.exit(0)
    if a[:1] == ["--lu"] and len(a) == 3:
        d = RACINE / f"contrats/{a[1]}"
        with open(d / "lu.txt", "a", encoding="utf-8", newline="\r\n") as f:
            for n in ("producteur", "juge", "testeur"):
                f.write(f"{n}.md {sha((d / f'{n}.md').read_bytes())} {a[2]}\n")
        sys.exit(0)
    if a == ["--prouver"]:
        sys.exit(0 if prouver() else 1)
    if a == ["--verifier"]:
        err = verifier(RACINE)
        print("\n".join(err) or "bouton 34 (script) : OUI")
        sys.exit(1 if err else 0)
    print(__doc__); sys.exit(2)
