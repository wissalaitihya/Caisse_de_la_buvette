
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import ventes 


class TestVentes(unittest.TestCase):

    def setUp(self):
        self.dossier_temporaire = tempfile.TemporaryDirectory()
        self.fichier = Path(self.dossier_temporaire.name) / "ventes.json"
        self.fichier.write_text("[]", encoding="utf-8")

        self.patch_fichier = patch.object(ventes, "FICHIER_VENTES", self.fichier)
        self.patch_fichier.start()

        self.articles = [
            {
                "id": 1,
                "nom": "Café",
                "prix": 6,
                "quantite": 2
            },
            {
                "id": 2,
                "nom": "Croissant",
                "prix": 5,
                "quantite": 2
            }
        ]

    def tearDown(self):
        self.patch_fichier.stop()
        self.dossier_temporaire.cleanup()

    def test_charger_ventes(self):
        self.assertEqual(ventes.charger_ventes(), [])

    def test_fichier_inexistant(self):
        self.fichier.unlink()

        with self.assertRaises(FileNotFoundError):
            ventes.charger_ventes()

    def test_json_invalide(self):
        self.fichier.write_text("{erreur}", encoding="utf-8")

        with self.assertRaises(ValueError):
            ventes.charger_ventes()

    def test_contenu_incorrect(self):
        self.fichier.write_text('{"numero": 1}', encoding="utf-8")

        with self.assertRaises(ValueError):
            ventes.charger_ventes()

    def test_generer_numero_commande(self):
        self.assertEqual(ventes.generer_numero_commande(), 1)

    def test_enregistrer_vente(self):
        vente = ventes.enregistrer_vente(1, self.articles)

        self.assertEqual(vente["numero"], 1)
        self.assertEqual(vente["total"], 22)
        self.assertEqual(len(vente["articles"]), 2)
        self.assertEqual(len(ventes.charger_ventes()), 1)

    def test_vente_vide(self):
        with self.assertRaises(ValueError):
            ventes.enregistrer_vente(1, [])

    def test_numero_invalide(self):
        with self.assertRaises(ValueError):
            ventes.enregistrer_vente(0, self.articles)

    def test_numero_en_double(self):
        ventes.enregistrer_vente(1, self.articles)

        with self.assertRaises(ValueError):
            ventes.enregistrer_vente(1, self.articles)

    def test_prix_invalide(self):
        articles = [
            {
                "id": 1,
                "nom": "Café",
                "prix": -6,
                "quantite": 2
            }
        ]

        with self.assertRaises(ValueError):
            ventes.enregistrer_vente(1, articles)

        self.assertEqual(ventes.charger_ventes(), [])

    def test_quantite_invalide(self):
        articles = [
            {
                "id": 1,
                "nom": "Café",
                "prix": 6,
                "quantite": 0
            }
        ]

        with self.assertRaises(ValueError):
            ventes.enregistrer_vente(1, articles)

    def test_ventes_du_jour(self):
        ventes.enregistrer_vente(1, self.articles)

        resultat = ventes.ventes_du_jour()

        self.assertEqual(len(resultat), 1)

    def test_chiffre_affaires(self):
        ventes.enregistrer_vente(1, self.articles)

        self.assertEqual(ventes.calculer_chiffre_affaires(), 22)

    def test_date_invalide(self):
        vente = {
            "numero": 1,
            "date": "date-invalide",
            "articles": self.articles,
            "total": 22
        }

        self.fichier.write_text(json.dumps([vente]), encoding="utf-8")

        with self.assertRaises(ValueError):
            ventes.charger_ventes()

    def test_total_incoherent(self):
        vente = {
            "numero": 1,
            "date": "2026-12-08T10:00:00",
            "articles": self.articles,
            "total": 100
        }

        self.fichier.write_text(json.dumps([vente]), encoding="utf-8")

        with self.assertRaises(ValueError):
            ventes.charger_ventes()

    def test_numero_suivant_apres_vente(self):
        ventes.enregistrer_vente(3, self.articles)

        self.assertEqual(ventes.generer_numero_commande(), 4)

    def test_erreur_ecriture_conserve_historique(self):
        ventes.enregistrer_vente(1, self.articles)
        historique_initial = self.fichier.read_bytes()

        with patch.object(ventes.Path, "replace", side_effect=OSError("Erreur simulée")):
            with self.assertRaises(OSError):
                ventes.enregistrer_vente(2, self.articles)

        self.assertEqual(self.fichier.read_bytes(), historique_initial)
        self.assertEqual(len(ventes.charger_ventes()), 1)

    def test_identifiant_article_invalide(self):
        articles = [
            {"id": 0, "nom": "Café", "prix": 6, "quantite": 2}
        ]

        with self.assertRaises(ValueError):
            ventes.enregistrer_vente(1, articles)

    def test_nom_article_invalide(self):
        articles = [
            {"id": 1, "nom": "", "prix": 6, "quantite": 2}
        ]

        with self.assertRaises(ValueError):
            ventes.enregistrer_vente(1, articles)

    def test_prix_infini(self):
        articles = [
            {"id": 1, "nom": "Café", "prix": float("inf"), "quantite": 2}
        ]

        with self.assertRaises(ValueError):
            ventes.enregistrer_vente(1, articles)

    def test_vente_autre_jour(self):
        vente = {
            "numero": 1,
            "date": "2020-01-01T10:00:00",
            "articles": self.articles,
            "total": 22
        }

        self.fichier.write_text(json.dumps([vente]), encoding="utf-8")

        self.assertEqual(ventes.ventes_du_jour(), [])
        self.assertEqual(ventes.calculer_chiffre_affaires(), 0)



if __name__ == "__main__":
    unittest.main()
