# Publication LinkedIn

## Post principal (à copier tel quel)

13 592 abonnés à l'électricité en Côte d'Ivoire en 1960.
4 048 259 en 2023.

Ce n'est pourtant pas le chiffre le plus intéressant du jeu de données.

J'ai analysé les données ouvertes du Ministère des Mines, du Pétrole et de l'Énergie sur data.gouv.ci. Le fichier fait 19 lignes et 366 octets. Trois choses en sont ressorties.

𝟭. Le pays a ajouté plus d'abonnés en 10 ans qu'en 53 ans.
1960-2013 : +1,21 million (≈ 22 800/an).
2014-2023 : +2,82 millions (≈ 282 500/an).
Le taux de croissance annuel moyen passe de +5,0 % à +13,3 %.

𝟮. 63 % de cette croissance récente relève d'un seul dispositif.
Sur les +2,73 millions d'abonnés gagnés depuis 2014, 1,72 million viennent du PEPT (Programme Électricité Pour Tous), qui lève la barrière du coût de branchement. Le segment classique progresse quand même de 78 % : le programme s'ajoute à la dynamique, il ne la remplace pas.

𝟯. 4 millions d'abonnés ≈ 2 ménages sur 3.
Un abonné est un contrat, pas une personne. Rapportés aux ménages (RGPH, INS), les 4 millions d'abonnés couvrent environ 68 % des foyers — à comparer aux 88 % de taux de couverture réseau annoncés pour 2023.
Avoir le réseau devant chez soi n'est pas être abonné. Tout l'écart est là.

Deux décisions méthodologiques ont conditionné le reste :
→ Le pas de temps est irrégulier (décennal jusqu'en 2010, puis annuel). Comparer des écarts bruts n'a aucun sens : j'ai raisonné en taux de croissance annuels moyens.
→ Les 9 valeurs manquantes du PEPT ne sont pas des données perdues. Le programme n'existait pas avant 2014. Interpoler aurait fabriqué de l'information qui n'existe pas.

Et une limite que les données imposent : concomitance n'est pas causalité. Le PEPT est déployé en même temps que le PRONER et d'importants investissements réseau. Je n'ai pas de contrefactuelle.

Bonus méthodologique : mes tests de non-régression ont attrapé une erreur dans ma propre documentation — j'annonçais 14 valeurs manquantes, il y en a 9. C'est exactement à ça qu'ils servent. Un chiffre publié doit rester vérifiable.

Le détail de la démarche, le code Python, les requêtes SQL et un tableau de bord interactif sont dans le dépôt (lien en commentaire).

Quelle donnée ouverte de votre pays mériterait ce type de regard ?

#DataAnalytics #Python #OpenData #CôteDIvoire #Énergie #DataVisualization #Pandas

---

## Variantes de première ligne (le hook)

**A — le contraste chiffré (recommandée, celle du post ci-dessus)**
> 13 592 abonnés à l'électricité en Côte d'Ivoire en 1960. 4 048 259 en 2023.
> Ce n'est pourtant pas le chiffre le plus intéressant du jeu de données.

**B — le paradoxe**
> 88 % du territoire ivoirien est couvert par le réseau électrique.
> Mais seulement 2 ménages sur 3 sont réellement abonnés. J'ai voulu comprendre l'écart.

**C — la contrainte technique**
> Un fichier de 19 lignes et 366 octets.
> Assez pour raconter 63 ans d'électrification d'un pays — à condition de poser les bonnes questions.

---

## Conseils de publication

- **Format** : téléverser `carrousel_linkedin_electrification_ci.pdf` en tant que document. LinkedIn le transforme automatiquement en carrousel feuilletable (8 pages, 1080x1080).
- **Les 3 premières lignes** sont seules visibles avant le « …voir plus » : le hook doit tenir dans cet espace.
- **Lien GitHub** : à placer en premier commentaire plutôt que dans le post, les publications sans lien sortant étant mieux diffusées. Commentaire suggéré :
  > Le dépôt complet — code Python, requêtes SQL commentées, tests de qualité et tableau de bord interactif : https://github.com/asaphfelix02-gif/electrification-ci
- **Moment** : mardi-jeudi, 7h-9h ou 12h-13h (heure d'Abidjan).
- Répondre aux commentaires dans la première heure améliore nettement la portée.
