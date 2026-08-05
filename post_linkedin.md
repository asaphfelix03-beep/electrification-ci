# Publication LinkedIn

Deux formats, à publier dans cet ordre : **l'article** pose le récit, **le post
avec carrousel** le diffuse. Le premier commentaire porte le lien du dépôt.

---

## 1. Article LinkedIn (format long — LinkedIn Pulse)

**Titre** : J'ai arrêté d'accumuler les tutoriels. J'ai pris 19 lignes de données publiques et je suis allé au bout. ⚡

---

Je n'ai rien publié depuis des semaines.

Pas par manque de temps. Parce que j'avais fini par comprendre quelque chose
d'inconfortable : je savais faire tourner du code que quelqu'un d'autre avait
pensé. Je ne savais pas si j'étais capable de poser mes propres questions à un
jeu de données, et d'assumer les réponses.

Alors je me suis fixé une contrainte, presque un défi : **prendre le plus petit
jeu de données publiques que je pouvais trouver, et voir jusqu'où il pouvait
m'emmener.**

Le fichier fait 19 lignes, 3 colonnes, 366 octets. Il vient de data.gouv.ci et
recense le nombre d'abonnés à l'électricité en Côte d'Ivoire, de 1960 à 2023.

Sur le papier, il n'y a rien à en tirer. C'est justement ce qui m'intéressait.

### Quatre questions, posées avant d'écrire la moindre ligne de code

Je me suis interdit de commencer par les graphiques. D'abord les questions :

**1. La croissance est-elle régulière, ou y a-t-il des ruptures ?**
Le taux de croissance moyen sur 63 ans est de +9,5 %/an. C'est un chiffre qui ne
veut rien dire : il agrège trois régimes différents. Un équipement initial rapide
après l'indépendance (+16,1 %/an), deux décennies de croissance ralentie
(+5,0 %/an), puis une réaccélération nette à partir de 2014 (+13,3 %/an).

**2. D'où vient la croissance récente ?**
63 % des abonnés gagnés depuis 2014 viennent du PEPT, le Programme Électricité
Pour Tous, qui lève la barrière du coût de branchement. Mais — et c'est le point
que je trouve le plus intéressant — le segment classique progresse quand même de
78 % sur la même période. Le programme s'ajoute à une dynamique de fond, il ne
s'y substitue pas.

**3. Quatre millions d'abonnés, c'est beaucoup ?**
Un chiffre absolu ne dit rien sans dénominateur. Et surtout : **un abonné est un
contrat, pas une personne.** Rapportés aux ménages recensés par l'INS, les
4 millions d'abonnés couvrent environ 2 foyers sur 3, soit 68 %.

Or le taux de couverture réseau annoncé pour 2023 est de 88 %.

Ces 20 points d'écart ne sont pas une contradiction entre deux sources. Ils
mesurent quelque chose de très concret : **avoir le réseau devant chez soi n'est
pas être abonné.** Des foyers vivent dans une localité électrifiée sans être
raccordés — coût du branchement, statut d'occupation du logement, habitat
informel.

**4. Et la suite ?**

C'est la question que je voulais vraiment traiter, parce qu'elle est celle qu'on
pose toujours mal.

J'ai gelé tout ce qui n'est pas pilotable — croissance démographique, taille des
ménages — et je n'ai fait varier qu'une seule chose : le rythme d'abonnement.

→ Au **rythme record de 2023** (401 640 nouveaux abonnements) : accès universel
en **2031**.
→ À la **moyenne des cinq dernières années** (370 306/an) : **2033**.
→ À la **moyenne de la décennie 2014-2023** (282 466/an) : **2042**.

**Onze ans d'écart.** Sur la seule base du rythme tenu.

La question n'est donc pas de savoir si l'accès universel sera atteint. C'est de
savoir à quelle cadence il est tenu — et le dernier kilomètre est
structurellement le plus difficile : habitat dispersé, ménages les plus modestes.

### Ce que j'ai vraiment appris, c'est en me trompant

J'ai voulu que chaque chiffre publié reste vérifiable. J'ai donc écrit 29 tests
automatisés : contrôles d'intégrité, contraintes en base, et surtout des tests de
non-régression sur chaque indicateur cité publiquement.

Au premier lancement de la suite, un test est tombé :

```
FAILED test_valeurs_manquantes_pept
AssertionError: assert 9 == 14
```

Ma propre documentation annonçait 14 valeurs manquantes. Il y en a 9.

Ce n'est pas une grosse erreur. Mais je l'avais relue plusieurs fois sans la
voir. C'est le dispositif qui l'a vue — pas moi.

C'est probablement ce que je retiens le plus de ce projet : **un contrôle
automatisé ne sert pas à prouver qu'on a raison, il sert à attraper les moments
où on a tort.** Y compris contre son auteur.

### Les décisions méthodologiques, c'est là que se joue l'analyse

Trois choix ont conditionné tout le reste :

**Le pas de temps est irrégulier** — décennal jusqu'en 2010, puis annuel.
Comparer « +140 000 abonnés sur 10 ans » à « +401 640 sur un an » n'a aucun sens.
Tout a été ramené en taux de croissance annuel moyen.

**Les 9 valeurs manquantes ne sont pas des données perdues.** Le PEPT n'existait
pas avant 2014. La valeur n'est pas inconnue : elle n'existe pas. J'ai imputé 0,
et j'ai gardé une colonne qui trace cette imputation. Interpoler aurait fabriqué
des abonnés à un programme qui n'existait pas.

**Concomitance n'est pas causalité.** Le PEPT est déployé en même temps que le
PRONER et d'importants investissements réseau. Je n'ai aucune contrefactuelle. Je
peux établir une comptabilité de la croissance, pas un effet causal — et je
préfère le dire que de le laisser croire.

### Ce que ça m'a demandé de construire

Une base SQLite modélisée, avec les règles métier déclarées en contraintes plutôt
que dispersées dans le code. Cinq requêtes SQL commentées, avec fonctions de
fenêtrage. Un rapport de qualité généré automatiquement. Huit visualisations. Un
tableau de bord interactif. Une intégration continue qui rejoue toute la chaîne à
chaque modification.

À plusieurs reprises, ça n'a pas marché du premier coup. C'est là que j'ai appris.

### La suite

Je ne suis pas analyste confirmé. Ce projet est une étape, pas une démonstration.

Ce que je veux faire ensuite : croiser ces données avec le découpage régional.
C'est la seule voie vers une vraie évaluation d'impact — comparer des zones à
intensité de déploiement différente, au lieu de constater une concomitance
nationale.

Le dépôt complet est en accès libre : code, requêtes SQL, tests, méthodologie et
limites assumées. Si vous y voyez une erreur de raisonnement ou une hypothèse
fragile, je suis très preneur — c'est exactement pour ça que je le publie.

Quelle donnée ouverte de votre pays mériterait ce type de regard ?

⚡ #DataAnalytics #Python #SQL #OpenData #CôteDIvoire #Énergie #DataVisualization

---

## 2. Post court, à publier avec le carrousel PDF

> Le carrousel `carrousel_linkedin_electrification_ci.pdf` (10 pages, 1080x1080)
> est à téléverser en tant que **document**. LinkedIn le transforme
> automatiquement en carrousel feuilletable.

13 592 abonnés à l'électricité en Côte d'Ivoire en 1960.
4 048 259 en 2023.

Ce n'est pourtant pas le chiffre le plus intéressant du jeu de données.

J'ai analysé les données ouvertes du Ministère des Mines, du Pétrole et de
l'Énergie. Le fichier fait 19 lignes et 366 octets. Trois choses en sont
ressorties.

𝟭. Le pays a ajouté plus d'abonnés en 10 ans qu'en 53 ans.
1960-2013 : +1,21 million (≈ 22 830/an). 2014-2023 : +2,82 millions
(≈ 282 466/an). Le taux de croissance annuel moyen passe de +5,0 % à +13,3 %.

𝟮. 63 % de cette croissance récente relève d'un seul dispositif.
Le PEPT (Programme Électricité Pour Tous) lève la barrière du coût de
branchement. Mais le segment classique progresse quand même de 78 % : le
programme s'ajoute à la dynamique, il ne la remplace pas.

𝟯. 4 millions d'abonnés ≈ 2 ménages sur 3.
Un abonné est un contrat, pas une personne. Rapportés aux ménages (RGPH, INS),
les 4 millions couvrent 68 % des foyers — contre 88 % de taux de couverture
réseau annoncés. Avoir le réseau devant chez soi n'est pas être abonné. Tout
l'écart est là.

Et une prédiction, en ne faisant varier que le rythme d'abonnement :
→ rythme record de 2023 maintenu → accès universel en 2031
→ moyenne de la décennie 2014-2023 → 2042

Onze ans d'écart. La question n'est pas de savoir si l'accès universel sera
atteint, mais à quelle cadence il est tenu.

Bonus : mes tests de non-régression ont attrapé une erreur dans ma propre
documentation — j'annonçais 14 valeurs manquantes, il y en a 9. C'est
exactement à ça qu'ils servent.

Quelle donnée ouverte de votre pays mériterait ce type de regard ?

#DataAnalytics #Python #SQL #OpenData #CôteDIvoire #Énergie #DataVisualization

---

## 3. Premier commentaire (à poster immédiatement après)

> Le dépôt complet — code Python, requêtes SQL commentées, 29 tests de qualité,
> méthodologie et limites assumées :
> https://github.com/asaphfelix03-beep/electrification-ci
>
> Le tableau de bord interactif :
> https://asaphfelix03-beep.github.io/electrification-ci/dashboard/

---

## 4. Variantes de première ligne (le hook)

**A — le contraste chiffré (celle du post ci-dessus)**
> 13 592 abonnés à l'électricité en Côte d'Ivoire en 1960. 4 048 259 en 2023.
> Ce n'est pourtant pas le chiffre le plus intéressant du jeu de données.

**B — la prédiction**
> Accès universel à l'électricité en Côte d'Ivoire : 2031 ou 2042 ?
> Onze ans d'écart, et une seule variable qui change.

**C — le paradoxe**
> 88 % du territoire ivoirien est couvert par le réseau électrique.
> Mais seulement 2 ménages sur 3 sont réellement abonnés. J'ai voulu comprendre l'écart.

**D — la contrainte technique**
> Un fichier de 19 lignes et 366 octets.
> Assez pour raconter 63 ans d'électrification d'un pays — à condition de poser les bonnes questions.

---

## 5. Conseils de publication

- **Ordre** : publier l'article (format long) d'abord, puis le post avec
  carrousel 2 à 3 jours plus tard en renvoyant vers l'article. Les deux formats
  ne touchent pas la même audience.
- **Les 3 premières lignes** sont seules visibles avant le « …voir plus » : le
  hook doit tenir dans cet espace.
- **Lien GitHub** : en premier commentaire, pas dans le post — les publications
  sans lien sortant sont mieux diffusées.
- **Moment** : mardi-jeudi, 7h-9h ou 12h-13h (heure d'Abidjan).
- Répondre aux commentaires dans la première heure améliore nettement la portée.
- **Ne pas republier le même projet une troisième fois.** Le découper :
  un post sur les requêtes SQL, un autre sur le choix d'imputation. Ce sont des
  sujets qui font réagir les data analysts.
