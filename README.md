# Électrification de la Côte d'Ivoire (1960-2023)

**Que disent réellement 19 lignes de données publiques ?**

[![CI](https://github.com/asaphfelix03-beep/electrification-ci/actions/workflows/ci.yml/badge.svg)](https://github.com/asaphfelix03-beep/electrification-ci/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![SQL](https://img.shields.io/badge/SQL-SQLite-003B57)
![Tests](https://img.shields.io/badge/tests-29%20pass%C3%A9s-brightgreen)
![Licence](https://img.shields.io/badge/licence-MIT-lightgrey)

Analyse de l'évolution du nombre d'abonnés à l'électricité en Côte d'Ivoire sur
63 ans, à partir des données ouvertes du Ministère des Mines, du Pétrole et de
l'Énergie.

📊 **[Tableau de bord interactif](https://claude.ai/code/artifact/98ba330d-10b1-4857-a987-fa2def035ad6)** ·
📄 [Carrousel LinkedIn (PDF)](carrousel_linkedin_electrification_ci.pdf) ·
📓 [Notebook d'analyse](notebooks/analyse_electrification_ci.ipynb) ·
🧮 [Requêtes SQL commentées](sql/) ·
📐 [Méthodologie détaillée](docs/methodologie.md)

---

## Contexte

Le jeu de données est minuscule : 19 enregistrements, 3 colonnes, 366 octets.
C'est précisément l'intérêt de l'exercice — une petite table publique peut
soutenir une analyse solide si les questions posées sont les bonnes, et si les
pièges méthodologiques qu'elle contient sont traités explicitement plutôt
qu'ignorés.

**Source** : [data.gouv.ci](https://data.gouv.ci) — Ministère des Mines, du Pétrole et de l'Énergie
**Licence des données** : Licence Ouverte / Open Licence v2.0
**Couverture** : 1960-2023 · abonnés totaux et abonnés PEPT (Programme Électricité Pour Tous, lancé en 2014)

## Questions d'analyse

1. La croissance des abonnés est-elle régulière, ou existe-t-il des ruptures de régime ?
2. Quelle part de la croissance récente est attribuable au PEPT ?
3. Que représentent 4 millions d'abonnés rapportés à la population réelle ?
4. En quelle année l'accès universel est-il atteint, selon le rythme d'abonnement tenu ?

## Trois décisions méthodologiques

| Problème identifié | Décision | Justification |
|---|---|---|
| Pas de temps irrégulier (décennal 1960-2010, puis annuel) | Raisonner en **TCAM** plutôt qu'en écarts bruts | Un écart sur 10 ans et un écart sur 1 an ne sont pas comparables |
| 9 valeurs manquantes sur `abonnés PEPT` | Imputer **0**, avec une colonne `pept_existe` qui trace l'information | Absence structurelle (le programme n'existait pas), pas donnée perdue : interpoler aurait fabriqué de l'information |
| Un chiffre absolu sans dénominateur | Rapporter les abonnés aux **ménages** (RGPH 2014/2021, INS) | Un abonné est un contrat, pas une personne |

Le raisonnement complet — y compris les méthodes écartées et le coût de chaque
hypothèse — est dans [`docs/methodologie.md`](docs/methodologie.md).

## Résultats

### 1. Trois régimes de croissance, pas une tendance unique

Le TCAM 1960-2023 (+9,5 %/an) est une moyenne trompeuse. L'échelle logarithmique
révèle la structure réelle.

![Régimes de croissance](figures/02_regimes_croissance_log.png)

| Période | TCAM | Abonnés ajoutés/an |
|---|---|---|
| 1960-1980 | +16,1 % | 12 847 |
| 1990-2010 | +5,0 % | 33 612 |
| 2010-2014 | +5,0 % | 58 270 |
| **2014-2023** | **+13,3 %** | **303 602** |

### 2. Le pays a ajouté plus d'abonnés en 10 ans qu'en 53 ans

+1,21 million d'abonnés entre 1960 et 2013 (≈ 22 800/an) contre **+2,82 millions
entre 2014 et 2023** (≈ 282 500/an).

![Rythme annuel](figures/04_rythme_annuel.png)

### 3. 63 % de la croissance récente relève d'un seul programme

Sur les +2,73 millions d'abonnés gagnés depuis 2014, 1,72 million sont des
abonnés PEPT. Le segment hors PEPT progresse néanmoins de 78 % : le programme
s'ajoute à une dynamique de fond, il ne s'y substitue pas.

![Contribution à la croissance](figures/05_contribution_croissance.png)

### 4. Environ 2 ménages sur 3 sont abonnés

Le taux de pénétration passe de ~30 % des ménages en 2014 à ~68 % en 2023.
L'écart avec le taux de couverture réseau annoncé (88 % en 2023) mesure une
réalité précise : **avoir le réseau devant chez soi n'est pas être abonné**.

![Pénétration ménages](figures/06_penetration_menages.png)

### 5. L'accès universel en 2030 : atteignable, sans relâchement

Maintenir le rythme de 2023 (+401 640 abonnements/an) mènerait à ≈ 97 % de
couverture des ménages en 2030. Le rythme requis pour 100 % est d'environ
**432 000 abonnements par an** — sur un segment structurellement plus difficile.

![Scénario 2030](figures/07_scenario_2030.png)

### 6. La prédiction : onze ans d'écart selon le seul rythme d'abonnement

Toutes les variables non pilotables sont gelées (croissance démographique
+2,4 %/an, taille de ménage 5,2). Seul le rythme d'abonnement varie.

![Trajectoires d'accès universel](figures/08_scenarios_acces_universel.png)

| Trajectoire | Rythme | Couverture 2030 | Accès universel |
|---|---|---|---|
| Rythme record de 2023 maintenu | 401 640/an | 96,9 % | **2031** |
| Moyenne des cinq dernières années | 370 306/an | 93,8 % | **2033** |
| Moyenne de la décennie 2014-2023 | 282 466/an | 85,2 % | **2042** |

La question n'est pas de savoir *si* l'accès universel sera atteint, mais
**à quelle cadence il est tenu**. Ce sont des scénarios, pas des prévisions :
aucun intervalle de confiance n'est produit — il serait fictif, faute de modèle
statistique estimé.

## Qualité des données : contrôlée, pas supposée

Le dépôt ne demande pas qu'on lui fasse confiance sur parole.

**1. Les contraintes sont déclarées dans la base.** Un chargement qui viole une
règle métier échoue :

```sql
CHECK (abonnes_pept <= abonnes_total)              -- le PEPT est un sous-ensemble
CHECK (abonnes_hors_pept = abonnes_total - abonnes_pept)
CHECK (pept_existe = 1 OR abonnes_pept = 0)        -- aucun abonné PEPT avant 2014
```

**2. Un rapport de profilage est généré** à chaque exécution :
[`outputs/rapport_qualite.md`](outputs/rapport_qualite.md) — volumétrie,
complétude, étendue, régularité du pas de temps, 7 contrôles d'intégrité, verdict.

**3. Chaque chiffre publié est couvert par un test de non-régression.** Si une
modification du code déplace un indicateur cité dans le README ou le post
LinkedIn, la suite échoue avant que la publication ne devienne fausse.

```
$ pytest -q
........................                                    [100%]
29 passed
```

> Ces contrôles ont déjà servi : le test de complétude a révélé que la première
> version de cette documentation annonçait **14** valeurs manquantes sur la
> colonne PEPT, alors qu'il y en a **9**. Corrigé, et désormais verrouillé par
> un test.

## La couche SQL

Cinq requêtes commentées, chacune répondant à une question d'analyse, exécutées
sur une base SQLite construite à partir des CSV bruts. Résultats versionnés dans
[`outputs/resultats_sql.md`](outputs/resultats_sql.md).

| Requête | Question | Techniques |
|---|---|---|
| [`01_controle_qualite.sql`](sql/01_controle_qualite.sql) | Puis-je faire confiance à ces 19 lignes ? | `UNION ALL`, `LAG`, contrôles attendu/observé |
| [`02_regimes_croissance.sql`](sql/02_regimes_croissance.sql) | Y a-t-il des ruptures de régime ? | CTE `VALUES`, double `JOIN`, `POWER`, `LN` |
| [`03_contribution_pept.sql`](sql/03_contribution_pept.sql) | D'où vient la croissance récente ? | Pivot conditionnel, décomposition par segment |
| [`04_penetration_menages.sql`](sql/04_penetration_menages.sql) | Quel dénominateur retenir ? | `LEFT JOIN`, `COALESCE`, traçage de la méthode |
| [`05_classement_annees.sql`](sql/05_classement_annees.sql) | Le rythme accélère-t-il encore ? | `RANK()`, moyenne mobile `ROWS BETWEEN`, `SUM() OVER ()` |

Exemple — le TCAM calculé directement en SQL, avec fenêtrage sur un pas de temps
irrégulier :

```sql
SELECT annee,
       ROUND((POWER(1.0 * abonnes_total / LAG(abonnes_total) OVER (ORDER BY annee),
                    1.0 / (annee - LAG(annee) OVER (ORDER BY annee))) - 1) * 100, 2)
           AS tcam_pct
FROM abonnes;
```

## Reproduire l'analyse

```bash
git clone https://github.com/asaphfelix03-beep/electrification-ci.git
cd electrification-ci
pip install -r requirements.txt

make all          # chaîne complète (Linux / macOS)
.\run_all.ps1     # équivalent Windows / PowerShell
```

Ou étape par étape :

```bash
python src/controle_qualite.py    # profilage de la source → outputs/rapport_qualite.md
python src/build_database.py      # CSV bruts → base SQLite (contraintes vérifiées)
python src/run_sql.py             # 5 requêtes analytiques → outputs/sql/*.csv
python src/analyse_abonnes_ci.py  # table analytique + 8 figures + indicateurs JSON
python src/build_dashboard.py     # tableau de bord HTML autonome
python src/carrousel_linkedin.py  # carrousel PDF 1080x1080
pytest -v                         # 29 tests qualité et non-régression
```

## Structure du dépôt

```
.
├── .github/workflows/ci.yml       # rejoue toute la chaîne à chaque push
├── data/
│   ├── raw/                       # données sources non modifiées
│   ├── processed/                 # table analytique, indicateurs, pénétration
│   └── electrification_ci.db      # base analytique SQLite (2 tables, 2 vues)
├── sql/
│   ├── 00_schema.sql              # DDL + contraintes d'intégrité + vues
│   └── 01..05_*.sql               # requêtes analytiques commentées
├── src/
│   ├── controle_qualite.py        # profilage de la donnée source
│   ├── build_database.py          # chargement CSV → SQLite
│   ├── run_sql.py                 # exécution des requêtes → CSV + Markdown
│   ├── analyse_abonnes_ci.py      # chaîne pandas : nettoyage → figures
│   ├── build_dashboard.py         # génération du tableau de bord
│   └── carrousel_linkedin.py      # carrousel de publication
├── tests/                         # 29 tests (qualité, contraintes, non-régression)
├── outputs/                       # rapport qualité + résultats SQL versionnés
├── figures/                       # 8 visualisations PNG 150 dpi
├── dashboard/index.html           # tableau de bord interactif autonome
├── notebooks/                     # notebook narratif de l'analyse
└── docs/
    ├── methodologie.md            # décisions, méthodes écartées, limites
    └── dictionnaire_donnees.md    # toutes les colonnes, unités, formules
```

## Compétences mises en œuvre

| Domaine | Mise en œuvre |
|---|---|
| **SQL** | Modélisation (table de faits + référentiel), contraintes `CHECK`, vues, CTE, fonctions de fenêtrage (`LAG`, `RANK`, moyenne mobile), pivot conditionnel |
| **Python / pandas** | Nettoyage, imputation tracée, variables dérivées, agrégation par période |
| **Qualité de données** | Profilage automatisé, contrôles d'intégrité, tests de non-régression sur les indicateurs publiés |
| **Visualisation** | 8 figures Matplotlib, tableau de bord HTML/SVG accessible (mode sombre, infobulles, tables de secours) |
| **Méthode** | Traitement d'un pas de temps irrégulier, choix de dénominateur, distinction concomitance/causalité, hypothèses de projection affichées |
| **Ingénierie** | Chaîne reproductible (`make` / PowerShell), CI GitHub Actions sur 2 versions de Python, sorties versionnées |
| **Communication** | Notebook narratif, carrousel LinkedIn, tableau de bord, documentation méthodologique |

## Limites

- 19 points de mesure, dont 6 avant 2010 : aucune méthode de série temporelle
  robuste (détection statistique de rupture, saisonnalité) n'est applicable.
- **Concomitance n'est pas causalité** : le PEPT est déployé en même temps que le
  PRONER (électrification rurale) et d'importants investissements de production.
  Aucune contrefactuelle n'est disponible.
- Un abonné ≠ un ménage ≠ une personne : compteurs collectifs, revente
  informelle et sous-comptage ne sont pas observables.
- Aucune donnée sur la qualité du service ni sur la consommation.
- Les effectifs de population 2023 sont des estimations postérieures au RGPH 2021.
- La taille moyenne de ménage (5,2) du RGPH 2021 est appliquée à toute la
  période : elle a probablement diminué, ce qui affecte l'amplitude — non le
  sens — du taux de pénétration.

## Sources complémentaires

- Institut National de la Statistique — RGPH 2014 et RGPH 2021 (population, ménages)
- Ministère des Mines, du Pétrole et de l'Énergie — communications publiques sur
  les taux de couverture (33 % en 2011 → 88 % en 2023)

## Licence

Code sous [licence MIT](LICENSE). Données sources sous Licence Ouverte /
Open Licence v2.0 — réutilisation libre avec mention du producteur.

---

*Stack : Python · pandas · NumPy · Matplotlib · SQL (SQLite) · pytest · GitHub Actions*
