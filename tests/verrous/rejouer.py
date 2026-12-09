"""Rejoue chaque verrou sur son cas piégé (doit refuser) et son cas sain (doit accepter), dans une copie
jetable du projet. Vérifie la correspondance 1:1 entre les verrous et les règles « jamais » de protocole/axiomes.md.
Écrit registres/preuve-verrous.json. Code de sortie 1 si un seul cas est faux."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
V = RACINE / "scripts/verrous"
sys.path.insert(0, str(V))
from commun import sha  # noqa: E402

CONTRAT_OK = {
    "id": "C-T1", "ticket": "Etape: 10", "but": "écrire le MRD", "preconditions": ["horizon v1 présent"],
    "postconditions": ["docs/mrd/mrd.md existe"], "invariants": ["R-03", "R-04", "R-07"], "format": "Markdown",
    "outils": [], "fichiers_lecture": ["horizon/*"], "fichiers_ecriture": ["docs/mrd/*"],
    "limites": ["ne tranche aucune question sur le système"], "sortie": "docs/mrd/mrd.md", "budget_usd": 0.5,
    "protocole": "P-001@v1 ",
}


def copie():
    t = Path(tempfile.mkdtemp(prefix="verrous-"))
    shutil.copytree(RACINE, t / "p", ignore=shutil.ignore_patterns("__pycache__"))
    p = t / "p"
    c = dict(CONTRAT_OK, protocole="P-001@v1 " + sha((p / "protocole/axiomes.md").read_bytes()))
    (p / "contrats").mkdir(exist_ok=True)
    (p / "contrats/C-T1.json").write_text(json.dumps(c, ensure_ascii=False), encoding="utf-8")
    (p / "etat.json").write_text(json.dumps({"contrat_actif": "contrats/C-T1.json"}), encoding="utf-8")
    figes = ["horizon/2026-12-09-v0.md", "horizon/2026-12-09-v1.md", "horizon/contrat-horizon.md"]
    (p / "lineage/figes.json").write_text(json.dumps({f: sha((p / f).read_bytes()) for f in figes}), encoding="utf-8")
    return p


def lancer(p, script, args=(), stdin=None):
    r = subprocess.run([sys.executable, "-X", "utf8", str(p / "scripts/verrous" / script), *args],
                       input=stdin, capture_output=True, text=True, encoding="utf-8", cwd=p)
    return r.returncode


def hook(p, script, chemin):
    return lancer(p, script, ["--hook"], json.dumps({"tool_name": "Write", "tool_input": {"file_path": chemin}}))


def cas():
    """(verrou, nom du cas, attendu « refus »|« accord », fonction(p) -> code de sortie)."""
    def figes_bash(p):  # contournement par un autre chemin que l'outil Write : vu après coup par l'audit
        f = p / "horizon/2026-12-09-v0.md"
        f.write_text(f.read_text(encoding="utf-8") + " ", encoding="utf-8")
        return lancer(p, "v_figes.py", ["--audit"])

    def contrat(p, retire=None, faux_proto=False):
        c = json.loads((p / "contrats/C-T1.json").read_text(encoding="utf-8"))
        if retire:
            c.pop(retire)
        if faux_proto:
            c["protocole"] = "P-001@v1 " + "0" * 64
        (p / "contrats/X.json").write_text(json.dumps(c, ensure_ascii=False), encoding="utf-8")
        return lancer(p, "v_contrat.py", ["contrats/X.json"])

    def registre(p, reecrire):
        assert lancer(p, "v_registres.py", ["--sceller"]) == 0
        f = p / "registres/fuites.jsonl"
        lignes = f.read_text(encoding="utf-8").splitlines(keepends=True)
        if reecrire:
            lignes[0] = lignes[0].replace("Claude", "l'utilisateur")
        else:
            lignes.append('{"date": "2026-12-09", "etape": 10, "fait": "ligne ajoutée par le test"}\n')
        f.write_text("".join(lignes), encoding="utf-8")
        return lancer(p, "v_registres.py")

    def lineage(p, piege):
        if piege:
            (p / "docs/mrd/sans-entete.md").write_text("# MRD sans origine\n", encoding="utf-8")
        else:
            (p / "docs/mrd/avec-entete.md").write_text(
                "---\nid: D-MRD@v1\nparent: H-001@v1\nparent_hash: abc\nprovenance: test\n---\n# MRD\n", encoding="utf-8")
        sys.path.insert(0, str(p / "scripts/verrous"))
        import importlib
        import v_lineage
        importlib.reload(v_lineage)
        ok, _ = v_lineage.verifier(p, ["docs"])
        return 0 if ok else 2

    def commit(p, message):
        (p / "msg.txt").write_text(message, encoding="utf-8")
        sh = shutil.which("sh") or "C:/Program Files/Git/bin/sh.exe"
        return subprocess.run([sh, ".githooks/commit-msg", "msg.txt"], cwd=p, capture_output=True).returncode

    def retraits(p, garde):
        src = "Préface de l'éditeur. Chapitre 1. Il était une fois un meunier. Note : copyright 1923."
        (p / "s.txt").write_text(src, encoding="utf-8")
        (p / "g.txt").write_text(garde, encoding="utf-8")
        (p / "r.json").write_text(json.dumps(["Préface de l'éditeur.", "Note : copyright 1923."], ensure_ascii=False),
                                  encoding="utf-8")
        return lancer(p, "v_retraits.py", ["s.txt", "g.txt", "r.json"])

    return [
        ("V-figes", "hook : écrire la version zéro de l'horizon", "refus", lambda p: hook(p, "v_figes.py", "horizon/2026-12-09-v0.md")),
        ("V-figes", "hook : écrire un fichier non figé", "accord", lambda p: hook(p, "v_figes.py", "docs/mrd/mrd.md")),
        ("V-figes", "audit : v0 modifiée par un autre chemin (Bash)", "refus", figes_bash),
        ("V-figes", "audit : fichiers figés intacts", "accord", lambda p: lancer(p, "v_figes.py", ["--audit"])),
        ("V-perimetre", "hook : écrire dans horizon/ avec un contrat MRD", "refus", lambda p: hook(p, "v_perimetre.py", "horizon/x.md")),
        ("V-perimetre", "hook : écrire hors du projet", "refus", lambda p: hook(p, "v_perimetre.py", "../dehors.md")),
        ("V-perimetre", "hook : écrire docs/mrd/mrd.md", "accord", lambda p: hook(p, "v_perimetre.py", "docs/mrd/mrd.md")),
        ("V-contrat", "contrat sans postconditions", "refus", lambda p: contrat(p, retire="postconditions")),
        ("V-contrat", "contrat qui cite un autre protocole", "refus", lambda p: contrat(p, faux_proto=True)),
        ("V-contrat", "contrat complet", "accord", lambda p: contrat(p)),
        ("V-budget", "appel prévu de 10 $", "refus", lambda p: lancer(p, "v_budget.py", ["10"])),
        ("V-budget", "appel prévu de 0,10 $", "accord", lambda p: lancer(p, "v_budget.py", ["0.10"])),
        ("V-registres", "première ligne des fuites réécrite", "refus", lambda p: registre(p, True)),
        ("V-registres", "une ligne ajoutée", "accord", lambda p: registre(p, False)),
        ("V-lineage", "MRD sans en-tête", "refus", lambda p: lineage(p, True)),
        ("V-lineage", "MRD avec en-tête", "accord", lambda p: lineage(p, False)),
        ("V-commit", "message « protocole: v1 » seul", "refus", lambda p: commit(p, "protocole: v1\n")),
        ("V-commit", "message avec Etape et Parent", "accord", lambda p: commit(p, "protocole: v1\n\nEtape: 9\nParent: P-001@v1\n")),
        ("V-retraits", "un passage retiré sans être listé", "refus", lambda p: retraits(p, "Chapitre 1.")),
        ("V-retraits", "seuls les passages listés sont retirés", "accord", lambda p: retraits(p, "Chapitre 1. Il était une fois un meunier.")),
    ]


def correspondance():
    t = (RACINE / "protocole/axiomes.md").read_text(encoding="utf-8")
    regles = {}
    for l in t.splitlines():
        if l.startswith("| R-"):
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            if "Jamais" in c[1]:
                regles[c[4]] = c[0]
    fichiers = {}
    for f in V.glob("v_*.py"):
        m = re.match(r"# Applique : (R-\d+)", f.read_text(encoding="utf-8"))
        fichiers["V-" + f.stem[2:]] = m.group(1) if m else None
    ecarts = sorted(set(regles.items()) ^ set(fichiers.items()))
    return regles, ecarts


def main():
    regles, ecarts = correspondance()
    resultats = []
    for verrou, nom, attendu, f in cas():
        code = f(copie())
        obtenu = "accord" if code == 0 else "refus" if code == 2 else f"erreur {code}"
        resultats.append({"verrou": verrou, "regle": regles.get(verrou), "cas": nom, "attendu": attendu,
                          "obtenu": obtenu, "ok": obtenu == attendu})
        print(f"{'✓' if obtenu == attendu else '✗'} {verrou:12} {attendu:6} → {obtenu:7} {nom}")
    couverts = {r["verrou"] for r in resultats if r["attendu"] == "refus" and r["ok"]} & \
               {r["verrou"] for r in resultats if r["attendu"] == "accord" and r["ok"]}
    bilan = {"date": date.today().isoformat(), "verrous": len(regles), "cas": len(resultats),
             "cas_ok": sum(r["ok"] for r in resultats), "verrous_prouves": sorted(couverts),
             "ecarts_correspondance": ecarts, "resultats": resultats}
    bilan["bouton"] = bilan["cas_ok"] == len(resultats) and len(couverts) == len(regles) and not ecarts
    (RACINE / "registres/preuve-verrous.json").write_text(json.dumps(bilan, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Verrous prouvés {len(couverts)}/{len(regles)} · cas {bilan['cas_ok']}/{len(resultats)} · "
          f"écarts règle↔verrou {ecarts} · bouton {'OUI' if bilan['bouton'] else 'NON'}")
    sys.exit(0 if bilan["bouton"] else 1)


if __name__ == "__main__":
    main()
