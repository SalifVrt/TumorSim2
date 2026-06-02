# TumorSim2

# Introduction
Ce projet a pour but de simuler le comportement d'un sphéroïde tumoral multicellulaire, en s'appuyant sur l'outil Physicell.

# Prérequis

- Python
- Git
- Make

# Installation

Pour clôner le repo, il faut effectuer un git clone avec un argument supplémentaire pour clôner le submodule Physicell :

```
git clone --recurse-submodules <lien>
```

Lorsque le dépôt est clôné, lancez un script Python pour installer la version Studio de Physicell :
```
python3 PhysiCell/beta/get_studio.py
```

Puis, créez un venv :
```
python3 -m venv venv
```

Puis, lancez la commande :
```
source venv/bin/activate
```
Cette commande permet d'entrer dans l'environnement du projet. Il est requis de lancer cette commande à chaque arrivée dans le projet.

Puis, une fois dans le venv, lancez la commande :
```
pip install -r requirements.txt
```

Suite à cela tout est prêt ! Vous pouvez commencer à travailler sur le projet et lancer la version Studio de Physicell via cette commande :
```
make run
```

# Contributeurs
**Encadrants du projet :** BAU Laetitia, THOMASSIN Magalie, DJERMOUNE El-Hadi

**Étudiants en charge du projet :** JEANNOT Morgane, RUSSO Nicolas, VÉRET Salif
