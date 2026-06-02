"""Wrapper facade for Physicell optimisations"""

import os
import subprocess


class PhysicellWrapper:
    def __init__(self, config_file: str):
        self.config_file = config_file

    def optimise_and_run(self):
        print("Bienvenue dans le wrapper Physicell !")
        print("Lancement de Physicell...")
        print("fichier de configuration choisi :", self.config_file)

