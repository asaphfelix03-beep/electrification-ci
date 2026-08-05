# -*- coding: utf-8 -*-
"""
Exécution des requêtes analytiques
==================================
Joue toutes les requêtes de sql/ (hors schéma) sur la base SQLite et
produit :
  · outputs/sql/<requete>.csv   — un fichier par requête
  · outputs/resultats_sql.md    — rapport lisible, tableaux Markdown

L'intérêt n'est pas d'exécuter du SQL depuis Python, c'est que les
résultats du dépôt soient reproductibles et versionnés : n'importe qui
peut vérifier qu'une requête produit bien le chiffre affiché.

Exécution : python src/run_sql.py
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from db import DB, connexion  # noqa: E402

BASE = Path(__file__).resolve().parents[1]
SQL = BASE / "sql"
OUT = BASE / "outputs" / "sql"


def entete(chemin: Path) -> str:
    """Titre de la requête = 1re ligne de commentaire utile (hors filets décoratifs)."""
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        texte = ligne.strip()
        if texte.startswith("--"):
            titre = texte.lstrip("-= ").strip()
            if titre:
                return titre
    return chemin.stem


def question(chemin: Path) -> str:
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        texte = ligne.strip().lstrip("- ").strip()
        if texte.startswith("Question :"):
            return texte
    return ""


def main() -> None:
    if not DB.exists():
        sys.exit("Base absente. Lancer d'abord : python src/build_database.py")

    OUT.mkdir(parents=True, exist_ok=True)
    requetes = sorted(p for p in SQL.glob("*.sql") if not p.name.startswith("00_"))
    rapport = [
        "# Résultats des requêtes SQL",
        "",
        "Généré par `python src/run_sql.py` — ne pas éditer à la main.",
        "",
        f"Base : `data/{DB.name}` · {len(requetes)} requêtes analytiques.",
        "",
    ]

    with connexion() as cnx:
        for chemin in requetes:
            df = pd.read_sql_query(chemin.read_text(encoding="utf-8"), cnx)
            df.to_csv(OUT / f"{chemin.stem}.csv", index=False, encoding="utf-8")

            rapport += [f"## {entete(chemin)}", ""]
            if q := question(chemin):
                rapport += [f"*{q}*", ""]
            rapport += [f"`sql/{chemin.name}`", "",
                        df.to_markdown(index=False), ""]

            print(f"\n{'=' * 78}\n{entete(chemin)}\n{'=' * 78}")
            print(df.to_string(index=False))

    (BASE / "outputs" / "resultats_sql.md").write_text(
        "\n".join(rapport), encoding="utf-8")
    print(f"\n{len(requetes)} requêtes exécutées → outputs/sql/*.csv "
          "et outputs/resultats_sql.md")


if __name__ == "__main__":
    main()
