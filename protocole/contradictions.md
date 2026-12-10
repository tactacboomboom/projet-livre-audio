---
id: P-005@v1
parent: P-001@v1
parent_hash: voir lineage/protocole-version.json
provenance: agents contra-opus et contra-sonnet ; tranché par Claude sur mandat
---
# Contradictions cherchées par 2 séances neuves (étape 9, 2026-12-09)

## contra-opus : 7 paire(s)
- R-06 × R-12 (possible) : Au tour 1, le script de budget refuse un appel qui ferait dépasser 10 $ ; si ce verrou compte comme un « bouton », R-12 demande de le noter « contourné » et de continuer, alors que R-06 interdit le dépassement.
- R-04 × R-12 (possible) : Au tour 1, le verrou refuse l'écriture d'un agent hors de ses fichiers autorisés ; si ce verrou compte comme un « bouton », R-12 fait continuer le tour en le contournant, ce que R-04 interdit.
- R-05 × R-12 (possible) : Au tour 1, le verrou de contrat refuse de lancer un agent dont le contrat est incomplet ; si ce verrou compte comme un « bouton », R-12 fait continuer le tour en lançant l'agent quand même, ce que R-05 interdit.
- R-11 × R-12 (possible) : Au tour 1, le verrou des retraits refuse un passage retiré absent de la liste montrée ; si ce verrou compte comme un « bouton », R-12 fait continuer le tour avec ce retrait, ce que R-11 interdit.
- R-03 × R-12 (possible) : Au tour 1, le verrou refuse une modification d'un fichier figé de l'horizon ; si ce verrou compte comme un « bouton », R-12 fait continuer le tour en le contournant, ce que R-03 interdit.
- R-02 × R-10 (possible) : L'IA tranche sur sources écrites une question de domaine que l'horizon ne règle pas (par exemple le format audio ou la voix) : elle crée alors une exigence qui ne vient ni de l'horizon ni de ses décisions.
- R-01 × R-02 (possible) : Le jugement de réussite porte sur une question de domaine (par exemple, la voix est-elle conforme aux règles du livre audio ?) que R-02 confie à l'IA, alors que R-01 réserve ce verdict à l'utilisateur.

## contra-sonnet : 2 paire(s)
- R-11 × R-12 (possible) : Au tour 1, le bouton qui affiche la liste des retraits avant l'écoute échoue : R-12 impose de le noter « contourné » et de continuer, alors que R-11 interdit de retirer un passage tant que la liste n'a pas été montrée.
- R-02 × R-10 (possible) : L'IA tranche seule une question de domaine (par exemple une règle de voix ou de format) sur sources écrites, ce qui crée de fait une exigence nouvelle, alors que R-10 réserve ce pouvoir à l'horizon et à ses décisions.

## Comparaison
- R-01 × R-02 : contra-opus
- R-02 × R-10 : contra-opus et contra-sonnet
- R-03 × R-12 : contra-opus
- R-04 × R-12 : contra-opus
- R-05 × R-12 : contra-opus
- R-06 × R-12 : contra-opus
- R-11 × R-12 : contra-opus et contra-sonnet

## Tranché (2026-12-09), par Claude sur mandat de l'utilisateur
Mandat : « je te donne mandat pour trancher à ma place par toi-même mais pas un autre agent -p […] On le note, donc on le sait. Mais certes, à l'avenir ce sera à moi de trancher. »
- R-03, R-04, R-05, R-06, R-11 × R-12 : R-12 ne vaut que pour les boutons d'étape ; un verrou n'est jamais contourné.
- R-02 × R-10 : un choix de domaine de l'IA est écrit avec sa source dans `horizon/decisions-sens.md` ; il devient une décision visible, couverte par R-10.
- R-01 × R-02 : l'avis de l'IA sur le domaine reste un avis ; le verdict est à l'utilisateur.
