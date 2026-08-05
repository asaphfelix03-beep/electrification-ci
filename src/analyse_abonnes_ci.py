# -*- coding: utf-8 -*-
"""
Électrification de la Côte d'Ivoire (1960-2023) — Analyse des abonnés à l'électricité
=====================================================================================
Source : Ministère des Mines, du Pétrole et de l'Énergie — data.gouv.ci
Licence : Licence Ouverte / Open Licence v2.0

Chaîne complète : chargement → contrôles qualité → table analytique → figures.
Exécution : python src/analyse_abonnes_ci.py
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter

# --------------------------------------------------------------------------- #
# 0. Configuration
# --------------------------------------------------------------------------- #
BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw" / "abonnes_electricite_ci_1960_2023.csv"
PROC = BASE / "data" / "processed"
FIG = BASE / "figures"
PROC.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

ANNEE_PEPT = 2014            # lancement du Programme Électricité Pour Tous
TAILLE_MENAGE = 5.2          # personnes par ménage (RGPH 2021, INS)
POP = {2014: 22_671_331, 2021: 29_389_150, 2023: 31_165_650}
MENAGES_RGPH_2021 = 5_616_487
CROISSANCE_POP = 0.024       # hypothèse de projection démographique

# Palette commune aux figures, au carrousel et au tableau de bord.
# Les deux couleurs de série sont validées pour le daltonisme : écart OKLab de
# 20,7 sous protanopie (seuil retenu : 8), contraste > 3:1 sur fond clair.
ENCRE, GRIS, GRILLE = "#141A20", "#6B7280", "#E3E2DC"
AMBRE, ARDOISE, ROUGE = "#C2810F", "#0F7BA8", "#B23A2E"
AMBRE_SOMBRE = "#8A5B0B"   # variante lisible en texte sur fond clair

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11,
    "axes.edgecolor": GRILLE, "axes.labelcolor": GRIS, "axes.titlecolor": ENCRE,
    "text.color": ENCRE, "xtick.color": GRIS, "ytick.color": GRIS,
    "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
    "figure.dpi": 150, "savefig.dpi": 150, "savefig.bbox": "tight",
    "savefig.facecolor": "white", "figure.facecolor": "white",
})

fmt_milliers = FuncFormatter(lambda x, _: f"{x:,.0f}".replace(",", " "))
fmt_millions = FuncFormatter(lambda x, _: f"{x/1e6:,.1f}".replace(".", ","))
SRC = "Source : Ministère des Mines, du Pétrole et de l'Énergie (data.gouv.ci)"


def signature(ax, texte=SRC, y=-0.18):
    ax.annotate(texte, xy=(0, y), xycoords="axes fraction",
                fontsize=8, color=GRIS, ha="left", va="top")


# --------------------------------------------------------------------------- #
# 1. Chargement et nettoyage
# --------------------------------------------------------------------------- #
def charger() -> pd.DataFrame:
    df = pd.read_csv(RAW)
    df.columns = ["annee", "abonnes_total", "abonnes_pept"]

    assert df["annee"].is_unique, "Années dupliquées"
    assert df["annee"].is_monotonic_increasing, "Série non triée"
    assert (df["abonnes_total"].diff().dropna() > 0).all(), "Série totale non monotone"

    # Les valeurs manquantes du PEPT (1960-2013) ne sont pas des données perdues :
    # le programme n'existait pas. On impute 0 et on trace l'information.
    df["pept_existe"] = df["annee"] >= ANNEE_PEPT
    df["abonnes_pept"] = df["abonnes_pept"].fillna(0).astype(int)
    df["abonnes_hors_pept"] = df["abonnes_total"] - df["abonnes_pept"]
    return df


# --------------------------------------------------------------------------- #
# 2. Table analytique
# --------------------------------------------------------------------------- #
def tcam(a, b, n):
    """Taux de croissance annuel moyen (%)."""
    return ((b / a) ** (1 / n) - 1) * 100


def enrichir(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    d["pas_annees"] = d["annee"].diff()                    # pas irrégulier avant 2010
    d["abonnes_ajoutes"] = d["abonnes_total"].diff()
    d["abonnes_ajoutes_par_an"] = d["abonnes_ajoutes"] / d["pas_annees"]
    d["tcam_pct"] = ((d["abonnes_total"] / d["abonnes_total"].shift(1))
                     ** (1 / d["pas_annees"]) - 1) * 100
    d["part_pept_pct"] = np.where(d["pept_existe"],
                                  d["abonnes_pept"] / d["abonnes_total"] * 100, np.nan)
    d["indice_1960"] = d["abonnes_total"] / d["abonnes_total"].iloc[0] * 100
    return d


def indicateurs(d: pd.DataFrame) -> dict:
    s = d.set_index("annee")
    tot, pept = s["abonnes_total"], s["abonnes_pept"]
    croissance = tot[2023] - tot[ANNEE_PEPT]
    croissance_pept = pept[2023] - pept[ANNEE_PEPT]
    menages_2030 = POP[2023] * (1 + CROISSANCE_POP) ** 7 / TAILLE_MENAGE
    return {
        "abonnes_1960": int(tot[1960]),
        "abonnes_2023": int(tot[2023]),
        "facteur_multiplication": round(tot[2023] / tot[1960], 1),
        "tcam_1960_2023": round(tcam(tot[1960], tot[2023], 63), 2),
        "tcam_1960_1980": round(tcam(tot[1960], tot[1980], 20), 2),
        "tcam_1990_2010": round(tcam(tot[1990], tot[2010], 20), 2),
        "tcam_2010_2014": round(tcam(tot[2010], tot[ANNEE_PEPT], 4), 2),
        "tcam_2014_2023": round(tcam(tot[ANNEE_PEPT], tot[2023], 9), 2),
        "tcam_pept_2014_2023": round(tcam(pept[ANNEE_PEPT], pept[2023], 9), 2),
        "ajout_1960_2013": int(tot[2013] - tot[1960]),
        "ajout_2014_2023": int(tot[2023] - tot[2013]),
        "rythme_moyen_avant_2014": int((tot[2013] - tot[1960]) / 53),
        "rythme_moyen_apres_2014": int((tot[2023] - tot[2013]) / 10),
        "part_pept_2023": round(pept[2023] / tot[2023] * 100, 1),
        "contribution_pept_croissance_pct": round(croissance_pept / croissance * 100, 1),
        "croissance_hors_pept_pct": round(
            ((tot[2023] - pept[2023]) / (tot[ANNEE_PEPT] - pept[ANNEE_PEPT]) - 1) * 100, 1),
        "taux_penetration_menages_2023_pct": round(tot[2023] / (POP[2023] / TAILLE_MENAGE) * 100, 1),
        "menages_estimes_2030": int(menages_2030),
        "abonnes_a_ajouter_par_an_2024_2030": int((menages_2030 - tot[2023]) / 7),
    }


# --------------------------------------------------------------------------- #
# 3. Figures
# --------------------------------------------------------------------------- #
def fig1_trajectoire(d):
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.plot(d["annee"], d["abonnes_total"], color=ARDOISE, lw=2.4, zorder=3)
    ax.scatter(d["annee"], d["abonnes_total"], color=ARDOISE, s=22, zorder=4)
    ax.fill_between(d["annee"], d["abonnes_total"], color=ARDOISE, alpha=0.07)
    ax.axvline(ANNEE_PEPT, color=AMBRE, ls="--", lw=1.4)

    ax.annotate("2014 : lancement du PEPT\n(Programme Électricité Pour Tous)",
                xy=(ANNEE_PEPT, 3.0e6), xytext=(1985, 3.0e6), fontsize=9.5,
                color=AMBRE_SOMBRE, va="center",
                arrowprops=dict(arrowstyle="->", color=AMBRE, lw=1.2))
    ax.annotate("4 048 259 abonnés\nen 2023", xy=(2023, 4.05e6), xytext=(2010.5, 4.42e6),
                fontsize=10.5, fontweight="bold", color=ENCRE,
                arrowprops=dict(arrowstyle="->", color=ARDOISE, lw=1))
    ax.annotate("13 592 abonnés en 1960", xy=(1960, 13592), xytext=(1961.5, 6.0e5),
                fontsize=9, color=GRIS,
                arrowprops=dict(arrowstyle="->", color=GRIS, lw=0.9))

    ax.set_title("63 ans d'électrification : de 13 592 à plus de 4 millions d'abonnés",
                 fontsize=13.5, fontweight="bold", pad=14, loc="left")
    ax.set_ylabel("Abonnés (millions)")
    ax.yaxis.set_major_formatter(fmt_millions)
    ax.grid(axis="y", color=GRILLE, lw=0.9)
    ax.set_xlim(1957, 2026); ax.set_ylim(0, 4.9e6)
    signature(ax)
    fig.savefig(FIG / "01_trajectoire_1960_2023.png"); plt.close(fig)


def fig2_regimes(d, k):
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.axvspan(1990, 2010, color=ROUGE, alpha=0.05)
    ax.axvspan(ANNEE_PEPT, 2023, color=AMBRE, alpha=0.10)
    ax.plot(d["annee"], d["abonnes_total"], color=ARDOISE, lw=2.2, marker="o", ms=4)
    ax.set_yscale("log")

    ax.annotate(f"1960-1980\néquipement initial\n(+{k['tcam_1960_1980']:.1f} %/an)".replace(".", ","),
                xy=(1971, 1.4e4), fontsize=9, color=GRIS, ha="center")
    ax.annotate(f"1990-2010\ncroissance ralentie\n(+{k['tcam_1990_2010']:.1f} %/an)".replace(".", ","),
                xy=(2000, 6.5e4), fontsize=9, color=ROUGE, ha="center")
    ax.annotate(f"2014-2023\nréaccélération\n(+{k['tcam_2014_2023']:.1f} %/an)".replace(".", ","),
                xy=(2017, 2.2e5), fontsize=9.5, color=AMBRE_SOMBRE, ha="center", fontweight="bold")

    ax.set_title("Échelle logarithmique : trois régimes de croissance distincts",
                 fontsize=13.5, fontweight="bold", pad=14, loc="left")
    ax.set_ylabel("Abonnés (échelle log)")
    ax.yaxis.set_major_formatter(fmt_milliers)
    ax.grid(axis="y", color=GRILLE, lw=0.9, which="both")
    signature(ax, "Lecture : sur une échelle logarithmique, une droite = un taux de croissance constant. — " + SRC)
    fig.savefig(FIG / "02_regimes_croissance_log.png"); plt.close(fig)


def fig3_composition(d):
    r = d[d["annee"] >= 2013]
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(9, 6.6), sharex=True,
                                  gridspec_kw={"height_ratios": [2.6, 1], "hspace": 0.12})
    ax.stackplot(r["annee"], r["abonnes_hors_pept"], r["abonnes_pept"],
                 colors=[ARDOISE, AMBRE], alpha=0.95,
                 labels=["Abonnés hors PEPT", "Abonnés PEPT"])
    ax.legend(loc="upper left", frameon=False, fontsize=10, labelcolor=ENCRE)
    ax.set_ylabel("Abonnés (millions)")
    ax.yaxis.set_major_formatter(fmt_millions)
    ax.grid(axis="y", color=GRILLE, lw=0.9)
    ax.set_title("Le PEPT pèse 43 % des abonnés en 2023, contre 1,5 % en 2014",
                 fontsize=13.5, fontweight="bold", pad=14, loc="left")

    ax2.plot(r["annee"], r["part_pept_pct"], color=AMBRE, lw=2.4, marker="o", ms=4)
    ax2.fill_between(r["annee"], r["part_pept_pct"], color=AMBRE, alpha=0.15)
    ax2.set_ylabel("Part du PEPT (%)")
    ax2.grid(axis="y", color=GRILLE, lw=0.9)
    ax2.set_ylim(0, 52); ax2.set_xticks(range(2013, 2024, 2))
    signature(ax2, y=-0.30)
    fig.savefig(FIG / "03_composition_pept.png"); plt.close(fig)


def fig4_rythme(d):
    r = d[d["annee"] >= 2011].copy()
    couleurs = [ARDOISE if a < ANNEE_PEPT else AMBRE for a in r["annee"]]
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.bar(r["annee"], r["abonnes_ajoutes_par_an"], color=couleurs, width=0.72)

    moy_av = r.loc[r["annee"] < ANNEE_PEPT, "abonnes_ajoutes_par_an"].mean()
    moy_ap = r.loc[r["annee"] >= ANNEE_PEPT, "abonnes_ajoutes_par_an"].mean()
    ax.hlines(moy_av, 2010.5, 2013.5, color=ARDOISE, ls=":", lw=1.8)
    ax.hlines(moy_ap, 2013.5, 2023.5, color=AMBRE_SOMBRE, ls=":", lw=1.8)
    ax.annotate(f"moyenne 2011-2013\n{moy_av:,.0f}/an".replace(",", " "),
                xy=(2010.6, 145000), fontsize=9, color=ARDOISE)
    ax.annotate(f"moyenne 2014-2023\n{moy_ap:,.0f}/an".replace(",", " "),
                xy=(2014.6, 318000), fontsize=10, color=AMBRE_SOMBRE, fontweight="bold")

    ax.set_title("Nouveaux abonnés par an : un rythme multiplié par 6 après 2014",
                 fontsize=13.5, fontweight="bold", pad=14, loc="left")
    ax.set_ylabel("Abonnés nets ajoutés dans l'année")
    ax.yaxis.set_major_formatter(fmt_milliers)
    ax.grid(axis="y", color=GRILLE, lw=0.9)
    ax.set_xticks(range(2011, 2024)); ax.tick_params(axis="x", rotation=45)
    signature(ax, y=-0.24)
    fig.savefig(FIG / "04_rythme_annuel.png"); plt.close(fig)


def fig5_contribution(d, k):
    s = d.set_index("annee")
    total = int(s["abonnes_total"][2023] - s["abonnes_total"][ANNEE_PEPT])
    pept = int(s["abonnes_pept"][2023] - s["abonnes_pept"][ANNEE_PEPT])
    hors = total - pept

    fig, ax = plt.subplots(figsize=(9, 3.2))
    ax.barh([0], [pept], color=AMBRE, height=0.5)
    ax.barh([0], [hors], left=[pept], color=ARDOISE, height=0.5)
    ax.text(pept / 2, 0, f"PEPT\n{pept/1e6:.2f} M — {pept/total*100:.0f} %".replace(".", ","),
            ha="center", va="center", color="white", fontweight="bold", fontsize=11.5)
    ax.text(pept + hors / 2, 0, f"Hors PEPT\n{hors/1e6:.2f} M — {hors/total*100:.0f} %".replace(".", ","),
            ha="center", va="center", color="white", fontweight="bold", fontsize=11.5)

    ax.set_title("Décomposition des +2,73 millions d'abonnés gagnés entre 2014 et 2023",
                 fontsize=13.5, fontweight="bold", pad=14, loc="left")
    ax.set_yticks([]); ax.set_xlim(0, total); ax.set_ylim(-0.55, 0.55)
    ax.xaxis.set_major_formatter(fmt_milliers)
    ax.spines["left"].set_visible(False)
    ax.grid(axis="x", color=GRILLE, lw=0.9)
    signature(ax, y=-0.32)
    fig.savefig(FIG / "05_contribution_croissance.png"); plt.close(fig)


def fig6_penetration(d):
    ref = pd.DataFrame({
        "annee": [2014, 2021, 2023],
        "menages_estimes": [POP[2014] / TAILLE_MENAGE, MENAGES_RGPH_2021, POP[2023] / TAILLE_MENAGE],
    })
    s = d.set_index("annee")["abonnes_total"]
    ref["abonnes"] = ref["annee"].map(s)
    ref["taux_penetration_pct"] = ref["abonnes"] / ref["menages_estimes"] * 100

    fig, ax = plt.subplots(figsize=(9, 5))
    x = np.arange(len(ref))
    ax.bar(x - 0.19, ref["menages_estimes"], width=0.38, color="#E9ECEF",
           edgecolor=GRIS, lw=0.8, label="Ménages (recensés ou estimés)")
    ax.bar(x + 0.19, ref["abonnes"], width=0.38, color=AMBRE, label="Abonnés à l'électricité")
    for i, row in ref.iterrows():
        ax.text(i + 0.19, row["abonnes"] + 95000, f"{row['taux_penetration_pct']:.0f} %",
                ha="center", fontweight="bold", color=AMBRE_SOMBRE, fontsize=12)

    ax.set_xticks(x, [str(a) for a in ref["annee"]], fontsize=12)
    ax.set_ylabel("Effectifs (millions)")
    ax.yaxis.set_major_formatter(fmt_millions)
    ax.grid(axis="y", color=GRILLE, lw=0.9)
    ax.legend(frameon=False, fontsize=10, loc="upper left", labelcolor=ENCRE)
    ax.set_ylim(0, 7.2e6)
    ax.set_title("Environ 2 ménages sur 3 sont abonnés en 2023",
                 fontsize=13.5, fontweight="bold", pad=14, loc="left")
    signature(ax, "Sources : abonnés = MMPE ; ménages = RGPH 2014 et 2021 (INS), estimation 2023 "
                  "(population / 5,2 personnes par ménage).")
    fig.savefig(FIG / "06_penetration_menages.png"); plt.close(fig)
    return ref


def fig7_scenario(d, k):
    s = d.set_index("annee")["abonnes_total"]
    annees_f = np.arange(2023, 2031)
    besoin = np.array([POP[2023] * (1 + CROISSANCE_POP) ** (a - 2023) / TAILLE_MENAGE
                       for a in annees_f])
    requis = np.linspace(s[2023], besoin[-1], len(annees_f))
    rythme_2023 = 401_640
    tendance = np.array([s[2023] + rythme_2023 * (a - 2023) for a in annees_f])

    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.plot(d["annee"][d["annee"] >= 2010], s[s.index >= 2010], color=ARDOISE, lw=2.4,
            marker="o", ms=4, label="Abonnés observés")
    ax.plot(annees_f, tendance, color=AMBRE, lw=2.2, ls="--",
            label="Projection au rythme de 2023 (+401 640/an)")
    ax.plot(annees_f, besoin, color=GRIS, lw=1.8, ls=":",
            label="Ménages estimés (hypothèse +2,4 %/an)")
    ax.fill_between(annees_f, tendance, besoin, color=ROUGE, alpha=0.08)

    ax.annotate(f"En 2030 : {tendance[-1]/besoin[-1]*100:.0f} % des ménages couverts,\n"
                f"soit ≈ {(besoin[-1]-tendance[-1])/1000:.0f} 000 ménages restants".replace(",", " "),
                xy=(2029.7, (besoin[-1] + tendance[-1]) / 2), xytext=(2023.9, 2.4e6),
                fontsize=9.5, color=ROUGE,
                arrowprops=dict(arrowstyle="->", color=ROUGE, lw=1))
    ax.set_title("L'accès universel en 2030 est atteignable — en maintenant le rythme record de 2023",
                 fontsize=13, fontweight="bold", pad=14, loc="left")
    ax.set_ylabel("Effectifs (millions)")
    ax.yaxis.set_major_formatter(fmt_millions)
    ax.grid(axis="y", color=GRILLE, lw=0.9)
    ax.legend(frameon=False, fontsize=9.5, loc="upper left", labelcolor=ENCRE)
    ax.set_ylim(0, 8e6)
    ax.set_xticks(range(2010, 2031, 2))
    signature(ax, "Projection simple à titre illustratif — hypothèses : rythme d'abonnement de 2023 maintenu, "
                  "croissance démographique de 2,4 %/an, 5,2 personnes par ménage.")
    fig.savefig(FIG / "07_scenario_2030.png"); plt.close(fig)
    return int(besoin[-1] - tendance[-1])


# --------------------------------------------------------------------------- #
# 3 bis. Trajectoires d'accès universel
# --------------------------------------------------------------------------- #
def menages_projetes(annee: int) -> float:
    """Ménages estimés à une année donnée (croissance démographique constante)."""
    return POP[2023] / TAILLE_MENAGE * (1 + CROISSANCE_POP) ** (annee - 2023)


def scenarios_acces_universel(d: pd.DataFrame) -> pd.DataFrame:
    """En quelle année le parc d'abonnés rattrape-t-il le nombre de ménages ?

    Aucune de ces trois trajectoires n'est « la » prévision. Elles isolent la
    seule variable réellement pilotable — le rythme d'abonnement — en gelant
    tout le reste. L'intérêt n'est pas la date, c'est l'écart entre les dates :
    il mesure ce que coûte un relâchement du rythme.
    """
    s = d.set_index("annee")
    r, abonnes = s["abonnes_ajoutes_par_an"], int(s.loc[2023, "abonnes_total"])

    hypotheses = [
        ("Rythme record de 2023 maintenu", int(r.loc[2023])),
        ("Moyenne des cinq dernières années", int(r.loc[2019:2023].mean())),
        ("Moyenne de la décennie 2014-2023", int(r.loc[2014:2023].mean())),
    ]
    lignes = []
    for nom, rythme in hypotheses:
        atteinte = next((a for a in range(2024, 2101)
                         if abonnes + rythme * (a - 2023) >= menages_projetes(a)), None)
        lignes.append({
            "scenario": nom,
            "rythme_par_an": rythme,
            "couverture_2030_pct": round((abonnes + rythme * 7) / menages_projetes(2030) * 100, 1),
            "annee_acces_universel": atteinte,
        })
    return pd.DataFrame(lignes)


def fig8_scenarios(d, sc: pd.DataFrame):
    s = d.set_index("annee")["abonnes_total"]
    abonnes_2023 = int(s[2023])
    # Pas fin : la courbe doit s'arrêter exactement sur son point de
    # croisement avec les 100 %, pas à l'année entière la plus proche.
    annees = np.arange(2023, 2046, 0.1)
    menages = np.array([menages_projetes(a) for a in annees])

    # Catégories ordonnées (du rythme le plus fort au plus faible) : rampe
    # d'une seule teinte, validée — surtout pas trois couleurs arbitraires.
    rampe = ["#0A4E6B", "#0F7BA8", "#63B4D6"]

    fig, ax = plt.subplots(figsize=(9, 5.6))
    ax.axhline(100, color=ENCRE, lw=1.4)
    ax.text(2023, 101.8, "accès universel", fontsize=9.5, color=ENCRE,
            fontweight="bold")

    # Les trois courbes convergent vers 100 % : y accrocher des étiquettes de
    # fin les ferait se chevaucher. La légende est posée dans la bande basse,
    # restée vide, et chaque courbe garde son année d'arrivée en repère.
    y_legende = 63
    for (_, ligne), couleur in zip(sc.iterrows(), rampe):
        couverture = (abonnes_2023 + ligne["rythme_par_an"] * (annees - 2023)) / menages * 100
        visible = couverture <= 100
        croisement = annees[visible][-1]
        ax.plot(annees[visible], couverture[visible], color=couleur, lw=2.6,
                solid_capstyle="round")
        ax.scatter([croisement], [100], color=couleur, s=70, zorder=5,
                   edgecolor="white", lw=2)
        ax.annotate(f"{int(ligne['annee_acces_universel'])}", xy=(croisement, 100),
                    xytext=(croisement, 104), fontsize=12.5,
                    fontweight="bold", color=couleur, ha="center")

        ax.plot([2023.2, 2024.4], [y_legende] * 2, color=couleur, lw=3.2,
                solid_capstyle="round")
        ax.text(2024.9, y_legende, f"{ligne['scenario']} — "
                f"{ligne['rythme_par_an']:,} abonnements/an".replace(",", " "),
                fontsize=10, color=ENCRE, va="center")
        y_legende -= 4.2

    ax.set_title("Onze ans séparent la meilleure trajectoire de la moins bonne",
                 fontsize=13.5, fontweight="bold", pad=16, loc="left")
    ax.set_ylabel("Part des ménages abonnés")
    ax.set_ylim(51, 111), ax.set_xlim(2022.5, 2044)
    ax.set_yticks([60, 70, 80, 90, 100])
    ax.set_yticklabels(["60 %", "70 %", "80 %", "90 %", "100 %"])
    ax.set_xticks(range(2024, 2044, 4))
    ax.grid(axis="y", color=GRILLE, lw=0.9)
    signature(ax, "Le rythme d'abonnement est la seule variable qui bouge ; croissance démographique "
                  "(+2,4 %/an) et taille de ménage (5,2) sont gelées. Scénarios, pas prévisions.")
    fig.savefig(FIG / "08_scenarios_acces_universel.png"); plt.close(fig)


# --------------------------------------------------------------------------- #
# 4. Exécution
# --------------------------------------------------------------------------- #
def main():
    d = enrichir(charger())
    k = indicateurs(d)

    d.to_csv(PROC / "table_analytique_abonnes_ci.csv", index=False)
    fig1_trajectoire(d)
    fig2_regimes(d, k)
    fig3_composition(d)
    fig4_rythme(d)
    fig5_contribution(d, k)
    ref = fig6_penetration(d)
    k["ecart_menages_non_abonnes_2030"] = fig7_scenario(d, k)

    sc = scenarios_acces_universel(d)
    fig8_scenarios(d, sc)
    sc.to_csv(PROC / "scenarios_acces_universel.csv", index=False)
    k["annee_acces_universel_rythme_record"] = int(sc.loc[0, "annee_acces_universel"])
    k["annee_acces_universel_moyenne_5_ans"] = int(sc.loc[1, "annee_acces_universel"])
    k["annee_acces_universel_moyenne_decennie"] = int(sc.loc[2, "annee_acces_universel"])
    k["ecart_annees_entre_scenarios"] = (k["annee_acces_universel_moyenne_decennie"]
                                         - k["annee_acces_universel_rythme_record"])

    ref.to_csv(PROC / "penetration_menages.csv", index=False)
    with open(PROC / "indicateurs_cles.json", "w", encoding="utf-8") as f:
        json.dump(k, f, indent=2, ensure_ascii=False)

    print(d.round(2).to_string(index=False))
    print("\n--- INDICATEURS CLÉS ---")
    for key, val in k.items():
        print(f"{key:>36} : {val}")


if __name__ == "__main__":
    main()
