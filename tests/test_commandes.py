
import unittest
from commandes import Commande


class TestCommande(unittest.TestCase):

    def setUp(self):
        self.commande = Commande()

        self.cafe = {
            "id": 1,
            "nom": "Café",
            "prix": 6
        }

        self.croissant = {
            "id": 5,
            "nom": "Croissant",
            "prix": 5
        }

    def test_commande_vide(self):
        self.assertEqual(self.commande.calculer_total(), 0)
        self.assertEqual(self.commande.nombre_articles(), 0)

    def test_ajouter_produit(self):
        self.commande.ajouter_produit(self.cafe)
        self.assertEqual(self.commande.nombre_articles(), 1)

    def test_quantite(self):
        self.commande.ajouter_produit(self.cafe)
        self.commande.ajouter_produit(self.cafe)

        self.assertEqual(self.commande.nombre_articles(), 2)
        self.assertEqual(self.commande.calculer_total(), 12)

    def test_supprimer_produit(self):
        self.commande.ajouter_produit(self.cafe)
        self.commande.supprimer_produit(1)

        self.assertEqual(self.commande.nombre_articles(), 0)

    def test_calcul_total(self):
        self.commande.ajouter_produit(self.cafe)
        self.commande.ajouter_produit(self.croissant)

        self.assertEqual(self.commande.calculer_total(), 11)

    def test_vider_commande(self):
        self.commande.ajouter_produit(self.cafe)
        self.commande.vider_commande()

        self.assertEqual(self.commande.calculer_total(), 0)

    def test_obtenir_commande(self):
        self.commande.ajouter_produit(self.cafe)

        copie = self.commande.obtenir_commande()
        copie.clear()

        self.assertEqual(self.commande.nombre_articles(), 1)


if __name__ == "__main__":
    unittest.main()

