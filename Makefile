ARGS ?= 

all: run

ifeq ($(OS),Windows_NT)
    EXE_EXT := .exe
	VENV_PYTHON = .venv\Scripts\python.exe
	VENV_PIP = .venv\Scripts\pip.exe
	SHELL := powershell.exe
    .SHELLFLAGS := -NoProfile -Command
	HAS_CUDA := $(shell powershell -NoProfile -Command \
        "if ((Get-PnpDevice -Class Display | Where-Object { $$_.FriendlyName -match 'NVIDIA' -and $$_.Status -eq 'OK' }) -and (Get-Command nvidia-smi -ErrorAction SilentlyContinue)) { 'yes' } else { '' }")
	LAUNCH_RUN = $(VENV_PYTHON) main.py $(ARGS)
	RM := cmd /c rmdir /S /Q

install:
	@echo "Creating virtual environment..."
	python -m venv .venv
	@echo "Updating pip..."
	$(VENV_PYTHON) -m pip install --upgrade pip
	@echo "Installing dependencies..."
	$(VENV_PIP) install -r requirements.txt -v
	@$$hw = @(Get-PnpDevice -Class Display | Where-Object { $$_.FriendlyName -match 'NVIDIA' -and $$_.Status -eq 'OK' }); $$smi = (Get-Command nvidia-smi -ErrorAction SilentlyContinue) -or (Test-Path ($$env:windir + '\sysnative\nvidia-smi.exe')) -or (Test-Path ($$env:windir + '\System32\nvidia-smi.exe')); if ($$hw.Count -gt 0) { if ($$smi) { Write-Host 'Nvidia GPU detected ! Installing CUDA packages...'; & '$(VENV_PIP)' install -r requirements-cuda.txt -v --force-reinstall torch; } else { Write-Host 'WARNING : Nvidia GPU detected, but (nvidia-smi) drivers are not installed on the device. Install it for GPU acceleration. CUDA step ignored.' -ForegroundColor Yellow; } } else { Write-Host 'No Nvidia GPU detected. CUDA step ignored.'; }
	
else
    EXE_EXT :=
	VENV_PYTHON = .venv/bin/python
	VENV_PIP = .venv/bin/pip
    HAS_CUDA := $(shell command -v nvidia-smi > /dev/null 2>&1 && lspci 2>/dev/null | grep -i 'nvidia' && echo 'yes' || true)
	LAUNCH_RUN = $(VENV_PYTHON) main.py $(ARGS)
	RM := rm -rf

install:
	@echo "Creating virtual environment..."
	python -m venv .venv
	@echo "Updating pip..."
	$(VENV_PYTHON) -m pip install --upgrade pip
	@echo "Installing dependencies..."
	$(VENV_PIP) install -r requirements.txt -v
	@if [ -n "$(HAS_CUDA)" ]; then \
		echo "👉 Nvidia GPU detected ! Installing CUDA packages..."; \
		$(VENV_PIP) install -r requirements-cuda.txt -v; \
	else \
		echo "ℹ️ No Nvidia GPU detected. CUDA step ignored."; \
	fi
	@echo ""
	@echo "===================================================="
	@echo "Intall finished successfully !"
	@echo "===================================================="

endif


run:
	@echo "Starting wrapper for project $(PROJ)..."
	$(LAUNCH_RUN)

test:
	@echo "Starting test suite..."
	$(VENV_PYTHON) -m pytest tests/ --junitxml=out/test-results.xml

bench:
	@echo "Starting benchmark..."
	$(VENV_PYTHON) -m tests.benchmark -c "$(CONFIG)"

clean:
	$(RM) .venv