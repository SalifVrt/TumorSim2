ifeq ($(OS),Windows_NT)
    EXE_EXT := .exe
	VENV_PYTHON = .venv\Scripts\python.exe
	VENV_PIP = .venv\Scripts\pip.exe
	SHELL := powershell.exe
    .SHELLFLAGS := -NoProfile -Command
else
    EXE_EXT :=
	VENV_PYTHON = .venv/bin/python
	VENV_PIP = .venv/bin/pip
endif

PROJ ?= spheroDvp

all: run

install:
	@echo "Création de l'environnement virtuel..."
	python -m venv .venv
	@echo "Mise à jour de pip..."
	$(VENV_PYTHON) -m pip install --upgrade pip
	@echo "Installation des dépendances..."
	$(VENV_PIP) install -r requirements.txt
	@echo ""
	@echo "===================================================="
	@echo "Installation terminée avec succès !"
	@echo "Pour lancer les tests, tapez : make test"
	@echo "===================================================="

run:
	python studio/bin/studio.py -e projects/$(PROJ)/$(PROJ)$(EXE_EXT) -c projects/$(PROJ)/config/PhysiCell_settings.xml

test:
	@echo "Lancement de la suite de tests..."
	$(VENV_PYTHON) -m pytest tests/

clean:
	$(RM) .venv