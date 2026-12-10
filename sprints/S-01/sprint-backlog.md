---
id: SG-01
parent: PG-001
parent_hash: 51e8b3bc981f747d4791be04b7979c8f83593bd7898b7cc6858373235f22dee7
capacite: CAPJ-S-01
date: 2026-12-10
provenance: Claude (séance AP), étape 29 du SaaS v1 ; Sprint Goal proposé et fixé par Claude à la place du PO et des Developers, sur mandat de l'utilisateur (fuite notée)
---
# Sprint Backlog S-01 (étape 29)

Vérifié par `python -X utf8 scripts/planning.py S-01`.

## Sujet 1 : pourquoi ce sprint a de la valeur

**SG-01** : à la fin du sprint, on sait si le premier maillon de la chaîne PDF → M4B tient sur un vrai livre libre de droits, c'est-à-dire si l'outil en tire un texte structuré par chapitres, socle du M4B à chapitres que vise PG-001 ; et on mesure la première vélocité réelle.

Lien à PG-001 : le Product Goal exige « un fichier M4B à chapitres produit par l'outil depuis son PDF à couche de texte » ; sans texte ni chapitres, aucune étape suivante (filtre, synthèse, M4B) ne peut démarrer.

## Sujet 2 : quoi (tickets ready, dans la capacité)

| ticket | titre | taille (points) | rang au backlog |
|---|---|---|---|
| T-001 | Admettre un livre : attestation de libre disposition | 2 | 1 |
| T-002 | Extraction du texte d'un PDF à couche de texte | 2 | 2 |
| T-003 | Chapitres de premier niveau | 2 | 3 |

Jauge : 6 points sélectionnés / 12 de capacité (sprint 1 : charge d'essai, vélocité inconnue).

## Dates et budget

| champ | valeur |
|---|---|
| début | 2026-12-11 |
| fin | 2026-12-16 |
| budget | 0.72 $ |
| timebox du planning | 1 h |

Budget : 6 points × 0,12 $ (coût maximal par point qui tient le budget du but, `sprints/S-01/capacite.json`).

## Risque connu
33 points restent au backlog pour une échéance au 16/12 et 12 points de capacité : PG-001 ne sera pas atteint à cette date. Le sprint sert à mesurer la vélocité réelle ; la décision sur la date (critère d'arrêt au 2026-12-20) revient à l'utilisateur.
