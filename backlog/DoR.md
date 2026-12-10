---
id: DOR-001
parent: PG-001
parent_hash: 51e8b3bc981f747d4791be04b7979c8f83593bd7898b7cc6858373235f22dee7
date: 2026-12-10
version: v1
provenance: Claude (séance AN), étape 22 du SaaS v1 ; décision humaine tranchée par Claude sur mandat de l'utilisateur (fuite notée)
---
# Definition of Ready — v1 (étape 22)

Un ticket est **prêt** (peut entrer dans un Sprint) si `python -X utf8 scripts/dor.py <ticket>` répond 0. La DoR est une pratique courante, absente du Scrum Guide 2020. Une règle = un champ du gabarit = une fonction de `scripts/dor.py` ; `--correspondance` le vérifie.

| règle | ce qu'elle exige | champ | vérification (scripts/dor.py) |
|---|---|---|---|
| DR-1 | parent valide : epic existante, empreinte fraîche ; éléments SRD liés existants | parent | dr1 |
| DR-2 | une valeur : « En tant que…, je veux…, afin de… » | Récit | dr2 |
| DR-3 | critères oui/non : chaque critère en Étant donné / Quand / Alors, posé en question | Critères | dr3 |
| DR-4 | fichiers autorisés nommés | Fichiers autorisés | dr4 |
| DR-5 | hors périmètre écrit | Hors périmètre | dr5 |
| DR-6 | dépendances : « aucune » ou des tickets existants | Dépendances | dr6 |
| DR-7 | taille d'un jour au plus | taille | dr7 |
| DR-8 | zéro question ouverte | Questions ouvertes | dr8 |
| DR-9 | version de la DoR appliquée enregistrée dans le ticket | dor | dr9 |

## Limites connues
- DR-7 : l'étape 23 écrit les tickets avec la taille vide ; la taille est estimée au Sprint Planning. Les tickets de l'étape 23 se vérifient avec `--redaction` (DR-7 sautée) : ils ne sont pas encore prêts.
- DR-1, DR-3 : le script voit la forme (parent existe, critère posé en question), pas la justesse ; la justesse va au juge de l'étape 23.
