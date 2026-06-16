# Guide Rapide : Paramétrage des Simulations PhysiCell (avec configuration XML)

Ce document explique comment utiliser et modifier le fichier `config/PhysiCell_settings.xml`. 
Ce fichier est le **tableau de bord** de la simulation : il permet de modifier la biologie et l'environnement **sans avoir à recompiler le code C++**.

---

## Configuration
1. Ouvrez le fichier `PhysiCell_settings.xml` avec un éditeur de texte.
2. Modifiez les valeurs souhaitées (voir sections ci-dessous).
3. Sauvegardez le fichier.
4. Lancez l'exécutable `./projet` : il lira vos nouvelles valeurs au démarrage.

---

## Structure du fichier XML



### 1. L'Espace et le Temps (`<domain>` et `<overall>`)
Définit la taille de la "boîte de Petri" et la durée de l'expérience.
* **`<dx>`, `<dy>`, `<dz>`** : Résolution de la grille spatiale (souvent 20 microns).
* **`<x_min>`, `<x_max>`, etc.** : Les limites de l'espace de simulation.
* **`<max_time>`** : Durée totale de la simulation (en minutes).

### 2. Le Microenvironnement (`<microenvironment_setup>`)
La "soupe chimique" dans laquelle baignent les cellules (oxygène, nutriments, médicaments).
* **`<variable>`** : Définit un nouveau substrat (ex: "oxygen").
* **`<diffusion_coefficient>`** : Vitesse de diffusion du substrat.
* **`<decay_rate>`** : Taux de dégradation naturelle du substrat.
* **`<initial_condition>`** : Concentration au début de la simulation.

### 3. Les Types Cellulaires (`<cell_definitions>`)
C'est ici que l'on crée nos "acteurs" (ex: cellules saines, tumorales, immunitaires). Pour chaque type, on définit son comportement :
* **`<phenotype>`** : Regroupe toutes les caractéristiques de la cellule.
  * **`<cycle>`** : Vitesse de division cellulaire.
  * **`<death>`** : Probabilité de mort (apoptose ou nécrose).
  * **`<motility>`** : Vitesse et type de déplacement (marche aléatoire, chimiotactisme).
  * **`<secretion>`** : Comment la cellule consomme ou sécrète les substrats du microenvironnement.

### 4. Vos Paramètres Sur-Mesure (`<user_parameters>`)
C'est la zone réservée à notre modèle mathématique spécifique. Le code C++ viendra lire ces valeurs.
* Exemple : `<taux_infection type="double">0.05</taux_infection>`
* *Note : Ne modifiez pas le nom de la balise (ex: `taux_infection`), uniquement la valeur chiffrée, sinon le C++ ne la trouvera plus*

---

## Points de vigilance
* **Respectez les unités :** Les unités standard de PhysiCell sont les **minutes** (temps) et les **microns** (espace).
* **Gare aux fautes de frappe :** Ne supprimez pas les chevrons `< >` ou les guillemets.
* **En cas de doute :** Repartez toujours d'une sauvegarde de l'ancien fichier XML.

## Compiler et Lancer la Simulation

Une fois que vous avez récupéré le projet sur votre machine (ou si vous avez modifié le code C++), vous devez le "compiler" pour mettre à jour l'exécutable. Si vous n'avez modifié que le fichier XML, la compilation n'est pas nécessaire, passez directement à l'étape 3.

### Les commandes à taper dans le terminal :

**1. Se placer dans le bon dossier :**
Ouvrez votre terminal et naviguez jusqu'au dossier racine du projet.

**2. Compiler le projet :**
Tapez simplement la commande suivante et appuyez sur Entrée :
```bash
make
```
*(Patientez un peu. Le système va lire le fichier `Makefile` et traduire le code. S'il n'y a pas d'erreur, un fichier exécutable va apparaître dans votre dossier).*

**3. Lancer la simulation :**
Pour démarrer l'expérience avec les paramètres de votre fichier XML, exécutez le programme généré :
```bash
./project
```
*(Note : selon la configuration de notre projet, l'exécutable pourrait s'appeler différemment, par exemple `./simulation`).*

**4. Nettoyer en cas de problème :**
Si la compilation échoue avec des erreurs étranges, ou si le projet a été mis à jour récemment, il est conseillé de faire un "grand ménage" avant de recompiler :
```bash
make clean
make
```
