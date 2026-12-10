---
id: DOD-001
parent: PG-001
parent_hash: 51e8b3bc981f747d4791be04b7979c8f83593bd7898b7cc6858373235f22dee7
date: 2026-12-10
version: v1
provenance: Claude (séance AN), étape 21 du SaaS v1 ; décision humaine tranchée par Claude sur mandat de l'utilisateur (fuite notée)
---
# Definition of Done — v1 (étape 21)

Un ticket est **Done** si la partie A répond 0 (`python -X utf8 scripts/dod.py T-xxx`) **et** si tu réponds oui aux 3 questions de la partie B. La DoD ne change que par un commit dédié « dod: vN », avec une décision datée, jamais pendant la production d'un ticket. Chaque ticket Done cite l'empreinte de la DoD appliquée (champ `dod` de sa grille, `juges/T-xxx.md`).

## Partie A — prouvée par script (`scripts/dod.py`, cas piégés : `--prouver`)
| ligne | question | vérificateur | protège |
|---|---|---|---|
| DD-1 | Les verrous d'état passent-ils (linéage des fichiers, figés, registres, budget) ? | dd1 → scripts/verrous/v_lineage, v_figes, v_registres, v_budget | R-03, R-06, R-07, R-08 |
| DD-2 | Le linéage de la chaîne et du backlog est-il vert ? | dd2 → scripts/lineage.py, scripts/backlog.py | R-08 |
| DD-3 | Les tests du ticket (fichiers `outil/tests/test_*.py` de ses fichiers autorisés) existent-ils et passent-ils ? | dd3 → python -m unittest | R-10 (le livrable fait ce que disent les critères, rien d'autre) |
| DD-4 | La grille du juge donne-t-elle « oui » à chaque critère du ticket ? | dd4 → juges/T-xxx.md | R-10 |
| DD-5 | La grille cite-t-elle l'empreinte de la DoD active ? | dd5 → juges/T-xxx.md, champ dod | R-08 |

## Partie B — pesée par toi (oui ou non)
| ligne | question | protège |
|---|---|---|
| DB-1 | Je l'ai lancé : fait-il ce que dit le récit du ticket ? | R-01 |
| DB-2 | Est-il conforme à l'horizon, sans rien en plus ? | R-10 |
| DB-3 | L'ai-je essayé sur le vrai livre, pas seulement sur le PDF de test ? | R-01 |

## Lignes de la sortie prescrite absentes au tour 1 (aucun vérificateur qui s'exécute)
- CI verte : `ci/verrous.yml` existe, jamais lancé (le projet n'a pas de dépôt git).
- Lint : aucun linter choisi.
- Trailer de commit : V-commit existe, mais aucun commit à lire sans dépôt git.
- Périmètre : V-perimetre tient pendant l'écriture (hook) ; aucun contrôle après coup sans `git diff`.
- Passation : aucun format de passation défini à ce stade.
