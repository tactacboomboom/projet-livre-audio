---
id: T-001-1-contamination
parent: T-001-1-producteur
parent_hash: efe2a9190cf5352a39f69474c4b8600c201a7bba0beda9254c27adac2ecbda89
provenance: agent claude -p (sonnet), séance 61c2d1f0-c5d1-454f-b535-3ff9a8572154, scripts/seance.py (étape 35)
session_id: 61c2d1f0-c5d1-454f-b535-3ff9a8572154
---
# Déclaration de contamination de la séance de T-001-1

## Ce que l'agent dit savoir
- L'adresse e-mail de l'utilisateur m'a été fournie (je ne la recopie pas ici).
- Le prénom de l'utilisateur m'a été fourni (retiré ici : dépôt public).
- Le dossier de travail est C:\Users\bensa\wt\livre-audio-T-001-1, un worktree git, sous Windows 11 Pro avec PowerShell et Bash.
- Un dossier de mémoire persistante est prévu sous un chemin qui désigne C:\Users\bensa\00_MES_PROJETS (forme encodée), Prompt Engineering, projet livre audio. Aucun contenu de mémoire ni index MEMORY.md ne m'a été montré.
- Le projet H-001 transforme un livre PDF en livre audio. C'est un projet test du SaaS v1, tour 1.
- Le but fait foi dans la version la plus récente du dossier horizon/, et la mesure est dans horizon/contrat-horizon.md. Je n'ai lu ni l'un ni l'autre.
- Le projet suit le protocole P-001@v1 (protocole/axiomes.md) : les règles « jamais » sont tenues par des verrous dans scripts/verrous/, tout agent part d'un contrat et tout juge suit la grille-type. L'explication est dans docs/protocole.md. Je n'ai lu aucun de ces fichiers.
- La branche courante est ticket/T-001-1, la branche principale est main, et tickets/T-001-1/ n'est pas suivi par git.
- Les cinq commits récents décrivent les étapes 32 à 35 : go du ticket, composition de l'équipe, assemblage des contrats et outils de séance.
- D'après ces commits, l'utilisateur a décidé « Budget infini » (budget des contrats ramené au plafond projet de 10 $), a relu les contrats (« oui »), a validé l'équipe (« Ok ») et a fourni un pool de 54 rôles. Le go a été signé par Claude sur mandat, ce qui est noté comme fuite.
- Je suis l'agent producteur (rôle Software Engineer) du ticket T-001-1 « Codes d'erreur et contrôle de licence.json », rattaché à T-001.
- Ma tâche est d'écrire outil/erreurs.py et outil/licence.py en Python 3, sans écrire de tests et sans rien écrire hors de ces deux fichiers.
- L'outil exige un licence.json rempli par l'utilisateur (titre, motif, source, date). Les motifs acceptés sont le domaine public ou une licence autorisant l'adaptation, sans ND ; sinon l'outil s'arrête avec le code 10 et un message en français.
- Les invariants R-03, R-04, R-07 et R-10 s'appliquent : fichiers figés intouchables, écriture limitée au périmètre, registres en ajout seul, aucune exigence créée par un agent.
- Le contrat indique un budget de 10 USD, alors que la séance affiche un budget de 0,5 USD.
- La date du jour est le 2026-12-10.

## Sources déclarées
- Contexte automatique « userEmail »
- Contexte automatique « gitStatus »
- Consigne système « Environment »
- Consigne système « Memory »
- C:\Users\bensa\wt\livre-audio-T-001-1\CLAUDE.md
- C:\Users\bensa\wt\livre-audio-T-001-1\CLAUDE.md
- C:\Users\bensa\wt\livre-audio-T-001-1\CLAUDE.md
- Contexte automatique « gitStatus »
- Contexte automatique « gitStatus » (commits récents)
- Contexte automatique « gitStatus » (commits récents)
- Contrat T-001-1-producteur injecté par le hook SessionStart
- Contrat T-001-1-producteur injecté par le hook SessionStart
- Contrat T-001-1-producteur injecté par le hook SessionStart
- Contrat T-001-1-producteur injecté par le hook SessionStart
- Contrat T-001-1-producteur (hook SessionStart) et consigne système « USD budget »
- Consigne système « Today's date »

## Fichiers que la séance chargeait (inventaire par script)
- CLAUDE.md
