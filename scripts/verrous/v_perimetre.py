# Applique : R-04 (jamais : un agent écrit hors des fichiers que son contrat autorise)
"""Mode --hook : lit l'outil d'écriture sur l'entrée standard ; le contrat actif est nommé dans etat.json."""
import fnmatch
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from commun import RACINE, lire_hook, relatif, sortie


def verifier(racine, cible, contrat=None):
    if contrat is None:
        etat = json.loads((Path(racine) / "etat.json").read_text(encoding="utf-8"))
        contrat = etat.get("contrat_actif")
    if not contrat:
        return False, "aucun contrat actif : aucune écriture permise"
    c = json.loads((Path(racine) / contrat).read_text(encoding="utf-8"))
    r = relatif(racine, cible)
    if r is None:
        return False, f"{cible} est hors du projet"
    ok = any(fnmatch.fnmatch(r, m) for m in c.get("fichiers_ecriture", []))
    return ok, f"{r} {'autorisé' if ok else 'hors périmètre'} par {c.get('id')}"


if __name__ == "__main__":
    sortie(*verifier(RACINE, lire_hook()))
