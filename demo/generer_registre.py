"""Fabrique le document de la démo : un faux registre de 15 pages, « scanné ».

Tout est inventé (commune, expéditeurs, montants). Le script produit :
- registre_scanne.pdf : des images seules, sans couche de texte ;
- verite_terrain.csv  : ce qui est réellement écrit sur chaque page.

Usage : python demo/generer_registre.py   (Pillow et numpy requis)
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

DOSSIER = Path(__file__).parent
PAGES, LIGNES = 15, 20
PAGE_ABIMEE = 11  # photocopie ratée : encre presque effacée
ENTETE = ["NUMERO", "DATE", "EXPEDITEUR", "OBJET", "MONTANT FCFA"]
LARGEURS = [190, 230, 400, 480, 260]

EXPEDITEURS = ["ETS EXEMPLE SUD", "MENUISERIE FICTIVE", "GARAGE MODELE", "PAPETERIE TEST", "IMPRIMERIE DEMO",
               "QUINCAILLERIE TYPE", "ECOLE IMAGINAIRE", "PHARMACIE EXEMPLE", "TRANSPORT FICTIF"]
OBJETS = ["Facture de fournitures", "Demande de paiement", "Entretien du batiment", "Achat de mobilier",
          "Reparation de vehicule", "Travaux de peinture", "Location de materiel", "Impression de registres"]


def police(taille, gras=False):
    try:
        return ImageFont.truetype("courbd.ttf" if gras else "cour.ttf", taille)
    except OSError:
        return ImageFont.load_default(taille)


def lignes_du_registre(alea):
    for numero in range(1, PAGES * LIGNES + 1):
        jour = date(1998, 1, 5) + timedelta(days=numero * 350 // (PAGES * LIGNES))
        yield [f"{numero:05d}", f"{jour:%d/%m/%Y}", alea.choice(EXPEDITEURS), alea.choice(OBJETS),
               f"{alea.randrange(15, 980) * 500:,}".replace(",", " ")]


def dessiner(page, lignes):
    image = Image.new("L", (1654, 2339), 255)
    trait = ImageDraw.Draw(image)
    trait.text((47, 90), "COMMUNE DE NDOMKOL (document fictif)", font=police(30, True), fill=20)
    trait.text((47, 140), f"Registre du courrier arrive, exercice 1998, feuillet {page} sur {PAGES}", font=police(26), fill=20)
    y = 230
    for rang, ligne in enumerate([ENTETE, *lignes]):
        x = 47
        for largeur, texte in zip(LARGEURS, ligne):
            trait.rectangle([x, y, x + largeur, y + 90], outline=60, width=3)
            trait.text((x + 14, y + 30), texte, font=police(27, rang == 0), fill=20)
            x += largeur
        y += 90
    return image


def scanner(image, page, alea):
    """Papier gris, grain, léger flou et page posée de travers."""
    bruit = np.random.default_rng(page)
    image = image.rotate(alea.uniform(-1.2, 1.2), fillcolor=255, resample=Image.BICUBIC)
    pixels = np.asarray(image.filter(ImageFilter.GaussianBlur(0.7)), dtype=float)
    encre = 0.09 if page == PAGE_ABIMEE else 0.85
    pixels = 236 - (255 - pixels) * encre + bruit.normal(0, 4, pixels.shape)
    return Image.fromarray(pixels.clip(0, 255).astype("uint8"))


def main():
    Image.init()  # charge le format JPEG, utilisé à l'intérieur du PDF
    alea = random.Random(1998)
    lignes = list(lignes_du_registre(alea))
    pages = []
    with open(DOSSIER / "verite_terrain.csv", "w", newline="", encoding="utf-8") as fichier:
        sortie = csv.writer(fichier)
        sortie.writerow(["PAGE", *ENTETE])
        for page in range(1, PAGES + 1):
            extrait = lignes[(page - 1) * LIGNES : page * LIGNES]
            sortie.writerows([page, *ligne] for ligne in extrait)
            pages.append(scanner(dessiner(page, extrait), page, alea))
    pages[0].save(DOSSIER / "registre_scanne.pdf", save_all=True, append_images=pages[1:], resolution=200, quality=60)


if __name__ == "__main__":
    main()
