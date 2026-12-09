# Applique : R-08 (jamais : un fichier produit sans en-tête de linéage)
"""Un .md porte un en-tête (id, parent, parent_hash si parent, provenance) ; tout autre fichier produit
est déclaré dans lineage/graph.yml par une ligne « <chemin>: id=… parent=… provenance=… »."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from commun import RACINE, entete, sortie

DOSSIERS = ["horizon", "protocole", "docs", "contrats", "backlog", "tickets", "juges", "sprints", "passation"]


def declares(racine):
    t = (Path(racine) / "lineage/graph.yml").read_text(encoding="utf-8")
    return {m.group(1) for m in re.finditer(r"^(\S+): id=\S+ parent=\S* provenance=\S+", t, re.M)}


def verifier(racine, dossiers=DOSSIERS):
    racine = Path(racine)
    graphe, fautifs = declares(racine), []
    for d in dossiers:
        for f in sorted((racine / d).rglob("*")) if (racine / d).exists() else []:
            if not f.is_file() or f.name == ".gitkeep":
                continue
            r = f.relative_to(racine).as_posix()
            if f.suffix == ".md":
                e = entete(f.read_text(encoding="utf-8")) or {}
                ok = e.get("id") and "parent" in e and e.get("provenance") and (e.get("parent_hash") or not e["parent"])
            else:
                ok = r in graphe
            if not ok:
                fautifs.append(r)
    return not fautifs, f"sans linéage : {fautifs}" if fautifs else "tous les fichiers produits ont leur linéage"


if __name__ == "__main__":
    sortie(*verifier(RACINE))
