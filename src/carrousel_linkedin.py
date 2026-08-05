# -*- coding: utf-8 -*-
"""
Génère le carrousel LinkedIn (PDF 1080x1080, format natif du document LinkedIn).
Exécution : python src/carrousel_linkedin.py  (après analyse_abonnes_ci.py)
"""
import json
from pathlib import Path

import matplotlib.image as mpimg
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

BASE = Path(__file__).resolve().parents[1]
FIG = BASE / "figures"
OUT = BASE / "carrousel_linkedin_electrification_ci.pdf"
K = json.loads((BASE / "data" / "processed" / "indicateurs_cles.json").read_text(encoding="utf-8"))

ENCRE, GRIS, AMBRE, ARDOISE, CREME = "#1F2933", "#6B7280", "#E8952E", "#2F4858", "#FBF7F1"
plt.rcParams["font.family"] = "DejaVu Sans"


def page(pdf, fond=CREME):
    fig = plt.figure(figsize=(7.2, 7.2), dpi=150, facecolor=fond)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_facecolor(fond); ax.axis("off")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    return fig, ax


def pied(ax, num, couleur=GRIS):
    ax.text(0.07, 0.045, "Données : Ministère des Mines, du Pétrole et de l'Énergie — data.gouv.ci",
            fontsize=7.5, color=couleur)
    ax.text(0.93, 0.045, f"{num}/8", fontsize=8, color=couleur, ha="right")


def slide_texte(pdf, kicker, titre, corps, num, fond=CREME, accent=AMBRE, encre=ENCRE):
    fig, ax = page(pdf, fond)
    ax.add_patch(plt.Rectangle((0.07, 0.90), 0.07, 0.008, color=accent))
    ax.text(0.07, 0.845, kicker, fontsize=11, color=accent, fontweight="bold")
    ax.text(0.07, 0.76, titre, fontsize=25, color=encre, fontweight="bold", va="top", wrap=True)
    ax.text(0.07, 0.62, corps, fontsize=12, color=encre, va="top", linespacing=1.6)
    pied(ax, num, encre if fond != CREME else GRIS)
    pdf.savefig(fig); plt.close(fig)


def slide_graphique(pdf, titre, lecture, image, num):
    fig, ax = page(pdf)
    ax.text(0.07, 0.945, titre, fontsize=18.5, color=ENCRE, fontweight="bold",
            va="top", linespacing=1.35)
    ax_img = fig.add_axes([0.045, 0.29, 0.91, 0.50])
    ax_img.imshow(mpimg.imread(FIG / image)); ax_img.axis("off")
    ax.text(0.07, 0.225, lecture, fontsize=12.5, color=ENCRE, va="top", linespacing=1.65)
    pied(ax, num)
    pdf.savefig(fig); plt.close(fig)


def main():
    with PdfPages(OUT) as pdf:
        # 1 — couverture
        fig, ax = page(pdf, ARDOISE)
        ax.add_patch(plt.Rectangle((0.07, 0.855), 0.10, 0.010, color=AMBRE))
        ax.text(0.07, 0.80, "C Ô T E   D ' I V O I R E   ·   1 9 6 0 - 2 0 2 3", fontsize=11.5,
                color=AMBRE, fontweight="bold")
        ax.text(0.07, 0.72, "13 592 abonnés\nà l'électricité en 1960.\n4 048 259 en 2023.",
                fontsize=31, color="white", fontweight="bold", va="top", linespacing=1.35)
        ax.text(0.07, 0.33, "Ce que 63 ans de données publiques disent\n"
                            "vraiment de l'électrification du pays.",
                fontsize=14.5, color="#C9D2DA", va="top", linespacing=1.7)
        ax.text(0.07, 0.14, "Analyse de données ouvertes · Python / pandas",
                fontsize=11, color=AMBRE, fontweight="bold")
        pied(ax, 1, "#8FA0AE")
        pdf.savefig(fig); plt.close(fig)

        # 2 — la trajectoire
        slide_graphique(
            pdf, "Une courbe qui change\nde nature en 2014",
            "En 63 ans, le nombre d'abonnés a été multiplié par 298.\n"
            "Mais la moyenne cache l'essentiel : la pente n'a rien à voir\n"
            "avant et après 2014.", "01_trajectoire_1960_2023.png", 2)

        # 3 — les régimes
        slide_graphique(
            pdf, "Trois régimes,\npas une croissance continue",
            "L'échelle logarithmique révèle ce que l'échelle classique masque :\n"
            "un boom post-indépendance (+16,1 %/an), deux décennies de\n"
            "quasi-stagnation (+5,0 %/an), puis une réaccélération (+13,3 %/an).",
            "02_regimes_croissance_log.png", 3)

        # 4 — le rythme
        slide_graphique(
            pdf, "Le pays a ajouté plus d'abonnés\nen 10 ans qu'en 53 ans",
            "1960-2013 : +1,21 million d'abonnés (≈ 22 800/an).\n"
            "2014-2023 : +2,82 millions d'abonnés (≈ 282 500/an).\n"
            "Un rythme multiplié par 12 par rapport à la moyenne historique.",
            "04_rythme_annuel.png", 4)

        # 5 — la décomposition
        slide_graphique(
            pdf, "63 % de la croissance vient\nd'un seul programme",
            "Sur les +2,73 millions d'abonnés gagnés depuis 2014,\n"
            "1,72 million relèvent du PEPT (branchements subventionnés).\n"
            "Le segment classique, lui, a tout de même progressé de 78 %.",
            "05_contribution_croissance.png", 5)

        # 6 — la nuance
        slide_graphique(
            pdf, "La nuance que\nles données imposent",
            "Un abonné est un contrat, pas une personne. Rapportés aux ménages,\n"
            "les 4 millions d'abonnés couvrent environ 2 ménages sur 3 —\n"
            "loin des taux de couverture réseau souvent cités.",
            "06_penetration_menages.png", 6)

        # 7 — la projection
        slide_graphique(
            pdf, "2030 : atteignable,\nmais sans relâchement",
            "Maintenir le rythme de 2023 (+401 640 abonnés/an) mènerait à\n"
            "≈ 97 % des ménages en 2030. Il faudrait ≈ 432 000 abonnements\n"
            "par an pour couvrir la totalité — soit 8 % de plus.",
            "07_scenario_2030.png", 7)

        # 8 — méthode et clôture
        slide_texte(
            pdf, "MÉTHODE", "Ce que j'ai fait avec\n19 lignes de données",
            "→  Traitement du pas de temps irrégulier (décennal puis annuel)\n"
            "     par taux de croissance annuels moyens (TCAM)\n\n"
            "→  Valeurs manquantes du PEPT traitées comme une absence\n"
            "     structurelle, pas comme une donnée perdue\n\n"
            "→  Décomposition de la croissance par segment\n\n"
            "→  Mise en perspective avec les ménages (RGPH, INS)\n\n"
            "Corrélation n'est pas causalité : d'autres programmes\n"
            "(PRONER, investissements réseau) agissent sur la même période.",
            8, fond=ARDOISE, accent=AMBRE, encre="white")

    print(f"Carrousel écrit : {OUT}")


if __name__ == "__main__":
    main()
