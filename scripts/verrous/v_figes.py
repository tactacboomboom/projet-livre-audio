# Applique : R-03 (jamais : modifier un fichier figé)
"""Deux modes : --hook (refuse l'écriture d'un fichier figé, avant) ; --audit (empreintes inchangées, après)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from commun import RACINE, lire_hook, relatif, sha, sortie

REGISTRE = "lineage/figes.json"


def figes(racine):
    return json.loads((Path(racine) / REGISTRE).read_text(encoding="utf-8"))


def verifier(racine, cible=None):
    f = figes(racine)
    if cible is not None:
        r = relatif(racine, cible)
        return (r not in f, f"{r} est figé : nouvelle version datée obligatoire" if r in f else f"{r} n'est pas figé")
    changes = [p for p, h in f.items() if not (Path(racine) / p).exists() or sha((Path(racine) / p).read_bytes()) != h]
    return (not changes, f"fichiers figés modifiés : {changes}" if changes else f"{len(f)} fichiers figés intacts")


if __name__ == "__main__":
    sortie(*(verifier(RACINE, lire_hook()) if "--hook" in sys.argv else verifier(RACINE)))
