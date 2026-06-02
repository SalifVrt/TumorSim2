ifeq ($(OS),Windows_NT)
    EXE_EXT := .exe
	VENV_PYTHON = .venv\Scripts\python.exe
	VENV_PIP = .venv\Scripts\pip.exe
	SHELL := powershell.exe
    .SHELLFLAGS := -NoProfile -Command

	HAS_CUDA := $(shell where.exe nvidia-smi 2>NUL)
	LAUNCH_RUN = $(VENV_PYTHON) studio\bin\studio.py -e projects\$(PROJ)\$(PROJ)$(EXE_EXT) -c projects\$(PROJ)\config\PhysiCell_settings.xml
	RM := cmd /c rmdir /S /Q
else
    EXE_EXT :=
	VENV_PYTHON = .venv/bin/python
	VENV_PIP = .venv/bin/pip

	HAS_CUDA := $(shell which nvidia-smi 2>/dev/null)
	LAUNCH_RUN = $(VENV_PYTHON) studio/bin/studio.py -e projects/$(PROJ)/$(PROJ)$(EXE_EXT) -c projects/$(PROJ)/config/PhysiCell_settings.xml
	RM := rm -rf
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

ifneq ($(HAS_CUDA),)
	@echo "👉 GPU Nvidia détecté ! Installation des packages CUDA..."
	$(VENV_PIP) install nvidia-cudnn-cu12==8.9.4.25

else
	@echo "ℹ️ Aucun GPU Nvidia détecté (ou pilotes absents). Étape CUDA ignorée."

endif
	@echo ""
	@echo "===================================================="
	@echo "Installation terminée avec succès !"
	@echo "Pour lancer les tests, tapez : make test"
	@echo "===================================================="


run:
	@echo "Lancement de PhysiCell Studio pour le projet $(PROJ)..."
	$(LAUNCH_RUN)
	python studio/bin/studio.py -e projects/$(PROJ)/$(PROJ)$(EXE_EXT) -c projects/$(PROJ)/config/PhysiCell_settings.xml


test:
	@echo "Lancement de la suite de tests..."
	$(VENV_PYTHON) -m pytest tests/


clean:
	$(RM) .venv