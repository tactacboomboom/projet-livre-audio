---
id: P-001@v1
parent: H-001-contrat
parent_hash: c914e4ae8c399e3eaf8b6f698d9b56e6d667e5978f99f0f9ee2dded440ac22f2
date: 2026-12-09
provenance: Claude (séance AK), contradictions tranchées par Claude sur mandat de l'utilisateur (violation notée, registres/fuites.jsonl)
plafond_regles: 12
---
# Axiomes du projet H-001 (livre PDF en livre audio)

Chaque règle est d'une seule classe : **verrou** (une machine refuse, sans exception) ou **jugement** (un humain ou une IA décide, rien ne bloque).
Toute règle « jamais » est un verrou et nomme le verrou qui la tient (étape 10).
Qui : **toi** (l'utilisateur), **IA** (Claude ou un agent), **machine** (script, hook, CI).

| id | règle | qui | classe | verrou | origine |
|---|---|---|---|---|---|
| R-01 | Seul l'utilisateur dit si le livre audio est réussi : oui ou non, après l'écoute ; un avis de l'IA sur le domaine reste un avis. | toi | jugement | — | horizon v0 (« c'est moi qui juge le résultat ») ; contrat-horizon (métrique) |
| R-02 | Les questions de domaine (formats, voix, règles du livre audio) sont tranchées par l'IA sur sources écrites, chaque choix écrit avec sa source dans `horizon/decisions-sens.md` ; seules les questions sur le système vont à l'utilisateur. | IA | jugement | — | findings, séance AI (2026-12-09) |
| R-03 | Jamais : modifier un fichier figé (versions de l'horizon, contrat de l'horizon) ; un changement passe par une nouvelle version datée. | machine | verrou | V-figes | SaaS v1, étapes 3 et 8 |
| R-04 | Jamais : un agent écrit hors des fichiers que son contrat autorise. | machine | verrou | V-perimetre | SaaS v1, étape 10 (« écriture hors périmètre ») |
| R-05 | Jamais : lancer un agent sans contrat complet (tous les champs du contrat-type, protocole cité par son empreinte). | machine | verrou | V-contrat | SaaS v1, étape 9 (contrat Meyer) |
| R-06 | Jamais : dépasser le budget du projet (10 $, somme du registre des appels). | machine | verrou | V-budget | contrat-horizon (budget_usd) |
| R-07 | Jamais : réécrire ou effacer une ligne d'un registre ; on ajoute seulement. | machine | verrou | V-registres | SaaS v1, étape 1 (registres « en ajout seul ») |
| R-08 | Jamais : un fichier produit sans en-tête de linéage (id, parent, empreinte du parent, provenance). | machine | verrou | V-lineage | SaaS v1, étape 1 (linéage) |
| R-09 | Jamais : un commit sans référence (ticket, ou étape du SaaS tant que les tickets n'existent pas) ni parent de linéage. | machine | verrou | V-commit | SaaS v1, étapes 10 et 39 |
| R-10 | Un agent ou un juge ne crée pas d'exigence : seuls l'horizon et ses décisions font foi. | IA | jugement | — | CLAUDE.md du projet Prompt Engineering ; findings, séance T |
| R-11 | Jamais : retirer un passage du livre sans qu'il figure dans la liste des retraits montrée avant l'écoute. | machine | verrou | V-retraits | horizon v0 (« je vois ce qui a été retiré avant l'écoute ») |
| R-12 | Au tour 1, un bouton d'étape en échec est noté « contourné » et le tour continue ; un verrou n'est jamais contourné. | toi | jugement | — | kernel AK, contrainte C2 |
