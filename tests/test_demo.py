"""Compare le classeur publié à ce qui est réellement écrit dans le registre.

Le moteur n'est pas dans ce dépôt : ces tests contrôlent son résultat, tel quel.
"""

import csv
from datetime import datetime
from pathlib import Path

import pytest
from openpyxl import load_workbook

DEMO = Path(__file__).parent.parent / "demo"
PAGE_ILLISIBLE = 11


def en_texte(valeur):
    """Valeur Excel typée (date, nombre) vers le texte imprimé sur la page."""
    if isinstance(valeur, datetime):
        return f"{valeur:%d/%m/%Y}"
    if isinstance(valeur, int):
        return f"{valeur:,}".replace(",", " ")
    return valeur


@pytest.fixture(scope="module")
def classeur():
    return load_workbook(DEMO / "registre_extrait.xlsx")


@pytest.fixture(scope="module")
def extrait(classeur):
    """Numéro de ligne du registre -> (page source, cases lues)."""
    _, *lignes = classeur.worksheets[0].iter_rows(values_only=True)
    resultat = {ligne[0]: (ligne[5], [en_texte(v) for v in ligne[:5]]) for ligne in lignes}
    assert len(resultat) == len(lignes), "numéro en double"
    return resultat


@pytest.fixture(scope="module")
def verite():
    with open(DEMO / "verite_terrain.csv", encoding="utf-8", newline="") as fichier:
        _, *lignes = csv.reader(fichier)
    return {ligne[1]: (int(ligne[0]), ligne[1:]) for ligne in lignes}


@pytest.fixture(scope="module")
def constats(classeur):
    lignes = classeur["Controle_qualite"].iter_rows(min_row=2, values_only=True)
    return [(page, constat) for page, statut, constat, _ in lignes if statut == "A verifier"]


def test_un_seul_tableau_pour_tout_le_registre(classeur):
    assert [nom for nom in classeur.sheetnames if nom.startswith("T0")] == classeur.sheetnames[:1]


def test_seule_la_page_illisible_manque(extrait, verite):
    assert set(extrait) <= set(verite), "ligne inventée"
    assert {verite[numero][0] for numero in set(verite) - set(extrait)} == {PAGE_ILLISIBLE}
    assert len(extrait) == 280


def test_chaque_ligne_renvoie_a_sa_vraie_page(extrait, verite):
    assert all(page == verite[numero][0] for numero, (page, _) in extrait.items())


def test_la_page_illisible_est_signalee(constats):
    assert any(page == PAGE_ILLISIBLE and "a peine lisible" in constat for page, constat in constats)


def test_toute_erreur_de_lecture_est_signalee(extrait, verite, constats):
    erreurs = [
        (page, lu)
        for numero, (page, cases) in extrait.items()
        for lu, ecrit in zip(cases, verite[numero][1], strict=True)
        if lu != ecrit
    ]
    assert len(erreurs) == 1  # 1 case sur 1 400
    for page, lu in erreurs:
        assert any(page == p and f'"{lu}"' in constat for p, constat in constats)
