-- =====================================================================
-- 00_schema.sql — Modèle de données (SQLite)
-- Exécuté par : python src/build_database.py
--
-- Les contraintes CHECK ne sont pas décoratives : elles font échouer le
-- chargement si une règle métier est violée (PEPT > total, série non
-- cohérente...). La qualité est vérifiée par la base, pas par confiance.
-- =====================================================================

DROP VIEW  IF EXISTS v_penetration_menages;
DROP VIEW  IF EXISTS v_evolution_annuelle;
DROP TABLE IF EXISTS abonnes;
DROP TABLE IF EXISTS demographie;

-- ---------------------------------------------------------------------
-- Table de faits : abonnés à l'électricité, 1 ligne = 1 année observée
-- ---------------------------------------------------------------------
CREATE TABLE abonnes (
    annee              INTEGER PRIMARY KEY
                       CHECK (annee BETWEEN 1960 AND 2100),
    abonnes_total      INTEGER NOT NULL CHECK (abonnes_total > 0),
    abonnes_pept       INTEGER NOT NULL DEFAULT 0 CHECK (abonnes_pept >= 0),
    pept_existe        INTEGER NOT NULL CHECK (pept_existe IN (0, 1)),
    abonnes_hors_pept  INTEGER NOT NULL CHECK (abonnes_hors_pept > 0),

    -- Un abonné PEPT est un abonné : le sous-ensemble ne peut excéder le tout.
    CHECK (abonnes_pept <= abonnes_total),
    -- Cohérence de la décomposition.
    CHECK (abonnes_hors_pept = abonnes_total - abonnes_pept),
    -- Avant 2014 le programme n'existe pas : aucun abonné PEPT possible.
    CHECK (pept_existe = 1 OR abonnes_pept = 0)
);

-- ---------------------------------------------------------------------
-- Table de référence : dénominateur démographique
-- Un chiffre d'abonnés sans dénominateur n'est pas un indicateur.
-- ---------------------------------------------------------------------
CREATE TABLE demographie (
    annee             INTEGER PRIMARY KEY,
    population        INTEGER NOT NULL CHECK (population > 0),
    menages_recenses  INTEGER CHECK (menages_recenses IS NULL OR menages_recenses > 0),
    taille_menage     REAL    NOT NULL CHECK (taille_menage BETWEEN 1 AND 15),
    nature            TEXT    NOT NULL CHECK (nature IN ('recense', 'estime')),
    source            TEXT    NOT NULL
);

-- ---------------------------------------------------------------------
-- Vue 1 : évolution annuelle
-- Le pas de temps est irrégulier (décennal jusqu'en 2010, puis annuel).
-- LAG() récupère l'observation précédente ; tout est ensuite ramené à
-- une base annuelle, sans quoi les écarts ne sont pas comparables.
-- ---------------------------------------------------------------------
CREATE VIEW v_evolution_annuelle AS
WITH base AS (
    SELECT
        annee,
        abonnes_total,
        abonnes_pept,
        abonnes_hors_pept,
        pept_existe,
        LAG(annee)         OVER (ORDER BY annee) AS annee_precedente,
        LAG(abonnes_total) OVER (ORDER BY annee) AS total_precedent
    FROM abonnes
)
SELECT
    annee,
    abonnes_total,
    abonnes_pept,
    abonnes_hors_pept,
    annee - annee_precedente                                   AS pas_annees,
    abonnes_total - total_precedent                            AS abonnes_ajoutes,
    CAST(ROUND(1.0 * (abonnes_total - total_precedent)
               / (annee - annee_precedente)) AS INTEGER)       AS abonnes_ajoutes_par_an,
    ROUND((POWER(1.0 * abonnes_total / total_precedent,
                 1.0 / (annee - annee_precedente)) - 1) * 100, 2) AS tcam_pct,
    CASE WHEN pept_existe = 1
         THEN ROUND(100.0 * abonnes_pept / abonnes_total, 2)
    END                                                        AS part_pept_pct,
    ROUND(100.0 * abonnes_total
          / (SELECT abonnes_total FROM abonnes WHERE annee = 1960), 0) AS indice_base_1960
FROM base
ORDER BY annee;

-- ---------------------------------------------------------------------
-- Vue 2 : taux de pénétration
-- Un abonné est un contrat, pas une personne : le bon dénominateur est
-- le ménage. On trace explicitement s'il est recensé ou estimé.
-- ---------------------------------------------------------------------
CREATE VIEW v_penetration_menages AS
SELECT
    d.annee,
    a.abonnes_total,
    d.population,
    COALESCE(d.menages_recenses,
             CAST(ROUND(d.population / d.taille_menage) AS INTEGER)) AS menages,
    CASE WHEN d.menages_recenses IS NOT NULL
         THEN 'recensé (RGPH)'
         ELSE 'estimé (population / ' || d.taille_menage || ' pers. par ménage)'
    END                                                              AS methode_menages,
    ROUND(100.0 * a.abonnes_total
          / COALESCE(d.menages_recenses, d.population / d.taille_menage), 1)
                                                                     AS taux_penetration_pct,
    d.nature,
    d.source
FROM demographie d
JOIN abonnes a USING (annee)
ORDER BY d.annee;
