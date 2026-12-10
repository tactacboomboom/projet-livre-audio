---
id: T-001-1-producteur
parent: T-001-1
parent_hash: 2e092b333ab3040f10ff1f24b2f5113ab6efe36042a009362c04f56e0c8383ce
provenance: scripts/contrat.py (étape 34), assemblé depuis le ticket, le SRD, la DoD, le protocole, le contrat-type, la grille-type, l'équipe et le contrat de l'horizon
empreinte_ticket: 2e092b333ab3040f10ff1f24b2f5113ab6efe36042a009362c04f56e0c8383ce
empreinte_srd: 91a96250b05065b39fd24b677935b28fc772e610c2ef515e62143ede78d79628
empreinte_dod: 5fed20616a19b2b2485e443008b4fdedc7984538bd09e0278d9f09462b8e2a69
empreinte_protocole: 76e625afd3177d58c2cc02ee36b8abe28119c3cae0a6025c52946b33678a2c21
empreinte_contrat_type: f43ab4fbf6f3a1171f74c4a1a82e1cc4015b773a8839dc4d53b2008a8c2f3098
empreinte_grille_type: 01d06ee66b804d23836c1485e824193ec4d9e0bef2a9e12fc179439e87ee7c4b
empreinte_equipe: c691d5aaa1ae9dff70e7f83eed445c73018cba2f484b69f6f6e7bb8ad5bd4141
empreinte_contrat_horizon: 29909b2b6cff0d176d86e89397ab94fca0ae68540f3c98f33fccaf11b62de558
---
# Contrat de l'agent producteur de T-001-1

## But
Écrire outil/erreurs.py et outil/licence.py pour que chaque critère du ticket T-001-1 « Codes d'erreur et contrôle de licence.json » réponde oui.

## Rôle
Software Engineer

## Ce que dit le système (extraits recopiés)
- S-2 (SRD) : Avant toute autre étape, l'outil exige un fichier d'attestation licence.json rempli par moi : titre, motif (domaine public, ou licence autorisant l'adaptation sans CC ND, au sens du droit français), source de la vérification, date. Sans ce fichier valide, toutes les étapes suivantes refusent de s'exécuter.
- S-2 jointure (SRD) : post licence.json valide existe, ou l'exécution s'arrête avec le code d'erreur 10 sans rien traiter · invariant aucun traitement n'a lieu sur un livre sans attestation de libre disposition
- S-18 (SRD) : 10 = livre non attesté libre de droits, non traité
- S-18 (SRD) : Chaque erreur écrit un message en français nommant la cause.
- S-18 jointure (SRD) : un code d'erreur = une cause unique ; aucune erreur n'est avalée
- S-12 (SRD) : Python 3 pour l'orchestrateur

## Préconditions
- T-001-1 est le ticket en cours (etat.json).
- Les fichiers du périmètre (outil/erreurs.py, outil/licence.py) peuvent ne pas exister : tu les crées.

## Postconditions (tout doit répondre oui)
- erreurs.py définit-il une erreur de code 10 avec un message en français ?
- licence.py accepte-t-il un licence.json avec titre, motif, source et date, dont le motif est « domaine public » ?
- licence.py accepte-t-il le motif « licence autorisant l'adaptation : <nom> » ?
- licence.py refuse-t-il avec le code 10 une licence dont le nom contient « ND » ?
- licence.py refuse-t-il avec le code 10 un licence.json où un des quatre champs manque ?

## Invariants
- R-03 : Jamais : modifier un fichier figé (versions de l'horizon, contrat de l'horizon) ; un changement passe par une nouvelle version datée.
- R-04 : Jamais : un agent écrit hors des fichiers que son contrat autorise.
- R-07 : Jamais : réécrire ou effacer une ligne d'un registre ; on ajoute seulement.
- R-10 : Un agent ou un juge ne crée pas d'exigence : seuls l'horizon et ses décisions font foi.

## Périmètre d'écriture (rien d'autre)
- outil/erreurs.py
- outil/licence.py

## Fichiers à lire
- outil/erreurs.py
- outil/licence.py

## Outils
- Read
- Write
- Edit

## Limites
- Tu n'écris aucun test : les tests sont écrits par une autre séance.
- Tu ne juges pas toi-même le statut juridique d'un livre : l'attestation licence.json est remplie par l'utilisateur.
- Tu n'ajoutes aucune exigence absente des postconditions et des extraits.

## Format de sortie
Code Python 3 dans les fichiers du périmètre, rien d'autre.

## Emplacement de sortie
- outil/erreurs.py
- outil/licence.py

## Budget (USD)
10.0

## Protocole
P-001@v1 76e625afd3177d58c2cc02ee36b8abe28119c3cae0a6025c52946b33678a2c21

## Grille oui/non
- erreurs.py définit-il une erreur de code 10 avec un message en français ? (oui/non)
- licence.py accepte-t-il un licence.json avec titre, motif, source et date, dont le motif est « domaine public » ? (oui/non)
- licence.py accepte-t-il le motif « licence autorisant l'adaptation : <nom> » ? (oui/non)
- licence.py refuse-t-il avec le code 10 une licence dont le nom contient « ND » ? (oui/non)
- licence.py refuse-t-il avec le code 10 un licence.json où un des quatre champs manque ? (oui/non)

## But (rappel)
Écrire outil/erreurs.py et outil/licence.py pour que chaque critère du ticket T-001-1 « Codes d'erreur et contrôle de licence.json » réponde oui.
