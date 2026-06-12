// app.js — Logique vocale et communication avec le serveur Flask

// ── Variables globales ─────────────────────────────────────────────
let reconnaissance = null;
let enEcoute = false;
let commandeEnCours = {};

// ── Initialisation de la reconnaissance vocale ─────────────────────
function initialiserVoix() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        afficherMessage("Votre navigateur ne supporte pas la reconnaissance vocale. Utilisez Chrome.");
        return false;
    }

    reconnaissance = new SpeechRecognition();
    reconnaissance.lang = "fr-FR";
    reconnaissance.continuous = false;
    reconnaissance.interimResults = true;

    // Pendant que le client parle — affichage en temps reel
    reconnaissance.onresult = function(event) {
        let texteIntermediaire = "";
        let texteFinal = "";

        for (let i = event.resultIndex; i < event.results.length; i++) {
            if (event.results[i].isFinal) {
                texteFinal += event.results[i][0].transcript;
            } else {
                texteIntermediaire += event.results[i][0].transcript;
            }
        }

        document.getElementById("transcriptionText").textContent =
            texteFinal || texteIntermediaire || "...";

        // Quand la phrase est finalisee, on l'envoie au serveur
        if (texteFinal) {
            envoyerAuServeur(texteFinal.trim());
        }
    };

    reconnaissance.onerror = function(event) {
        console.error("Erreur reconnaissance vocale :", event.error);
        if (event.error === "not-allowed") {
            afficherMessage("Acces au microphone refuse. Autorisez le micro dans votre navigateur.");
        } else if (event.error === "no-speech") {
            afficherMessage("Aucune voix detectee. Reessayez.");
        }
        arreterEcoute();
    };

    reconnaissance.onend = function() {
        arreterEcoute();
    };

    return true;
}

// ── Toggle micro ───────────────────────────────────────────────────
function toggleEcoute() {
    if (enEcoute) {
        arreterEcoute();
    } else {
        demarrerEcoute();
    }
}

function demarrerEcoute() {
    if (!reconnaissance && !initialiserVoix()) return;

    reconnaissance.start();
    enEcoute = true;

    // Feedback visuel
    document.getElementById("btnMicro").textContent = "Ecoute en cours... (cliquez pour arreter)";
    document.getElementById("btnMicro").classList.add("actif");
    document.getElementById("avatarCircle").classList.add("ecoute");
    document.getElementById("statusText").textContent = "Je vous ecoute...";
    document.getElementById("transcriptionText").textContent = "...";
}

function arreterEcoute() {
    if (reconnaissance && enEcoute) {
        reconnaissance.stop();
    }
    enEcoute = false;

    document.getElementById("btnMicro").textContent = "Appuyer pour parler";
    document.getElementById("btnMicro").classList.remove("actif");
    document.getElementById("avatarCircle").classList.remove("ecoute");
    document.getElementById("statusText").textContent = "Pret a prendre votre commande";
}

// ── Communication avec Flask ───────────────────────────────────────
async function envoyerAuServeur(texte) {
    document.getElementById("statusText").textContent = "Analyse en cours...";

    try {
        const reponse = await fetch("/api/commande", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ texte: texte })
        });

        const data = await reponse.json();

        if (data.erreur) {
            afficherMessage("Erreur : " + data.erreur);
            return;
        }

        // Mise a jour de l'interface
        afficherMessage(data.message);
        parler(data.message);
        commandeEnCours = data.commande;
        mettreAJourRecap(data.commande);

    } catch (erreur) {
        console.error("Erreur serveur :", erreur);
        afficherMessage("Impossible de joindre le serveur. Verifiez que Flask tourne.");
    }
}

async function confirmerCommande() {
    try {
        const reponse = await fetch("/api/confirmer", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ nom: "Client" })
        });

        const data = await reponse.json();

        if (data.erreur) {
            afficherMessage("Erreur : " + data.erreur);
            return;
        }

        afficherMessage(data.message);
        parler(data.message);

        // Reset de l'interface apres confirmation
        setTimeout(() => {
            commandeEnCours = {};
            mettreAJourRecap({});
            document.getElementById("transcriptionText").textContent = "—";
        }, 4000);

    } catch (erreur) {
        console.error("Erreur confirmation :", erreur);
    }
}

function annulerCommande() {
    commandeEnCours = {};
    mettreAJourRecap({});
    document.getElementById("transcriptionText").textContent = "—";
    document.getElementById("assistantMessage").textContent =
        "Commande annulee. Je suis pret pour une nouvelle commande !";
    parler("Commande annulee. Je suis pret pour une nouvelle commande.");
}

// ── Mise a jour du recapitulatif visuel ───────────────────────────
function mettreAJourRecap(commande) {
    const recap = document.getElementById("commandeRecap");
    const aUneCommande = commande.pizza || commande.taille;

    if (!aUneCommande) {
        recap.style.display = "none";
        return;
    }

    recap.style.display = "block";
    document.getElementById("recapPizza").textContent = commande.pizza || "—";
    document.getElementById("recapTaille").textContent = commande.taille || "—";
    document.getElementById("recapBoissons").textContent =
        (commande.boissons && commande.boissons.length > 0)
            ? commande.boissons.join(", ")
            : "Aucune";
    document.getElementById("recapAdresse").textContent = commande.adresse || "Non renseignee";
    document.getElementById("recapPrix").textContent =
        commande.prix_total ? commande.prix_total + " FCFA" : "—";
}

// ── Synthese vocale (Text-to-Speech navigateur) ────────────────────
function parler(texte) {
    if (!window.speechSynthesis) return;

    // Annule toute synthese en cours
    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(texte);
    utterance.lang = "fr-FR";
    utterance.rate = 1.0;
    utterance.pitch = 1.0;

    // Choisir une voix francaise si disponible
    const voix = window.speechSynthesis.getVoices();
    const voixFr = voix.find(v => v.lang.startsWith("fr"));
    if (voixFr) utterance.voice = voixFr;

    window.speechSynthesis.speak(utterance);
}

// ── Affichage du message dans la bulle de dialogue ────────────────
function afficherMessage(texte) {
    document.getElementById("assistantMessage").textContent = texte;
    document.getElementById("statusText").textContent = "Pret a prendre votre commande";
}

// ── Message de bienvenue au chargement ────────────────────────────
window.addEventListener("load", function() {
    // Charger les voix disponibles (asynchrone dans certains navigateurs)
    if (window.speechSynthesis) {
        window.speechSynthesis.getVoices();
        window.speechSynthesis.onvoiceschanged = function() {
            window.speechSynthesis.getVoices();
        };
    }

    const messageBienvenue = "Bienvenue chez ENSPD IA PIZZA ! Appuyez sur le bouton et dites votre commande.";
    afficherMessage(messageBienvenue);

    // Petit delai pour que les voix soient chargees avant de parler
    setTimeout(() => parler(messageBienvenue), 800);
});