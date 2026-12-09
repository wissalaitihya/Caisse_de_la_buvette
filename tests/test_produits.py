
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import produits


class TestProduits(unittest.TestCase):

    def setUp(self):

        self.dossier_temporaire = tempfile.TemporaryDirectory()

        self.fichier = (
            Path(self.dossier_temporaire.name)
            / "produits.json"
        )

        self.catalogue = [
            {
                "id": 1,
                "nom": "Café",
                "prix": 6
            },
            {
                "id": 5,
                "nom": "Croissant",
                "prix": 5
            }
        ]

        self.fichier.write_text(
            json.dumps(self.catalogue),
            encoding="utf-8"
        )

        self.patch_fichier = patch.object(
            produits,
            "FICHIER_PRODUITS",
            self.fichier
        )

        self.patch_fichier.start()

    def tearDown(self):
        self.patch_fichier.stop()
        self.dossier_temporaire.cleanup()

    def test_charger_produits(self):
        self.assertEqual(
            produits.charger_produits(),
            self.catalogue
        )

    def test_fichier_inexistant(self):
        self.fichier.unlink()

        with self.assertRaises(FileNotFoundError):
            produits.charger_produits()

    def test_json_invalide(self):
        self.fichier.write_text(
            "{erreur}",
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            produits.charger_produits()

    def test_contenu_incorrect(self):
        self.fichier.write_text(
            '{"id": 1}',
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            produits.charger_produits()

    def test_produit_invalide(self):
        self.fichier.write_text(
            '["Café"]',
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            produits.charger_produits()

    def test_informations_manquantes(self):
        catalogue = [
            {"id": 1, "nom": "Café"}
        ]

        self.fichier.write_text(
            json.dumps(catalogue),
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            produits.charger_produits()

    def test_identifiant_invalide(self):
        self.catalogue[0]["id"] = 0

        self.fichier.write_text(
            json.dumps(self.catalogue),
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            produits.charger_produits()

    def test_identifiant_en_double(self):
        self.catalogue[1]["id"] = 1

        self.fichier.write_text(
            json.dumps(self.catalogue),
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            produits.charger_produits()

    def test_nom_invalide(self):
        self.catalogue[0]["nom"] = ""

        self.fichier.write_text(
            json.dumps(self.catalogue),
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            produits.charger_produits()

    def test_prix_invalide(self):
        self.catalogue[0]["prix"] = -6

        self.fichier.write_text(
            json.dumps(self.catalogue),
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            produits.charger_produits()

    def test_prix_infini(self):
        self.catalogue[0]["prix"] = float("inf")

        self.fichier.write_text(
            json.dumps(self.catalogue),
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            produits.charger_produits()

    def test_prix_decimal(self):
        self.catalogue[0]["prix"] = 6.50

        self.fichier.write_text(
            json.dumps(self.catalogue),
            encoding="utf-8"
        )

        resultat = produits.charger_produits()

        self.assertEqual(resultat[0]["prix"], 6.50)

    def test_prix_booleen(self):
        self.catalogue[0]["prix"] = True

        self.fichier.write_text(
            json.dumps(self.catalogue),
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            produits.charger_produits()

    def test_chercher_produit_existant(self):
        produit = produits.chercher_produit(1)

        self.assertEqual(produit["nom"], "Café")
        self.assertEqual(produit["prix"], 6)

    def test_chercher_produit_inexistant(self):
        self.assertIsNone(
            produits.chercher_produit(99)
        )

    def test_recherche_identifiant_invalide(self):
        with self.assertRaises(ValueError):
            produits.chercher_produit(0)

    def test_catalogue_vide(self):
        self.fichier.write_text(
            "[]",
            encoding="utf-8"
        )

        self.assertEqual(
            produits.charger_produits(),
            []
        )


if __name__ == "__main__":
    unittest.main()
