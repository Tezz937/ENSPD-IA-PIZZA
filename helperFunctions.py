import os
import json
from groq import Groq
from dotenv import load_dotenv
from excel_handler import sauvegarder_commande, lire_commandes, initialiser_excel
from nlp_engine import generer_reponse as nlp_fallback

# Charge les variables depuis .env
load_dotenv()

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

MENU_CONTEXT = """
Restaurant ENSPD IA PIZZA — Menu :
Pizzas : Margherita (3500), Pepperoni (4500), Quatre Fromages (5000),
         Vegetarienne (4000), Poulet BBQ (5500) — prix en FCFA pour taille Moyenne
Tailles : Petite (x1.0), Moyenne (x1.3), Grande (x1.6) du prix de base
Extras : fromage +500, champignons +400, olives +300, jambon +600, piment +200
Boissons : Coca, Fanta, Eau, Jus d'orange — 500 FCFA chacune
"""

def analyser_commande(texte_client: str) -> dict:
    """
    Envoie le texte du client a Groq.
    Retourne un dict structure avec la commande comprise.
    En cas d'echec du LLM, bascule sur le moteur NLP local.
    """
    prompt_systeme = f"""Tu es l'assistant vocal du restaurant ENSPD IA PIZZA.
Analyse le message du client et reponds UNIQUEMENT en JSON valide, sans texte autour.

{MENU_CONTEXT}

Format de reponse obligatoire :
{{
  "pizza": "nom exact ou null",
  "taille": "Petite ou Moyenne ou Grande ou null",
  "quantite": 1,
  "extras": [],
  "boissons": [],
  "adresse": "adresse ou null",
  "prix_total": 0,
  "compris": true,
  "message_client": "reponse naturelle et chaleureuse en francais"
}}

Calcule prix_total en appliquant le multiplicateur de taille sur le prix de base,
puis ajoute les extras et boissons. Si la commande est incomplete,
mets compris a false et demande la precision manquante dans message_client."""

    try:
        reponse = client.chat.completions.create(
            model="llama3-8b-8192",
            messages=[
                {"role": "system", "content": prompt_systeme},
                {"role": "user", "content": texte_client}
            ],
            temperature=0.3,
        )
        texte_json = reponse.choices[0].message.content.strip()
        texte_json = texte_json.replace("```json", "").replace("```", "").strip()
        return json.loads(texte_json)

    except Exception as e:
        # Fallback sur le moteur NLP local si Groq echoue
        print(f"Groq indisponible ({e}), bascule sur NLP local")
        resultat_nlp = nlp_fallback(texte_client)
        commande = resultat_nlp.get("commande") or {}
        return {
            "pizza": commande.get("pizza"),
            "taille": commande.get("taille", "Moyenne"),
            "quantite": commande.get("quantite", 1),
            "extras": commande.get("extras", []),
            "boissons": [],
            "adresse": None,
            "prix_total": commande.get("prix_total", 0),
            "compris": resultat_nlp["type"] == "commande",
            "message_client": resultat_nlp["message"]
        }


def enregistrer_commande(commande: dict, nom_client: str = "Client") -> int:
    """
    Adapte le format recu du LLM vers celui attendu par excel_handler,
    puis sauvegarde. Retourne le numero de commande.
    """
    commande_formatee = {
        "pizza": commande.get("pizza", "Inconnue"),
        "taille": commande.get("taille", "Moyenne"),
        "quantite": commande.get("quantite", 1),
        "extras": commande.get("extras", []),
        "boissons": commande.get("boissons", []),
        "prix_total": commande.get("prix_total", 0),
        "adresse": commande.get("adresse", "Non renseignee"),
    }
    return sauvegarder_commande(nom_client, commande_formatee)


def obtenir_commandes() -> list:
    """Retourne toutes les commandes depuis Excel."""
    return lire_commandes()