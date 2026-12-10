# Étape 32 du SaaS v1 : donner le go du ticket du jour. Sans vert, pas de go (le bouton reste gris).
"""Usage : python -X utf8 scripts/go.py --ecran S-nn T-xxx-n            → affiche l'écran du go (fil, DoR rejouée, budget)
         python -X utf8 scripts/go.py --signer S-nn T-xxx-n "<qui>"  → si tout est vert, écrit etat.json « en_cours » avec les empreintes
         python -X utf8 scripts/go.py --verifier S-nn                → code 0 si le ticket en cours passe encore le bouton 32
         python -X utf8 scripts/go.py --prouver                      → code 0 si chaque règle refuse son cas piégé
Règles : GO-1 DoR du ticket parent verte au moment du go (scripts/dor.py) ; GO-2 linéage frais : ticket du jour → T-xxx → E-xx → PG-001 → H-001,
empreintes à jour ; GO-3 dépendances terminées : tickets du jour d'ordre plus petit sur le même fichier « fait », et tickets cités en
« Dépendances » du parent entièrement faits ; GO-4 aucun autre ticket en cours ; GO-5 go signé (champ « signe_par ») ; GO-6 ticket = celui retenu
par le dernier daily du sprint ; GO-7 (vérification après coup) les empreintes notées dans etat.json sont encore celles des fichiers."""
import json
import re
import shutil
import sys
import tempfile
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / "verrous"))
from commun import RACINE, entete, sha
from daily import etat as etat_daily, git
from decoupe import chaine
import dor


def fichier(r, nid):
    """Fichier d'un maillon du fil (ticket du jour, ticket, epic, Product Goal, horizon)."""
    if re.fullmatch(r"T-\d+-\d+", nid):
        return r / f"tickets/{nid}.md"
    if re.fullmatch(r"T-\d+", nid):
        return r / f"backlog/tickets/{nid}.md"
    if nid == "PG-001":
        return r / "backlog/product-goal.md"
    if nid.startswith("E-"):
        return next((f for f in (r / "backlog/epics").glob("*.md") if (entete(f.read_text(encoding="utf-8")) or {}).get("id") == nid), None)
    m = re.fullmatch(r"H-001@v(\d+)", nid)
    if m:
        return next(iter(sorted((r / "horizon").glob(f"*-v{m.group(1)}.md"))), None)
    return None


def fil(r, tid):
    e = entete(fichier(r, tid).read_text(encoding="utf-8")) or {}
    p = e.get("parent", "")
    err = None if fichier(r, p) and e.get("parent_hash") == sha(fichier(r, p).read_bytes()) else f"{tid} → {p} absent ou périmé"
    vus, ch = chaine(r, p)
    return [tid] + vus, err or ch


def controler(r, sprint, tid, signe_par, etat_json):
    err = []
    tj = fichier(r, tid)
    if not tj or not tj.exists():
        return [f"GO-6 : {tid} n'existe pas"], []
    p = (entete(tj.read_text(encoding="utf-8")) or {}).get("parent", "")
    rouge = dor.verifier_ticket(r / f"backlog/tickets/{p}.md", r)
    if rouge:
        err.append(f"GO-1 : DoR rouge pour {p} : {rouge}")
    maillons, ch = fil(r, tid)
    if ch:
        err.append(f"GO-2 : linéage périmé : {ch}")
    s = etat_daily(r, sprint, git(r, "rev-parse", "HEAD").strip())
    if tid in s["bloque"]:
        err.append(f"GO-3 : {tid} attend un ticket du jour d'ordre plus petit sur le même fichier")
    for d in dor.puces((r / f"backlog/tickets/{p}.md").read_text(encoding="utf-8"), "Dépendances"):
        dep = d.split()[0]
        if dep != "aucune" and (not [x for x in s["fait"] if x.startswith(dep + "-")] or [x for x in s["restant"] if x.startswith(dep + "-")]):
            err.append(f"GO-3 : dépendance {dep} non terminée")
    autre = (etat_json.get("en_cours") or {}).get("ticket")
    if autre and autre != tid:
        err.append(f"GO-4 : {autre} est déjà en cours")
    if not (signe_par or "").strip():
        err.append("GO-5 : go non signé")
    dailys = sorted((r / f"sprints/{sprint}/daily").glob("*.md"))
    retenu = (re.search(r"^- retenu : (\S+)", dailys[-1].read_text(encoding="utf-8"), re.M) or [None, None])[1] if dailys else None
    if retenu != tid:
        err.append(f"GO-6 : le dernier daily a retenu {retenu}, pas {tid}")
    return err, maillons


def empreintes(r, maillons):
    return {m: sha(fichier(r, m).read_bytes()) for m in maillons if fichier(r, m)}


def ecran(sprint, tid):
    e = json.loads((RACINE / "etat.json").read_text(encoding="utf-8"))
    err, maillons = controler(RACINE, sprint, tid, "x", e)
    s = etat_daily(RACINE, sprint, git(RACINE, "rev-parse", "HEAD").strip())
    print("Fil jusqu'à l'horizon :")
    for m in maillons:
        f = fichier(RACINE, m)
        titre = re.search(r"^# (.+)$", f.read_text(encoding="utf-8"), re.M).group(1) if f else m
        print(f"  {m:10} {titre}")
    print(f"DoR rejouée : {'verte' if not any(x.startswith('GO-1') for x in err) else 'ROUGE'}")
    print(f"Budget maximal de la séance : {round(s['budget_sprint_usd'] - s['depense_sprint_usd'], 2)} $ (reste du budget du sprint)")
    print("Bouton « Go » : " + ("actif" if not err else "GRIS\n  " + "\n  ".join(err)))


def signer(sprint, tid, qui):
    f = RACINE / "etat.json"
    e = json.loads(f.read_text(encoding="utf-8"))
    err, maillons = controler(RACINE, sprint, tid, qui, e)
    if err:
        print("Bouton gris :\n  " + "\n  ".join(err)); sys.exit(1)
    e["en_cours"] = {"ticket": tid, "sprint": sprint, "signe_par": qui, "date": datetime.now().isoformat(timespec="seconds"),
                     "dor": sha((RACINE / "backlog/DoR.md").read_bytes()), "empreintes": empreintes(RACINE, maillons)}
    f.write_text(json.dumps(e, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"go : {tid} en cours (etat.json)")


def verifier(r, sprint):
    e = json.loads((r / "etat.json").read_text(encoding="utf-8"))
    c = e.get("en_cours")
    if not c:
        return ["aucun ticket en cours"]
    if isinstance(c, list):
        return [f"GO-4 : {len(c)} tickets en cours, un seul permis"]
    err = [x for x in controler(r, sprint, c["ticket"], c.get("signe_par"), e)[0]]
    err += [f"GO-7 : empreinte de {m} changée depuis le go" for m, h in c["empreintes"].items() if sha(fichier(r, m).read_bytes()) != h]
    if c.get("dor") != sha((r / "backlog/DoR.md").read_bytes()):
        err.append("GO-7 : DoR changée depuis le go")
    return err


def prouver():
    def copie():
        d = Path(tempfile.mkdtemp()) / "p"
        shutil.copytree(RACINE, d, ignore=shutil.ignore_patterns("__pycache__"))
        return d
    e0 = json.loads((RACINE / "etat.json").read_text(encoding="utf-8"))
    tid = e0["en_cours"]["ticket"]
    p = entete((RACINE / f"tickets/{tid}.md").read_text(encoding="utf-8"))["parent"]

    def ecrire(r, rel, avant, apres):
        f = r / rel; t = f.read_text(encoding="utf-8"); assert avant in t, rel; f.write_text(t.replace(avant, apres, 1), encoding="utf-8")

    pieges = {
        "GO-1": lambda r: ecrire(r, f"backlog/tickets/{p}.md", "## Questions ouvertes\n- aucune", "## Questions ouvertes\n- laquelle ?"),
        "GO-2": lambda r: ecrire(r, f"tickets/{tid}.md", "parent_hash: ", "parent_hash: 0"),
        "GO-3": lambda r: ecrire(r, f"backlog/tickets/{p}.md", "## Dépendances\n- aucune", "## Dépendances\n- T-002"),
        "GO-4": lambda r: (r / "etat.json").write_text(json.dumps(dict(e0, en_cours=[e0["en_cours"], dict(e0["en_cours"], ticket="T-002-1")])), encoding="utf-8"),
        "GO-5": lambda r: (r / "etat.json").write_text(json.dumps(dict(e0, en_cours=dict(e0["en_cours"], signe_par=""))), encoding="utf-8"),
        "GO-6": lambda r: [ecrire(r, f"sprints/S-01/daily/{f.name}", f"- retenu : {tid}", "- retenu : T-001-2")
                           for f in sorted((r / "sprints/S-01/daily").glob("*.md"))[-1:]],
        "GO-7": lambda r: ecrire(r, "backlog/DoR.md", "\n", "\n\n"),
    }
    ok = True
    for regle, piege in pieges.items():
        r = copie(); piege(r)
        refuse = any(x.startswith(regle) for x in verifier(r, "S-01"))
        print(("OK    " if refuse else "ÉCHEC ") + f"{regle} refuse son cas piégé"); ok &= refuse
    return ok


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--prouver"]:
        sys.exit(0 if prouver() else 1)
    if a[:1] == ["--ecran"]:
        ecran(a[1], a[2]); sys.exit(0)
    if a[:1] == ["--signer"]:
        signer(a[1], a[2], a[3]); sys.exit(0)
    if a[:1] == ["--verifier"]:
        err = verifier(RACINE, a[1])
        print("\n".join(err) or "bouton 32 (script) : OUI")
        sys.exit(1 if err else 0)
    print(__doc__); sys.exit(2)
