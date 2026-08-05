# -*- coding: utf-8 -*-
"""Fixtures partagées : accès au code source et à la base analytique."""

import sqlite3
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / "src"))

from db import DB, connexion  # noqa: E402


@pytest.fixture(scope="session")
def base_projet() -> Path:
    return BASE


@pytest.fixture(scope="session")
def donnees_brutes() -> pd.DataFrame:
    return pd.read_csv(BASE / "data" / "raw" / "abonnes_electricite_ci_1960_2023.csv")


@pytest.fixture(scope="session")
def scenarios() -> pd.DataFrame:
    """Trajectoires d'accès universel produites par analyse_abonnes_ci.py."""
    chemin = BASE / "data" / "processed" / "scenarios_acces_universel.csv"
    if not chemin.exists():
        subprocess.run([sys.executable, str(BASE / "src" / "analyse_abonnes_ci.py")],
                       check=True, capture_output=True)
    return pd.read_csv(chemin)


@pytest.fixture(scope="session")
def cnx(request) -> sqlite3.Connection:
    """Connexion à la base ; la construit si elle n'existe pas encore (utile en CI)."""
    if not DB.exists():
        subprocess.run([sys.executable, str(BASE / "src" / "build_database.py")],
                       check=True, capture_output=True)
    connexion_ = connexion()
    request.addfinalizer(connexion_.close)
    return connexion_


@pytest.fixture()
def base_vierge():
    """Base en mémoire, schéma seul : sert à tester les contraintes d'intégrité."""
    cnx = connexion(":memory:")
    cnx.executescript((BASE / "sql" / "00_schema.sql").read_text(encoding="utf-8"))
    yield cnx
    cnx.close()
