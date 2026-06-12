# app.py
import os
from flask import Flask, render_template, request, jsonify
from helperFunctions import analyser_commande, enregistrer_commande, obtenir_commandes

app = Flask(__name__)

commande_en_cours = {}

@app.route("/")
def index():
    global commande_en_cours
    commande_en_cours = {}
    return render_template("main.html")

@app.route("/api/commande", methods=["POST"])
def traiter_commande():
    global commande_en_cours
    data = request.get_json()
    texte = data.get("texte", "").strip()

    if not texte:
        return jsonify({"erreur": "Texte vide recu"}), 400

    resultat = analyser_commande(texte)

    # Mise a jour progressive — on ne remplace que ce qui est nouveau
    for champ in ["pizza", "taille", "quantite", "extras", "boissons", "adresse", "prix_total"]:
        valeur = resultat.get(champ)
        if valeur:
            commande_en_cours[champ] = valeur

    return jsonify({
        "message": resultat.get("message_client", ""),
        "commande": commande_en_cours,
        "compris": resultat.get("compris", False)
    })

@app.route("/api/confirmer", methods=["POST"])
def confirmer_commande():
    global commande_en_cours

    if not commande_en_cours.get("pizza"):
        return jsonify({"erreur": "Commande incomplete"}), 400

    data = request.get_json() or {}
    nom_client = data.get("nom", "Client")

    numero = enregistrer_commande(commande_en_cours, nom_client)
    commande_en_cours = {}

    return jsonify({
        "numero": numero,
        "message": f"Commande numero {numero} confirmee ! Preparation en cours, comptez 20 minutes. Merci !"
    })

@app.route("/api/commandes", methods=["GET"])
def liste_commandes():
    # Endpoint pour voir toutes les commandes (utile pour la demo)
    return jsonify(obtenir_commandes())

@app.route("/commandes")
def voir_commandes():
    return render_template("commandes.html")

if __name__ == "__main__":
    if not os.environ.get("GROQ_API_KEY"):
        print("ATTENTION : variable GROQ_API_KEY non definie !")
    app.run(debug=True, port=8080, host="0.0.0.0")