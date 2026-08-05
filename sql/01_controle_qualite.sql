-- =====================================================================
-- 01 — Contrôle qualité de la table de faits
-- Question : puis-je faire confiance à ces 19 lignes ?
--
-- Chaque contrôle renvoie une valeur attendue, une valeur observée et un
-- statut. Un seul « ÉCHEC » invalide l'analyse en aval.
-- =====================================================================

WITH controles AS (

    SELECT 1 AS n,
           'Volumétrie : nombre d''observations'            AS controle,
           '19'                                             AS attendu,
           CAST(COUNT(*) AS TEXT)                           AS observe,
           CASE WHEN COUNT(*) = 19 THEN 'OK' ELSE 'ÉCHEC' END AS statut
    FROM abonnes

    UNION ALL
    SELECT 2,
           'Couverture temporelle',
           '1960-2023',
           MIN(annee) || '-' || MAX(annee),
           CASE WHEN MIN(annee) = 1960 AND MAX(annee) = 2023 THEN 'OK' ELSE 'ÉCHEC' END
    FROM abonnes

    UNION ALL
    SELECT 3,
           'Unicité de la clé (année)',
           '0 doublon',
           CAST(COUNT(*) - COUNT(DISTINCT annee) AS TEXT) || ' doublon(s)',
           CASE WHEN COUNT(*) = COUNT(DISTINCT annee) THEN 'OK' ELSE 'ÉCHEC' END
    FROM abonnes

    UNION ALL
    -- Un parc d'abonnés est un stock cumulé : il ne peut pas décroître.
    -- Une baisse signalerait une rupture de méthode de comptage.
    SELECT 4,
           'Monotonie : le parc d''abonnés ne décroît jamais',
           '0 année en baisse',
           CAST(SUM(baisse) AS TEXT) || ' année(s) en baisse',
           CASE WHEN SUM(baisse) = 0 THEN 'OK' ELSE 'ÉCHEC' END
    FROM (
        SELECT CASE WHEN abonnes_total < LAG(abonnes_total) OVER (ORDER BY annee)
                    THEN 1 ELSE 0 END AS baisse
        FROM abonnes
    )

    UNION ALL
    -- Le PEPT est un sous-ensemble des abonnés, pas un parc parallèle.
    SELECT 5,
           'Cohérence : abonnés PEPT <= abonnés totaux',
           '0 violation',
           CAST(COUNT(*) AS TEXT) || ' violation(s)',
           CASE WHEN COUNT(*) = 0 THEN 'OK' ELSE 'ÉCHEC' END
    FROM abonnes WHERE abonnes_pept > abonnes_total

    UNION ALL
    -- Contrôle de l'imputation : les 0 imputés avant 2014 traduisent une
    -- absence structurelle (programme inexistant), pas une donnée perdue.
    SELECT 6,
           'Imputation : aucun abonné PEPT avant le lancement (2014)',
           '0 anomalie',
           CAST(COUNT(*) AS TEXT) || ' anomalie(s)',
           CASE WHEN COUNT(*) = 0 THEN 'OK' ELSE 'ÉCHEC' END
    FROM abonnes WHERE annee < 2014 AND abonnes_pept > 0

    UNION ALL
    SELECT 7,
           'Complétude : aucune valeur nulle sur le total',
           '0 valeur nulle',
           CAST(COUNT(*) AS TEXT) || ' valeur(s) nulle(s)',
           CASE WHEN COUNT(*) = 0 THEN 'OK' ELSE 'ÉCHEC' END
    FROM abonnes WHERE abonnes_total IS NULL

    UNION ALL
    -- Le pas de temps n'est PAS régulier : c'est un constat documenté,
    -- pas un défaut. Il interdit de comparer des écarts bruts.
    SELECT 8,
           'Régularité du pas de temps (constat, non bloquant)',
           'pas irrégulier assumé',
           CAST(COUNT(DISTINCT pas) AS TEXT) || ' pas distincts : '
             || GROUP_CONCAT(DISTINCT pas) || ' an(s)',
           'INFO'
    FROM (
        SELECT annee - LAG(annee) OVER (ORDER BY annee) AS pas
        FROM abonnes
    ) WHERE pas IS NOT NULL
)

SELECT n AS "#", controle, attendu, observe, statut
FROM controles
ORDER BY n;
