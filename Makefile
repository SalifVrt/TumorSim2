ifeq ($(OS),Windows_NT)
    EXE_EXT := .exe
else
    EXE_EXT :=
endif

PROJ ?= spheroDvp

run:
	python studio/bin/studio.py -e projects/$(PROJ)/$(PROJ)$(EXE_EXT) -c projects/$(PROJ)/config/PhysiCell_settings.xml

test:
	echo "Lancement de la suite de tests..."
	python -m pytest tests/
