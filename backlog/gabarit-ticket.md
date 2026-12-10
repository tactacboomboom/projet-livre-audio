---
id: GAB-T-001
parent: DOR-001
parent_hash: 81715c4aef80c91499477ee64fda15098eb01936b7f9835c8b6f4a6d249f1998
date: 2026-12-10
provenance: Claude (séance AN), étape 22 du SaaS v1
---
# Gabarit de ticket (fermé) — copier sous backlog/tickets/T-xxx.md

Les champs en `nom:` vont dans l'en-tête ; les `## nom` sont des sections. Aucun autre champ.

```
---
id: T-xxx
parent: E-xx
parent_hash: <empreinte du fichier de l'epic>
srd: S-a, S-b
prd: F-a
dor: <12 premiers caractères de l'empreinte de backlog/DoR.md>
taille:
date: AAAA-MM-JJ
provenance: <qui a rédigé>
---
# T-xxx — <titre court>

## Récit
En tant que …, je veux …, afin de …

## Critères
- Étant donné …, quand …, alors … ?

## Hors périmètre
- …

## Fichiers autorisés
- …

## Dépendances
- aucune | T-yyy (raison)

## Alternatives rejetées
- …

## Questions ouvertes
- aucune
```

## Champs → règles
parent: DR-1 · Récit: DR-2 · Critères: DR-3 · Fichiers autorisés: DR-4 · Hors périmètre: DR-5 · Dépendances: DR-6 · taille: DR-7 · Questions ouvertes: DR-8 · dor: DR-9

## Exemple prêt / non prêt
- Prêt : tous les champs remplis, `taille: ≤ 1 jour`, chaque critère finit par « ? », `Questions ouvertes` = « aucune ».
- Non prêt : « Alors l'audio est de bonne qualité. » (pas une question oui/non), `taille:` vide, ou une question encore ouverte.
