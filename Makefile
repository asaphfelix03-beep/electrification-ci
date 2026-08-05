# Chaîne de traitement complète — Électrification de la Côte d'Ivoire
# Usage : make all   (ou make <cible>)
# Sous Windows sans make : .\run_all.ps1

PYTHON ?= python

.PHONY: all install qualite base sql figures dashboard carrousel test clean

all: qualite base sql figures dashboard carrousel test  ## Chaîne complète

install:            ## Installer les dépendances
	$(PYTHON) -m pip install -r requirements.txt

qualite:            ## Profilage de la donnée source → outputs/rapport_qualite.md
	$(PYTHON) src/controle_qualite.py

base:               ## CSV bruts → base SQLite
	$(PYTHON) src/build_database.py

sql:                ## Requêtes analytiques → outputs/sql/*.csv + resultats_sql.md
	$(PYTHON) src/run_sql.py

figures:            ## Table analytique + 8 figures PNG + indicateurs JSON
	$(PYTHON) src/analyse_abonnes_ci.py

dashboard:          ## Tableau de bord HTML
	$(PYTHON) src/build_dashboard.py

carrousel:          ## Carrousel LinkedIn (PDF 1080x1080)
	$(PYTHON) src/carrousel_linkedin.py

test:               ## Tests qualité et non-régression
	$(PYTHON) -m pytest -q

clean:              ## Supprimer les sorties régénérables
	rm -f data/electrification_ci.db
	rm -rf outputs/sql
	rm -f outputs/*.md
	rm -rf .pytest_cache
