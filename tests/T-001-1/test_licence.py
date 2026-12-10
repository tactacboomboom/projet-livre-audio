"""Tests du ticket T-001-1, écrits avant le code.

Interface attendue (détaillée dans contrats/T-001-1/controles.md) :
- outil.erreurs.ErreurLivreNonAtteste : exception avec un attribut `code`,
  constructible sans argument, dont str() donne le message ;
- outil.licence.verifier(chemin) : lit le licence.json désigné, se termine
  sans exception s'il est accepté, lève ErreurLivreNonAtteste sinon.

Les imports de `outil` sont faits dans chaque test, pour que chaque critère
échoue séparément tant que le code manque.
"""

import json
import re
import tempfile
import unittest
from pathlib import Path

ATTESTATION = {
    "titre": "Candide",
    "motif": "domaine public",
    "source": "notice du catalogue de la BnF",
    "date": "2026-12-10",
}

PREFIXE_LICENCE = "licence autorisant l'adaptation : "

# Indice de français : au moins un de ces mots dans le message.
MOTS_FRANCAIS = {
    "le", "la", "les", "un", "une", "du", "des", "est", "ne", "pas",
    "sans", "aucun", "aucune", "livre",
}


class TestLicence(unittest.TestCase):

    def verifier(self, attestation):
        """Écrit l'attestation dans un licence.json temporaire et le vérifie."""
        from outil import licence

        with tempfile.TemporaryDirectory() as dossier:
            chemin = Path(dossier) / "licence.json"
            chemin.write_text(
                json.dumps(attestation, ensure_ascii=False), encoding="utf-8"
            )
            licence.verifier(chemin)

    def assert_refus_code_10(self, attestation):
        from outil import erreurs

        with self.assertRaises(erreurs.ErreurLivreNonAtteste) as contexte:
            self.verifier(attestation)
        self.assertEqual(contexte.exception.code, 10)

    def test_ca1_erreur(self):
        """T-001-1/CA-1 : erreurs.py définit une erreur de code 10 avec un message en français."""
        from outil import erreurs

        erreur = erreurs.ErreurLivreNonAtteste()
        self.assertIsInstance(erreur, Exception)
        self.assertEqual(erreur.code, 10)
        mots = set(re.findall(r"\w+", str(erreur).lower()))
        self.assertTrue(
            mots & MOTS_FRANCAIS,
            f"message absent ou pas en français : {str(erreur)!r}",
        )

    def test_ca2_domaine_public(self):
        """T-001-1/CA-2 : un licence.json complet au motif « domaine public » est accepté."""
        self.verifier(ATTESTATION)

    def test_ca3_licence(self):
        """T-001-1/CA-3 : le motif « licence autorisant l'adaptation : <nom> » est accepté."""
        for nom in ("CC BY 4.0", "CC BY-SA 4.0"):
            with self.subTest(nom=nom):
                self.verifier({**ATTESTATION, "motif": PREFIXE_LICENCE + nom})

    def test_ca4_nd(self):
        """T-001-1/CA-4 : une licence dont le nom contient « ND » est refusée avec le code 10."""
        for nom in ("CC BY-ND 4.0", "CC BY-NC-ND 4.0"):
            with self.subTest(nom=nom):
                self.assert_refus_code_10(
                    {**ATTESTATION, "motif": PREFIXE_LICENCE + nom}
                )

    def test_ca5_champ_manquant(self):
        """T-001-1/CA-5 : un licence.json où un des quatre champs manque est refusé avec le code 10."""
        for champ in ("titre", "motif", "source", "date"):
            with self.subTest(champ=champ):
                incomplet = {
                    cle: valeur
                    for cle, valeur in ATTESTATION.items()
                    if cle != champ
                }
                self.assert_refus_code_10(incomplet)


if __name__ == "__main__":
    unittest.main()
