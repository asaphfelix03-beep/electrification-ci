-- =====================================================================
-- 04 — Taux de pénétration et écart réseau / abonnement
-- Question : que représentent 4 millions d'abonnés rapportés au pays ?
--
-- Un abonné est un CONTRAT, pas une personne. Le dénominateur pertinent
-- est le ménage. L'écart entre le taux de couverture réseau annoncé et
-- le taux de pénétration mesuré est l'indicateur le plus parlant du
-- dossier : avoir le réseau devant chez soi n'est pas être abonné.
--
-- Taux de couverture réseau : communications publiques du Ministère des
-- Mines, du Pétrole et de l'Énergie (33 % en 2011, 88 % en 2023).
-- =====================================================================

-- Seules les valeurs publiquement documentées sont renseignées ; les
-- autres années restent NULL plutôt que d'être interpolées.
WITH couverture_reseau_annoncee(annee, taux_couverture_pct) AS (
    VALUES (2023, 88.0)
)

SELECT
    v.annee,
    v.population,
    v.menages,
    v.methode_menages                                     AS denominateur,
    v.abonnes_total                                       AS abonnes,
    v.taux_penetration_pct                                AS penetration_menages_pct,
    c.taux_couverture_pct                                 AS couverture_reseau_annoncee_pct,
    ROUND(c.taux_couverture_pct - v.taux_penetration_pct, 1) AS ecart_points,
    -- Ménages qui ont le réseau à proximité mais ne sont pas abonnés.
    CAST(ROUND(v.menages * (c.taux_couverture_pct - v.taux_penetration_pct) / 100.0)
         AS INTEGER)                                      AS menages_couverts_non_abonnes,
    ROUND(1.0 * v.population / v.abonnes_total, 1)        AS habitants_par_abonnement
FROM v_penetration_menages v
LEFT JOIN couverture_reseau_annoncee c USING (annee)
ORDER BY v.annee;
