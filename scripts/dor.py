# Étape 22 du SaaS v1 : Definition of Ready. Une règle DR-n = un champ du gabarit = une fonction ci-dessous.
"""Usage : python -X utf8 scripts/dor.py <ticket.md>... [--redaction]  → code 0 si chaque ticket est prêt.
         python -X utf8 scripts/dor.py --correspondance                → code 0 si DoR.md ↔ gabarit ↔ RÈGLES.
         python -X utf8 scripts/dor.py --prouver                       → code 0 si chaque règle refuse son cas piégé.
--redaction : à l'étape 23 la taille reste vide (estimée au Sprint Planning) ; DR-7 est sautée."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "verrous"))
from commun import RACINE, entete, sha


def section(t, nom):
    m = re.search(rf"^## {nom}\n(.*?)(?=^## |\Z)", t, re.S | re.M)
    return m.group(1).strip() if m else None


def puces(t, nom):
    s = section(t, nom)
    return [l[2:].strip() for l in (s or "").splitlines() if l.startswith("- ")]


def ids_srd(racine):
    return set(re.findall(r"^\| (S-\d+) \|", (racine / "docs/srd/SRD.md").read_text(encoding="utf-8"), re.M))


def dr1(t, e, racine):  # parent valide
    ep = racine / f"backlog/epics/{e.get('parent', '')}.md"
    srd = [s.strip() for s in e.get("srd", "").split(",") if s.strip()]
    ok = ep.exists() and e.get("parent_hash") == sha(ep.read_bytes()) and srd and set(srd) <= ids_srd(racine)
    return ok, "epic parente existante et fraîche, S-xx existants"


def dr2(t, e, racine):  # valeur
    r = section(t, "Récit") or ""
    ok = "En tant que" in r and "je veux" in r and any(k in r for k in ("afin de", "afin d'", "afin que"))
    return ok, "« En tant que…, je veux…, afin de… »"


def dr3(t, e, racine):  # critères oui/non
    c = puces(t, "Critères")
    ok = bool(c) and all(all(k in x.lower() for k in ("étant donné", "quand", "alors")) and x.endswith("?") for x in c)
    return ok, "chaque critère Étant donné / Quand / Alors, en question"


def dr4(t, e, racine):  # fichiers autorisés
    return bool(puces(t, "Fichiers autorisés")), "au moins un fichier autorisé"


def dr5(t, e, racine):  # hors périmètre
    return bool(puces(t, "Hors périmètre")), "au moins une ligne hors périmètre"


def dr6(t, e, racine):  # dépendances
    d = puces(t, "Dépendances")
    ok = bool(d) and all(x == "aucune" or (racine / f"backlog/tickets/{x.split()[0]}.md").exists() for x in d)
    return ok, "« aucune » ou des tickets existants"


def dr7(t, e, racine):  # taille
    return e.get("taille", "") == "≤ 1 jour", "taille estimée ≤ 1 jour"


def dr8(t, e, racine):  # zéro question ouverte
    return puces(t, "Questions ouvertes") == ["aucune"], "questions ouvertes : aucune"


def dr9(t, e, racine):  # version de DoR appliquée
    return e.get("dor") == sha((racine / "backlog/DoR.md").read_bytes())[:12], "empreinte de la DoR active"


REGLES = {"DR-1": ("parent", dr1), "DR-2": ("Récit", dr2), "DR-3": ("Critères", dr3),
          "DR-4": ("Fichiers autorisés", dr4), "DR-5": ("Hors périmètre", dr5), "DR-6": ("Dépendances", dr6),
          "DR-7": ("taille", dr7), "DR-8": ("Questions ouvertes", dr8), "DR-9": ("dor", dr9)}


def verifier_ticket(f, racine=RACINE, redaction=False):
    t = Path(f).read_text(encoding="utf-8")
    e = entete(t) or {}
    return [k for k, (_, fn) in REGLES.items() if not (redaction and k == "DR-7") and not fn(t, e, racine)[0]]


def correspondance(racine=RACINE):
    dor = (racine / "backlog/DoR.md").read_text(encoding="utf-8")
    gab = (racine / "backlog/gabarit-ticket.md").read_text(encoding="utf-8")
    ecarts = sorted(set(re.findall(r"^\| (DR-\d+) \|", dor, re.M)) ^ set(REGLES))
    for k, (champ, _) in REGLES.items():
        if not (re.search(rf"^{champ}:", gab, re.M) or re.search(rf"^## {champ}$", gab, re.M)):
            ecarts.append(f"{k}: champ « {champ} » absent du gabarit")
        if not re.search(rf"^\| {k} \| [^|]*\| {re.escape(champ)} \|", dor, re.M):
            ecarts.append(f"{k}: champ « {champ} » non cité dans DoR.md")
    return ecarts


def prouver(racine=RACINE):
    """Un ticket conforme passe ; chaque règle refuse sa version piégée (et seulement elle)."""
    import shutil, tempfile
    base = (racine / "backlog/tickets/T-001.md").read_text(encoding="utf-8")
    pieges = {"DR-1": ("parent: E-01", "parent: E-99"), "DR-2": ("afin de", "pour"),
              "DR-3": ("?\n", "\n"), "DR-4": ("## Fichiers autorisés\n", "## Fichiers autorisés\n\n## X\n"),
              "DR-5": ("## Hors périmètre\n", "## Hors périmètre\n\n## X\n"),
              "DR-6": ("## Dépendances\n- ", "## Dépendances\n- T-999 "), "DR-7": ("taille: ≤ 1 jour", "taille: 3 jours"),
              "DR-8": ("## Questions ouvertes\n- aucune", "## Questions ouvertes\n- laquelle ?"),
              "DR-9": ("\ndor: ", "\ndor: 0")}
    res = []
    with tempfile.TemporaryDirectory() as d:
        r = Path(d)
        for p in ("backlog", "docs/srd"):
            shutil.copytree(racine / p, r / p)
        f = r / "backlog/tickets/T-PIEGE.md"
        sain = re.sub(r"^taille:.*$", "taille: ≤ 1 jour", base, count=1, flags=re.M)
        f.write_text(sain, encoding="utf-8")
        res.append(("sain", verifier_ticket(f, r) == []))
        for k, (a, b) in pieges.items():
            f.write_text(sain.replace(a, b, 1), encoding="utf-8")
            res.append((k, verifier_ticket(f, r) == [k]))
    return res


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--correspondance" in a:
        e = correspondance()
        print("correspondance DR ↔ champ ↔ fonction :", e or "complète")
        sys.exit(1 if e else 0)
    if "--prouver" in a:
        r = prouver()
        print(" · ".join(f"{k} {'✓' if ok else '✗'}" for k, ok in r))
        sys.exit(0 if all(ok for _, ok in r) else 1)
    red = "--redaction" in a
    ko = {f: verifier_ticket(f, redaction=red) for f in a if not f.startswith("--")}
    for f, k in ko.items():
        print(f"{'✓' if not k else '✗'} {Path(f).stem} {k or ''}")
    sys.exit(1 if any(ko.values()) else 0)
