# Résultats des requêtes SQL

Généré par `python src/run_sql.py` — ne pas éditer à la main.

Base : `data/electrification_ci.db` · 5 requêtes analytiques.

## 01 — Contrôle qualité de la table de faits

*Question : puis-je faire confiance à ces 19 lignes ?*

`sql/01_controle_qualite.sql`

|   # | controle                                                 | attendu               | observe                      | statut   |
|----:|:---------------------------------------------------------|:----------------------|:-----------------------------|:---------|
|   1 | Volumétrie : nombre d'observations                       | 19                    | 19                           | OK       |
|   2 | Couverture temporelle                                    | 1960-2023             | 1960-2023                    | OK       |
|   3 | Unicité de la clé (année)                                | 0 doublon             | 0 doublon(s)                 | OK       |
|   4 | Monotonie : le parc d'abonnés ne décroît jamais          | 0 année en baisse     | 0 année(s) en baisse         | OK       |
|   5 | Cohérence : abonnés PEPT <= abonnés totaux               | 0 violation           | 0 violation(s)               | OK       |
|   6 | Imputation : aucun abonné PEPT avant le lancement (2014) | 0 anomalie            | 0 anomalie(s)                | OK       |
|   7 | Complétude : aucune valeur nulle sur le total            | 0 valeur nulle        | 0 valeur(s) nulle(s)         | OK       |
|   8 | Régularité du pas de temps (constat, non bloquant)       | pas irrégulier assumé | 2 pas distincts : 10,1 an(s) | INFO     |

## 02 — Régimes de croissance par période

*Question : la croissance est-elle régulière, ou y a-t-il des ruptures ?*

`sql/02_regimes_croissance.sql`

| periode                           |   duree_ans |   abonnes_debut |   abonnes_fin |   abonnes_ajoutes |   abonnes_ajoutes_par_an |   tcam_pct |   annees_pour_doubler |
|:----------------------------------|------------:|----------------:|--------------:|------------------:|-------------------------:|-----------:|----------------------:|
| 1960-1980  équipement initial     |          20 |           13592 |        270523 |            256931 |                    12847 |      16.13 |                   4.6 |
| 1980-1990  ralentissement         |          10 |          270523 |        410522 |            139999 |                    14000 |       4.26 |                  16.6 |
| 1990-2010  croissance ralentie    |          20 |          410522 |       1082758 |            672236 |                    33612 |       4.97 |                  14.3 |
| 2010-2014  avant le PEPT          |           4 |         1082758 |       1315837 |            233079 |                    58270 |       4.99 |                  14.2 |
| 2014-2023  réaccélération (PEPT)  |           9 |         1315837 |       4048259 |           2732422 |                   303602 |      13.3  |                   5.6 |
| 1960-2023  ENSEMBLE DE LA PÉRIODE |          63 |           13592 |       4048259 |           4034667 |                    64042 |       9.46 |                   7.7 |

## 03 — Décomposition de la croissance depuis 2014

*Question : quelle part de la croissance récente relève du PEPT ?*

`sql/03_contribution_pept.sql`

| segment                                |   abonnes_2014 |   abonnes_2023 |   abonnes_gagnes |   croissance_pct |   part_de_la_croissance_totale_pct |   tcam_2014_2023_pct |
|:---------------------------------------|---------------:|---------------:|-----------------:|-----------------:|-----------------------------------:|---------------------:|
| PEPT (Programme Électricité Pour Tous) |          19616 |        1738467 |          1718851 |           8762.5 |                               62.9 |                64.59 |
| Hors PEPT (abonnement classique)       |        1296221 |        2309792 |          1013571 |             78.2 |                               37.1 |                 6.63 |
| TOTAL                                  |        1315837 |        4048259 |          2732422 |            207.7 |                              100   |                13.3  |

## 04 — Taux de pénétration et écart réseau / abonnement

*Question : que représentent 4 millions d'abonnés rapportés au pays ?*

`sql/04_penetration_menages.sql`

|   annee |   population |   menages | denominateur                               |   abonnes |   penetration_menages_pct |   couverture_reseau_annoncee_pct |   ecart_points |   menages_couverts_non_abonnes |   habitants_par_abonnement |
|--------:|-------------:|----------:|:-------------------------------------------|----------:|--------------------------:|---------------------------------:|---------------:|-------------------------------:|---------------------------:|
|    2014 |     22671331 |   4359871 | estimé (population / 5.2 pers. par ménage) |   1315837 |                      30.2 |                              nan |          nan   |                  nan           |                       17.2 |
|    2021 |     29389150 |   5616487 | recensé (RGPH)                             |   3254968 |                      58   |                              nan |          nan   |                  nan           |                        9   |
|    2023 |     31165650 |   5993394 | estimé (population / 5.2 pers. par ménage) |   4048259 |                      67.5 |                               88 |           20.5 |                    1.22865e+06 |                        7.7 |

## 05 — Classement des années par nouveaux abonnements

*Question : le rythme d'abonnement accélère-t-il encore, ou plafonne-t-il ?*

`sql/05_classement_annees.sql`

|   annee |   nouveaux_abonnes |   rang |   croissance_pct |   part_pept_du_parc_pct |   moyenne_mobile_3_ans |   part_du_cumul_pct |
|--------:|-------------------:|-------:|-----------------:|------------------------:|-----------------------:|--------------------:|
|    2011 |              28775 |     13 |             2.66 |                  nan    |                  28775 |                 1   |
|    2012 |              42534 |     12 |             3.83 |                  nan    |                  35655 |                 1.4 |
|    2013 |              69528 |     11 |             6.02 |                  nan    |                  46946 |                 2.3 |
|    2014 |              92242 |     10 |             7.54 |                    1.49 |                  68101 |                 3.1 |
|    2015 |             116942 |      9 |             8.89 |                    2.22 |                  92904 |                 3.9 |
|    2016 |             198664 |      8 |            13.87 |                   10.76 |                 135949 |                 6.7 |
|    2017 |             266383 |      7 |            16.33 |                   18.94 |                 193996 |                 9   |
|    2018 |             298899 |      6 |            15.75 |                   25.72 |                 254649 |                10.1 |
|    2019 |             341429 |      4 |            15.54 |                   30.26 |                 302237 |                11.5 |
|    2020 |             377534 |      3 |            14.87 |                   35.08 |                 339287 |                12.7 |
|    2021 |             339280 |      5 |            11.64 |                   37.65 |                 352748 |                11.4 |
|    2022 |             391651 |      2 |            12.03 |                   40.5  |                 369488 |                13.2 |
|    2023 |             401640 |      1 |            11.01 |                   42.94 |                 377524 |                13.5 |
