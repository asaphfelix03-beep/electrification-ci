# Dictionnaire de données

Toutes les tables, colonnes et variables dérivées du projet, avec leur origine
et leur unité. Une variable qui n'est pas décrite ici n'existe pas dans le dépôt.

---

## 1. Source primaire — `data/raw/abonnes_electricite_ci_1960_2023.csv`

19 lignes · 3 colonnes · 366 octets
Producteur : **Ministère des Mines, du Pétrole et de l'Énergie**, via [data.gouv.ci](https://data.gouv.ci)
Licence : Licence Ouverte / Open Licence v2.0
Téléchargement : jeu de données « Nombre d'abonnés à l'électricité »

| Colonne source | Type | Unité | Valeurs manquantes | Description |
|---|---|---|---|---|
| `Année` | entier | année civile | 0 | Année d'observation. Pas décennal de 1960 à 2010, annuel de 2010 à 2023. |
| `Nombre d'abonnés total` | entier | contrats | 0 | Parc total d'abonnés à l'électricité au 31 décembre. Stock cumulé. |
| `Nombre d'abonnés PEPT` | entier | contrats | 9 (1960-2013) | Sous-ensemble du parc total : abonnés raccordés via le Programme Électricité Pour Tous, lancé en 2014. |

**Point d'attention** : `Nombre d'abonnés PEPT` est un **sous-ensemble** de
`Nombre d'abonnés total`, pas un parc parallèle. Les additionner serait un
double comptage.

---

## 2. Source secondaire — `data/raw/demographie_ci.csv`

3 lignes · 6 colonnes
Producteur : **Institut National de la Statistique (INS)** — RGPH 2014 et RGPH 2021

| Colonne | Type | Unité | Description |
|---|---|---|---|
| `annee` | entier | année civile | Année de référence (2014, 2021, 2023). |
| `population` | entier | personnes | Population résidente. Recensée (2014, 2021) ou estimée (2023). |
| `menages_recenses` | entier \| vide | ménages | Nombre de ménages effectivement recensés. Renseigné pour 2021 uniquement (RGPH 2021). |
| `taille_menage` | décimal | personnes/ménage | Taille moyenne des ménages retenue : **5,2** (RGPH 2021). Hypothèse appliquée à toute la période, cf. `methodologie.md`. |
| `nature` | texte | — | `recense` ou `estime` : indique si la population est issue d'un recensement ou d'une estimation. |
| `source` | texte | — | Référence précise du producteur. |

---

## 3. Table de faits — `abonnes` (base SQLite)

Table nettoyée, chargée par `src/build_database.py`. Clé primaire : `annee`.

| Colonne | Type | Unité | Origine | Description |
|---|---|---|---|---|
| `annee` | INTEGER PK | année | source | Année d'observation. |
| `abonnes_total` | INTEGER | contrats | source | Parc total d'abonnés. Contrainte : `> 0`. |
| `abonnes_pept` | INTEGER | contrats | source, imputé | Abonnés PEPT. **0 imputé** avant 2014. Contrainte : `<= abonnes_total`. |
| `pept_existe` | INTEGER (0/1) | booléen | dérivé | `1` si `annee >= 2014`. **Trace l'imputation** : distingue « zéro observé » de « programme inexistant ». |
| `abonnes_hors_pept` | INTEGER | contrats | dérivé | `abonnes_total - abonnes_pept`. Segment d'abonnement classique. |

Contraintes déclarées dans le schéma (`sql/00_schema.sql`) — un chargement qui
les viole échoue :
- `abonnes_pept <= abonnes_total`
- `abonnes_hors_pept = abonnes_total - abonnes_pept`
- `pept_existe = 1 OR abonnes_pept = 0`

## 4. Table de référence — `demographie` (base SQLite)

Reprise directe de `demographie_ci.csv`, avec contrôle de plausibilité sur
`taille_menage` (borne 1-15 personnes).

---

## 5. Vue `v_evolution_annuelle`

Une ligne par année observée. Ramène toutes les variations à une base annuelle
comparable malgré le pas de temps irrégulier.

| Colonne | Unité | Formule |
|---|---|---|
| `pas_annees` | années | `annee - LAG(annee)` |
| `abonnes_ajoutes` | contrats | `abonnes_total - LAG(abonnes_total)` |
| `abonnes_ajoutes_par_an` | contrats/an | `abonnes_ajoutes / pas_annees` |
| `tcam_pct` | % / an | `((abonnes_total / LAG(abonnes_total)) ^ (1 / pas_annees) - 1) × 100` |
| `part_pept_pct` | % | `abonnes_pept / abonnes_total × 100`, **NULL avant 2014** |
| `indice_base_1960` | indice | `abonnes_total / abonnes_total(1960) × 100` |

## 6. Vue `v_penetration_menages`

| Colonne | Unité | Formule / règle |
|---|---|---|
| `menages` | ménages | `menages_recenses` si disponible, sinon `population / taille_menage` |
| `methode_menages` | texte | `recensé (RGPH)` ou `estimé (population / 5.2 …)` — la provenance du dénominateur est toujours affichée |
| `taux_penetration_pct` | % | `abonnes_total / menages × 100` |
| `habitants_par_abonnement` | personnes | `population / abonnes_total` (calculé dans `sql/04`) |

---

## 7. Sorties générées

| Fichier | Contenu |
|---|---|
| `data/processed/table_analytique_abonnes_ci.csv` | Table analytique complète (pandas) : 19 lignes × 11 colonnes |
| `data/processed/indicateurs_cles.json` | 20 indicateurs publiés, réutilisés par le carrousel et le dashboard |
| `data/processed/penetration_menages.csv` | Table de pénétration (3 lignes) |
| `data/processed/scenarios_acces_universel.csv` | Trois trajectoires d'accès universel : rythme, couverture 2030, année d'atteinte |
| `data/electrification_ci.db` | Base analytique SQLite : 2 tables, 2 vues |
| `outputs/rapport_qualite.md` | Profilage de la source, 7 contrôles d'intégrité, verdict |
| `outputs/resultats_sql.md` | Résultat des 5 requêtes analytiques, en Markdown |
| `outputs/sql/*.csv` | Résultat de chaque requête, un fichier par requête |
| `figures/*.png` | 8 visualisations, 150 dpi |
| `dashboard/index.html` | Tableau de bord autonome (données injectées depuis la base) |

## 8. Indicateurs publiés (`indicateurs_cles.json`)

Chacun est couvert par un test de non-régression dans `tests/`.

| Clé | Valeur | Unité | Lecture |
|---|---|---|---|
| `abonnes_1960` / `abonnes_2023` | 13 592 / 4 048 259 | contrats | Bornes de la série |
| `facteur_multiplication` | 297,8 | ratio | Parc 2023 / parc 1960 |
| `tcam_1960_2023` | 9,46 | %/an | Croissance moyenne sur 63 ans |
| `tcam_1960_1980` | 16,13 | %/an | Régime d'équipement initial |
| `tcam_1990_2010` | 4,97 | %/an | Régime ralenti |
| `tcam_2014_2023` | 13,30 | %/an | Régime post-PEPT |
| `tcam_pept_2014_2023` | 64,59 | %/an | Croissance propre au segment PEPT |
| `ajout_1960_2013` | 1 210 003 | contrats | Abonnés ajoutés en 53 ans |
| `ajout_2014_2023` | 2 824 664 | contrats | Abonnés ajoutés en 10 ans |
| `part_pept_2023` | 42,9 | % | Poids du PEPT dans le parc |
| `contribution_pept_croissance_pct` | 62,9 | % | Part du PEPT dans la croissance 2014-2023 |
| `croissance_hors_pept_pct` | 78,2 | % | Progression du segment classique |
| `taux_penetration_menages_2023_pct` | 67,5 | % | Ménages abonnés en 2023 |
| `menages_estimes_2030` | 7 075 751 | ménages | Projection démographique |
| `abonnes_a_ajouter_par_an_2024_2030` | 432 498 | contrats/an | Rythme requis pour 100 % en 2030 |
| `ecart_menages_non_abonnes_2030` | 216 012 | ménages | Ménages restants au rythme de 2023 |
| `annee_acces_universel_rythme_record` | 2031 | année | Accès universel si le rythme 2023 est maintenu |
| `annee_acces_universel_moyenne_5_ans` | 2033 | année | Accès universel au rythme moyen 2019-2023 |
| `annee_acces_universel_moyenne_decennie` | 2042 | année | Accès universel au rythme moyen 2014-2023 |
| `ecart_annees_entre_scenarios` | 11 | années | Écart entre la meilleure et la moins bonne trajectoire |

## 9. Table `scenarios_acces_universel.csv`

| Colonne | Unité | Description |
|---|---|---|
| `scenario` | texte | Libellé de l'hypothèse de rythme |
| `rythme_par_an` | contrats/an | Nouveaux abonnements annuels supposés constants |
| `couverture_2030_pct` | % | Part des ménages abonnés atteinte en 2030 |
| `annee_acces_universel` | année | Première année où le parc d'abonnés rattrape le nombre de ménages projeté |

Hypothèses gelées dans les trois trajectoires : croissance démographique
**+2,4 %/an** et taille de ménage **5,2**. Seul le rythme d'abonnement varie —
c'est la seule variable réellement pilotable.
