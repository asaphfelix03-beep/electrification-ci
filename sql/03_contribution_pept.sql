-- =====================================================================
-- 03 — Décomposition de la croissance depuis 2014
-- Question : quelle part de la croissance récente relève du PEPT ?
--
-- Piège évité : constater que le PEPT pèse 43 % du parc en 2023 ne dit
-- rien de son rôle dans la croissance. On décompose donc la VARIATION
-- 2014→2023, segment par segment, et on regarde si le segment classique
-- a ralenti (substitution) ou progressé (addition).
-- =====================================================================

WITH bornes AS (
    SELECT
        MAX(CASE WHEN annee = 2014 THEN abonnes_total     END) AS total_2014,
        MAX(CASE WHEN annee = 2023 THEN abonnes_total     END) AS total_2023,
        MAX(CASE WHEN annee = 2014 THEN abonnes_pept      END) AS pept_2014,
        MAX(CASE WHEN annee = 2023 THEN abonnes_pept      END) AS pept_2023,
        MAX(CASE WHEN annee = 2014 THEN abonnes_hors_pept END) AS hors_2014,
        MAX(CASE WHEN annee = 2023 THEN abonnes_hors_pept END) AS hors_2023
    FROM abonnes
    WHERE annee IN (2014, 2023)
),
segments AS (
    SELECT 1 AS ordre, 'PEPT (Programme Électricité Pour Tous)' AS segment,
           pept_2014 AS abonnes_2014, pept_2023 AS abonnes_2023,
           pept_2023 - pept_2014 AS variation,
           total_2023 - total_2014 AS variation_totale
    FROM bornes
    UNION ALL
    SELECT 2, 'Hors PEPT (abonnement classique)',
           hors_2014, hors_2023, hors_2023 - hors_2014, total_2023 - total_2014
    FROM bornes
    UNION ALL
    SELECT 3, 'TOTAL',
           total_2014, total_2023, total_2023 - total_2014, total_2023 - total_2014
    FROM bornes
)

SELECT
    segment,
    abonnes_2014,
    abonnes_2023,
    variation                                          AS abonnes_gagnes,
    ROUND(100.0 * variation / abonnes_2014, 1)         AS croissance_pct,
    ROUND(100.0 * variation / variation_totale, 1)     AS part_de_la_croissance_totale_pct,
    ROUND((POWER(1.0 * abonnes_2023 / abonnes_2014, 1.0 / 9) - 1) * 100, 2) AS tcam_2014_2023_pct
FROM segments
ORDER BY ordre;
