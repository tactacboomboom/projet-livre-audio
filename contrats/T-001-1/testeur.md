---
id: T-001-1-testeur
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
# Contrat de l'agent testeur de T-001-1

## But
Écrire, avant le code, un test par critère du ticket T-001-1 dans tests/T-001-1/, qui échoue tant que outil/erreurs.py et outil/licence.py ne font pas ce que dit le critère, et la table contrats/T-001-1/controles.md (critère, test ou point humain, type de contrôle).

## Rôle
QA Engineer / SDET

## Ce que dit le système (extraits recopiés)
- S-2 (SRD) : Avant toute autre étape, l'outil exige un fichier d'attestation licence.json rempli par moi : titre, motif (domaine public, ou licence autorisant l'adaptation sans CC ND, au sens du droit français), source de la vérification, date. Sans ce fichier valide, toutes les étapes suivantes refusent de s'exécuter.
- S-2 jointure (SRD) : post licence.json valide existe, ou l'exécution s'arrête avec le code d'erreur 10 sans rien traiter · invariant aucun traitement n'a lieu sur un livre sans attestation de libre disposition
- S-18 (SRD) : 10 = livre non attesté libre de droits, non traité
- S-18 (SRD) : Chaque erreur écrit un message en français nommant la cause.
- S-18 jointure (SRD) : un code d'erreur = une cause unique ; aucune erreur n'est avalée
- S-12 (SRD) : Python 3 pour l'orchestrateur

## Préconditions
- Les fichiers outil/erreurs.py, outil/licence.py n'existent pas encore, ou ne font pas encore ce que disent les critères.

## Postconditions (tout doit répondre oui)
- Critère 1 (T-001-1/CA-1) : erreurs.py définit-il une erreur de code 10 avec un message en français ?
- Critère 2 (T-001-1/CA-2) : licence.py accepte-t-il un licence.json avec titre, motif, source et date, dont le motif est « domaine public » ?
- Critère 3 (T-001-1/CA-3) : licence.py accepte-t-il le motif « licence autorisant l'adaptation : <nom> » ?
- Critère 4 (T-001-1/CA-4) : licence.py refuse-t-il avec le code 10 une licence dont le nom contient « ND » ?
- Critère 5 (T-001-1/CA-5) : licence.py refuse-t-il avec le code 10 un licence.json où un des quatre champs manque ?
- Chaque critère a au moins une méthode de test nommée test_ca<numéro>_<mot>, dont la docstring commence par son identifiant (T-001-1/CA-1 à T-001-1/CA-5).
- Chaque test échoue aujourd'hui parce que outil/erreurs.py et outil/licence.py manquent ou ne font pas ce que dit le critère.
- contrats/T-001-1/controles.md a un en-tête (id, parent: T-001-1, parent_hash, provenance) et un tableau | CA | critère | contrôle | type |, une ligne par critère ; type = script, juge ou humain.

## Invariants
- R-03 : Jamais : modifier un fichier figé (versions de l'horizon, contrat de l'horizon) ; un changement passe par une nouvelle version datée.
- R-04 : Jamais : un agent écrit hors des fichiers que son contrat autorise.
- R-07 : Jamais : réécrire ou effacer une ligne d'un registre ; on ajoute seulement.
- R-10 : Un agent ou un juge ne crée pas d'exigence : seuls l'horizon et ses décisions font foi.

## Périmètre d'écriture (rien d'autre)
- tests/T-001-1/test_*.py
- contrats/T-001-1/controles.md

## Fichiers à lire
- outil/erreurs.py
- outil/licence.py

## Outils
- Read
- Write
- Edit

## Limites
- Tu n'écris ni outil/erreurs.py ni outil/licence.py ni aucun autre fichier hors du périmètre d'écriture.
- Tu n'ajoutes aucun critère : un test vérifie un critère du ticket, rien d'autre.
- Un test qui réussit sans code est un défaut.

## Format de sortie
Python 3, module unittest de la bibliothèque standard, fichiers tests/T-001-1/test_*.py qui importent outil.erreurs et outil.licence ; controles.md en Markdown.

## Emplacement de sortie
- tests/T-001-1/
- contrats/T-001-1/controles.md

## Budget (USD)
10.0

## Protocole
P-001@v1 76e625afd3177d58c2cc02ee36b8abe28119c3cae0a6025c52946b33678a2c21

## Grille oui/non
- T-001-1/CA-1 a-t-il un test ou un point humain ? (oui/non)
- T-001-1/CA-2 a-t-il un test ou un point humain ? (oui/non)
- T-001-1/CA-3 a-t-il un test ou un point humain ? (oui/non)
- T-001-1/CA-4 a-t-il un test ou un point humain ? (oui/non)
- T-001-1/CA-5 a-t-il un test ou un point humain ? (oui/non)
- Chaque test échoue-t-il pour la bonne raison (code absent ou faux), et pas à cause du test lui-même ? (oui/non)
- Chaque test vérifie-t-il son critère, et rien d'autre ? (oui/non)

## But (rappel)
Écrire, avant le code, un test par critère du ticket T-001-1 dans tests/T-001-1/, qui échoue tant que outil/erreurs.py et outil/licence.py ne font pas ce que dit le critère, et la table contrats/T-001-1/controles.md (critère, test ou point humain, type de contrôle).
