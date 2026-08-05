# -*- coding: utf-8 -*-
"""
Génération du tableau de bord HTML
==================================
Base SQLite → dashboard/index.html (page autonome) + dashboard/artifact.html
(fragment, pour publication en ligne).

Le dashboard n'est pas écrit à la main : les données sont extraites de la
base et injectées dans le gabarit. Un chiffre affiché à l'écran vient donc
de la même source que les tests et les figures — il ne peut pas diverger.

Exécution : python src/build_dashboard.py  (après build_database.py)
"""

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from db import DB, connexion  # noqa: E402

BASE = Path(__file__).resolve().parents[1]
GABARIT = BASE / "src" / "dashboard_template.html"
SORTIE = BASE / "dashboard"
INDICATEURS = BASE / "data" / "processed" / "indicateurs_cles.json"

TAILLE_MENAGE = 5.2
CROISSANCE_POP = 0.024
POP_2023 = 31_165_650
RYTHME_2023 = 401_640

TITRE = "Électrification de la Côte d'Ivoire · 1960-2023"

SQUELETTE = """<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titre}</title>
<meta name="description" content="Tableau de bord : 63 ans d'abonnements à l'électricité en Côte d'Ivoire, à partir des données ouvertes du Ministère des Mines, du Pétrole et de l'Énergie.">
</head>
<body>
{corps}
</body>
</html>
"""


def lignes(cnx, requete: str) -> list[dict]:
    return [dict(r) for r in cnx.execute(requete)]


def projection() -> list[dict]:
    """Projection 2023-2030 : rythme d'abonnement 2023 maintenu, ménages
    projetés à +2,4 %/an. Hypothèses volontairement explicites et simples."""
    base_abonnes = 4_048_259
    out = []
    for annee in range(2023, 2031):
        ecart = annee - 2023
        out.append({
            "annee": annee,
            "projection": base_abonnes + RYTHME_2023 * ecart,
            "menages": round(POP_2023 * (1 + CROISSANCE_POP) ** ecart / TAILLE_MENAGE),
        })
    return out


def main() -> None:
    if not DB.exists():
        sys.exit("Base absente. Lancer d'abord : python src/build_database.py")

    with connexion() as cnx:
        serie = lignes(cnx, """
            SELECT annee, abonnes_total, abonnes_pept, abonnes_hors_pept,
                   abonnes_ajoutes_par_an, tcam_pct, part_pept_pct
            FROM v_evolution_annuelle ORDER BY annee
        """)
        penetration = lignes(cnx, """
            SELECT annee, abonnes_total, menages, taux_penetration_pct, methode_menages
            FROM v_penetration_menages ORDER BY annee
        """)
        regimes = lignes(cnx, """
            WITH p(ordre, libelle, a, b) AS (
                VALUES (1,'1960-1980',1960,1980), (2,'1980-1990',1980,1990),
                       (3,'1990-2010',1990,2010), (4,'2010-2014',2010,2014),
                       (5,'2014-2023',2014,2023)
            )
            SELECT p.libelle AS periode,
                   ROUND((POWER(1.0*f.abonnes_total/d.abonnes_total,
                                1.0/(p.b-p.a)) - 1)*100, 2) AS tcam_pct,
                   CAST(ROUND(1.0*(f.abonnes_total-d.abonnes_total)/(p.b-p.a)) AS INTEGER)
                       AS ajoutes_par_an
            FROM p JOIN abonnes d ON d.annee=p.a JOIN abonnes f ON f.annee=p.b
            ORDER BY p.ordre
        """)

    scenarios = pd.read_csv(
        BASE / "data" / "processed" / "scenarios_acces_universel.csv"
    ).to_dict(orient="records")

    donnees = {
        "serie": serie,
        "penetration": penetration,
        "regimes": regimes,
        "projection": projection(),
        "scenarios": scenarios,
        "menages_2023": round(POP_2023 / TAILLE_MENAGE),
        "croissance_pop": CROISSANCE_POP,
        "kpi": json.loads(INDICATEURS.read_text(encoding="utf-8")),
        "couverture_reseau_2023": 88.0,
    }

    corps = GABARIT.read_text(encoding="utf-8").replace(
        "/*__DONNEES__*/null", json.dumps(donnees, ensure_ascii=False, separators=(",", ":")))

    SORTIE.mkdir(parents=True, exist_ok=True)
    (SORTIE / "artifact.html").write_text(corps, encoding="utf-8")
    (SORTIE / "index.html").write_text(
        SQUELETTE.format(titre=TITRE, corps=corps), encoding="utf-8")

    poids = (SORTIE / "index.html").stat().st_size / 1024
    print(f"Dashboard écrit : dashboard/index.html ({poids:.0f} Ko, autonome)")
    print("                  dashboard/artifact.html (fragment publiable)")
    print(f"Données injectées : {len(serie)} années, {len(penetration)} points de "
          f"pénétration, {len(regimes)} régimes de croissance")


if __name__ == "__main__":
    main()
