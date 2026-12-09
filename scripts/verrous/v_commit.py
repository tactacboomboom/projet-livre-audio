# Applique : R-09 (jamais : un commit sans référence ni parent de linéage)
"""Usage (hook git commit-msg) : python v_commit.py <fichier du message>.
Exige une ligne « Ticket: T-… » ou « Etape: <n> » (avant que les tickets existent), et une ligne « Parent: <id> »."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from commun import sortie


def verifier(message):
    ref = re.search(r"^(Ticket: T-\d+|Etape: \d+)\s*$", message, re.M)
    parent = re.search(r"^Parent: \S+\s*$", message, re.M)
    manque = [n for n, x in (("référence (Ticket ou Etape)", ref), ("Parent", parent)) if not x]
    return not manque, f"manque : {manque}" if manque else "commit référencé"


if __name__ == "__main__":
    sortie(*verifier(Path(sys.argv[1]).read_text(encoding="utf-8")))
