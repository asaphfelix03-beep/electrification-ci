# -*- coding: utf-8 -*-
"""
Profilage et contrôle qualité de la donnée source
=================================================
Produit outputs/rapport_qualite.md : ce que contient réellement le fichier
brut, avant toute transformation.

Étape volontairement séparée de l'analyse. On ne décide pas d'une méthode
d'imputation après avoir vu les résultats qu'elle produit : on regarde
d'abord la donnée, on documente ce qu'on y trouve, puis on tranche.

Exécution : python src/controle_qualite.py
"""

from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw" / "abonnes_electricite_ci_1960_2023.csv"
OUT = BASE / "outputs" / "rapport_qualite.md"
ANNEE_PEPT = 2014


def md_tableau(df: pd.DataFrame) -> str:
    return df.to_markdown(index=False)


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    brut = pd.read_csv(RAW)
    poids = RAW.stat().st_size
    df = brut.copy()
    df.columns = ["annee", "abonnes_total", "abonnes_pept"]

    # --- Structure ----------------------------------------------------
    structure = pd.DataFrame({
        "colonne": brut.columns,
        "type_pandas": [str(t) for t in brut.dtypes],
        "valeurs_non_nulles": brut.notna().sum().values,
        "valeurs_manquantes": brut.isna().sum().values,
        "taux_manquant_pct": (brut.isna().mean() * 100).round(1).values,
        "valeurs_distinctes": brut.nunique().values,
    })

    # --- Étendue ------------------------------------------------------
    etendue = pd.DataFrame({
        "colonne": ["annee", "abonnes_total", "abonnes_pept"],
        "minimum": [df["annee"].min(), df["abonnes_total"].min(), df["abonnes_pept"].min()],
        "maximum": [df["annee"].max(), df["abonnes_total"].max(), df["abonnes_pept"].max()],
        "mediane": [df["annee"].median(), df["abonnes_total"].median(), df["abonnes_pept"].median()],
    })

    # --- Pas de temps -------------------------------------------------
    pas = df["annee"].diff().dropna().astype(int)
    repartition_pas = (pas.value_counts().rename_axis("pas_annees")
                       .reset_index(name="occurrences").sort_values("pas_annees"))

    # --- Contrôles ----------------------------------------------------
    manquants_pept = int(df["abonnes_pept"].isna().sum())
    manquants_avant_2014 = int(df.loc[df["annee"] < ANNEE_PEPT, "abonnes_pept"].isna().sum())
    controles = [
        ("Aucune année dupliquée", df["annee"].is_unique),
        ("Série triée par année croissante", df["annee"].is_monotonic_increasing),
        ("Parc d'abonnés strictement croissant", bool((df["abonnes_total"].diff().dropna() > 0).all())),
        ("Aucune valeur manquante sur le total", int(df["abonnes_total"].isna().sum()) == 0),
        ("Abonnés PEPT <= abonnés totaux", bool((df["abonnes_pept"].fillna(0) <= df["abonnes_total"]).all())),
        ("Valeurs manquantes PEPT toutes antérieures à 2014",
         manquants_pept == manquants_avant_2014),
        ("Aucune valeur négative", bool((df.fillna(0) >= 0).all().all())),
    ]
    tab_controles = pd.DataFrame(
        [(nom, "OK" if ok else "ÉCHEC") for nom, ok in controles],
        columns=["contrôle", "statut"])
    verdict = all(ok for _, ok in controles)

    # --- Rapport ------------------------------------------------------
    rapport = f"""# Rapport de qualité — données sources

Généré par `python src/controle_qualite.py` — ne pas éditer à la main.

Fichier analysé : `data/raw/{RAW.name}`
Source : Ministère des Mines, du Pétrole et de l'Énergie (data.gouv.ci) —
Licence Ouverte / Open Licence v2.0

## 1. Volumétrie

| Indicateur | Valeur |
|---|---|
| Lignes | {len(brut)} |
| Colonnes | {brut.shape[1]} |
| Poids du fichier | {poids} octets |
| Période couverte | {df['annee'].min()}-{df['annee'].max()} |
| Cellules totales | {brut.size} |
| Cellules renseignées | {int(brut.notna().sum().sum())} ({brut.notna().sum().sum() / brut.size * 100:.1f} %) |

Le jeu de données est minuscule. C'est une contrainte structurante, pas un
détail : elle interdit toute méthode de série temporelle robuste et impose
de raisonner en taux plutôt qu'en modèles.

## 2. Structure et complétude

{md_tableau(structure)}

## 3. Étendue des valeurs

{md_tableau(etendue)}

## 4. Régularité du pas de temps

{md_tableau(repartition_pas)}

Le pas est **irrégulier** : décennal de 1960 à 2010, annuel ensuite.
Conséquence directe : comparer des écarts bruts (« +140 000 abonnés » sur
10 ans vs sur 1 an) n'a aucun sens. Toute l'analyse est menée en taux de
croissance annuel moyen (TCAM).

## 5. Valeurs manquantes de la colonne PEPT

- Valeurs manquantes : **{manquants_pept} sur {len(brut)}** ({manquants_pept / len(brut) * 100:.0f} %)
- Toutes antérieures à {ANNEE_PEPT} : **{'oui' if manquants_pept == manquants_avant_2014 else 'non'}**

Ces vides ne sont pas des données perdues : le Programme Électricité Pour
Tous a été lancé en {ANNEE_PEPT}. Avant cette date, la valeur n'est pas
inconnue — elle n'existe pas.

**Décision : imputation à 0**, accompagnée d'un indicateur `pept_existe`
qui conserve la distinction. Interpoler ou remplir par la moyenne aurait
fabriqué une information inexistante et faussé toute la décomposition de
la croissance.

## 6. Contrôles d'intégrité

{md_tableau(tab_controles)}

## Verdict

**{'Jeu de données exploitable.' if verdict else 'Anomalies détectées — analyse suspendue.'}**
{'Aucune anomalie bloquante. Les deux points d’attention (pas irrégulier, valeurs manquantes structurelles) sont traités explicitement et documentés dans `docs/methodologie.md`.' if verdict else ''}
"""
    OUT.write_text(rapport, encoding="utf-8")

    print(tab_controles.to_string(index=False))
    print(f"\nVerdict : {'DONNÉES EXPLOITABLES' if verdict else 'ANOMALIES DÉTECTÉES'}")
    print(f"Rapport écrit → {OUT.relative_to(BASE)}")


if __name__ == "__main__":
    main()
