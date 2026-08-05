# Rapport de qualité — données sources

Généré par `python src/controle_qualite.py` — ne pas éditer à la main.

Fichier analysé : `data/raw/abonnes_electricite_ci_1960_2023.csv`
Source : Ministère des Mines, du Pétrole et de l'Énergie (data.gouv.ci) —
Licence Ouverte / Open Licence v2.0

## 1. Volumétrie

| Indicateur | Valeur |
|---|---|
| Lignes | 19 |
| Colonnes | 3 |
| Poids du fichier | 366 octets |
| Période couverte | 1960-2023 |
| Cellules totales | 57 |
| Cellules renseignées | 48 (84.2 %) |

Le jeu de données est minuscule. C'est une contrainte structurante, pas un
détail : elle interdit toute méthode de série temporelle robuste et impose
de raisonner en taux plutôt qu'en modèles.

## 2. Structure et complétude

| colonne                | type_pandas   |   valeurs_non_nulles |   valeurs_manquantes |   taux_manquant_pct |   valeurs_distinctes |
|:-----------------------|:--------------|---------------------:|---------------------:|--------------------:|---------------------:|
| Année                  | int64         |                   19 |                    0 |                 0   |                   19 |
| Nombre d'abonnés total | int64         |                   19 |                    0 |                 0   |                   19 |
| Nombre d'abonnés PEPT  | float64       |                   10 |                    9 |                47.4 |                   10 |

## 3. Étendue des valeurs

| colonne       |   minimum |        maximum |          mediane |
|:--------------|----------:|---------------:|-----------------:|
| annee         |      1960 | 2023           |   2014           |
| abonnes_total |     13592 |    4.04826e+06 |      1.31584e+06 |
| abonnes_pept  |     19616 |    1.73847e+06 | 666544           |

## 4. Régularité du pas de temps

|   pas_annees |   occurrences |
|-------------:|--------------:|
|            1 |            13 |
|           10 |             5 |

Le pas est **irrégulier** : décennal de 1960 à 2010, annuel ensuite.
Conséquence directe : comparer des écarts bruts (« +140 000 abonnés » sur
10 ans vs sur 1 an) n'a aucun sens. Toute l'analyse est menée en taux de
croissance annuel moyen (TCAM).

## 5. Valeurs manquantes de la colonne PEPT

- Valeurs manquantes : **9 sur 19** (47 %)
- Toutes antérieures à 2014 : **oui**

Ces vides ne sont pas des données perdues : le Programme Électricité Pour
Tous a été lancé en 2014. Avant cette date, la valeur n'est pas
inconnue — elle n'existe pas.

**Décision : imputation à 0**, accompagnée d'un indicateur `pept_existe`
qui conserve la distinction. Interpoler ou remplir par la moyenne aurait
fabriqué une information inexistante et faussé toute la décomposition de
la croissance.

## 6. Contrôles d'intégrité

| contrôle                                          | statut   |
|:--------------------------------------------------|:---------|
| Aucune année dupliquée                            | OK       |
| Série triée par année croissante                  | OK       |
| Parc d'abonnés strictement croissant              | OK       |
| Aucune valeur manquante sur le total              | OK       |
| Abonnés PEPT <= abonnés totaux                    | OK       |
| Valeurs manquantes PEPT toutes antérieures à 2014 | OK       |
| Aucune valeur négative                            | OK       |

## Verdict

**Jeu de données exploitable.**
Aucune anomalie bloquante. Les deux points d’attention (pas irrégulier, valeurs manquantes structurelles) sont traités explicitement et documentés dans `docs/methodologie.md`.
