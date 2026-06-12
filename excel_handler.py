# excel_handler.py
# Rôle : sauvegarder et lire les commandes dans un fichier Excel

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from datetime import datetime
import os

FICHIER_EXCEL = "commandes.xlsx"

# ─── Couleurs pour le style du fichier Excel ──────────────────────────
COULEUR_ENTETE = "C0392B"   # Rouge ENSPD
COULEUR_IMPAIR = "FADBD8"   # Rose clair
COULEUR_PAIR   = "FFFFFF"   # Blanc


def initialiser_excel():
    """Cree le fichier Excel avec les en-tetes si il n'existe pas encore."""
    if not os.path.exists(FICHIER_EXCEL):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Commandes"

        entetes = [
            "N°", "Date", "Heure", "Client",
            "Pizza", "Taille", "Quantite",
            "Extras", "Boissons", "Adresse", "Prix Total (FCFA)"
        ]

        for col, entete in enumerate(entetes, start=1):
            cellule = ws.cell(row=1, column=col, value=entete)
            cellule.font = Font(bold=True, color="FFFFFF", size=11)
            cellule.fill = PatternFill("solid", fgColor=COULEUR_ENTETE)
            cellule.alignment = Alignment(horizontal="center")

        largeurs = [5, 12, 8, 15, 18, 10, 10, 20, 15, 25, 18]
        for col, largeur in enumerate(largeurs, start=1):
            ws.column_dimensions[
                openpyxl.utils.get_column_letter(col)
            ].width = largeur

        wb.save(FICHIER_EXCEL)


def sauvegarder_commande(nom_client, commande):
    """Ajoute une nouvelle ligne de commande dans le fichier Excel."""
    initialiser_excel()

    wb = openpyxl.load_workbook(FICHIER_EXCEL)
    ws = wb.active

    numero = ws.max_row
    maintenant = datetime.now()

    extras_txt = ", ".join(commande.get("extras", [])) or "Aucun"
    boissons_txt = ", ".join(commande.get("boissons", [])) or "Aucune"

    nouvelle_ligne = [
        numero,
        maintenant.strftime("%d/%m/%Y"),
        maintenant.strftime("%H:%M"),
        nom_client,
        commande.get("pizza", "?"),
        commande.get("taille", "?"),
        commande.get("quantite", 1),
        extras_txt,
        boissons_txt,
        commande.get("adresse", "Non renseignee"),
        commande.get("prix_total", 0),
    ]

    couleur = COULEUR_IMPAIR if numero % 2 == 0 else COULEUR_PAIR
    row_idx = ws.max_row + 1

    for col, valeur in enumerate(nouvelle_ligne, start=1):
        cellule = ws.cell(row=row_idx, column=col, value=valeur)
        cellule.fill = PatternFill("solid", fgColor=couleur)
        cellule.alignment = Alignment(horizontal="center")

    wb.save(FICHIER_EXCEL)
    return numero


def lire_commandes():
    """Retourne toutes les commandes sous forme de liste de dictionnaires."""
    initialiser_excel()

    wb = openpyxl.load_workbook(FICHIER_EXCEL)
    ws = wb.active

    commandes = []
    entetes = [cell.value for cell in ws[1]]

    for row in ws.iter_rows(min_row=2, values_only=True):
        if any(row):  # ignore les lignes vides
            commandes.append(dict(zip(entetes, row)))

    return commandes