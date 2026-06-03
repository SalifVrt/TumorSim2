PROJ ?= spheroDvp

all: run

ifeq ($(OS),Windows_NT)
    EXE_EXT := .exe
	VENV_PYTHON = .venv\Scripts\python.exe
	VENV_PIP = .venv\Scripts\pip.exe
	SHELL := powershell.exe
    .SHELLFLAGS := -NoProfile -Command
	HAS_CUDA := $(shell powershell -NoProfile -Command \
        "if ((Get-PnpDevice -Class Display | Where-Object { $$_.FriendlyName -match 'NVIDIA' -and $$_.Status -eq 'OK' }) -and (Get-Command nvidia-smi -ErrorAction SilentlyContinue)) { 'yes' } else { '' }")
	LAUNCH_RUN = $(VENV_PYTHON) studio\bin\studio.py -e projects\$(PROJ)\$(PROJ)$(EXE_EXT) -c projects\$(PROJ)\config\PhysiCell_settings.xml
	RM := cmd /c rmdir /S /Q

install:
	@echo "Création de l'environnement virtuel..."
	python -m venv .venv
	@echo "Mise à jour de pip..."
	$(VENV_PYTHON) -m pip install --upgrade pip
	@echo "Installation des dépendances..."
	$(VENV_PIP) install -r requirements.txt -v
	@$$hw = @(Get-PnpDevice -Class Display | Where-Object { $$_.FriendlyName -match 'NVIDIA' -and $$_.Status -eq 'OK' }); $$smi = (Get-Command nvidia-smi -ErrorAction SilentlyContinue) -or (Test-Path ($$env:windir + '\sysnative\nvidia-smi.exe')) -or (Test-Path ($$env:windir + '\System32\nvidia-smi.exe')); if ($$hw.Count -gt 0) { if ($$smi) { Write-Host 'GPU Nvidia et pilotes detectes ! Installation des packages CUDA...'; & '$(VENV_PIP)' install -r requirements-cuda.txt -v --force-reinstall torch; } else { Write-Host 'ATTENTION : GPU Nvidia detecte, mais les pilotes (nvidia-smi) sont introuvables. Installez-les pour l''acceleration GPU. Etape CUDA ignoree.' -ForegroundColor Yellow; } } else { Write-Host 'Aucun GPU Nvidia detecte. Etape CUDA ignoree.'; }
	
else
    EXE_EXT :=
	VENV_PYTHON = .venv/bin/python
	VENV_PIP = .venv/bin/pip
    HAS_CUDA := $(shell command -v nvidia-smi > /dev/null 2>&1 && lspci 2>/dev/null | grep -i 'nvidia' && echo 'yes' || true)
	LAUNCH_RUN = $(VENV_PYTHON) studio/bin/studio.py -e projects/$(PROJ)/$(PROJ)$(EXE_EXT) -c projects/$(PROJ)/config/PhysiCell_settings.xml
	RM := rm -rf

install:
	@echo "Création de l'environnement virtuel..."
	python -m venv .venv
	@echo "Mise à jour de pip..."
	$(VENV_PYTHON) -m pip install --upgrade pip
	@echo "Installation des dépendances..."
	$(VENV_PIP) install -r requirements.txt -v
	@if [ -n "$(HAS_CUDA)" ]; then \
		echo "👉 GPU Nvidia détecté ! Installation des packages CUDA..."; \
		$(VENV_PIP) install -r requirements-cuda.txt -v; \
	else \
		echo "ℹ️ Aucun GPU Nvidia détecté. Étape CUDA ignorée."; \
	fi
	@echo ""
	@echo "===================================================="
	@echo "Installation terminée avec succès !"
	@echo "===================================================="

endif


run:
	@echo "Lancement de PhysiCell Studio pour le projet $(PROJ)..."
	$(LAUNCH_RUN)

test:
	@echo "Lancement de la suite de tests..."
	$(VENV_PYTHON) -m pytest tests/


clean:
	$(RM) .venv