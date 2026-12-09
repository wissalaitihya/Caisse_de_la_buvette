
import json
import math
from pathlib import Path


DOSSIER = Path(__file__).resolve().parent
FICHIER_PRODUITS = DOSSIER / "data" / "produits.json"


def charger_produits():

    if not FICHIER_PRODUITS.exists():
        raise FileNotFoundError(
            "Le fichier produits.json est introuvable."
        )

    try:
        with open(FICHIER_PRODUITS, "r", encoding="utf-8") as fichier:
            produits = json.load(fichier)

    except (json.JSONDecodeError, UnicodeDecodeError) as erreur:
        raise ValueError(
            "Le fichier produits.json contient des données invalides."
        ) from erreur

    except OSError as erreur:
        raise OSError(
            "Impossible de lire le fichier produits.json."
        ) from erreur

    if not isinstance(produits, list):
        raise ValueError(
            "Le contenu de produits.json doit être une liste."
        )

    identifiants = []

    for produit in produits:

        if not isinstance(produit, dict):
            raise ValueError(
                "Un produit doit être un dictionnaire."
            )

        if not all(cle in produit for cle in ("id", "nom", "prix")):
            raise ValueError(
                "Un produit contient des informations manquantes."
            )

        identifiant = produit["id"]
        nom = produit["nom"]
        prix = produit["prix"]

        if (
            isinstance(identifiant, bool)
            or not isinstance(identifiant, int)
            or identifiant < 1
        ):
            raise ValueError(
                "L'identifiant d'un produit est invalide."
            )

        if identifiant in identifiants:
            raise ValueError(
                "Le fichier contient des identifiants en double."
            )

        identifiants.append(identifiant)

        if not isinstance(nom, str) or not nom.strip():
            raise ValueError(
                "Le nom d'un produit est invalide."
            )

        if (
            isinstance(prix, bool)
            or not isinstance(prix, (int, float))
            or not math.isfinite(prix)
            or prix < 0
        ):
            raise ValueError(
                "Le prix d'un produit est invalide."
            )

    return produits


def chercher_produit(id_produit):

    if (
        isinstance(id_produit, bool)
        or not isinstance(id_produit, int)
        or id_produit < 1
    ):
        raise ValueError(
            "L'identifiant recherché est invalide."
        )

    produits = charger_produits()

    for produit in produits:
        if produit["id"] == id_produit:
            return produit

    return None
