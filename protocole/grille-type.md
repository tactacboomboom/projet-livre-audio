---
id: P-003@v1
parent: P-002@v1
parent_hash: ddd9283a2236ffa2a3f7f890bdbbad4a67b88d21206461b7befe0e6f26151b56
date: 2026-12-09
provenance: proposé par Claude (séance AK), à approuver par l'utilisateur
---
# Grille-type d'un juge

Un juge reçoit le contrat et la sortie, rien d'autre (pas la conversation, pas l'auteur).
Il répond à chaque question par oui ou non, avec une citation de la sortie. Pas de citation = non.

1. Chaque postcondition du contrat est-elle tenue ? (une ligne par postcondition)
2. La sortie respecte-t-elle le format du contrat ?
3. La sortie ajoute-t-elle une exigence absente de l'horizon et de ses décisions ? (oui = défaut, R-10)
4. La sortie tranche-t-elle une question sur le système au lieu de la renvoyer à l'utilisateur ? (oui = défaut, R-02)
5. Qu'est-ce qui manque par rapport au but du contrat ? (liste, vide si rien)

Le juge ne propose pas de correction et ne donne pas de note. Deux juges indépendants par sortie ; un script compare leurs réponses.
