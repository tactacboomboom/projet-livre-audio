# Étape 28 du SaaS v1 : capacité, vélocité et budget d'un sprint d'une semaine.
"""Usage : python -X utf8 scripts/velocite.py --planifier S-nn T-xxx...  → écrit sprints/S-nn/capacite.json
         python -X utf8 scripts/velocite.py --cloturer S-nn             → ajoute la ligne du sprint à registres/velocite.jsonl
         python -X utf8 scripts/velocite.py --verifier                  → code 0 si capacite.json et velocite.jsonl se recalculent à l'identique
         python -X utf8 scripts/velocite.py --prouver                   → code 0 si chaque règle refuse son cas piégé.
Règles : VE-1 seuls les tickets Done comptent (dod.py passe et commit de fusion « Ticket: T-xxx » sur main) ;
VE-2 aucun demi-point ; VE-3 charge ≤ capacité ; VE-4 au sprint 1 (vélocité inconnue) : 3 tickets au plus, chacun ≤ 2 points ;
VE-5 seuls des tickets ready ; VE-6 vélocité = moyenne des 3 derniers sprints clos."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "verrous"))
from commun import RACINE, entete, sha

PETIT = 2  # points : « petit ticket » au sprint 1 (une demi-journée au plus)


def tailles(r):
    t = (r / "backlog/estimations.md").read_text(encoding="utf-8")
    return {m.group(1): m.group(2) for m in re.finditer(r"^\| (T-\d+) \|[^|]*\|[^|]*\| ([^|]*?) \|", t, re.M)}


def ready(r):
    t = (r / "backlog/ready.md").read_text(encoding="utf-8")
    return {m.group(1) for m in re.finditer(r"^\| \d+ \| (T-\d+) \|.*\| ready \|", t, re.M)}


def capacite_md(r):
    t = (r / "scrum/capacite.md").read_text(encoding="utf-8")
    m = re.search(r"^\| (\d+) \| ([\d-]+) \| ([\d-]+) \| (\d+) \| (\d+) \| (\d+) \|", t, re.M)
    return t, dict(sprint=int(m.group(1)), debut=m.group(2), fin=m.group(3), jours=int(m.group(4)),
                   points_par_jour=int(m.group(5)), capacite=int(m.group(6)))


def budget(r):
    b = float(re.search(r"^- budget_usd: ([\d.]+)", (r / "horizon/contrat-horizon.md").read_text(encoding="utf-8"), re.M).group(1))
    dep = sum(json.loads(l)["cout_usd"] for l in (r / "registres/appels-agent.jsonl").read_text(encoding="utf-8").splitlines() if l.strip())
    return b, dep


def historique(r):
    f = r / "registres/velocite.jsonl"
    return [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()] if f.exists() else []


def entier(x):
    """VE-2 : une taille est un entier de points, jamais un demi-point."""
    return isinstance(x, int) or (isinstance(x, str) and re.fullmatch(r"\d+", x.strip()) is not None)


def calculer(r, sprint, choix, depense=None):
    t_cap, cap = capacite_md(r)
    ta, rd, hist = tailles(r), ready(r), historique(r)
    erreurs = []
    for t in choix:
        if t not in ta or not entier(ta[t]):
            erreurs.append(f"VE-2 : {t} n'a pas une taille entière ({ta.get(t)!r})")
        if t not in rd:
            erreurs.append(f"VE-5 : {t} n'est pas ready")
    if erreurs:
        return None, erreurs
    pts = {t: int(ta[t]) for t in choix}
    charge = sum(pts.values())
    derniers = hist[-3:]
    vel = round(sum(h["points_done"] for h in derniers) / len(derniers), 2) if derniers else None
    if vel is None:
        if len(choix) > 3:
            erreurs.append(f"VE-4 : sprint 1, {len(choix)} tickets choisis, 3 au plus")
        erreurs += [f"VE-4 : sprint 1, {t} fait {p} points, petit = {PETIT} au plus" for t, p in pts.items() if p > PETIT]
    if charge > cap["capacite"]:
        erreurs.append(f"VE-3 : charge {charge} > capacité {cap['capacite']}")
    b, dep = budget(r)
    dep = dep if depense is None else depense  # dépense figée au planning : le recalcul ne bouge pas quand le registre grandit
    reste_points = sum(int(v) for v in ta.values() if entier(v))
    cout_point = round(sum(h["cout_usd"] for h in derniers) / max(1, sum(h["points_done"] for h in derniers)), 4) if derniers else None
    return dict(
        id=f"CAPJ-{sprint}", parent="CAP-001", parent_hash=sha((r / "scrum/capacite.md").read_bytes()), sprint=sprint,
        debut=cap["debut"], fin=cap["fin"], jours_ouvres=cap["jours"], capacite_points=cap["capacite"],
        velocite_moyenne_3=vel,
        prevision="hypothèse : vélocité inconnue au sprint 1" if vel is None else "moyenne des 3 derniers sprints clos",
        charge_essai={"tickets": pts, "points": charge} if vel is None else None,
        budget_usd=b, depense_usd=round(dep, 2), reste_usd=round(b - dep, 2),
        points_restants_backlog=reste_points,
        cout_usd_par_point=cout_point,
        cout_projete_jusqu_a_PG_001=round(cout_point * reste_points, 2) if cout_point is not None else
        "hypothèse : inconnu au sprint 1 (aucun point Done, donc aucun coût par point mesuré) ; plafond qui tient le budget = reste / points restants",
        cout_max_par_point_pour_tenir_le_budget=round(round(b - dep, 2) / reste_points, 4) if reste_points else None,
        source="scripts/velocite.py",
    ), erreurs


def done(r, t):
    """VE-1 : Done = la partie A de la DoD passe ET un commit de fusion « Ticket: T-xxx » existe sur main."""
    if subprocess.run([sys.executable, "-X", "utf8", str(r / "scripts/dod.py"), t], cwd=r, capture_output=True).returncode:
        return None
    log = subprocess.run(["git", "log", "main", "--merges", "--format=%H", f"--grep=^Ticket: {t}$"], cwd=r,
                         capture_output=True, text=True).stdout.split()
    return log[0] if log else None


def cloture(r, sprint, est_done=done):
    cap = json.loads((r / f"sprints/{sprint}/capacite.json").read_text(encoding="utf-8"))
    sel = re.findall(r"^\| (T-\d+) \|", (r / f"sprints/{sprint}/sprint-backlog.md").read_text(encoding="utf-8"), re.M)
    ta = tailles(r)
    comptes = {t: est_done(r, t) for t in sel}
    pts = sum(int(ta[t]) for t, c in comptes.items() if c)
    return dict(sprint=sprint, capacite_points=cap["capacite_points"], points_done=pts,
                tickets_done={t: c for t, c in comptes.items() if c}, non_done=[t for t, c in comptes.items() if not c],
                cout_usd=None)


def ecrire(chemin, d):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_bytes((json.dumps(d, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def verifier(r=RACINE):
    """Recalcul : chaque capacite.json doit sortir à l'identique du script ; chaque ligne de velocite.jsonl ne compte que des Done."""
    ok = True
    for f in sorted(r.glob("sprints/S-*/capacite.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        choix = list((d.get("charge_essai") or {}).get("tickets", {}))
        re_d, err = calculer(r, d["sprint"], choix, depense=d["depense_usd"])
        if err or re_d != d:
            print(f"ÉCHEC {f.relative_to(r).as_posix()} : {err or 'ne se recalcule pas à l’identique'}"); ok = False
        else:
            print(f"OK    {f.relative_to(r).as_posix()} : charge {re_d['charge_essai']['points'] if re_d['charge_essai'] else '—'} / capacité {re_d['capacite_points']}")
    for h in historique(r):
        for t, c in h["tickets_done"].items():
            if done(r, t) != c:
                print(f"ÉCHEC velocite.jsonl : {t} compté au sprint {h['sprint']} mais pas Done/fusionné"); ok = False
    return ok


def prouver():
    """Chaque règle refuse son cas piégé, dans une copie jetable."""
    cas = []
    with tempfile.TemporaryDirectory() as d:
        r = Path(d) / "p"
        shutil.copytree(RACINE, r, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        _, e = calculer(r, "S-01", ["T-001", "T-002", "T-003", "T-006"]); cas.append(("VE-4 plus de 3 tickets au sprint 1", any("VE-4" in x for x in e)))
        _, e = calculer(r, "S-01", ["T-004"]); cas.append(("VE-4 ticket de 3 points au sprint 1", any("VE-4" in x for x in e)))
        _, e = calculer(r, "S-01", ["T-999"]); cas.append(("VE-5 ticket non ready", any("VE-5" in x for x in e)))
        cas.append(("VE-2 demi-point refusé", not entier("1,5") and not entier("2.5")))
        (r / "registres/velocite.jsonl").write_text(json.dumps(dict(sprint="S-00", points_done=1, cout_usd=0.1, tickets_done={})) + "\n", encoding="utf-8")
        t = (r / "scrum/capacite.md").read_text(encoding="utf-8")
        (r / "scrum/capacite.md").write_text(re.sub(r"\| 3 \| 12 \|", "| 1 | 4 |", t), encoding="utf-8")
        _, e = calculer(r, "S-02", ["T-004", "T-013"]); cas.append(("VE-3 charge > capacité", any("VE-3" in x for x in e)))
        (r / "sprints/S-09").mkdir(parents=True)
        ecrire(r / "sprints/S-09/capacite.json", dict(capacite_points=12))
        (r / "sprints/S-09/sprint-backlog.md").write_text("| T-001 | x |\n", encoding="utf-8")
        h = cloture(r, "S-09", est_done=lambda _r, _t: None)
        cas.append(("VE-1 ticket non Done non compté", h["points_done"] == 0 and h["non_done"] == ["T-001"]))
        shutil.rmtree(r / "sprints/S-09")
        (r / "scrum/capacite.md").write_text(t, encoding="utf-8")
        (r / "registres/velocite.jsonl").write_text(json.dumps(dict(sprint="S-08", points_done=2, cout_usd=0.1, tickets_done={"T-001": "abc"})) + "\n", encoding="utf-8")
        cas.append(("VE-1 ligne qui compte un non-Done fait échouer --verifier", not verifier(r)))
    for nom, b in cas:
        print(("OK    " if b else "ÉCHEC ") + nom)
    return all(b for _, b in cas)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--planifier"]:
        d, err = calculer(RACINE, a[1], a[2:])
        if err:
            print("\n".join(err)); sys.exit(1)
        ecrire(RACINE / f"sprints/{a[1]}/capacite.json", d); print(json.dumps(d, ensure_ascii=False, indent=2))
    elif a[:1] == ["--cloturer"]:
        h = cloture(RACINE, a[1])
        with open(RACINE / "registres/velocite.jsonl", "ab") as f:
            f.write((json.dumps(h, ensure_ascii=False) + "\r\n").encode("utf-8"))
        print(h)
    elif a[:1] == ["--verifier"]:
        sys.exit(0 if verifier() else 1)
    elif a[:1] == ["--prouver"]:
        sys.exit(0 if prouver() else 1)
    else:
        print(__doc__); sys.exit(2)
