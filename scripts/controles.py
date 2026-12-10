# Étape 36 du SaaS v1 : écrire les contrôles avant le code (tests rouges, table critère → contrôle).
"""Usage : python -X utf8 scripts/controles.py --lancer T-xxx-n <modele> <budget>  → agent testeur claude -p dans le dossier de travail du ticket
         python -X utf8 scripts/controles.py --ecran T-xxx-n [dossier]           → tableau critère → test → résultat, chaque test expliqué
         python -X utf8 scripts/controles.py --verifier T-xxx-n [dossier]        → code 0 si le bouton 36 passe (partie script)
         python -X utf8 scripts/controles.py --prouver                           → code 0 si chaque règle refuse son cas piégé
Règles : CO-1 controles.md a son en-tête de linéage et une ligne par critère (identifiant CA, critère non vide, type script/juge/humain) ;
CO-2 chaque critère de type script a au moins une méthode test_ca<m>_… dont la docstring commence par T-xxx-n/CA-m ;
CO-3 chaque test échoue aujourd'hui (FAIL ou ERROR, jamais ok) ; CO-4 il échoue pour la bonne raison : le code du périmètre
manque ou est faux (ModuleNotFoundError ou ImportError sur outil.*, AttributeError, AssertionError), pas une faute du test ;
CO-5 aucun test sans critère (CA inconnu) ; CO-6 les tests n'importent que outil.* et la bibliothèque standard ;
CO-7 les écritures de l'agent restent dans son périmètre (git status du dossier de travail)."""
import fnmatch
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "verrous"))
sys.path.insert(0, str(Path(__file__).parent))
from commun import RACINE, entete, sha
import contrat as ctr

STDLIB = set(sys.stdlib_module_names)
RAISONS = ("ModuleNotFoundError: No module named 'outil", "ImportError", "AttributeError", "AssertionError")


def dossier(t, d=None):
    return Path(d) if d else Path.home() / "wt" / f"livre-audio-{t}"


def criteres(d, t):
    return ctr.section((d / f"tickets/{t}.md").read_text(encoding="utf-8"), "Critères")


def table(d, t):
    f = d / f"contrats/{t}/controles.md"
    if not f.exists():
        return None, []
    x = f.read_text(encoding="utf-8")
    lignes = [[c.strip() for c in l.strip().strip("|").split("|")] for l in x.splitlines() if re.match(r"^\|\s*\S*CA-\d+", l)]
    return entete(x) or {}, lignes


def methodes(d, t):
    """(fichier, classe.méthode, CA, docstring ok, imports) pour chaque test_ca…"""
    out = []
    for f in sorted((d / f"tests/{t}").glob("test_*.py")):
        s = f.read_text(encoding="utf-8")
        imports = set(re.findall(r"^\s*(?:from|import)\s+([\w.]+)", s, re.M))
        for m in re.finditer(r"^    def (test_ca(\d+)_\w*)\(self[^)]*\):\n\s+(?:\"\"\"|''')(.*?)(?:\"\"\"|''')", s, re.M | re.S):
            cls = [c for c in re.findall(r"^class (\w+)", s[:m.start()], re.M)][-1:]
            out.append((f.relative_to(d).as_posix(), f"{cls[0] if cls else '?'}.{m.group(1)}", int(m.group(2)),
                        m.group(3).strip().startswith(f"{t}/CA-{m.group(2)}"), imports))
        for m in re.finditer(r"^    def (test_\w+)\(", s, re.M):
            if not re.match(r"test_ca\d+_", m.group(1)):
                out.append((f.relative_to(d).as_posix(), m.group(1), 0, False, imports))
    return out


def executer(d, fichier, meth):
    """Résultat d'une méthode : (statut, raison) avec statut ok / FAIL / ERROR."""
    p = subprocess.run([sys.executable, "-X", "utf8", "-c",
                        "import sys,unittest,importlib.util as u;sys.path.insert(0,'.');"
                        f"s=u.spec_from_file_location('t',{fichier!r});m=u.module_from_spec(s)\n"
                        "try:\n s.loader.exec_module(m)\nexcept Exception as e:\n print('ERROR',type(e).__name__+': '+str(e));sys.exit()\n"
                        f"r=unittest.TextTestRunner(stream=open('nul' if sys.platform=='win32' else '/dev/null','w')).run(unittest.defaultTestLoader.loadTestsFromName({meth!r},m))\n"
                        "x=(r.failures or r.errors)\n"
                        "print('ok' if not x else ('FAIL' if r.failures else 'ERROR'), x[0][1].strip().splitlines()[-1] if x else '')"],
                       cwd=d, capture_output=True, text=True, encoding="utf-8", timeout=120)
    sortie = (p.stdout.strip().splitlines() or ["ERROR " + p.stderr.strip()[-200:]])[-1]
    statut, _, raison = sortie.partition(" ")
    return statut, raison


def controler(d, t):
    err, crit = [], criteres(d, t)
    en, lignes = table(d, t)
    par_ca = {int(re.search(r"CA-(\d+)", l[0]).group(1)): l for l in lignes if len(l) >= 4}
    if not en or not en.get("id") or en.get("parent") != t or not en.get("parent_hash") or not en.get("provenance"):
        err.append("CO-1 : controles.md absent ou sans en-tête de linéage")
    for i, c in enumerate(crit, 1):
        l = par_ca.get(i)
        if not l or not l[1] or l[3] not in ("script", "juge", "humain"):
            err.append(f"CO-1 : CA-{i} absent de la table, critère vide, ou type inconnu")
    ms = methodes(d, t)
    for i in range(1, len(crit) + 1):
        if par_ca.get(i, ["", "", "", "script"])[3] == "script" and not any(ca == i and ok for _, _, ca, ok, _ in ms):
            err.append(f"CO-2 : CA-{i} sans méthode test_ca{i}_… à docstring « {t}/CA-{i} »")
    for f, m, ca, ok, imp in ms:
        if not 1 <= ca <= len(crit):
            err.append(f"CO-5 : {f}::{m} ne vérifie aucun critère du ticket")
            continue
        statut, raison = executer(d, f, m)
        if statut == "ok":
            err.append(f"CO-3 : {f}::{m} réussit sans code (test creux)")
        elif not any(raison.startswith(x) or x in raison.split(":")[0] for x in RAISONS):
            err.append(f"CO-4 : {f}::{m} échoue pour une autre raison : {raison[:100]}")
    hors = sorted({i.split(".")[0] for *_, imp in ms for i in imp} - STDLIB - {"outil"})
    if hors:
        err.append(f"CO-6 : imports hors bibliothèque standard et outil : {hors}")
    c = json.loads((d / f"contrats/{t}/testeur.json").read_text(encoding="utf-8"))
    st = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=d, capture_output=True, text=True, encoding="utf-8").stdout
    ecrits = [l[3:].strip().strip('"') for l in st.splitlines()]
    permis = c["fichiers_ecriture"] + [f"tickets/{t}/*", "etat.json"]
    dehors = [f for f in ecrits if not any(fnmatch.fnmatch(f, m) for m in permis)]
    if dehors:
        err.append(f"CO-7 : écrit hors du périmètre du testeur : {dehors}")
    return err


def ecran(d, t):
    crit = criteres(d, t)
    _, lignes = table(d, t)
    ms = methodes(d, t)
    for i, c in enumerate(crit, 1):
        l = next((x for x in lignes if re.search(rf"CA-{i}\b", x[0])), ["", "", "?", "?"])
        print(f"\nCA-{i} : {c}\n  contrôle : {l[2]}  ·  type : {l[3]}")
        for f, m, ca, _, _ in ms:
            if ca == i:
                statut, raison = executer(d, f, m)
                print(f"  {f}::{m} → {statut} ({raison[:90]})")


def lancer(t, modele, budget):
    import v_budget, v_contrat
    d = dossier(t)
    rel = f"contrats/{t}/testeur.json"
    ok, raison = v_contrat.verifier(d, rel)
    if not ok:
        sys.exit(f"ARRÊT : {raison}")
    reste = 10.0 - sum((json.loads(l).get("cout_usd") or 0) for l in (RACINE / "registres/appels-agent.jsonl").read_text(encoding="utf-8").splitlines() if l.strip())
    budget = min(budget, round(reste, 2))
    ok, raison = v_budget.verifier(RACINE, budget)
    if not ok:
        sys.exit(f"ARRÊT : {raison}")
    e = d / "etat.json"
    avant = e.read_bytes()
    etat = json.loads(avant)
    etat["contrat_actif"] = rel
    e.write_text(json.dumps(etat, ensure_ascii=False, indent=1).replace("\n", "\r\n") + "\r\n", encoding="utf-8", newline="")
    try:
        p = subprocess.run(["claude", "-p", "Exécute ton contrat, reçu au démarrage de la séance. Ne rends rien d'autre que les fichiers de ta sortie.",
                            "--model", modele, "--permission-mode", "acceptEdits", "--tools", "Read,Write,Edit", "--max-budget-usd", str(budget),
                            "--setting-sources", "project", "--strict-mcp-config", "--disable-slash-commands",
                            "--no-session-persistence", "--output-format", "json"],
                           capture_output=True, text=True, encoding="utf-8", cwd=d, timeout=1800)
    finally:
        e.write_bytes(avant)
    (d / f"tickets/{t}/brut-testeur.txt").write_text(p.stdout + p.stderr, encoding="utf-8")
    meta = json.loads(p.stdout) if p.stdout.strip().startswith("{") else {}
    with open(RACINE / "registres/appels-agent.jsonl", "ab") as f:
        f.write((json.dumps({"agent": f"testeur-{t}", "modele": modele, "cout_usd": meta.get("total_cost_usd"),
                             "date": "2026-12-10"}, ensure_ascii=False) + "\r\n").encode("utf-8"))
    print(f"testeur : {meta.get('total_cost_usd')} $ ; {meta.get('num_turns')} tours ; code {p.returncode}")


def prouver():
    t = json.loads((RACINE / "etat.json").read_text(encoding="utf-8"))["en_cours"]["ticket"]
    crit = criteres(RACINE, t)

    def base(d):
        (d / f"tests/{t}").mkdir(parents=True, exist_ok=True)
        tab = "\n".join(f"| {t}/CA-{i} | {c} | tests/{t}/test_x.py::T.test_ca{i}_a | script |" for i, c in enumerate(crit, 1))
        (d / f"contrats/{t}/controles.md").write_text(f"---\nid: {t}-controles\nparent: {t}\nparent_hash: x\nprovenance: preuve\n---\n| CA | critère | contrôle | type |\n|---|---|---|---|\n{tab}\n", encoding="utf-8")
        meths = "".join(f"    def test_ca{i}_a(self):\n        \"\"\"{t}/CA-{i} : critère {i}\"\"\"\n        from outil import licence\n        self.assertTrue(licence.ok())\n\n" for i in range(1, len(crit) + 1))
        (d / f"tests/{t}/test_x.py").write_text(f"import unittest\n\n\nclass T(unittest.TestCase):\n{meths}", encoding="utf-8")

    def remplacer(rel, a, b):
        def m(d):
            f = d / rel.format(t=t); x = f.read_text(encoding="utf-8"); y = x.replace(a, b, 1)
            assert x != y, f"motif absent : {a}"; f.write_text(y, encoding="utf-8")
        return m

    pieges = {
        "CO-1": remplacer("contrats/{t}/controles.md", "| script |", "| à voir |"),
        "CO-2": remplacer("tests/{t}/test_x.py", f'"""{t}/CA-1 :', '"""CA-1 :'),
        "CO-3": remplacer("tests/{t}/test_x.py", "from outil import licence\n        self.assertTrue(licence.ok())", "self.assertTrue(True)"),
        "CO-4": remplacer("tests/{t}/test_x.py", "self.assertTrue(licence.ok())", "self.assertTrue(licence.ok(]))"),
        "CO-5": remplacer("tests/{t}/test_x.py", "def test_ca1_a(self):", "def test_ca9_a(self):\n        \"\"\"x\"\"\"\n        self.fail()\n\n    def test_ca1_a(self):"),
        "CO-6": remplacer("tests/{t}/test_x.py", "import unittest\n", "import unittest\nimport requests\n"),
        "CO-7": lambda d: (d / "outil").mkdir(exist_ok=True) or (d / "outil/licence.py").write_text("x = 1\n", encoding="utf-8"),
    }
    ok = True
    d0 = Path(tempfile.mkdtemp()) / "p"
    shutil.copytree(RACINE, d0, ignore=shutil.ignore_patterns("__pycache__"))
    subprocess.run(["git", "add", "-A"], cwd=d0, capture_output=True)
    subprocess.run(["git", "-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", "preuve"], cwd=d0, capture_output=True)
    base(d0)
    temoin = controler(d0, t)
    if temoin:
        print("ÉCHEC témoin non vert :", temoin); return False
    for regle, piege in pieges.items():
        d = Path(tempfile.mkdtemp()) / "p"
        shutil.copytree(d0, d)
        piege(d)
        refuse = any(x.startswith(regle) for x in controler(d, t))
        print(("OK    " if refuse else "ÉCHEC ") + f"{regle} refuse son cas piégé"); ok &= refuse
    return ok


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--lancer"] and len(a) == 4:
        lancer(a[1], a[2], float(a[3])); sys.exit(0)
    if a[:1] == ["--ecran"] and len(a) in (2, 3):
        ecran(dossier(a[1], a[2] if len(a) == 3 else None), a[1]); sys.exit(0)
    if a[:1] == ["--verifier"] and len(a) in (2, 3):
        err = controler(dossier(a[1], a[2] if len(a) == 3 else None), a[1])
        print("\n".join(err) or "bouton 36 (script) : OUI")
        sys.exit(1 if err else 0)
    if a == ["--prouver"]:
        sys.exit(0 if prouver() else 1)
    print(__doc__); sys.exit(2)
