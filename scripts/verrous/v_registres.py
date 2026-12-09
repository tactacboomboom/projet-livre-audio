# Applique : R-07 (jamais : réécrire ou effacer une ligne d'un registre ; ajout seul)
"""--audit : chaque registre commence par son contenu scellé ; --sceller : enregistre l'état actuel (après un audit ok)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from commun import RACINE, sha, sortie

SCEAUX = "lineage/sceaux-registres.json"
REGISTRES = ["registres/fuites.jsonl", "registres/appels-agent.jsonl"]


def verifier(racine):
    s = json.loads((Path(racine) / SCEAUX).read_text(encoding="utf-8"))
    casses = []
    for f in REGISTRES:
        b = (Path(racine) / f).read_bytes()
        n, h = s[f]["octets"], s[f]["sha256"]
        if len(b) < n or sha(b[:n]) != h:
            casses.append(f)
    return not casses, f"registres réécrits : {casses}" if casses else "registres en ajout seul"


def sceller(racine):
    ok, raison = verifier(racine) if (Path(racine) / SCEAUX).exists() else (True, "premier sceau")
    if not ok:
        return ok, raison
    s = {f: {"octets": len(b), "sha256": sha(b)} for f in REGISTRES for b in [(Path(racine) / f).read_bytes()]}
    (Path(racine) / SCEAUX).write_text(json.dumps(s, indent=1), encoding="utf-8")
    return True, "sceaux mis à jour"


if __name__ == "__main__":
    sortie(*(sceller(RACINE) if "--sceller" in sys.argv else verifier(RACINE)))
