
class Commande:
    
    # Constructeur : initialise une commande vide
    def __init__(self):
        self.lignes = []

    def ajouter_produit(self, produit):
        for ligne in self.lignes:
            if ligne["id"] == produit["id"]:
                ligne["quantite"] += 1
                return

        nouvelle_ligne = produit.copy()
        nouvelle_ligne["quantite"] = 1
        self.lignes.append(nouvelle_ligne)

    def supprimer_produit(self, id_produit):
        self.lignes = [
            ligne for ligne in self.lignes
            if ligne["id"] != id_produit
        ]

    def calculer_total(self):
        total = 0
        for ligne in self.lignes:
            total += ligne["prix"] * ligne["quantite"]
        return total

    def nombre_articles(self):
        return sum(
            ligne["quantite"] for ligne in self.lignes
        )

    def vider_commande(self):
        self.lignes.clear()

    def obtenir_commande(self):
        return [ligne.copy() for ligne in self.lignes]
