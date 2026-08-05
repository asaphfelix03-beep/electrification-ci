-- =====================================================================
-- 02 — Régimes de croissance par période
-- Question : la croissance est-elle régulière, ou y a-t-il des ruptures ?
--
-- Le pas de temps étant irrégulier, on compare des TCAM (taux de
-- croissance annuel moyen), seule mesure comparable entre une période
-- de 20 ans et une période de 4 ans :
--        TCAM = (fin / début) ^ (1 / nb_années) - 1
-- =====================================================================

WITH periodes(ordre, libelle, an_debut, an_fin) AS (
    VALUES
        (1, '1960-1980  équipement initial',     1960, 1980),
        (2, '1980-1990  ralentissement',         1980, 1990),
        (3, '1990-2010  croissance ralentie',    1990, 2010),
        (4, '2010-2014  avant le PEPT',          2010, 2014),
        (5, '2014-2023  réaccélération (PEPT)',  2014, 2023),
        (9, '1960-2023  ENSEMBLE DE LA PÉRIODE', 1960, 2023)
)

SELECT
    p.libelle                                            AS periode,
    p.an_fin - p.an_debut                                AS duree_ans,
    d.abonnes_total                                      AS abonnes_debut,
    f.abonnes_total                                      AS abonnes_fin,
    f.abonnes_total - d.abonnes_total                    AS abonnes_ajoutes,
    CAST(ROUND(1.0 * (f.abonnes_total - d.abonnes_total)
               / (p.an_fin - p.an_debut)) AS INTEGER)    AS abonnes_ajoutes_par_an,
    ROUND((POWER(1.0 * f.abonnes_total / d.abonnes_total,
                 1.0 / (p.an_fin - p.an_debut)) - 1) * 100, 2) AS tcam_pct,
    -- Nombre d'années pour doubler le parc à ce rythme (règle exacte,
    -- pas l'approximation « règle de 70 ») : ln(2) / ln(1 + tcam)
    ROUND(LN(2.0) / LN(1.0 * POWER(1.0 * f.abonnes_total / d.abonnes_total,
                                   1.0 / (p.an_fin - p.an_debut))), 1) AS annees_pour_doubler
FROM periodes p
JOIN abonnes d ON d.annee = p.an_debut
JOIN abonnes f ON f.annee = p.an_fin
ORDER BY p.ordre;
