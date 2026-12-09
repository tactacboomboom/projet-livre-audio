# Applique : R-11 (jamais : retirer un passage du livre sans qu'il figure dans la liste des retraits)
"""Usage : python v_retraits.py <texte source> <texte gardé> <retraits.json (liste ordonnée de passages)>.
Accepte seulement si : source moins les retraits listés, dans l'ordre = texte gardé (espaces normalisés)."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from commun import sortie


def norm(t):
    return re.sub(r"\s+", " ", t).strip()


def verifier(source, garde, retraits):
    reste, pos, morceaux = norm(source), 0, []
    for r in retraits:
        i = reste.find(norm(r), pos)
        if i < 0:
            return False, f"retrait listé introuvable dans la source : « {r[:40]} »"
        morceaux.append(reste[pos:i])
        pos = i + len(norm(r))
    morceaux.append(reste[pos:])
    ok = norm(" ".join(morceaux)) == norm(garde)
    return ok, "texte gardé = source − retraits listés" if ok else "le texte gardé ne correspond pas : retrait non listé ou ajout"


if __name__ == "__main__":
    s, g, r = (Path(x).read_text(encoding="utf-8") for x in sys.argv[1:4])
    sortie(*verifier(s, g, json.loads(r)))
