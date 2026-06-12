# nlp_engine.py
# Moteur NLP pour ENSPD IA PIZZA
# Rôle : comprendre les commandes en langage naturel

import re

# ─── Menu du restaurant ───────────────────────────────────────────────
PIZZAS = {
    "margherita": 3500,
    "pepperoni": 4500,
    "4 fromages": 5000,
    "quatre fromages": 5000,
    "végétarienne": 4000,
    "vegetarienne": 4000,
    "poulet bbq": 5500,
    "poulet": 5500,
    "reine": 4500,
}

TAILLES = {
    "petite": {"label": "Petite", "multiplicateur": 1.0},
    "moyenne": {"label": "Moyenne", "multiplicateur": 1.3},
    "grande": {"label": "Grande", "multiplicateur": 1.6},
    "small": {"label": "Petite", "multiplicateur": 1.0},
    "medium": {"label": "Moyenne", "multiplicateur": 1.3},
    "large": {"label": "Grande", "multiplicateur": 1.6},
}

EXTRAS = {
    "fromage": 500,
    "champignons": 400,
    "olives": 300,
    "jambon": 600,
    "ananas": 400,
    "piment": 200,
    "oeuf": 300,
    "oeuf": 300,
}

# ─── Détection d'intention ────────────────────────────────────────────
def detecter_intention(texte):
    """Retourne l'intention principale du message."""
    texte = texte.lower()

    mots_commande = ["je veux", "commande", "commander", "prendre", "donner",
                     "j'aimerais", "j'voudrais", "voudrais", "une pizza", "un pizza"]
    mots_voir = ["voir", "liste", "historique", "mes commandes", "affiche"]
    mots_salut = ["bonjour", "bonsoir", "salut", "hello", "hi", "bj"]
    mots_aide = ["aide", "help", "menu", "quoi", "que proposez", "avez-vous"]
    mots_merci = ["merci", "thanks", "ok", "parfait", "super", "nickel"]

    for mot in mots_salut:
        if mot in texte:
            return "salutation"
    for mot in mots_commande:
        if mot in texte:
            return "commande"
    for mot in mots_voir:
        if mot in texte:
            return "voir_commandes"
    for mot in mots_aide:
        if mot in texte:
            return "aide"
    for mot in mots_merci:
        if mot in texte:
            return "remerciement"

    # Si une pizza est mentionnée sans phrase de commande
    for pizza in PIZZAS:
        if pizza in texte:
            return "commande"

    return "inconnu"


# ─── Extraction des entités ───────────────────────────────────────────
def extraire_entites(texte):
    """Extrait pizza, taille, quantité et extras depuis le texte."""
    texte_lower = texte.lower()
    entites = {
        "pizza": None,
        "taille": "Moyenne",       # taille par défaut
        "quantite": 1,
        "extras": [],
        "prix_unitaire": 0,
        "prix_total": 0,
    }

    # Détecter la pizza
    for nom, prix in PIZZAS.items():
        if nom in texte_lower:
            entites["pizza"] = nom.title()
            entites["prix_unitaire"] = prix
            break

    # Détecter la taille
    for mot, info in TAILLES.items():
        if mot in texte_lower:
            entites["taille"] = info["label"]
            entites["prix_unitaire"] = int(
                entites["prix_unitaire"] * info["multiplicateur"]
            )
            break

    # Détecter la quantité (cherche un nombre dans le texte)
    match = re.search(r'\b([1-9]|10)\b', texte_lower)
    if match:
        entites["quantite"] = int(match.group())

    # Détecter les extras
    for extra, prix_extra in EXTRAS.items():
        if extra in texte_lower:
            entites["extras"].append(extra)
            entites["prix_unitaire"] += prix_extra

    # Calcul du prix total
    entites["prix_total"] = entites["prix_unitaire"] * entites["quantite"]

    return entites


# ─── Générateur de réponse ────────────────────────────────────────────
def generer_reponse(texte, nom_client="Client"):
    """Point d'entrée principal : reçoit un texte, retourne une réponse."""
    intention = detecter_intention(texte)

    if intention == "salutation":
        return {
            "type": "salutation",
            "message": (
                f"Bonsoir et bienvenue chez 🍕 *ENSPD IA PIZZA* ! "
                f"Je suis votre assistant virtuel. "
                f"Que puis-je vous servir ce soir ?"
            ),
            "commande": None,
        }

    elif intention == "aide":
        menu_txt = "\n".join(
            [f"  • {n.title()} — {p} FCFA" for n, p in PIZZAS.items()
             if n not in ["quatre fromages", "vegetarienne", "poulet"]]
        )
        return {
            "type": "aide",
            "message": (
                f"🍕 *Notre menu du jour :*\n{menu_txt}\n\n"
                f"Tailles disponibles : Petite / Moyenne / Grande\n"
                f"Extras : fromage, champignons, olives, jambon, piment...\n\n"
                f"Exemple : *'Je veux 2 pizzas Pepperoni grandes avec champignons'*"
            ),
            "commande": None,
        }

    elif intention == "commande":
        entites = extraire_entites(texte)

        if not entites["pizza"]:
            return {
                "type": "clarification",
                "message": (
                    "Je n'ai pas bien compris votre commande 😅 "
                    "Pouvez-vous préciser quelle pizza vous souhaitez ? "
                    "Tapez *'menu'* pour voir nos pizzas."
                ),
                "commande": None,
            }

        extras_txt = (
            f" avec {', '.join(entites['extras'])}" if entites["extras"] else ""
        )
        msg = (
            f"✅ Commande enregistrée !\n"
            f"🍕 {entites['quantite']}x {entites['pizza']} "
            f"({entites['taille']}){extras_txt}\n"
            f"💰 Total : *{entites['prix_total']} FCFA*\n\n"
            f"Votre commande sera prête dans 20-30 minutes. Merci !"
        )
        return {
            "type": "commande",
            "message": msg,
            "commande": entites,
        }

    elif intention == "voir_commandes":
        return {
            "type": "voir_commandes",
            "message": "Voici l'historique de vos commandes 📋",
            "commande": None,
        }

    elif intention == "remerciement":
        return {
            "type": "remerciement",
            "message": "Avec plaisir ! 😊 Bonne dégustation chez ENSPD IA PIZZA 🍕",
            "commande": None,
        }

    else:
        return {
            "type": "inconnu",
            "message": (
                "Désolé, je n'ai pas compris 😕 "
                "Essayez : *'Je veux une pizza Margherita'* "
                "ou tapez *'menu'* pour voir nos offres."
            ),
            "commande": None,
        }