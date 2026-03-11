PROJ ?= spheroDvp

run:
	python studio/bin/studio.py -e projects/$(PROJ)/$(PROJ) -c projects/$(PROJ)/config/PhysiCell_settings.xml