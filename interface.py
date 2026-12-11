import tkinter as tk
from tkinter import ttk, messagebox

from produits import charger_produits
from commandes import Commande
from ventes import (
    generer_numero_commande,
    enregistrer_vente,
    calculer_chiffre_affaires,
)


class Application:

    def __init__(self, fenetre):
        self.fenetre = fenetre
        self.fenetre.title("Caisse de la buvette")

        self.commande = Commande()

        try:
            self.produits = charger_produits()
        except (FileNotFoundError, ValueError, OSError) as erreur:
            messagebox.showerror("Erreur", str(erreur))
            self.fenetre.destroy()
            return

        self.creer_produits()
        self.creer_commande()
        self.afficher_commande()

    # ---------- Partie gauche : les produits ----------
    def creer_produits(self):
        cadre = tk.LabelFrame(self.fenetre, text="Produits", padx=10, pady=10)
        cadre.grid(row=0, column=0, padx=10, pady=10, sticky="n")

        for i, produit in enumerate(self.produits):
            texte = f"{produit['nom']}\n{produit['prix']} DH"
            bouton = tk.Button(
                cadre,
                text=texte,
                width=14,
                height=3,
                command=lambda p=produit: self.ajouter(p),
            )
            bouton.grid(row=i // 3, column=i % 3, padx=5, pady=5)

    # ---------- Partie droite : la commande ----------
    def creer_commande(self):
        cadre = tk.LabelFrame(self.fenetre, text="Commande", padx=10, pady=10)
        cadre.grid(row=0, column=1, padx=10, pady=10, sticky="n")

        colonnes = ("nom", "quantite", "prix")
        self.tableau = ttk.Treeview(
            cadre, columns=colonnes, show="headings", height=10
        )
        self.tableau.heading("nom", text="Produit")
        self.tableau.heading("quantite", text="Qté")
        self.tableau.heading("prix", text="Prix")
        self.tableau.column("nom", width=150)
        self.tableau.column("quantite", width=50, anchor="center")
        self.tableau.column("prix", width=80, anchor="e")
        self.tableau.pack()

        self.label_total = tk.Label(cadre, text="Total : 0.00 DH", font=("Arial", 14, "bold"))
        self.label_total.pack(pady=10)

        tk.Button(cadre, text="Supprimer l'article", command=self.supprimer).pack(fill="x")
        tk.Button(cadre, text="Vider la commande", command=self.vider).pack(fill="x", pady=5)
        tk.Button(cadre, text="Valider la commande", bg="green", fg="white",
                  command=self.valider).pack(fill="x")

        self.label_ca = tk.Label(cadre, text="")
        self.label_ca.pack(pady=10)
        self.afficher_chiffre_affaires()

    # ---------- Actions ----------
    def ajouter(self, produit):
        self.commande.ajouter_produit(produit)
        self.afficher_commande()

    def supprimer(self):
        selection = self.tableau.selection()
        if not selection:
            messagebox.showinfo("Info", "Choisissez un article dans la commande.")
            return
        self.commande.supprimer_produit(int(selection[0]))
        self.afficher_commande()

    def vider(self):
        self.commande.vider_commande()
        self.afficher_commande()

    def valider(self):
        if self.commande.nombre_articles() == 0:
            messagebox.showwarning("Attention", "La commande est vide.")
            return

        try:
            numero = generer_numero_commande()
            vente = enregistrer_vente(numero, self.commande.obtenir_commande())
        except (FileNotFoundError, ValueError, OSError) as erreur:
            messagebox.showerror("Erreur", str(erreur))
            return

        messagebox.showinfo(
            "Commande enregistrée",
            f"Commande n°{numero}\nTotal : {vente['total']:.2f} DH",
        )
        self.commande.vider_commande()
        self.afficher_commande()
        self.afficher_chiffre_affaires()

    # ---------- Affichage ----------
    def afficher_commande(self):
        for ligne in self.tableau.get_children():
            self.tableau.delete(ligne)

        for ligne in self.commande.obtenir_commande():
            prix_ligne = ligne["prix"] * ligne["quantite"]
            self.tableau.insert(
                "", "end", iid=str(ligne["id"]),
                values=(ligne["nom"], ligne["quantite"], f"{prix_ligne:.2f} DH"),
            )

        total = self.commande.calculer_total()
        self.label_total.config(text=f"Total : {total:.2f} DH")

    def afficher_chiffre_affaires(self):
        try:
            ca = calculer_chiffre_affaires()
            self.label_ca.config(text=f"Chiffre d'affaires du jour : {ca:.2f} DH")
        except (FileNotFoundError, ValueError, OSError):
            self.label_ca.config(text="Chiffre d'affaires indisponible")


if __name__ == "__main__":
    fenetre = tk.Tk()
    Application(fenetre)
    fenetre.mainloop()