---
id: T-001-1-controles
parent: T-001-1
parent_hash: 2e092b333ab3040f10ff1f24b2f5113ab6efe36042a009362c04f56e0c8383ce
provenance: agent testeur, contrat T-001-1-testeur
---
# Contrôles de T-001-1

| CA | critère | contrôle | type |
|---|---|---|---|
| T-001-1/CA-1 | erreurs.py définit une erreur de code 10 avec un message en français | tests/T-001-1/test_licence.py::test_ca1_erreur | script |
| T-001-1/CA-2 | licence.py accepte un licence.json complet au motif « domaine public » | tests/T-001-1/test_licence.py::test_ca2_domaine_public | script |
| T-001-1/CA-3 | licence.py accepte le motif « licence autorisant l'adaptation : <nom> » | tests/T-001-1/test_licence.py::test_ca3_licence | script |
| T-001-1/CA-4 | licence.py refuse avec le code 10 une licence dont le nom contient « ND » | tests/T-001-1/test_licence.py::test_ca4_nd | script |
| T-001-1/CA-5 | licence.py refuse avec le code 10 un licence.json où un des quatre champs manque | tests/T-001-1/test_licence.py::test_ca5_champ_manquant | script |

## Choix d'interface faits par les tests
Les critères ne fixent pas ces noms. Ce sont des choix du testeur, pas des exigences de l'horizon ; l'agent qui code doit les connaître.

- `outil.erreurs.ErreurLivreNonAtteste` : exception avec un attribut `code`, constructible sans argument, dont `str()` donne le message.
- `outil.licence.verifier(chemin)` : `chemin` est un `pathlib.Path` vers licence.json (UTF-8) ; aucune exception si accepté, `ErreurLivreNonAtteste` si refusé.
- Clés du JSON : `titre`, `motif`, `source`, `date`.

## Limite du contrôle
CA-1 : le français est vérifié par un indice (au moins un mot français courant dans le message), pas par une lecture du texte.
