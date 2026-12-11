import tkinter as tk
from tkinter import ttk, messagebox

from produits import charger_produits
from commandes import Commande
from ventes import generer_numero_commande, enregistrer_vente

ERREURS = (FileNotFoundError, ValueError, OSError)


class Application:

    def __init__(self, fenetre, produits, numero):
        self.fenetre = fenetre
        self.produits = produits
        self.numero = numero
        self.commande = Commande()

        self.fenetre.title("Buvette du campus")

        self.creer_zone_produits()
        self.creer_zone_commande()
        self.rafraichir()

    # ---------- Zone gauche : grille 3 x 3 ----------
    def creer_zone_produits(self):
        cadre = tk.Frame(self.fenetre, padx=10, pady=10)
        cadre.grid(row=0, column=0, sticky="n")

        for i, produit in enumerate(self.produits[:9]):
            texte = f"{produit['nom']}\n{produit['prix']} DH"
            bouton = tk.Button(
                cadre, text=texte, width=15, height=4,
                command=lambda p=produit: self.ajouter(p)
            )
            bouton.grid(row=i // 3, column=i % 3, padx=5, pady=5)

    # ---------- Zone droite : commande ----------
    def creer_zone_commande(self):
        cadre = tk.Frame(self.fenetre, padx=10, pady=10)
        cadre.grid(row=0, column=1, sticky="n")

        self.label_numero = tk.Label(cadre, font=("Arial", 14, "bold"))
        self.label_numero.pack()

        self.tableau = ttk.Treeview(
            cadre, columns=("article", "qte", "prix"),
            show="headings", height=10
        )
        self.tableau.heading("article", text="Article")
        self.tableau.heading("qte", text="Qté")
        self.tableau.heading("prix", text="Prix")
        self.tableau.column("article", width=160)
        self.tableau.column("qte", width=50, anchor="center")
        self.tableau.column("prix", width=80, anchor="e")
        self.tableau.pack(pady=10)

        self.label_articles = tk.Label(cadre)
        self.label_articles.pack()

        self.label_total = tk.Label(cadre, font=("Arial", 14, "bold"))
        self.label_total.pack(pady=5)

        tk.Button(cadre, text="Encaisser", bg="green", fg="white",
                  command=self.encaisser).pack(fill="x", pady=5)
        tk.Button(cadre, text="Vider", command=self.vider).pack(fill="x")

    # ---------- Actions ----------
    def ajouter(self, produit):
        self.commande.ajouter_produit(produit)
        self.rafraichir()

    def vider(self):
        self.commande.vider_commande()
        self.rafraichir()

    def encaisser(self):
        if self.commande.nombre_articles() == 0:
            messagebox.showwarning("Attention", "La commande est vide.")
            return

        try:
            enregistrer_vente(self.numero, self.commande.obtenir_commande())
        except ERREURS as erreur:
            messagebox.showerror("Erreur", str(erreur))
            return

        messagebox.showinfo("Vente enregistrée", f"Commande n°{self.numero} encaissée.")
        self.commande.vider_commande()

        try:
            self.numero = generer_numero_commande()
        except ERREURS as erreur:
            messagebox.showerror("Erreur", str(erreur))

        self.rafraichir()

    # ---------- Affichage ----------
    def rafraichir(self):
        self.tableau.delete(*self.tableau.get_children())

        for ligne in self.commande.obtenir_commande():
            prix_ligne = ligne["prix"] * ligne["quantite"]
            self.tableau.insert(
                "", "end",
                values=(ligne["nom"], ligne["quantite"], f"{prix_ligne:g} DH")
            )

        self.label_numero.config(text=f"Commande n° {self.numero}")
        self.label_articles.config(text=f"Articles : {self.commande.nombre_articles()}")
        self.label_total.config(text=f"Total : {self.commande.calculer_total():g} DH")


def lancer_interface():
    fenetre = tk.Tk()

    try:
        produits = charger_produits()
        numero = generer_numero_commande()
    except ERREURS as erreur:
        messagebox.showerror("Erreur", str(erreur))
        fenetre.destroy()
        return

    Application(fenetre, produits, numero)
    fenetre.mainloop()
