# Applique : R-06 (jamais : dépasser le budget du projet)
"""Usage : python v_budget.py <coût prévu du prochain appel en $> — refuse si le total dépasserait le budget."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from commun import RACINE, sortie


def verifier(racine, prevu=0.0):
    t = (Path(racine) / "horizon/contrat-horizon.md").read_text(encoding="utf-8")
    budget = float(re.search(r"^- budget_usd: ([\d.]+)", t, re.M).group(1))
    depense = sum((json.loads(l).get("cout_usd") or 0) for l in
                  (Path(racine) / "registres/appels-agent.jsonl").read_text(encoding="utf-8").splitlines() if l.strip())
    ok = depense + prevu <= budget
    return ok, f"dépensé {depense:.2f} $ + prévu {prevu:.2f} $ {'≤' if ok else '>'} budget {budget:.2f} $"


if __name__ == "__main__":
    sortie(*verifier(RACINE, float(sys.argv[1]) if len(sys.argv) > 1 else 0.0))
