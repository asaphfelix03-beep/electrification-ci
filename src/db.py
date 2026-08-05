# -*- coding: utf-8 -*-
"""
Accès à la base analytique SQLite.

Un seul point d'entrée pour toutes les connexions du projet, afin que le
chemin de la base et les garanties de fonctionnement soient identiques
partout (scripts, tests, CI).

POWER() / LN() ne sont disponibles nativement que si SQLite a été compilé
avec SQLITE_ENABLE_MATH_FUNCTIONS. Ce n'est pas garanti sur toutes les
plateformes : on les réimplémente en Python si elles manquent, pour que
les requêtes du dossier sql/ tournent à l'identique partout.
"""

import math
import sqlite3
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DB = BASE / "data" / "electrification_ci.db"


def _math_natif(cnx: sqlite3.Connection) -> bool:
    try:
        cnx.execute("SELECT power(2.0, 0.5)").fetchone()
        return True
    except sqlite3.OperationalError:
        return False


def connexion(chemin: Path = DB) -> sqlite3.Connection:
    """Connexion SQLite avec clés étrangères actives et fonctions math garanties."""
    cnx = sqlite3.connect(chemin)
    cnx.row_factory = sqlite3.Row
    cnx.execute("PRAGMA foreign_keys = ON")
    if not _math_natif(cnx):
        cnx.create_function("power", 2, lambda a, b: a ** b)
        cnx.create_function("ln", 1, math.log)
    return cnx
