---
id: P-002@v1
parent: P-001@v1
parent_hash: 9a6f3f5f5ad4d2649d693f4eb5cb72be947120179e05238c3b60d17c5cf006f0
date: 2026-12-09
provenance: proposé par Claude (séance AK), à approuver par l'utilisateur
---
# Contrat-type d'un agent (contrat Meyer)

Un contrat = un fichier `contrats/<id>.json`. Tous les champs sont obligatoires et non vides, sauf `outils` qui peut être une liste vide (verrou V-contrat, R-05).

| champ | contenu |
|---|---|
| id | identifiant du contrat (ex. C-012) |
| ticket | ticket ou étape du SaaS qui le demande |
| but | une phrase : ce que l'agent doit rendre |
| preconditions | ce qui doit être vrai avant le lancement (fichiers d'entrée présents, empreintes) |
| postconditions | ce qui doit être vrai à la sortie, vérifiable par un script ou une grille |
| invariants | ce qui ne doit jamais changer (au minimum : R-03, R-04, R-07) |
| format | format exact de la sortie (JSON, Markdown, schéma) |
| outils | outils permis ; vide = aucun outil |
| fichiers_lecture | fichiers que l'agent peut lire |
| fichiers_ecriture | fichiers que l'agent peut écrire (motifs, relatifs à la racine du projet) |
| limites | ce que l'agent ne fait pas (ex. « ne tranche aucune question de domaine ») |
| sortie | chemin du fichier rendu |
| budget_usd | plafond de cet appel |
| protocole | `P-001@v1` et l'empreinte de `protocole/axiomes.md` |
