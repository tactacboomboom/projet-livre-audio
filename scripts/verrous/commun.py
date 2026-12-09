"""Outils communs aux verrous. Chaque verrou expose verifier(...) -> (ok: bool, raison: str)."""
import hashlib
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]


def sha(t):
    return hashlib.sha256(t.encode("utf-8") if isinstance(t, str) else t).hexdigest()


def entete(t):
    m = re.match(r"---\n(.*?)\n---\n", t, re.S)
    if not m:
        return None
    return {k.strip(): v.strip() for k, v in (l.split(":", 1) for l in m.group(1).splitlines() if ":" in l)}


def relatif(racine, chemin):
    """Chemin relatif à la racine du projet, en « / » ; None s'il sort du projet."""
    p = Path(chemin)
    p = (p if p.is_absolute() else Path(racine) / p).resolve()
    try:
        return p.relative_to(Path(racine).resolve()).as_posix()
    except ValueError:
        return None


def sortie(ok, raison, hook=False):
    """Code de sortie : 0 accepte ; 2 refuse (convention des hooks Claude Code : l'outil est bloqué)."""
    print(("OK : " if ok else "REFUS : ") + raison, file=sys.stdout if ok else sys.stderr)
    sys.exit(0 if ok else 2)


def lire_hook():
    d = json.loads(sys.stdin.read() or "{}")
    ti = d.get("tool_input", {})
    return ti.get("file_path") or ti.get("notebook_path") or ""
