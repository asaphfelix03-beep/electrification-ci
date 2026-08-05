# -*- coding: utf-8 -*-
"""
Tests de qualité des données et de non-régression des indicateurs.

Un chiffre publié sur LinkedIn ou dans un rapport doit rester vérifiable.
Ces tests échouent si une modification du code déplace un indicateur clé :
c'est le garde-fou qui distingue une analyse d'un fichier de calcul.

Exécution : pytest -v
"""

import sqlite3

import pytest

ANNEE_PEPT = 2014


# --------------------------------------------------------------------- #
# 1. Contrat de la donnée source
# --------------------------------------------------------------------- #
class TestDonneesSources:

    def test_dimensions_attendues(self, donnees_brutes):
        assert donnees_brutes.shape == (19, 3)

    def test_colonnes_attendues(self, donnees_brutes):
        assert list(donnees_brutes.columns) == [
            "Année", "Nombre d'abonnés total", "Nombre d'abonnés PEPT"]

    def test_aucune_annee_dupliquee(self, donnees_brutes):
        assert donnees_brutes["Année"].is_unique

    def test_serie_triee(self, donnees_brutes):
        assert donnees_brutes["Année"].is_monotonic_increasing

    def test_parc_strictement_croissant(self, donnees_brutes):
        # Un parc d'abonnés est un stock cumulé : une baisse signalerait
        # une rupture de méthode de comptage, pas une réalité de terrain.
        assert (donnees_brutes["Nombre d'abonnés total"].diff().dropna() > 0).all()

    def test_valeurs_manquantes_pept_toutes_anterieures_au_lancement(self, donnees_brutes):
        manquantes = donnees_brutes[donnees_brutes["Nombre d'abonnés PEPT"].isna()]
        assert len(manquantes) == 9
        assert (manquantes["Année"] < ANNEE_PEPT).all()


# --------------------------------------------------------------------- #
# 2. Intégrité imposée par la base
# --------------------------------------------------------------------- #
class TestContraintesBase:

    def test_pept_superieur_au_total_est_rejete(self, base_vierge):
        with pytest.raises(sqlite3.IntegrityError):
            base_vierge.execute(
                "INSERT INTO abonnes VALUES (1999, 100, 200, 1, -100)")

    def test_abonne_pept_avant_2014_est_rejete(self, base_vierge):
        with pytest.raises(sqlite3.IntegrityError):
            base_vierge.execute(
                "INSERT INTO abonnes VALUES (2000, 100, 10, 0, 90)")

    def test_decomposition_incoherente_est_rejetee(self, base_vierge):
        # hors_pept doit valoir exactement total - pept.
        with pytest.raises(sqlite3.IntegrityError):
            base_vierge.execute(
                "INSERT INTO abonnes VALUES (2005, 1000, 200, 1, 999)")

    def test_annee_dupliquee_est_rejetee(self, base_vierge):
        base_vierge.execute("INSERT INTO abonnes VALUES (2001, 1000, 0, 0, 1000)")
        with pytest.raises(sqlite3.IntegrityError):
            base_vierge.execute("INSERT INTO abonnes VALUES (2001, 2000, 0, 0, 2000)")

    def test_taille_menage_aberrante_est_rejetee(self, base_vierge):
        with pytest.raises(sqlite3.IntegrityError):
            base_vierge.execute(
                "INSERT INTO demographie VALUES (2023, 31165650, NULL, 42.0, 'estime', 'test')")


# --------------------------------------------------------------------- #
# 3. Base chargée : cohérence des vues
# --------------------------------------------------------------------- #
class TestBaseChargee:

    def test_dix_neuf_lignes_chargees(self, cnx):
        assert cnx.execute("SELECT COUNT(*) FROM abonnes").fetchone()[0] == 19

    def test_decomposition_exacte_sur_toutes_les_lignes(self, cnx):
        ecarts = cnx.execute(
            "SELECT COUNT(*) FROM abonnes "
            "WHERE abonnes_pept + abonnes_hors_pept <> abonnes_total").fetchone()[0]
        assert ecarts == 0

    def test_vue_evolution_couvre_toute_la_serie(self, cnx):
        assert cnx.execute("SELECT COUNT(*) FROM v_evolution_annuelle").fetchone()[0] == 19

    def test_penetration_2023_coherente(self, cnx):
        taux = cnx.execute(
            "SELECT taux_penetration_pct FROM v_penetration_menages "
            "WHERE annee = 2023").fetchone()[0]
        assert 60 <= taux <= 75, "Le taux de pénétration 2023 sort de l'intervalle plausible"

    def test_penetration_inferieure_a_100(self, cnx):
        maxi = cnx.execute(
            "SELECT MAX(taux_penetration_pct) FROM v_penetration_menages").fetchone()[0]
        assert maxi < 100, "Plus d'abonnements que de ménages : dénominateur à revoir"


# --------------------------------------------------------------------- #
# 4. Non-régression des indicateurs publiés
# --------------------------------------------------------------------- #
class TestIndicateursPublies:
    """Chaque valeur ci-dessous est citée dans le README, le post LinkedIn
    ou le carrousel. Si le code change et qu'un de ces chiffres bouge, le
    test échoue avant que la publication ne devienne fausse."""

    def test_abonnes_2023(self, cnx):
        assert cnx.execute(
            "SELECT abonnes_total FROM abonnes WHERE annee = 2023").fetchone()[0] == 4_048_259

    def test_abonnes_1960(self, cnx):
        assert cnx.execute(
            "SELECT abonnes_total FROM abonnes WHERE annee = 1960").fetchone()[0] == 13_592

    def test_tcam_2014_2023_vaut_13_3_pct(self, cnx):
        tcam = cnx.execute("""
            SELECT ROUND((POWER(1.0 * f.abonnes_total / d.abonnes_total, 1.0 / 9) - 1) * 100, 2)
            FROM abonnes d JOIN abonnes f ON d.annee = 2014 AND f.annee = 2023
        """).fetchone()[0]
        assert tcam == pytest.approx(13.30, abs=0.01)

    def test_contribution_pept_a_la_croissance_63_pct(self, cnx):
        part = cnx.execute("""
            WITH b AS (
                SELECT MAX(CASE WHEN annee = 2014 THEN abonnes_total END) AS t14,
                       MAX(CASE WHEN annee = 2023 THEN abonnes_total END) AS t23,
                       MAX(CASE WHEN annee = 2014 THEN abonnes_pept  END) AS p14,
                       MAX(CASE WHEN annee = 2023 THEN abonnes_pept  END) AS p23
                FROM abonnes
            )
            SELECT ROUND(100.0 * (p23 - p14) / (t23 - t14), 1) FROM b
        """).fetchone()[0]
        assert part == pytest.approx(62.9, abs=0.1)

    def test_segment_hors_pept_progresse_aussi(self, cnx):
        """Point central de l'analyse : le PEPT s'ajoute à une dynamique de
        fond, il ne s'y substitue pas. Si ce test tombe, la conclusion tombe."""
        croissance = cnx.execute("""
            WITH b AS (
                SELECT MAX(CASE WHEN annee = 2014 THEN abonnes_hors_pept END) AS h14,
                       MAX(CASE WHEN annee = 2023 THEN abonnes_hors_pept END) AS h23
                FROM abonnes
            )
            SELECT ROUND(100.0 * (h23 - h14) / h14, 1) FROM b
        """).fetchone()[0]
        assert croissance == pytest.approx(78.2, abs=0.1)
        assert croissance > 0

    def test_part_pept_du_parc_2023(self, cnx):
        part = cnx.execute(
            "SELECT ROUND(100.0 * abonnes_pept / abonnes_total, 1) "
            "FROM abonnes WHERE annee = 2023").fetchone()[0]
        assert part == pytest.approx(42.9, abs=0.1)

    def test_rythme_2023_record_de_la_serie(self, cnx):
        """2023 doit rester l'année record en nouveaux abonnements : la
        projection 2030 du README repose entièrement sur ce rythme."""
        ligne = cnx.execute("""
            SELECT annee, abonnes_ajoutes_par_an FROM v_evolution_annuelle
            WHERE annee >= 2011 ORDER BY abonnes_ajoutes_par_an DESC LIMIT 1
        """).fetchone()
        assert ligne["annee"] == 2023
        assert ligne["abonnes_ajoutes_par_an"] == 401_640


# --------------------------------------------------------------------- #
# 5. Trajectoires d'accès universel
# --------------------------------------------------------------------- #
class TestScenariosAccesUniversel:
    """La projection est le seul résultat tourné vers l'avenir : ses propriétés
    structurelles doivent tenir, sinon la conclusion publiée est fausse."""

    def test_trois_trajectoires(self, scenarios):
        assert len(scenarios) == 3
        assert list(scenarios.columns) == [
            "scenario", "rythme_par_an", "couverture_2030_pct", "annee_acces_universel"]

    def test_un_rythme_plus_fort_avance_la_date(self, scenarios):
        """Propriété monotone : plus le rythme est élevé, plus l'accès universel
        est proche. Si ce test tombe, le calcul est faux, pas la donnée."""
        trie = scenarios.sort_values("rythme_par_an", ascending=False)
        assert trie["annee_acces_universel"].is_monotonic_increasing
        assert trie["couverture_2030_pct"].is_monotonic_decreasing

    def test_dates_publiees(self, scenarios):
        s = scenarios.set_index("scenario")["annee_acces_universel"]
        assert s["Rythme record de 2023 maintenu"] == 2031
        assert s["Moyenne de la décennie 2014-2023"] == 2042

    def test_ecart_de_onze_ans(self, scenarios):
        """Le chiffre qui porte la conclusion du post LinkedIn."""
        ecart = (scenarios["annee_acces_universel"].max()
                 - scenarios["annee_acces_universel"].min())
        assert ecart == 11

    def test_rythmes_coherents_avec_la_serie(self, scenarios, cnx):
        """Le rythme du scénario « record » doit être celui réellement observé
        en 2023, pas une valeur saisie à la main."""
        record = cnx.execute(
            "SELECT abonnes_ajoutes_par_an FROM v_evolution_annuelle "
            "WHERE annee = 2023").fetchone()[0]
        s = scenarios.set_index("scenario")["rythme_par_an"]
        assert s["Rythme record de 2023 maintenu"] == record


# --------------------------------------------------------------------- #
# 6. Cohérence Python / SQL
# --------------------------------------------------------------------- #
def test_python_et_sql_donnent_le_meme_tcam(cnx):
    """Les figures sont produites par pandas, les tableaux par SQL.
    Les deux chaînes doivent converger — sinon un chiffre du dépôt est faux."""
    from analyse_abonnes_ci import charger, enrichir, tcam

    pandas_ = enrichir(charger()).set_index("annee")
    sql_ = {r["annee"]: r["tcam_pct"] for r in cnx.execute(
        "SELECT annee, tcam_pct FROM v_evolution_annuelle WHERE annee >= 2011")}

    for annee, valeur_sql in sql_.items():
        assert pandas_.loc[annee, "tcam_pct"] == pytest.approx(valeur_sql, abs=0.01), \
            f"Divergence Python/SQL sur le TCAM {annee}"

    assert tcam(1_000, 2_000, 1) == pytest.approx(100.0)
