# Étape 31 du SaaS v1 : Daily Scrum en duo. L'état vient de git (jamais d'un récit d'agent).
"""Usage : python -X utf8 scripts/daily.py --ecran S-nn       → affiche l'écran et ouvre sprints/S-nn/daily/AAAA-MM-JJ.md (brouillon)
         python -X utf8 scripts/daily.py --clore S-nn DATE  → horodate la fin, puis contrôle
         python -X utf8 scripts/daily.py --verifier S-nn    → code 0 si chaque daily du sprint passe le bouton 31
         python -X utf8 scripts/daily.py --prouver          → code 0 si chaque règle refuse son cas piégé
État, calculé à la révision git notée dans le daily (« rev ») :
  fait     = ticket du jour cité par un commit « fait: T-xxx-n » ;
  en cours = etat.json, champ « en_cours » ;
  bloqué   = non fait, et un ticket du jour d'ordre plus petit, non fait, partage un fichier de son périmètre ;
  proposé  = le plus petit ordre ni fait ni bloqué ;
  fuites   = contournements du registre depuis le planning (étape ≥ 28) : le registre n'a pas de champ de fermeture ;
  budget   = dépense du registre des appels moins la dépense figée au planning (capacite.json), face au budget du sprint.
Règles : DS-1 l'état écrit = l'état recalculé depuis git ; DS-2 obstacles saisis (même « rien ») ; DS-3 chaque ticket bloqué a une action ;
DS-4 ticket retenu = ticket du jour du sprint, non fait ; DS-5 retenu ≠ proposé → raison écrite ; DS-6 date ≤ fin du sprint ;
DS-7 durée ouverture → clôture ≤ 15 min."""
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "verrous"))
from commun import RACINE, entete


def git(r, *a):
    return subprocess.run(["git", "-C", str(r), *a], capture_output=True, text=True, encoding="utf-8").stdout


def lire(r, rev, chemin):
    return git(r, "show", f"{rev}:{chemin}")


def section(t, nom):
    m = re.search(rf"^## {nom}\n(.*?)(?=^## |\Z)", t, re.S | re.M)
    return [l[2:].strip().strip("`") for l in (m.group(1) if m else "").splitlines() if l.startswith("- ")]


def etat(r, sprint, rev):
    jours = {}
    for chemin in git(r, "ls-tree", "--name-only", rev, "tickets/").split():
        if re.fullmatch(r"tickets/T-\d+-\d+\.md", chemin):
            t = lire(r, rev, chemin); e = entete(t) or {}
            if e.get("sprint") == sprint:
                jours[e["id"]] = (int(e["ordre"]), set(section(t, "Périmètre")))
    fait = set(re.findall(r"^fait: (T-\d+-\d+)", git(r, "log", "--format=%s", rev), re.M)) & set(jours)
    en_cours = (json.loads(lire(r, rev, "etat.json") or "{}")).get("en_cours")
    bloque = sorted(
        x for x, (o, p) in jours.items() if x not in fait
        and any(y not in fait and oy < o and p & py for y, (oy, py) in jours.items()))
    libres = sorted((o, x) for x, (o, _) in jours.items() if x not in fait and x not in bloque)
    fuites = [json.loads(l) for l in lire(r, rev, "registres/fuites.jsonl").splitlines() if l.strip()]
    cap = json.loads(lire(r, rev, f"sprints/{sprint}/capacite.json"))
    appels = sum(json.loads(l)["cout_usd"] for l in lire(r, rev, "registres/appels-agent.jsonl").splitlines() if l.strip())
    sb = lire(r, rev, f"sprints/{sprint}/sprint-backlog.md")
    return {
        "sprint_goal": (re.search(r"^\*\*(SG-\d+)\*\* : ", sb, re.M) or [None, None])[1],
        "fait": sorted(fait),
        "en_cours": en_cours,
        "restant": sorted(x for x in jours if x not in fait),
        "bloque": bloque,
        "propose": libres[0][1] if libres else None,
        "fuites_ouvertes": sum(1 for f in fuites if f.get("type") == "contournement" and int(re.match(r"\d*", str(f.get("etape", ""))).group() or 0) >= 28),
        "budget_sprint_usd": float(re.search(r"^\| budget \| ([\d.]+) \$", sb, re.M).group(1)),
        "depense_sprint_usd": round(appels - cap["depense_usd"], 2),
        "fin_sprint": cap["fin"],
    }


def bloc_json(t):
    m = re.search(r"^## État.*?\n```json\n(.*?)\n```", t, re.S | re.M)
    return json.loads(m.group(1)) if m else None


def controler(r, sprint, t):
    e = entete(t) or {}
    ecrit, err = bloc_json(t), []
    calcule = etat(r, sprint, e.get("rev", "")) if e.get("rev") else None
    if not ecrit or ecrit != calcule:
        err.append("DS-1 : l'état écrit diffère de l'état recalculé depuis git à la révision « rev »")
    obst = "\n".join(l for l in (re.search(r"^## Obstacles.*?\n(.*?)(?=^## |\Z)", t, re.S | re.M) or [None, ""])[1].splitlines()
                     if l.strip() and not l.startswith("<!--")).strip()
    if not obst:
        err.append("DS-2 : obstacles non saisis (écrire « rien » s'il n'y en a pas)")
    actions = {a.split(" : ")[0].strip() for a in section(t, "Actions") if " : " in a and a.split(" : ", 1)[1].strip()}
    err += [f"DS-3 : {x} est bloqué sans action" for x in (calcule or {}).get("bloque", []) if x not in actions]
    retenu = (re.search(r"^- retenu : (\S+)", t, re.M) or [None, None])[1]
    if not calcule or retenu not in calcule["restant"]:
        err.append(f"DS-4 : ticket retenu {retenu!r} hors des tickets du jour restants du sprint")
    raison = (re.search(r"^- raison : (.+)$", t, re.M) or [None, ""])[1].strip()
    if calcule and retenu != calcule["propose"] and not raison:
        err.append(f"DS-5 : {retenu} retenu au lieu de {calcule['propose']} sans raison écrite")
    if not calcule or e.get("date", "") > calcule["fin_sprint"]:
        err.append("DS-6 : date du daily après la fin du sprint")
    try:
        duree = (datetime.fromisoformat(e["cloture"]) - datetime.fromisoformat(e["ouverture"])).total_seconds() / 60
        if not 0 <= duree <= 15:
            err.append(f"DS-7 : durée {duree:.0f} min, plafond 15 min")
    except (KeyError, ValueError):
        err.append("DS-7 : ouverture ou clôture absente")
    return err


def ecran(sprint):
    rev = git(RACINE, "rev-parse", "HEAD").strip()
    s = etat(RACINE, sprint, rev)
    date = datetime.now().strftime("%Y-%m-%d")
    f = RACINE / f"sprints/{sprint}/daily/{date}.md"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(
        f"---\nid: DS-{sprint}-{date}\nsprint: {sprint}\ndate: {date}\nrev: {rev}\n"
        f"ouverture: {datetime.now().isoformat(timespec='seconds')}\n---\n"
        f"# Daily Scrum {sprint} du {date} (étape 31)\n\n"
        f"## État (calculé par scripts/daily.py depuis git, révision rev)\n```json\n{json.dumps(s, ensure_ascii=False, indent=2)}\n```\n\n"
        "## Obstacles (mots de l'utilisateur, à la question « qu'est-ce qui menace le Sprint Goal ? »)\n\n"
        "## Actions\n\n## Ticket du jour\n- proposé : " + str(s["propose"]) + "\n- retenu : \n- raison : \n\n## Plan du jour\n",
        encoding="utf-8")
    for k, v in s.items():
        print(f"{k:20} {v}")
    print(f"\nQuestion : qu'est-ce qui menace le Sprint Goal ?   (chronomètre : 15 min)\nBrouillon : {f.relative_to(RACINE).as_posix()}")


def prouver():
    f = sorted((RACINE / "sprints/S-01/daily").glob("*.md"))[-1]
    t0 = f.read_text(encoding="utf-8")
    s = bloc_json(t0)
    pieges = {
        "DS-1": lambda t: t.replace(f'"fait": {json.dumps(s["fait"])}', '"fait": ["T-001-1"]', 1) if s["fait"] != ["T-001-1"]
                else t.replace('"fait": ["T-001-1"]', '"fait": []', 1),
        "DS-2": lambda t: re.sub(r"(^## Obstacles.*?\n).*?(?=^## )", r"\1\n", t, flags=re.S | re.M),
        "DS-3": lambda t: re.sub(r"(^## Actions\n).*?(?=^## )", r"\1\n", t, flags=re.S | re.M),
        "DS-4": lambda t: re.sub(r"^- retenu : .*$", "- retenu : T-999-1", t, flags=re.M),
        "DS-5": lambda t: re.sub(r"^- raison : .*$", "- raison : ", re.sub(r"^- retenu : .*$", "- retenu : " + next(
            x for x in s["restant"] if x != s["propose"]), t, flags=re.M), flags=re.M),
        "DS-6": lambda t: re.sub(r"^date: .*$", "date: 2099-01-01", t, count=1, flags=re.M),
        "DS-7": lambda t: re.sub(r"^cloture: .*$", "cloture: 2099-01-01T00:00:00", t, count=1, flags=re.M),
    }
    ok = True
    for regle, piege in pieges.items():
        t = piege(t0)
        assert t != t0, f"piège {regle} : texte inchangé"
        refuse = any(x.startswith(regle) for x in controler(RACINE, "S-01", t))
        print(("OK    " if refuse else "ÉCHEC ") + f"{regle} refuse son cas piégé"); ok &= refuse
    return ok


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--prouver"]:
        sys.exit(0 if prouver() else 1)
    if a[:1] == ["--ecran"]:
        ecran(a[1]); sys.exit(0)
    if a[:1] == ["--clore"]:
        f = RACINE / f"sprints/{a[1]}/daily/{a[2]}.md"
        t = f.read_text(encoding="utf-8")
        t = re.sub(r"^(ouverture: .*)$", lambda m: m.group(1) + f"\ncloture: {datetime.now().isoformat(timespec='seconds')}", t, count=1, flags=re.M)
        f.write_text(t, encoding="utf-8"); a = ["--verifier", a[1]]
    if a[:1] == ["--verifier"]:
        fichiers = sorted((RACINE / f"sprints/{a[1]}/daily").glob("*.md"))
        err = [f"{f.name} : {x}" for f in fichiers for x in controler(RACINE, a[1], f.read_text(encoding="utf-8"))]
        print("\n".join(err) or f"bouton 31 (script) : OUI ({len(fichiers)} daily)")
        sys.exit(1 if err or not fichiers else 0)
    print(__doc__); sys.exit(2)
