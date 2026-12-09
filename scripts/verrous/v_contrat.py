# Applique : R-05 (jamais : lancer un agent sans contrat complet)
"""Usage : python v_contrat.py contrats/<id>.json — à appeler par le lanceur avant tout agent."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from commun import RACINE, sha, sortie

PEUT_ETRE_VIDE = {"outils"}


def champs(racine):
    t = (Path(racine) / "protocole/contrat-type.md").read_text(encoding="utf-8")
    return re.findall(r"^\| (\w+) \| ", t, re.M)[1:]  # la 1re ligne est l'en-tête « champ »


def verifier(racine, contrat):
    try:
        c = json.loads((Path(racine) / contrat).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return False, f"contrat illisible : {e}"
    manquants = [k for k in champs(racine) if k not in c or (k not in PEUT_ETRE_VIDE and c[k] in ("", [], None))]
    if manquants:
        return False, f"champs manquants ou vides : {manquants}"
    emp = sha((Path(racine) / "protocole/axiomes.md").read_bytes())
    if emp not in str(c["protocole"]):
        return False, "le contrat ne cite pas l'empreinte actuelle du protocole"
    return True, f"{c['id']} complet"


if __name__ == "__main__":
    sortie(*verifier(RACINE, sys.argv[1]))
