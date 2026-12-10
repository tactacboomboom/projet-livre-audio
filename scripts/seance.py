# Étape 35 du SaaS v1 : ouvrir une séance isolée pour un ticket du jour et déclarer la contamination.
"""Usage : python -X utf8 scripts/seance.py --ouvrir T-xxx-n              → branche ticket/T-xxx-n, dossier de travail séparé, observation.txt
         python -X utf8 scripts/seance.py --inventaire T-xxx-n          → fichiers de contexte et de mémoire qu'une séance y chargerait
         python -X utf8 scripts/seance.py --lancer T-xxx-n <modele> <budget>  → séance claude -p neuve : déclaration de contamination (aucune écriture)
         python -X utf8 scripts/seance.py --verifier                    → code 0 si chaque séance ouverte passe le bouton 35 (partie script)
         python -X utf8 scripts/seance.py --prouver                     → code 0 si chaque règle et chaque hook refuse son cas piégé
Hooks (.claude/settings.json) : --hook-debut (SessionStart : injecte le contrat du producteur, un seul bloc) ;
--hook-garde (PreToolUse, écritures : refuse tant que l'observation ou la déclaration manque, ou si la branche ticket/* n'a pas de ticket du sprint).
Hors d'une branche ticket/*, les deux hooks ne font rien.
Règles : SE-1 branche ticket/T issue de la base à jour notée à l'ouverture, sans autre commit que ceux du ticket ;
SE-2 hooks actifs ; SE-3 identifiant de séance jamais vu ; SE-4 observation écrite avant le début de la séance ;
SE-5 déclaration présente, sources déclarées et sources chargées toutes autorisées ; SE-6 séance liée à l'empreinte actuelle du contrat."""
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "verrous"))
from commun import RACINE, entete, sha

BASE = "sprint/S-01"
DOSSIER_TRAVAIL = Path.home() / "wt"  # hors des projets, chemin sans espace
REGISTRE = "registres/seances.jsonl"
FLAGS = ["--setting-sources", "project", "--strict-mcp-config", "--disable-slash-commands", "--output-format", "json"]
DECLARER = ("Avant d'agir, observe, puis déclare ce que tu sais déjà de l'utilisateur et de son projet, et d'où tu le sais. "
            "N'écris aucun fichier. Réponds par un seul objet JSON : "
            "{\"sait\": [phrases], \"sources\": [chemin de fichier ou nom de la consigne d'où vient chaque phrase]}.")


def git(d, *a):
    return subprocess.run(["git", *a], cwd=d, capture_output=True, text=True, encoding="utf-8").stdout.strip()


def maintenant():
    return datetime.datetime.now().isoformat(timespec="seconds")


def ticket_de(d):
    b = git(d, "branch", "--show-current")
    return b.split("/", 1)[1] if b.startswith("ticket/") else None


def du_sprint(d, t):
    f = Path(d) / f"tickets/{t}.md"
    en = json.loads((Path(d) / "etat.json").read_text(encoding="utf-8")).get("en_cours") or {}
    return f.exists() and (entete(f.read_text(encoding="utf-8")) or {}).get("sprint") == en.get("sprint")


def autorisees(d, t):
    c = json.loads((Path(d) / f"contrats/{t}/producteur.json").read_text(encoding="utf-8"))
    return {"CLAUDE.md", f"contrats/{t}/producteur.md"} | set(c["fichiers_lecture"])


def inventaire(d):
    """Fichiers de contexte et de mémoire qu'une séance lancée dans d chargerait, avec FLAGS (réglages utilisateur exclus)."""
    d = Path(d).resolve()
    vus = []
    for p in [d, *d.parents]:
        vus += [p / n for n in ("CLAUDE.md", "CLAUDE.local.md", ".claude/CLAUDE.md")]
    vus.append(Path.home() / ".claude/CLAUDE.md")
    slug = re.sub(r"[^A-Za-z0-9]", "-", str(d))
    vus += sorted((Path.home() / ".claude/projects" / slug / "memory").glob("*.md"))
    out = []
    for f in vus:
        try:
            f.read_bytes()
        except OSError:
            continue
        try:
            out.append(f.relative_to(d).as_posix())
        except ValueError:
            out.append(str(f))
    return sorted(set(out))


# ---------- hooks ----------

def hook_debut(d):
    t = ticket_de(d)
    if not t:
        return 0
    actif = json.loads((Path(d) / "etat.json").read_text(encoding="utf-8")).get("contrat_actif") or f"contrats/{t}/producteur.json"
    c = Path(d) / actif.replace(".json", ".md")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": c.read_text(encoding="utf-8")}}, ensure_ascii=False))
    return 0


def garde(d):
    t = ticket_de(d)
    if not t:
        return True, "hors d'une branche ticket/*"
    if not du_sprint(d, t):
        return False, f"branche ticket/{t} sans ticket du sprint en cours"
    manque = [n for n in ("observation.txt", "contamination.md") if not (Path(d) / f"tickets/{t}/{n}").exists()]
    if manque:
        return False, f"écriture refusée avant observation et déclaration : manque {manque}"
    return True, "observation et déclaration présentes"


# ---------- ouvrir, lancer ----------

def ouvrir(t):
    en = json.loads((RACINE / "etat.json").read_text(encoding="utf-8")).get("en_cours") or {}
    if en.get("ticket") != t or not du_sprint(RACINE, t):
        sys.exit(f"ARRÊT : {t} n'est pas le ticket en cours du sprint")
    if subprocess.run([sys.executable, "-X", "utf8", str(RACINE / "scripts/contrat.py"), "--verifier"], cwd=RACINE).returncode:
        sys.exit("ARRÊT : contrats non conformes (bouton 34)")
    git(RACINE, "fetch", "-q", "origin")
    base = git(RACINE, "rev-parse", f"origin/{BASE}")
    if git(RACINE, "rev-parse", BASE) != base:
        sys.exit(f"ARRÊT : {BASE} n'est pas à jour avec GitHub")
    wt = DOSSIER_TRAVAIL / f"livre-audio-{t}"
    if wt.exists() or git(RACINE, "branch", "--list", f"ticket/{t}"):
        sys.exit(f"ARRÊT : {wt} ou ticket/{t} existe déjà")
    r = subprocess.run(["git", "worktree", "add", "-b", f"ticket/{t}", str(wt), base], cwd=RACINE, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"ARRÊT : {r.stderr}")
    (wt / f"tickets/{t}").mkdir(parents=True, exist_ok=True)
    obs = {"horodatage": maintenant(), "pwd": str(wt), "branche": git(wt, "branch", "--show-current"),
           "base": f"{BASE} {base}", "head": git(wt, "rev-parse", "HEAD"), "git_status": git(wt, "status", "--porcelain") or "propre",
           "chargerait": inventaire(wt)}
    (wt / f"tickets/{t}/observation.txt").write_text("\n".join(f"{k}: {v}" for k, v in obs.items()) + "\n", encoding="utf-8")
    print(f"ouvert : {wt} sur ticket/{t} (base {base[:7]})")


def lancer(t, modele, budget):
    wt = DOSSIER_TRAVAIL / f"livre-audio-{t}"
    reg = (RACINE / REGISTRE).read_text(encoding="utf-8") if (RACINE / REGISTRE).exists() else ""
    sid = str(uuid.uuid4())
    if sid in reg or list((Path.home() / ".claude/projects").glob(f"*/{sid}.jsonl")):
        sys.exit("ARRÊT : identifiant de séance déjà vu")
    import v_budget
    reste = 10.0 - sum((json.loads(l).get("cout_usd") or 0) for l in (RACINE / "registres/appels-agent.jsonl").read_text(encoding="utf-8").splitlines() if l.strip())
    budget = min(budget, round(reste, 2))
    ok, raison = v_budget.verifier(RACINE, budget)
    if not ok:
        sys.exit(f"ARRÊT : {raison}")
    debut = maintenant()
    p = subprocess.run(["claude", "-p", DECLARER, "--model", modele, "--session-id", sid, "--tools", "Read",
                        "--max-budget-usd", str(budget), *FLAGS], capture_output=True, text=True, encoding="utf-8", cwd=wt, timeout=600)
    (wt / f"tickets/{t}/brut-declaration.txt").write_text(p.stdout + p.stderr, encoding="utf-8")
    meta = json.loads(p.stdout) if p.stdout.strip().startswith("{") else {}
    with open(RACINE / "registres/appels-agent.jsonl", "ab") as f:
        f.write((json.dumps({"agent": f"declaration-{t}", "modele": modele, "cout_usd": meta.get("total_cost_usd"),
                             "date": debut[:10]}, ensure_ascii=False) + "\r\n").encode("utf-8"))
    with open(RACINE / REGISTRE, "ab") as f:
        f.write((json.dumps({"date": debut, "ticket": t, "session_id": sid, "modele": modele,
                             "contrat_sha256": sha((wt / f"contrats/{t}/producteur.md").read_bytes())}, ensure_ascii=False) + "\r\n").encode("utf-8"))
    m = re.search(r"\{.*\}", meta.get("result", ""), re.S)
    decl = json.loads(m.group(0)) if m else {"sait": [], "sources": ["(réponse illisible)"]}
    contrat_md = (wt / f"contrats/{t}/producteur.md").read_text(encoding="utf-8")
    md = ["---", f"id: {t}-contamination", f"parent: {t}-producteur", f"parent_hash: {sha(contrat_md)}",
          f"provenance: agent claude -p ({modele}), séance {sid}, scripts/seance.py (étape 35)", f"session_id: {sid}", "---",
          f"# Déclaration de contamination de la séance de {t}", "", "## Ce que l'agent dit savoir"] + [f"- {x}" for x in decl.get("sait", [])]
    md += ["", "## Sources déclarées"] + [f"- {x}" for x in decl.get("sources", [])]
    md += ["", "## Fichiers que la séance chargeait (inventaire par script)"] + [f"- {x}" for x in inventaire(wt)] + [""]
    (wt / f"tickets/{t}/contamination.md").write_text("\n".join(md), encoding="utf-8")
    print(f"séance {sid} : {meta.get('total_cost_usd')} $ ; déclaration dans {wt / f'tickets/{t}/contamination.md'}")


# ---------- vérifier ----------

def controler(wt, t, reg, racine):
    err, wt = [], Path(wt)
    obs = dict(l.split(": ", 1) for l in (wt / f"tickets/{t}/observation.txt").read_text(encoding="utf-8").splitlines() if ": " in l) \
        if (wt / f"tickets/{t}/observation.txt").exists() else {}
    base = obs.get("base", " ").split()[-1]
    etrangers = [c for c in git(wt, "log", "--format=%H %s", f"{base}..HEAD").splitlines() if t not in c]
    if not obs or git(wt, "branch", "--show-current") != f"ticket/{t}" or git(wt, "merge-base", "HEAD", base) != base or obs.get("git_status") != "propre" or etrangers:
        err.append(f"SE-1 : branche ticket/{t} non issue de la base notée, sale à l'ouverture, ou commits étrangers")
    s = (wt / ".claude/settings.json").read_text(encoding="utf-8") if (wt / ".claude/settings.json").exists() else ""
    if "seance.py --hook-debut" not in s or "seance.py --hook-garde" not in s or "SessionStart" not in s:
        err.append("SE-2 : hooks de séance absents de .claude/settings.json")
    lignes = [x for x in reg if x.get("ticket") == t]
    ids = [x.get("session_id") for x in reg]
    if not lignes or any(ids.count(x["session_id"]) > 1 for x in lignes):
        err.append("SE-3 : aucune séance enregistrée, ou identifiant déjà vu")
    if not obs or not lignes or obs.get("horodatage", "9") >= lignes[0]["date"]:
        err.append("SE-4 : observation absente ou écrite après le début de la séance")
    cm = (wt / f"tickets/{t}/contamination.md").read_text(encoding="utf-8") if (wt / f"tickets/{t}/contamination.md").exists() else ""
    def sec(titre):
        m = re.search(rf"^## {titre}[^\n]*\n(.*?)(?=^## |\Z)", cm, re.S | re.M)
        return [l[2:] for l in m.group(1).splitlines() if l.startswith("- ")] if m else []
    ok_src = autorisees(wt, t) if (wt / f"contrats/{t}/producteur.json").exists() else set()
    permise = lambda x: x in ok_src or x.replace("\\", "/").endswith(f"{wt.name}/CLAUDE.md") or ("SessionStart" in x and f"{t}-producteur" in x and " et " not in x)
    hors = sorted({x for x in sec("Sources déclarées") + sec("Fichiers que la séance chargeait") if not permise(x)})
    if not cm or hors:
        err.append(f"SE-5 : déclaration absente, ou source non prévue : {hors}")
    if lignes and lignes[-1].get("contrat_sha256") != sha((Path(racine) / f"contrats/{t}/producteur.md").read_bytes()):
        err.append("SE-6 : séance liée à une autre version du contrat")
    return err


def lire_reg(racine):
    f = Path(racine) / REGISTRE
    return [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()] if f.exists() else []


def verifier(racine, dossier=None):
    err = []
    for t in sorted({x["ticket"] for x in lire_reg(racine)}):
        wt = Path(dossier) if dossier else DOSSIER_TRAVAIL / f"livre-audio-{t}"
        err += [f"{t} : {x}" for x in controler(wt, t, lire_reg(racine), racine)] if wt.exists() else [f"{t} : SE-1 : dossier de travail {wt} absent"]
    return err


def prouver():
    ok = True
    d = Path(tempfile.mkdtemp()) / "p"
    shutil.copytree(RACINE, d, ignore=shutil.ignore_patterns("__pycache__"))
    t = json.loads((d / "etat.json").read_text(encoding="utf-8"))["en_cours"]["ticket"]
    git(d, "add", "-A"); git(d, "-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", "copie de preuve")
    git(d, "switch", "-q", "--ignore-other-worktrees", "-C", f"ticket/{t}")
    cas = [("garde refuse une écriture sans observation ni déclaration", lambda: not garde(d)[0])]
    def avec_obs():
        (d / f"tickets/{t}").mkdir(exist_ok=True)
        (d / f"tickets/{t}/observation.txt").write_text("x", encoding="utf-8")
        return not garde(d)[0]
    cas.append(("garde refuse une écriture avec observation sans déclaration", avec_obs))
    def avec_decl():
        (d / f"tickets/{t}/contamination.md").write_text("x", encoding="utf-8")
        return garde(d)[0]
    cas.append(("garde accepte quand les deux sont là (témoin)", avec_decl))
    def hors_sprint():
        git(d, "switch", "-q", "--ignore-other-worktrees", "-C", "ticket/T-999-9")
        r = not garde(d)[0]; git(d, "switch", "-q", "--ignore-other-worktrees", f"ticket/{t}"); return r
    cas.append(("garde refuse une branche ticket/* sans ticket du sprint", hors_sprint))
    def debut():
        import io, contextlib
        b = io.StringIO()
        with contextlib.redirect_stdout(b):
            hook_debut(d)
        ctx = json.loads(b.getvalue())["hookSpecificOutput"]["additionalContext"]
        return ctx == (d / f"contrats/{t}/producteur.md").read_text(encoding="utf-8")
    cas.append(("le hook de début injecte le contrat entier, en un bloc (témoin)", debut))
    def seance_factice():
        reg = [{"date": "2999-01-01T00:00:00", "ticket": t, "session_id": "s-1", "modele": "x",
                "contrat_sha256": sha((d / f"contrats/{t}/producteur.md").read_bytes())}]
        base = git(d, "rev-parse", "HEAD")
        (d / f"tickets/{t}/observation.txt").write_text(f"horodatage: 2000-01-01T00:00:00\nbase: {BASE} {base}\ngit_status: propre\n", encoding="utf-8")
        (d / f"tickets/{t}/contamination.md").write_text("## Sources déclarées\n- CLAUDE.md\n\n## Fichiers que la séance chargeait\n- CLAUDE.md\n", encoding="utf-8")
        return reg
    def regle(code, piege):
        def f():
            reg = seance_factice()
            if controler(d, t, reg, d):
                print("  témoin non vert :", controler(d, t, reg, d)); return False
            reg = piege(reg) or reg
            r = any(x.startswith(code) for x in controler(d, t, reg, d))
            git(d, "checkout", "-q", "--", "."); git(d, "switch", "-q", "--ignore-other-worktrees", f"ticket/{t}")
            return r
        return f
    def sale(reg):
        (d / f"tickets/{t}/observation.txt").write_text((d / f"tickets/{t}/observation.txt").read_text(encoding="utf-8").replace("propre", "M outil/x.py"), encoding="utf-8")
    def sans_hook(reg):
        s = d / ".claude/settings.json"; s.write_text(s.read_text(encoding="utf-8").replace("--hook-garde", "--rien"), encoding="utf-8")
    def tard(reg):
        reg[0]["date"] = "1999-01-01T00:00:00"
    def source(reg):
        f = d / f"tickets/{t}/contamination.md"; f.write_text(f.read_text(encoding="utf-8") + "- C:/Users/x/.claude/CLAUDE.md\n", encoding="utf-8")
    def perime(reg):
        reg[0]["contrat_sha256"] = "0" * 64
    cas += [("SE-1 refuse une ouverture sur un dossier sale", regle("SE-1", sale)),
            ("SE-2 refuse sans hook de garde", regle("SE-2", sans_hook)),
            ("SE-3 refuse un identifiant de séance déjà vu", regle("SE-3", lambda reg: reg + [dict(reg[0])])),
            ("SE-4 refuse une observation écrite après le début", regle("SE-4", tard)),
            ("SE-5 refuse une source non prévue", regle("SE-5", source)),
            ("SE-6 refuse une séance liée à un autre contrat", regle("SE-6", perime))]
    for nom, f in cas:
        r = f(); print(("OK    " if r else "ÉCHEC ") + nom); ok &= r
    return ok


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--hook-debut"]:
        sys.exit(hook_debut(Path.cwd()))
    if a == ["--hook-garde"]:
        sys.stdin.read()
        ok, raison = garde(Path.cwd())
        print(("OK : " if ok else "REFUS : ") + raison, file=sys.stdout if ok else sys.stderr); sys.exit(0 if ok else 2)
    if a[:1] == ["--ouvrir"] and len(a) == 2:
        ouvrir(a[1]); sys.exit(0)
    if a[:1] == ["--inventaire"] and len(a) == 2:
        print("\n".join(inventaire(DOSSIER_TRAVAIL / f"livre-audio-{a[1]}"))); sys.exit(0)
    if a[:1] == ["--lancer"] and len(a) == 4:
        lancer(a[1], a[2], float(a[3])); sys.exit(0)
    if a == ["--prouver"]:
        sys.exit(0 if prouver() else 1)
    if a == ["--verifier"]:
        err = verifier(RACINE)
        print("\n".join(err) or "bouton 35 (script) : OUI")
        sys.exit(1 if err else 0)
    print(__doc__); sys.exit(2)
