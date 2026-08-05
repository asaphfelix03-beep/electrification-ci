# Méthodologie

Ce document explique **pourquoi** l'analyse est construite ainsi. Le code dit ce
qui est fait ; ce fichier dit ce qui a été écarté, et à quel prix.

---

## 1. Ce que la donnée permet — et interdit

19 observations, dont 6 avant 2010. Cette volumétrie fixe le plafond
méthodologique avant toute autre considération :

| Méthode | Applicable ? | Raison |
|---|---|---|
| Statistiques descriptives, taux de croissance | Oui | Ne suppose aucune structure temporelle |
| Décomposition d'une variation par segment | Oui | Arithmétique sur deux bornes observées |
| Ratios avec dénominateur externe | Oui | Sous réserve de tracer la provenance du dénominateur |
| Détection statistique de rupture (Chow, CUSUM) | **Non** | Puissance nulle sur 19 points à pas irrégulier |
| ARIMA, lissage exponentiel, saisonnalité | **Non** | Série trop courte, pas irrégulier, aucune saisonnalité observable en annuel |
| Régression multivariée | **Non** | Aucune variable explicative dans la source |
| Inférence causale | **Non** | Aucune contrefactuelle, aucun groupe de contrôle |

Le choix affiché est donc d'aller au bout de ce que permet une petite table,
plutôt que d'appliquer une méthode sophistiquée qui donnerait un résultat
techniquement produit mais statistiquement vide.

---

## 2. Décision n° 1 — Pas de temps irrégulier → raisonner en taux annualisé

**Le problème.** La série est décennale de 1960 à 2010 (1960, 1970, 1980, 1990,
2000, 2010), puis annuelle. Deux écarts bruts consécutifs ne portent pas sur la
même durée.

**L'erreur évitée.** Comparer « +140 000 abonnés entre 1980 et 1990 » à
« +401 640 abonnés en 2023 » revient à comparer une décennie à une année. Un
graphique en barres des écarts bruts sur toute la série aurait produit une lecture
fausse — les barres décennales écrasant visuellement les barres annuelles.

**La décision.** Tout est ramené au **taux de croissance annuel moyen (TCAM)** :

```
TCAM = (valeur_fin / valeur_début) ^ (1 / nombre_d_années) − 1
```

C'est la seule mesure qui rende une période de 20 ans comparable à une période
de 4 ans. Les écarts bruts ne sont utilisés que sur la sous-période 2011-2023,
où le pas est uniformément annuel (`sql/05_classement_annees.sql` le restreint
explicitement).

**Conséquence assumée.** Le TCAM lisse : il ne dit rien de la trajectoire *à
l'intérieur* d'une période décennale. Une décennie de stagnation suivie d'un
rattrapage donne le même TCAM qu'une croissance régulière. C'est accepté, faute
de points intermédiaires.

---

## 3. Décision n° 2 — Valeurs manquantes structurelles → imputer 0, et le tracer

**Le problème.** 9 des 19 lignes n'ont pas de valeur pour `abonnés PEPT`
(1960-2013).

**Le diagnostic.** Ces vides ne sont pas des données perdues. Le Programme
Électricité Pour Tous a été lancé en 2014 : avant cette date, la valeur n'est pas
*inconnue*, elle **n'existe pas**. C'est une absence structurelle (« missing by
design »), pas une non-réponse.

**Les options écartées :**

| Option | Pourquoi elle est écartée |
|---|---|
| Interpolation linéaire | Fabriquerait des abonnés PEPT en 1985, à un programme créé en 2014 |
| Imputation par la moyenne | Même problème, en pire : gonflerait le parc historique |
| Suppression des lignes | Perdrait 9 des 19 lignes, soit toute la période 1960-2013 — l'essentiel de la profondeur historique |
| Laisser `NULL` | Défendable, mais casse l'arithmétique de `abonnes_hors_pept` sur toute la période |

**La décision.** Imputer `0`, **et conserver l'information de l'imputation** dans
une colonne dédiée `pept_existe` (0/1). L'imputation seule serait une perte
d'information ; l'imputation tracée n'en est pas une. La contrainte
`CHECK (pept_existe = 1 OR abonnes_pept = 0)` inscrit la règle dans la base :
aucun abonné PEPT ne peut être enregistré avant 2014.

Toutes les statistiques relatives au PEPT (`part_pept_pct`) restent `NULL` avant
2014, et non `0 %` : un pourcentage d'un programme inexistant n'a pas de sens.

---

## 4. Décision n° 3 — Un chiffre absolu sans dénominateur ne dit rien

**Le problème.** « 4 millions d'abonnés » ne se compare à rien.

**Le piège du mauvais dénominateur.** Rapporter les abonnés à la *population*
donnerait « 13 % des Ivoiriens sont abonnés », un chiffre qui semble
catastrophique et qui est surtout faux dans sa lecture : **un abonné est un
contrat de fourniture, généralement partagé par un foyer entier**, pas une
personne.

**La décision.** Le dénominateur pertinent est le **ménage**. Deux sources :
- 2021 : ménages **recensés** (RGPH 2021, INS) — 5 616 487
- 2014 et 2023 : ménages **estimés** = population / 5,2 personnes par ménage

La vue `v_penetration_menages` affiche systématiquement la colonne
`methode_menages` : un lecteur voit immédiatement si le dénominateur est recensé
ou estimé. Un chiffre estimé n'est jamais présenté avec la même autorité qu'un
chiffre recensé.

**Hypothèse explicite et son coût.** La taille moyenne de ménage (5,2) issue du
RGPH 2021 est appliquée à 2014 et 2023. Elle a probablement diminué sur la
période (urbanisation, nucléarisation des foyers). Si elle valait 5,5 en 2014,
le nombre de ménages serait plus faible et le taux de pénétration 2014 plus
élevé que les ~30 % annoncés. **Le sens de l'analyse — une forte progression —
n'est pas affecté ; l'amplitude exacte l'est.**

---

## 5. L'écart réseau / abonnement

Le taux de couverture réseau communiqué publiquement (88 % en 2023) et le taux
de pénétration mesuré (~68 % des ménages) ne mesurent pas la même chose :

- **Couverture réseau** : part de la population vivant dans une localité
  desservie par le réseau électrique.
- **Pénétration** : part des ménages titulaires d'un contrat d'abonnement.

L'écart de ~20 points n'est donc pas une contradiction entre deux sources, mais
un **indicateur en soi** : des foyers vivent dans une localité électrifiée sans
être raccordés — coût du branchement, statut d'occupation du logement, habitat
informel. C'est précisément la barrière que le PEPT cible.

Seule la valeur 2023 (88 %) est documentée publiquement ; les années antérieures
restent `NULL` dans `sql/04_penetration_menages.sql` plutôt que d'être
interpolées.

---

## 6. Décomposition de la croissance : ce qu'elle prouve et ce qu'elle ne prouve pas

La décomposition 2014→2023 établit une **comptabilité**, pas une causalité :

- 62,9 % des abonnés gagnés depuis 2014 sont des abonnés PEPT. C'est un fait
  arithmétique, non contestable.
- Le segment hors PEPT progresse de 78,2 % sur la même période. C'est ce chiffre
  qui fait la conclusion : le PEPT **s'ajoute** à une dynamique préexistante, il
  ne la remplace pas. Si le segment classique avait stagné, l'hypothèse d'un
  simple transfert d'abonnés vers le dispositif subventionné aurait été
  plausible.

**Ce qui reste hors de portée.** Le PEPT est déployé simultanément au PRONER
(électrification rurale) et à d'importants investissements de production. Aucune
région témoin, aucune date d'entrée échelonnée exploitable, aucune donnée
individuelle : **rien ne permet d'isoler l'effet propre du programme**. Une
évaluation d'impact demanderait des données de déploiement géographique et
temporel dont ce jeu ne dispose pas.

---

## 7. La projection 2030 — statut exact

La projection est un **scénario arithmétique**, pas une prévision :

| Hypothèse | Valeur | Fragilité |
|---|---|---|
| Rythme d'abonnement maintenu | +401 640/an (record 2023) | Le dernier kilomètre est plus coûteux : habitat dispersé, ménages modestes |
| Croissance démographique | +2,4 %/an | Cohérent avec les tendances récentes ; toute révision déplace la cible |
| Taille de ménage constante | 5,2 | Probablement décroissante, ce qui **augmenterait** le nombre de ménages à raccorder |

Les trois hypothèses sont affichées sur la figure et dans le tableau de bord.
Résultat : ≈ 97 % des ménages couverts en 2030 au rythme actuel ; il faudrait
≈ 432 000 abonnements par an pour atteindre 100 %.

Aucun intervalle de confiance n'est produit — il serait fictif, la projection
n'étant pas issue d'un modèle statistique estimé.

---

## 8. Reproductibilité et non-régression

Trois mécanismes garantissent qu'un chiffre publié reste vérifiable :

1. **Les contraintes de la base** (`sql/00_schema.sql`) : le chargement échoue si
   une règle métier est violée. La qualité n'est pas vérifiée par confiance.
2. **Les tests de non-régression** (`tests/`) : chaque chiffre cité dans le
   README, le post LinkedIn ou le carrousel est couvert par un test. Si une
   modification du code déplace un indicateur, la suite échoue **avant** que la
   publication ne devienne fausse.
3. **La cohérence Python / SQL** : les figures sont produites par pandas, les
   tableaux par SQL. Un test compare les deux chaînes sur le TCAM de chaque
   année — une divergence signalerait qu'un chiffre du dépôt est faux.

Ces contrôles ont déjà servi : le test de complétude
(`test_valeurs_manquantes_pept_toutes_anterieures_au_lancement`) a révélé une
erreur factuelle de la première version de la documentation, où le nombre de
valeurs manquantes de la colonne PEPT était annoncé à 14 alors qu'il est de
**9**. Le contrôle automatisé a rattrapé ce que la relecture avait laissé passer.
