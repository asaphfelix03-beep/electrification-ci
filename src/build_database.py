# -*- coding: utf-8 -*-
"""
Construction de la base analytique SQLite
=========================================
CSV bruts (data/raw/) → data/electrification_ci.db

Le schéma vit dans sql/00_schema.sql : les contraintes d'intégrité sont
déclarées dans la base, pas dispersées dans le code. Si une règle métier
est violée, le chargement échoue — c'est le comportement recherché.

Exécution : python src/build_database.py
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from db import DB, connexion  # noqa: E402

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw"
SCHEMA = BASE / "sql" / "00_schema.sql"
ANNEE_PEPT = 2014


def charger_abonnes() -> pd.DataFrame:
    df = pd.read_csv(RAW / "abonnes_electricite_ci_1960_2023.csv")
    df.columns = ["annee", "abonnes_total", "abonnes_pept"]

    # Les 9 valeurs manquantes de la colonne PEPT ne sont pas des données
    # perdues : le programme n'existait pas avant 2014. On impute 0 et on
    # conserve l'information dans un indicateur dédié (pept_existe).
    df["pept_existe"] = (df["annee"] >= ANNEE_PEPT).astype(int)
    df["abonnes_pept"] = df["abonnes_pept"].fillna(0).astype(int)
    df["abonnes_hors_pept"] = df["abonnes_total"] - df["abonnes_pept"]
    return df[["annee", "abonnes_total", "abonnes_pept",
               "pept_existe", "abonnes_hors_pept"]]


def charger_demographie() -> pd.DataFrame:
    df = pd.read_csv(RAW / "demographie_ci.csv")
    df["menages_recenses"] = df["menages_recenses"].astype("Int64")
    return df


def main() -> None:
    DB.parent.mkdir(parents=True, exist_ok=True)
    abonnes, demo = charger_abonnes(), charger_demographie()

    with connexion() as cnx:
        cnx.executescript(SCHEMA.read_text(encoding="utf-8"))
        abonnes.to_sql("abonnes", cnx, if_exists="append", index=False)
        demo.to_sql("demographie", cnx, if_exists="append", index=False)

        lignes = cnx.execute("SELECT COUNT(*) AS n FROM abonnes").fetchone()["n"]
        annees = cnx.execute("SELECT MIN(annee) AS a, MAX(annee) AS b FROM abonnes").fetchone()
        vues = [r["name"] for r in cnx.execute(
            "SELECT name FROM sqlite_master WHERE type='view' ORDER BY name")]

    print(f"Base créée      : {DB.relative_to(BASE)}")
    print(f"Table abonnes   : {lignes} lignes ({annees['a']}-{annees['b']})")
    print(f"Table demographie : {len(demo)} lignes")
    print(f"Vues            : {', '.join(vues)}")
    print("Toutes les contraintes d'intégrité ont été satisfaites.")


if __name__ == "__main__":
    main()
