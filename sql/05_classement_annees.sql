-- =====================================================================
-- 05 — Classement des années par nouveaux abonnements
-- Question : le rythme d'abonnement accélère-t-il encore, ou plafonne-t-il ?
--
-- Restreint à 2011-2023, seule sous-période à pas annuel : classer une
-- variation décennale à côté d'une variation annuelle n'aurait aucun sens.
-- Fonctions de fenêtrage : RANK() pour le classement, moyenne mobile 3 ans
-- pour lisser le bruit d'une année isolée.
-- =====================================================================

SELECT
    annee,
    abonnes_ajoutes_par_an                          AS nouveaux_abonnes,
    RANK() OVER (ORDER BY abonnes_ajoutes_par_an DESC) AS rang,
    tcam_pct                                        AS croissance_pct,
    part_pept_pct                                   AS part_pept_du_parc_pct,
    CAST(ROUND(AVG(abonnes_ajoutes_par_an) OVER (
             ORDER BY annee ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
         )) AS INTEGER)                             AS moyenne_mobile_3_ans,
    -- Part de l'année dans le total des nouveaux abonnements 2011-2023.
    ROUND(100.0 * abonnes_ajoutes_par_an
          / SUM(abonnes_ajoutes_par_an) OVER (), 1) AS part_du_cumul_pct
FROM v_evolution_annuelle
WHERE annee >= 2011
ORDER BY annee;
