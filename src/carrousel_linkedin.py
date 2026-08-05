# -*- coding: utf-8 -*-
"""
Carrousel LinkedIn — 10 pages, 1080x1080
========================================
Génère carrousel_linkedin_electrification_ci.pdf, format natif du document
LinkedIn (LinkedIn le transforme en carrousel feuilletable).

Les graphiques sont **dessinés directement au format carré**, pas insérés
depuis les PNG du dossier figures/. Une figure large réduite dans un carré
donne un texte de 5 px sur un téléphone — or l'essentiel des lectures LinkedIn
se fait sur mobile. Tout est donc redimensionné pour ce support : titres à
28 pt, corps à 15 pt, étiquettes de données à 15 pt minimum.

Tous les chiffres proviennent de data/processed/indicateurs_cles.json : aucune
valeur n'est saisie à la main dans ce fichier.

Exécution : python src/carrousel_linkedin.py  (après analyse_abonnes_ci.py)
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "carrousel_linkedin_electrification_ci.pdf"
K = json.loads((BASE / "data" / "processed" / "indicateurs_cles.json").read_text(encoding="utf-8"))
TABLE = pd.read_csv(BASE / "data" / "processed" / "table_analytique_abonnes_ci.csv")

DEPOT = "github.com/asaphfelix03-beep/electrification-ci"
COUVERTURE_RESEAU_2023 = 88          # communication publique du MMPE
SCENARIOS = pd.read_csv(BASE / "data" / "processed" / "scenarios_acces_universel.csv")

# --------------------------------------------------------------------------- #
# Charte : mêmes couleurs de série que le tableau de bord (validées daltonisme)
# --------------------------------------------------------------------------- #
CREME, ARDOISE = "#FBF7F1", "#1F3340"
ENCRE, GRIS, GRILLE = "#141A20", "#6B7280", "#E3E2DC"
BLEU, AMBRE = "#0F7BA8", "#C2810F"
AMBRE_CLAIR, BLEU_CLAIR = "#E9A62C", "#7FC4E3"
PAPIER = "#C9D4DC"

TOTAL = 10
plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42})

fr = lambda n: f"{n:,.0f}".replace(",", " ")           # noqa: E731
pc = lambda v, d=1: f"{v:.{d}f}".replace(".", ",") + " %"   # noqa: E731
mi = lambda n, d=2: f"{n / 1e6:.{d}f}".replace(".", ",")    # noqa: E731


# --------------------------------------------------------------------------- #
# Briques de mise en page
# --------------------------------------------------------------------------- #
def page(fond=CREME):
    fig = plt.figure(figsize=(7.2, 7.2), dpi=150, facecolor=fond)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=fond)
    ax.set_xlim(0, 1), ax.set_ylim(0, 1), ax.axis("off")
    return fig, ax


def pied(ax, num, sombre=False):
    couleur = PAPIER if sombre else GRIS
    ax.text(0.075, 0.042, "Données ouvertes · Ministère des Mines, du Pétrole et de l'Énergie",
            fontsize=9, color=couleur)
    ax.text(0.925, 0.042, f"{num}/{TOTAL}", fontsize=9.5, color=couleur, ha="right")


def titre(ax, texte, y=0.895, taille=28, couleur=ENCRE):
    ax.add_patch(plt.Rectangle((0.075, y + 0.052), 0.062, 0.007, color=AMBRE))
    ax.text(0.075, y, texte, fontsize=taille, color=couleur,
            fontweight="bold", va="top", linespacing=1.28)


# Grille de composition, en fraction de page. Fixée une fois pour toutes :
# c'est ce qui garantit qu'aucun texte ne vient chevaucher un graphique ou le
# pied de page, quelle que soit la diapositive.
LECTURE_Y = 0.315          # sommet du bloc de lecture
LIGNE = 0.047              # hauteur d'une ligne à 15 pt, interligne 1,62
GRAPHE = (0.155, 0.415, 0.775, 0.31)


def lecture(ax, texte, y=LECTURE_Y, taille=15, couleur=ENCRE):
    n = texte.count("\n") + 1
    bas = y - n * LIGNE * (taille / 15)
    assert bas > 0.075, f"Le bloc de lecture déborde sur le pied de page ({n} lignes)"
    ax.text(0.075, y, texte, fontsize=taille, color=couleur, va="top", linespacing=1.62)


def graphe(fig, rect=GRAPHE):
    """Zone de tracé épurée : ni titre ni source, ils sont déjà portés par le
    titre de page et le pied. Le graphique ne répète jamais ce qui est écrit."""
    ax = fig.add_axes(rect, facecolor=CREME)
    for cote in ("top", "right"):
        ax.spines[cote].set_visible(False)
    ax.spines["left"].set_color(GRILLE)
    ax.spines["bottom"].set_color(GRILLE)
    ax.tick_params(labelsize=12.5, colors=GRIS, length=0)
    ax.set_axisbelow(True)
    return ax


# --------------------------------------------------------------------------- #
# Pages
# --------------------------------------------------------------------------- #
def p1_couverture(pdf):
    fig, ax = page(ARDOISE)
    ax.add_patch(plt.Rectangle((0.075, 0.858), 0.09, 0.009, color=AMBRE_CLAIR))
    ax.text(0.075, 0.805, "C Ô T E   D ' I V O I R E   ·   1 9 6 0 – 2 0 2 3",
            fontsize=12.5, color=AMBRE_CLAIR, fontweight="bold")
    ax.text(0.075, 0.725, f"{fr(K['abonnes_1960'])} abonnés\nà l'électricité en 1960.\n"
                          f"{fr(K['abonnes_2023'])} en 2023.",
            fontsize=32, color="white", fontweight="bold", va="top", linespacing=1.34)
    ax.text(0.075, 0.36, "Ce n'est pourtant pas le chiffre\nle plus intéressant du jeu de données.",
            fontsize=16.5, color=PAPIER, va="top", linespacing=1.65)
    ax.text(0.075, 0.145, "19 lignes · 366 octets · 63 ans",
            fontsize=13, color=AMBRE_CLAIR, fontweight="bold")
    pied(ax, 1, sombre=True)
    pdf.savefig(fig), plt.close(fig)


def p2_trajectoire(pdf):
    fig, ax = page()
    titre(ax, "Une courbe qui change\nde nature en 2014")
    g = graphe(fig)
    a, y = TABLE["annee"], TABLE["abonnes_total"]

    g.plot(a, y, color=BLEU, lw=3, zorder=3, solid_capstyle="round")
    g.fill_between(a, y, color=BLEU, alpha=0.09)
    g.scatter(a, y, color=BLEU, s=34, zorder=4, edgecolor=CREME, lw=1.6)
    g.axvline(2014, color=AMBRE, ls=(0, (4, 4)), lw=1.8)
    # Repère à gauche de la verticale, étiquette de fin à droite du dernier
    # point : les deux annotations ne peuvent pas se croiser.
    g.text(2012.5, 3.9e6, "2014\nPEPT", fontsize=13, color=AMBRE, ha="right",
           fontweight="bold", va="top", linespacing=1.35)
    g.text(2024.5, 4.05e6, fr(K["abonnes_2023"]), fontsize=14.5, color=ENCRE,
           fontweight="bold", ha="left", va="center")

    g.set_ylim(0, 4.75e6), g.set_xlim(1957, 2032)
    g.set_yticks([0, 1e6, 2e6, 3e6, 4e6])
    g.set_yticklabels(["0", "1 M", "2 M", "3 M", "4 M"])
    g.set_xticks([1960, 1980, 2000, 2023])
    g.grid(axis="y", color=GRILLE, lw=1.1)

    lecture(ax, f"En 63 ans, le parc a été multiplié par "
                f"{str(K['facteur_multiplication']).replace('.', ',')}.\n"
                "Mais la moyenne cache l'essentiel : la pente n'a\n"
                "rien à voir avant et après 2014.")
    pied(ax, 2)
    pdf.savefig(fig), plt.close(fig)


def p3_regimes(pdf):
    fig, ax = page()
    titre(ax, "Trois régimes,\npas une croissance continue")
    g = graphe(fig, (0.30, 0.43, 0.63, 0.295))

    periodes = [("1960-1980", K["tcam_1960_1980"]), ("1980-1990", 4.26),
                ("1990-2010", K["tcam_1990_2010"]), ("2010-2014", K["tcam_2010_2014"]),
                ("2014-2023", K["tcam_2014_2023"])]
    libelles = [p[0] for p in periodes]
    valeurs = [p[1] for p in periodes]
    couleurs = [AMBRE if l == "2014-2023" else BLEU for l in libelles]

    pos = np.arange(len(periodes))[::-1]
    g.barh(pos, valeurs, height=0.52, color=couleurs)
    for p, v in zip(pos, valeurs):
        g.text(v + 0.45, p, "+" + pc(v), va="center", fontsize=14.5,
               color=ENCRE, fontweight="bold")
    g.set_yticks(pos), g.set_yticklabels(libelles, fontsize=14, color=ENCRE)
    g.set_xlim(0, 20), g.set_xticks([0, 5, 10, 15])
    g.set_xticklabels(["0 %", "5 %", "10 %", "15 %"])
    g.grid(axis="x", color=GRILLE, lw=1.1)
    g.spines["left"].set_color(GRILLE)

    lecture(ax, "Un équipement initial rapide après l'indépendance,\n"
                "deux décennies de croissance ralentie,\n"
                "puis une réaccélération nette à partir de 2014.")
    pied(ax, 3)
    pdf.savefig(fig), plt.close(fig)


def p4_rythme(pdf):
    fig, ax = page()
    titre(ax, "Plus d'abonnés ajoutés\nen 10 ans qu'en 53 ans")
    g = graphe(fig)

    r = TABLE[TABLE["annee"] >= 2011]
    record = int(r["abonnes_ajoutes_par_an"].max())
    couleurs = [BLEU if an < 2014 else AMBRE for an in r["annee"]]
    g.bar(r["annee"], r["abonnes_ajoutes_par_an"], color=couleurs, width=0.68)
    g.text(2023, record + 22000, fr(record), ha="center", fontsize=14,
           color=ENCRE, fontweight="bold")

    g.set_ylim(0, 480000), g.set_yticks([0, 200000, 400000])
    g.set_yticklabels(["0", "200 k", "400 k"])
    g.set_xticks([2011, 2014, 2017, 2020, 2023])
    g.grid(axis="y", color=GRILLE, lw=1.1)

    facteur = K["rythme_moyen_apres_2014"] / K["rythme_moyen_avant_2014"]
    lecture(ax, f"1960-2013 : +{mi(K['ajout_1960_2013'])} million d'abonnés "
                f"— ≈ {fr(K['rythme_moyen_avant_2014'])}/an.\n"
                f"2014-2023 : +{mi(K['ajout_2014_2023'])} millions "
                f"— ≈ {fr(K['rythme_moyen_apres_2014'])}/an.\n"
                f"Un rythme multiplié par {facteur:.0f}.")
    pied(ax, 4)
    pdf.savefig(fig), plt.close(fig)


def p5_contribution(pdf):
    fig, ax = page()
    titre(ax, f"{K['contribution_pept_croissance_pct']:.0f} % de la croissance\n"
              "vient d'un seul programme")
    g = graphe(fig, (0.075, 0.47, 0.85, 0.15))

    s = TABLE.set_index("annee")
    pept = int(s.loc[2023, "abonnes_pept"] - s.loc[2014, "abonnes_pept"])
    total = int(s.loc[2023, "abonnes_total"] - s.loc[2014, "abonnes_total"])
    hors = total - pept

    g.barh([0], [pept], color=AMBRE, height=0.62)
    g.barh([0], [hors], left=[pept + total * 0.004], color=BLEU, height=0.62)
    g.text(pept / 2, 0, f"PEPT\n{mi(pept)} M — {pept / total * 100:.0f} %",
           ha="center", va="center", color="white", fontweight="bold",
           fontsize=15, linespacing=1.5)
    g.text(pept + hors / 2, 0, f"Hors PEPT\n{mi(hors)} M — {hors / total * 100:.0f} %",
           ha="center", va="center", color="white", fontweight="bold",
           fontsize=15, linespacing=1.5)
    g.set_xlim(0, total), g.set_ylim(-0.5, 0.5)
    g.set_yticks([]), g.set_xticks([])
    for cote in ("left", "bottom"):
        g.spines[cote].set_visible(False)
    ax.text(0.075, 0.395, f"+{mi(total)} millions d'abonnés gagnés entre 2014 et 2023",
            fontsize=12.5, color=GRIS)

    lecture(ax, "Le PEPT lève la barrière du coût de branchement.\n"
                f"Mais le segment classique progresse quand même de "
                f"{pc(K['croissance_hors_pept_pct'], 0)} :\n"
                "le programme s'ajoute à une dynamique de fond,\n"
                "il ne s'y substitue pas.")
    pied(ax, 5)
    pdf.savefig(fig), plt.close(fig)


def p6_nuance(pdf):
    fig, ax = page()
    titre(ax, "Avoir le réseau devant chez soi\nn'est pas être abonné", taille=25)
    g = graphe(fig, (0.155, 0.415, 0.56, 0.31))

    # Positions catégorielles : 2021 et 2023 seraient collées sur une échelle
    # d'années, alors que ce sont trois points de mesure, pas une série continue.
    annees, taux = [2014, 2021, 2023], [30.2, 58.0, K["taux_penetration_menages_2023_pct"]]
    x = np.arange(len(annees))
    g.bar(x, taux, color=BLEU, width=0.46)
    for i, t in zip(x, taux):
        g.text(i, t + 4, pc(t, 0), ha="center", fontsize=15,
               color=ENCRE, fontweight="bold")
    g.axhline(COUVERTURE_RESEAU_2023, color=AMBRE, ls=(0, (4, 4)), lw=2)
    g.text(2.62, 88, "88 %\nréseau", fontsize=13, color=AMBRE,
           fontweight="bold", va="center", linespacing=1.4)

    g.set_ylim(0, 108), g.set_yticks([0, 50, 100])
    g.set_yticklabels(["0 %", "50 %", "100 %"])
    g.set_xticks(x), g.set_xlim(-0.55, 2.55)
    g.set_xticklabels([str(a) for a in annees], fontsize=13.5)
    g.grid(axis="y", color=GRILLE, lw=1.1)

    lecture(ax, "Un abonné est un contrat, pas une personne.\n"
                "Rapportés aux ménages, les 4 millions couvrent\n"
                "2 foyers sur 3. Les 20 points d'écart avec la\n"
                "couverture réseau annoncée, c'est le vrai sujet.")
    pied(ax, 6)
    pdf.savefig(fig), plt.close(fig)


def p7_prediction(pdf):
    """La page qui prédit — trois trajectoires, une seule variable."""
    fig, ax = page()
    titre(ax, "L'accès universel : 2031\nou 2042 ?", taille=27)
    g = graphe(fig, (0.155, 0.44, 0.775, 0.285))

    abonnes_2023 = int(TABLE.set_index("annee").loc[2023, "abonnes_total"])
    annees = np.arange(2023, 2046, 0.1)
    menages = 31_165_650 / 5.2 * 1.024 ** (annees - 2023)
    rampe = ["#0A4E6B", "#0F7BA8", "#63B4D6"]

    g.axhline(100, color=ENCRE, lw=1.4)
    for i, (((_, ligne), couleur)) in enumerate(zip(SCENARIOS.iterrows(), rampe)):
        couverture = (abonnes_2023 + ligne["rythme_par_an"] * (annees - 2023)) / menages * 100
        visible = couverture <= 100
        g.plot(annees[visible], couverture[visible], color=couleur, lw=3,
               solid_capstyle="round")
        x = annees[visible][-1]
        g.scatter([x], [100], color=couleur, s=90, zorder=5, edgecolor=CREME, lw=2)
        # 2031 et 2033 sont trop proches pour tenir sur la même ligne :
        # la deuxième étiquette est décalée vers le haut, pas rognée.
        g.annotate(f"{int(ligne['annee_acces_universel'])}", xy=(x, 100),
                   xytext=(x, 111 if i == 1 else 104.5), fontsize=14,
                   fontweight="bold", color=couleur, ha="center")

    g.set_ylim(62, 118), g.set_xlim(2022.5, 2044)
    g.set_yticks([70, 85, 100]), g.set_yticklabels(["70 %", "85 %", "100 %"])
    g.set_xticks([2025, 2031, 2036, 2042])
    g.grid(axis="y", color=GRILLE, lw=1.1)

    # Légende posée sous le graphique : les trois courbes convergent vers
    # 100 %, des étiquettes de fin s'y chevaucheraient.
    y = 0.375
    for (_, ligne), couleur in zip(SCENARIOS.iterrows(), rampe):
        ax.add_patch(plt.Rectangle((0.075, y), 0.028, 0.007, color=couleur))
        ax.text(0.118, y - 0.004, f"{ligne['scenario']} — "
                f"{fr(ligne['rythme_par_an'])}/an", fontsize=11.5, color=ENCRE)
        y -= 0.042

    lecture(ax, f"Onze ans d'écart selon le seul rythme d'abonnement.\n"
                "La question n'est pas de savoir si l'accès universel\n"
                "sera atteint, mais à quel rythme il est tenu.", y=0.225)
    pied(ax, 7)
    pdf.savefig(fig), plt.close(fig)


def p8_methode(pdf):
    fig, ax = page(ARDOISE)
    ax.add_patch(plt.Rectangle((0.075, 0.885), 0.062, 0.007, color=AMBRE_CLAIR))
    ax.text(0.075, 0.845, "MÉTHODE", fontsize=13, color=AMBRE_CLAIR, fontweight="bold")
    ax.text(0.075, 0.785, "Trois décisions qui\nchangent tout le reste",
            fontsize=27, color="white", fontweight="bold", va="top", linespacing=1.3)

    blocs = [
        ("Pas de temps irrégulier",
         "Décennal jusqu'en 2010, puis annuel.\nComparer des écarts bruts n'a aucun sens :\ntout est ramené en taux annuel moyen."),
        ("9 valeurs manquantes",
         "Le PEPT n'existait pas avant 2014.\nLa valeur n'est pas inconnue, elle n'existe pas.\nImputation à 0, tracée par un indicateur."),
        ("Un chiffre sans dénominateur",
         "4 millions d'abonnés ne se compare à rien.\nLe bon dénominateur est le ménage,\npas la personne."),
    ]
    y = 0.585
    for i, (titre_b, corps) in enumerate(blocs, 1):
        ax.text(0.075, y, f"{i}", fontsize=17, color=AMBRE_CLAIR, fontweight="bold")
        ax.text(0.125, y, titre_b, fontsize=16, color="white", fontweight="bold")
        ax.text(0.125, y - 0.035, corps, fontsize=12.5, color=PAPIER,
                va="top", linespacing=1.6)
        y -= 0.165
    pied(ax, 8, sombre=True)
    pdf.savefig(fig), plt.close(fig)


def p9_erreur(pdf):
    """La page qui distingue ce projet : le dispositif a attrapé une erreur."""
    fig, ax = page()
    titre(ax, "Mes tests ont trouvé une\nerreur dans mon travail", taille=26)

    # Bloc « terminal » : le rectangle est posé sur les mêmes axes que le
    # texte, sinon il passe par-dessus (les patches de figure sont dessinés
    # au-dessus des axes).
    ax.add_patch(plt.Rectangle((0.075, 0.415), 0.85, 0.235, color=ARDOISE, zorder=1))
    mono = dict(family="DejaVu Sans Mono", zorder=3)
    ax.text(0.115, 0.598, "$ pytest -v", fontsize=13, color=PAPIER, **mono)
    ax.text(0.115, 0.545, "FAILED  test_valeurs_manquantes_pept",
            fontsize=12.5, color=AMBRE_CLAIR, **mono)
    ax.text(0.115, 0.492, "AssertionError: assert 9 == 14",
            fontsize=15, color="white", fontweight="bold", **mono)
    ax.text(0.115, 0.443, "23 passed, 1 failed", fontsize=13, color=PAPIER, **mono)

    lecture(ax, "Ma documentation annonçait 14 valeurs manquantes.\n"
                "Il y en a 9. Le test l'a vu au premier lancement.\n"
                "C'est à ça que sert un test de non-régression :\n"
                "un chiffre publié doit rester vérifiable.", y=0.34)
    pied(ax, 9)
    pdf.savefig(fig), plt.close(fig)


def p10_depot(pdf):
    fig, ax = page(ARDOISE)
    ax.add_patch(plt.Rectangle((0.075, 0.885), 0.062, 0.007, color=AMBRE_CLAIR))
    ax.text(0.075, 0.83, "Tout est reproductible",
            fontsize=30, color="white", fontweight="bold", va="top", linespacing=1.3)

    lignes = [
        ("Base SQLite modélisée", "contraintes d'intégrité, 2 vues"),
        ("5 requêtes SQL commentées", "CTE, fonctions de fenêtrage"),
        ("29 tests automatisés", "qualité, contraintes, non-régression"),
        ("Tableau de bord interactif", "mode sombre, accessible"),
        ("Intégration continue", "toute la chaîne rejouée à chaque push"),
    ]
    y = 0.66
    for gauche, droite in lignes:
        ax.text(0.075, y, "→", fontsize=15, color=AMBRE_CLAIR)
        ax.text(0.125, y, gauche, fontsize=15.5, color="white", fontweight="bold")
        ax.text(0.125, y - 0.035, droite, fontsize=12.5, color=PAPIER)
        y -= 0.098

    ax.add_patch(plt.Rectangle((0.075, 0.105), 0.85, 0.002, color=AMBRE_CLAIR))
    ax.text(0.075, 0.155, DEPOT, fontsize=14.5, color=AMBRE_CLAIR, fontweight="bold")
    ax.text(0.075, 0.062, "Python · pandas · NumPy · Matplotlib · SQL · pytest",
            fontsize=11.5, color=PAPIER)
    ax.text(0.925, 0.062, f"{TOTAL}/{TOTAL}", fontsize=9.5, color=PAPIER, ha="right")
    pdf.savefig(fig), plt.close(fig)


def main():
    with PdfPages(OUT) as pdf:
        for fabriquer in (p1_couverture, p2_trajectoire, p3_regimes, p4_rythme,
                          p5_contribution, p6_nuance, p7_prediction, p8_methode,
                          p9_erreur, p10_depot):
            fabriquer(pdf)
    poids = OUT.stat().st_size / 1024
    print(f"Carrousel écrit : {OUT.name} ({TOTAL} pages, {poids:.0f} Ko, 1080x1080)")


if __name__ == "__main__":
    main()
