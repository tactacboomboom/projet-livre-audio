---
id: ORDRE-001
parent: PG-001
parent_hash: 51e8b3bc981f747d4791be04b7979c8f83593bd7898b7cc6858373235f22dee7
date: 2026-12-10
provenance: Claude (séance AO), étape 25 du SaaS v1 ; ordre choisi par Claude à la place du PO, sur mandat de l'utilisateur (fuite notée)
---
# Ordre du Product Backlog (étape 25)

Vérifié par `python -X utf8 scripts/ordre.py`. Valeur et réduction de risque de 1 à 5. Score indicatif = (valeur + risque) / taille ; la taille est en points de l'étape 26 (1 = une heure ou moins, 2 = une demi-journée, 3 = une journée, 5 = plus d'une journée), médiane de trois estimations neuves.

| rang | id | valeur | risque | taille | raison | dépendances | provenance |
|---|---|---|---|---|---|---|---|
| 1 | T-001 | 3 | 2 | 2 | porte légale : sans attestation, aucune étape ne démarre (premier rang) | aucune | Claude (mandat) |
| 2 | T-002 | 4 | 4 | 2 | tout le reste lit ce texte ; risque PDF réel levé tôt (deuxième rang) | T-001 | Claude (mandat) |
| 3 | T-003 | 3 | 4 | 2 | signets du PDF inconnus à ce stade (S-4) : risque levé avant le filtre (troisième rang) | T-002 | Claude (mandat) |
| 4 | T-004 | 5 | 5 | 3 | socle du filtre (partition, marges) ; découpé à l'étape 26 | T-003 | Claude (mandat) |
| 5 | T-013 | 5 | 4 | 3 | retire notes, tableaux, figures, listes longues : cœur de F-4 | T-004 | Claude (mandat) |
| 6 | T-014 | 5 | 3 | 2 | sections hors auteur : cœur de F-4 | T-013 | Claude (mandat) |
| 7 | T-005 | 2 | 2 | 3 | utile mais secondaire ; placé ici par la dépendance de T-006 | T-014 | Claude (mandat) |
| 8 | T-006 | 4 | 2 | 2 | le PG exige d'avoir vu la liste avant la synthèse | T-005 | Claude (mandat) |
| 9 | T-008 | 5 | 5 | 3 | plus gros risque (qualité de la voix, S-20) ; ne peut pas monter plus haut : dépend de T-006 | T-006 | Claude (mandat) |
| 10 | T-011 | 4 | 3 | 2 | fidélité : aucune phrase sautée | T-008 | Claude (mandat) |
| 11 | T-007 | 3 | 2 | 3 | relances : utiles seulement après un premier audio | T-006, T-011 | Claude (mandat) |
| 12 | T-009 | 5 | 3 | 2 | le M4B est le livrable du PG | T-008, T-003, T-007 | Claude (mandat) |
| 13 | T-010 | 5 | 2 | 2 | la métrique du PG (verdict) | T-009 | Claude (mandat) |
| 14 | T-012 | 5 | 4 | 2 | preuve de bout en bout sur un vrai livre | T-010, T-007 | Claude (mandat) |

## Chaîne jusqu'à l'horizon
Chaque rang → T-xxx → son epic (E-01, E-02, E-03) → PG-001 → H-001@v1 ; contrôlée par `scripts/check_ticket.py` (étape 24).
