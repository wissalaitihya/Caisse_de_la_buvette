import sys
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import interface


class TestInterface(unittest.TestCase):

    def setUp(self):
        try:
            self.fenetre = tk.Tk()
        except tk.TclError:
            self.skipTest("Pas d'écran disponible")

        self.cafe = {"id": 1, "nom": "Café", "prix": 6}
        self.jus = {"id": 3, "nom": "Jus d'orange", "prix": 10}
        self.croissant = {"id": 5, "nom": "Croissant", "prix": 5}

        self.app = interface.Application(
            self.fenetre, [self.cafe, self.jus, self.croissant], 1
        )

    def tearDown(self):
        self.fenetre.destroy()

    def remplir(self):
        for produit in (self.cafe, self.cafe, self.croissant, self.croissant, self.jus):
            self.app.ajouter(produit)

    def test_scenario(self):
        self.remplir()

        self.assertEqual(self.app.label_total.cget("text"), "Total : 32 DH")
        self.assertEqual(self.app.label_articles.cget("text"), "Articles : 5")

    @patch("interface.enregistrer_vente")
    def test_vider_sans_vente(self, mock_vente):
        self.remplir()
        self.app.vider()

        mock_vente.assert_not_called()
        self.assertEqual(self.app.commande.nombre_articles(), 0)

    @patch("interface.messagebox")
    @patch("interface.enregistrer_vente")
    def test_encaisser_commande_vide(self, mock_vente, mock_box):
        self.app.encaisser()

        mock_vente.assert_not_called()
        mock_box.showwarning.assert_called_once()

    @patch("interface.messagebox")
    @patch("interface.generer_numero_commande", return_value=2)
    @patch("interface.enregistrer_vente")
    def test_encaisser(self, mock_vente, mock_numero, mock_box):
        self.remplir()
        self.app.encaisser()

        mock_vente.assert_called_once()
        self.assertEqual(self.app.numero, 2)
        self.assertEqual(self.app.commande.nombre_articles(), 0)

    @patch("interface.messagebox")
    @patch("interface.enregistrer_vente", side_effect=OSError("Erreur"))
    def test_erreur_conserve_commande(self, mock_vente, mock_box):
        self.remplir()
        self.app.encaisser()

        mock_box.showerror.assert_called_once()
        self.assertEqual(self.app.commande.nombre_articles(), 5)
        self.assertEqual(self.app.numero, 1)


if __name__ == "__main__":
    unittest.main()