# Étape 24 du SaaS v1 : contrôle de forme des tickets avant le backlog ordonné (prouve la forme, pas la justesse).
"""Usage : python -X utf8 scripts/check_ticket.py            → code 0 si aucun ticket de backlog/tickets/ n'est refusé.
         python -X utf8 scripts/check_ticket.py --prouver   → code 0 si chaque règle refuse son cas piégé.
Comparé à : backlog/gabarit-ticket.md (champs), backlog/DoR.md (empreinte), registres/lineage.json (S-xx, F-xx).
La taille peut rester vide ici : elle est estimée à l'étape 26 et exigée à l'étape 27 (DR-7)."""
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "verrous"))
from commun import RACINE, entete, sha

HORIZON = "horizon/2026-12-09-v1.md"
MOTS_INTERDITS = ["rapide", "propre", "etc."]
QUESTIONS_OUVERTES = ("combien", "quel ", "quelle", "quels", "quelles", "comment", "pourquoi", "où ")


def gabarit(r):
    """Champs d'en-tête et sections du gabarit fermé (bloc de code de gabarit-ticket.md)."""
    g = re.search(r"```\n(.*?)```", (r / "backlog/gabarit-ticket.md").read_text(encoding="utf-8"), re.S).group(1)
    return list((entete(g) or {}).keys()), re.findall(r"^## (.+)$", g, re.M)


def sections(t):
    return dict(re.findall(r"^## (.+?)\n(.*?)(?=^## |\Z)", t, re.S | re.M))


def puces(s):
    return [l[2:].strip() for l in (s or "").splitlines() if l.startswith("- ")]


def liste(e, cle):
    return [x.strip() for x in e.get(cle, "").split(",") if x.strip()]


def frais(r, e, rel):
    return (r / rel).exists() and e.get("parent_hash") == sha((r / rel).read_bytes())


def chemin_concret(p):
    return bool(re.fullmatch(r"[\w.\-]+(/[\w.\-]+)*/?", p)) and "/" in p and ".." not in p


def deps(t):
    return [x.split()[0] for x in puces(sections(t).get("Dépendances")) if x != "aucune"]


def verifier(r):
    """Ticket → liste de raisons de refus ; plus la clé « _backlog » pour les règles entre tickets."""
    cles, secs = gabarit(r)
    noeuds = set(json.loads((r / "registres/lineage.json").read_text(encoding="utf-8"))["graphe"])
    dor = sha((r / "backlog/DoR.md").read_bytes())[:12]
    tk = {p.stem: p.read_text(encoding="utf-8") for p in sorted((r / "backlog/tickets").glob("T-*.md"))}
    ref = {k: [] for k in tk}
    ref["_backlog"] = []
    # chaîne amont commune : epic → PG-001 → H-001@v1
    pg = entete((r / "backlog/product-goal.md").read_text(encoding="utf-8")) or {}
    pg_ok = pg.get("parent") == "H-001@v1" and frais(r, pg, HORIZON)
    for k, t in tk.items():
        e, s, x = entete(t) or {}, sections(t), ref[k]
        # champs obligatoires, rien d'autre (gabarit fermé)
        manq = [c for c in cles if c not in e] + [f"## {c}" for c in secs if c not in s]
        trop = [c for c in e if c not in cles] + [f"## {c}" for c in s if c not in secs]
        vides = [c for c in cles if c in e and c != "taille" and not e[c]] + \
                [f"## {c}" for c in secs if c in s and not s[c].strip()]
        if manq: x.append(f"champ manquant : {', '.join(manq)}")
        if trop: x.append(f"champ hors gabarit : {', '.join(trop)}")
        if vides: x.append(f"champ vide : {', '.join(vides)}")
        if e.get("id") != k: x.append(f"id « {e.get('id')} » ≠ nom du fichier")
        if e.get("dor") and e["dor"] != dor: x.append("DoR appliquée périmée")
        if e.get("taille") and e["taille"] not in ("1", "2", "3", "5", "≤ 1 jour"):
            x.append(f"taille « {e['taille']} » hors échelle")
        # mots interdits (en-tête compris)
        for m in MOTS_INTERDITS:
            if re.search(rf"(?<!\w){re.escape(m)}" + (r"(?!\w)" if m[-1].isalnum() else ""), t, re.I):
                x.append(f"mot interdit « {m} »")
        # critères en question fermée
        for c in puces(s.get("Critères")):
            low = c.lower()
            if not (all(w in low for w in ("étant donné", "quand", "alors")) and c.endswith("?")):
                x.append(f"critère pas en Étant donné / Quand / Alors … ? : « {c[:50]}… »")
            elif any(q in low.split("alors", 1)[1] for q in QUESTIONS_OUVERTES):
                x.append(f"critère en question ouverte : « {c[:50]}… »")
        # périmètre en chemins concrets
        for p in puces(s.get("Fichiers autorisés")):
            if not chemin_concret(p): x.append(f"fichier autorisé pas un chemin concret : « {p} »")
        # parent existant, et chemin complet jusqu'à H-001
        ep = f"backlog/epics/{e.get('parent', '')}.md"
        ee = entete((r / ep).read_text(encoding="utf-8")) if (r / ep).exists() else None
        if not ee or not frais(r, e, ep): x.append(f"epic parente « {e.get('parent')} » absente ou périmée")
        elif not (ee.get("parent") == "PG-001" and frais(r, ee, "backlog/product-goal.md") and pg_ok):
            x.append("chaîne epic → PG-001 → H-001@v1 cassée ou périmée")
        inconnus = [i for i in liste(e, "srd") if f"S-001/{i}" not in noeuds] + \
                   [i for i in liste(e, "prd") if f"P-001/{i}" not in noeuds]
        if inconnus: x.append(f"absents du linéage : {', '.join(inconnus)}")
        # dépendances existantes
        for d in deps(t):
            if d not in tk: x.append(f"dépendance inconnue : {d}")
    # dépendances sans boucle
    graphe = {k: [d for d in deps(t) if d in tk] for k, t in tk.items()}
    etat = {}

    def boucle(n, pile):
        etat[n] = 1
        for d in graphe[n]:
            if etat.get(d) == 1:
                return pile[pile.index(d):] + [d]
            if not etat.get(d) and (c := boucle(d, pile + [d])):
                return c
        etat[n] = 2
        return None

    for n in graphe:
        if not etat.get(n) and (c := boucle(n, [n])):
            for m in set(c): ref[m].append(f"boucle de dépendances : {' → '.join(c)}")
            break
    # chevauchements de périmètre : un même fichier dans deux tickets non ordonnés par leurs dépendances
    def amont(n, vu=None):
        vu = set() if vu is None else vu
        for d in graphe.get(n, []):
            if d not in vu:
                vu.add(d)
                amont(d, vu)
        return vu

    if not any("boucle" in y for v in ref.values() for y in v):
        perim = {k: set(puces(sections(t).get("Fichiers autorisés"))) for k, t in tk.items()}
        ks = sorted(tk)
        for i, a in enumerate(ks):
            for b in ks[i + 1:]:
                communs = {p for p in perim[a] for q in perim[b] if p == q or p.startswith(q) and q.endswith("/")
                           or q.startswith(p) and p.endswith("/")}
                if communs and a not in amont(b) and b not in amont(a):
                    msg = f"chevauchement non ordonné avec {{}} : {', '.join(sorted(communs))}"
                    ref[a].append(msg.format(b))
                    ref[b].append(msg.format(a))
    # couverture SRD → tickets
    from backlog import SRD_SANS_TICKET
    srd = set(re.findall(r"^\| (S-\d+) \|", (r / "docs/srd/SRD.md").read_text(encoding="utf-8"), re.M))
    cites = {i for t in tk.values() for i in liste(entete(t) or {}, "srd")}
    perdus = sorted(srd - cites - set(SRD_SANS_TICKET))
    if perdus: ref["_backlog"].append(f"S-xx sans ticket : {', '.join(perdus)}")
    return ref


def prouver():
    """Le backlog réel passe ; chaque piège fait refuser le ticket visé pour la raison visée."""
    pieges = {
        "champ manquant": ("T-001", "## Hors périmètre\n", "## Hors champ\n"),
        "champ hors gabarit": ("T-001", "\ntaille:", "\npriorité: 1\ntaille:"),
        "champ vide": ("T-001", "prd: F-1", "prd:"),
        "id": ("T-001", "id: T-001", "id: T-101"),
        "DoR appliquée périmée": ("T-001", "dor: ", "dor: 0"),
        "taille « 8 » hors échelle": ("T-001", "taille:", "taille: 8"),
        "mot interdit « etc. »": ("T-001", "outil/licence.py", "outil/licence.py, etc."),
        "critère pas en": ("T-001", "le code 10 ?", "le code 10."),
        "critère en question ouverte": ("T-001", "alors l'étape démarre-t-elle ?", "alors combien de temps prend l'étape ?"),
        "pas un chemin concret": ("T-001", "- outil/erreurs.py", "- les fichiers d'erreurs"),
        "epic parente": ("T-001", "parent: E-01", "parent: E-99"),
        "absents du linéage": ("T-001", "srd: S-2,", "srd: S-99,"),
        "dépendance inconnue": ("T-002", "- T-001 (", "- T-099 ("),
        "boucle de dépendances": ("T-001", "## Dépendances\n- aucune", "## Dépendances\n- T-003 (piège)"),
        "chevauchement non ordonné avec T-007": ("T-009", "- T-007 (", "- aucune ("),
        "S-xx sans ticket": ("T-006", "srd: S-7", "srd: S-8"),
    }
    res = [("sain", not any(verifier(RACINE).values()))]
    for nom, (k, a, b) in pieges.items():
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            for p in ("backlog", "docs", "horizon", "registres", "scripts"):
                shutil.copytree(RACINE / p, r / p, ignore=shutil.ignore_patterns("__pycache__"))
            f = r / f"backlog/tickets/{k}.md"
            t = f.read_text(encoding="utf-8")
            assert a in t, (nom, a)
            f.write_text(t.replace(a, b, 1), encoding="utf-8")
            v = verifier(r)
            cible = "_backlog" if nom == "S-xx sans ticket" else k
            res.append((nom, any(nom in y for y in v[cible])))
    return res


if __name__ == "__main__":
    if "--prouver" in sys.argv:
        res = prouver()
        print(" · ".join(f"{k} {'✓' if ok else '✗'}" for k, ok in res))
        sys.exit(0 if all(ok for _, ok in res) else 1)
    v = verifier(RACINE)
    for k, raisons in v.items():
        if k == "_backlog":
            continue
        print(f"{'🟩 conforme' if not raisons else '🟥 refusé '} {k}" + "".join(f"\n      · {y}" for y in raisons))
    for y in v["_backlog"]:
        print(f"🟥 backlog · {y}")
    n = sum(1 for k, y in v.items() if y and k != "_backlog")
    print(f"bouton 24 : {'OUI' if not any(v.values()) else 'NON'} ({n} ticket(s) refusé(s))")
    sys.exit(1 if any(v.values()) else 0)
