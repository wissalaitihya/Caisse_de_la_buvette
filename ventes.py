import json
import math
import tempfile
from pathlib import Path
from datetime import datetime

DOSSIER = Path(__file__).resolve().parent
FICHIER_VENTES = DOSSIER / "data" / "ventes.json"


def charger_ventes():
    if not FICHIER_VENTES.exists():
        raise FileNotFoundError("Le fichier ventes.json est introuvable.")

    try:
        with open(FICHIER_VENTES, "r", encoding="utf-8") as fichier:
            ventes = json.load(fichier)
    except (json.JSONDecodeError, UnicodeDecodeError) as erreur:
        raise ValueError("Le fichier ventes.json contient des données invalides.") from erreur
    except OSError as erreur:
        raise OSError("Impossible de lire le fichier ventes.json.") from erreur

    if not isinstance(ventes, list):
        raise ValueError("Le contenu de ventes.json doit être une liste.")

    numeros = []

    for vente in ventes:
        if not isinstance(vente, dict):
            raise ValueError("Une vente doit être un dictionnaire.")

        if not all(cle in vente for cle in ("numero", "date", "articles", "total")):
            raise ValueError("Une vente contient des informations manquantes.")

        numero = vente["numero"]
        date = vente["date"]
        articles = vente["articles"]
        total = vente["total"]

        if isinstance(numero, bool) or not isinstance(numero, int) or numero < 1:
            raise ValueError("Un numéro de vente est invalide.")

        if numero in numeros:
            raise ValueError("Le fichier contient des numéros de vente en double.")

        numeros.append(numero)

        if not isinstance(date, str):
            raise ValueError("La date d'une vente doit être une chaîne de caractères.")

        try:
            datetime.fromisoformat(date)
        except ValueError:
            raise ValueError("Une date de vente est invalide.")

        if not isinstance(articles, list) or len(articles) == 0:
            raise ValueError("Une vente doit contenir au moins un article.")

        total_calcule = 0

        for article in articles:
            if not isinstance(article, dict):
                raise ValueError("Un article doit être un dictionnaire.")

            if not all(cle in article for cle in ("id", "nom", "prix", "quantite")):
                raise ValueError("Un article contient des informations manquantes.")

            identifiant = article["id"]
            nom = article["nom"]
            prix = article["prix"]
            quantite = article["quantite"]

            if isinstance(identifiant, bool) or not isinstance(identifiant, int) or identifiant < 1:
                raise ValueError("Un identifiant d'article est invalide.")

            if not isinstance(nom, str) or not nom.strip():
                raise ValueError("Le nom d'un article est invalide.")

            if isinstance(prix, bool) or not isinstance(prix, (int, float)) or not math.isfinite(prix) or prix < 0:
                raise ValueError("Le prix d'un article est invalide.")

            if isinstance(quantite, bool) or not isinstance(quantite, int) or quantite < 1:
                raise ValueError("La quantité d'un article est invalide.")

            total_calcule += prix * quantite

        if isinstance(total, bool) or not isinstance(total, (int, float)) or not math.isfinite(total) or total < 0:
            raise ValueError("Le total d'une vente est invalide.")

        if not math.isclose(total, total_calcule, rel_tol=1e-9):
            raise ValueError("Le total enregistré ne correspond pas aux articles.")

    return ventes



def generer_numero_commande():

    ventes = charger_ventes()

    if len(ventes) == 0:
        return 1

    numeros = []

    for vente in ventes:
        numeros.append(vente["numero"])

    return max(numeros) + 1


def enregistrer_vente(numero, articles):
    if isinstance(numero, bool) or not isinstance(numero, int) or numero < 1:
        raise ValueError("Le numéro de vente doit être un entier positif.")

    if not isinstance(articles, list) or len(articles) == 0:
        raise ValueError("Impossible d'enregistrer une vente vide.")

    ventes = charger_ventes()

    for vente in ventes:
        if vente["numero"] == numero:
            raise ValueError("Ce numéro de vente existe déjà.")

    articles_valides = []
    total = 0

    for article in articles:
        if not isinstance(article, dict):
            raise ValueError("Chaque article doit être un dictionnaire.")

        if not all(cle in article for cle in ("id", "nom", "prix", "quantite")):
            raise ValueError("Un article contient des informations manquantes.")

        identifiant = article["id"]
        nom = article["nom"]
        prix = article["prix"]
        quantite = article["quantite"]

        if isinstance(identifiant, bool) or not isinstance(identifiant, int) or identifiant < 1:
            raise ValueError("L'identifiant d'un article est invalide.")

        if not isinstance(nom, str) or not nom.strip():
            raise ValueError("Le nom d'un article est invalide.")

        if isinstance(prix, bool) or not isinstance(prix, (int, float)) or not math.isfinite(prix) or prix < 0:
            raise ValueError("Le prix d'un article est invalide.")

        if isinstance(quantite, bool) or not isinstance(quantite, int) or quantite < 1:
            raise ValueError("La quantité d'un article est invalide.")

        articles_valides.append({
            "id": identifiant,
            "nom": nom.strip(),
            "prix": prix,
            "quantite": quantite
        })

        total += prix * quantite

    if not math.isfinite(total):
        raise ValueError("Le total de la vente est trop élevé.")

    nouvelle_vente = {
        "numero": numero,
        "date": datetime.now().isoformat(timespec="seconds"),
        "articles": articles_valides,
        "total": total
    }

    ventes.append(nouvelle_vente)
    fichier_temporaire = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=FICHIER_VENTES.parent,
            suffix=".tmp",
            delete=False
        ) as fichier:
            fichier_temporaire = Path(fichier.name)
            json.dump(ventes, fichier, ensure_ascii=False, indent=4, allow_nan=False)

        fichier_temporaire.replace(FICHIER_VENTES)

    except (OSError, TypeError, ValueError) as erreur:
        if fichier_temporaire is not None:
            try:
                fichier_temporaire.unlink(missing_ok=True)
            except OSError:
                pass

        raise OSError("Impossible d'enregistrer la vente dans ventes.json.") from erreur

    return nouvelle_vente

def ventes_du_jour():

    ventes = charger_ventes()

    aujourd_hui = datetime.now().date()

    resultats = []

    for vente in ventes:
        date_vente = datetime.fromisoformat(vente["date"]).date()

        if date_vente == aujourd_hui:
            resultats.append(vente)

    return resultats

def calculer_chiffre_affaires():

    ventes = ventes_du_jour()

    chiffre_affaires = 0

    for vente in ventes:
        chiffre_affaires += vente["total"]

    return chiffre_affaires
