# Rapport: Modèle de Simulation Actuel - Sphéroïde Tumoral Multicellulaire

**Auteur:** Nicolas RUSSO  
**Date:** 29 mars 2026  
**Projet:** PIDR - Étude in silico de l'évolution d'un sphéroïde tumoral multicellulaire  
**Logiciel:** PhysiCell (v1.13+)

---

## Table des matières

- [Rapport: Modèle de Simulation Actuel - Sphéroïde Tumoral Multicellulaire](#rapport-modèle-de-simulation-actuel---sphéroïde-tumoral-multicellulaire)
  - [Table des matières](#table-des-matières)
  - [1. Explication du modèle utilisé](#1-explication-du-modèle-utilisé)
    - [1.1 Introduction](#11-introduction)
    - [1.1 Système Étudié](#11-système-étudié)
    - [2.2 Processus Cellulaires Modélisés](#22-processus-cellulaires-modélisés)
      - [Cycle Cellulaire](#cycle-cellulaire)
      - [Mort Cellulaire](#mort-cellulaire)
      - [Transport des Nutriments](#transport-des-nutriments)
  - [2. Configuration PhysiCell Actuelle](#2-configuration-physicell-actuelle)
    - [2.1 Paramètres de Domaine](#21-paramètres-de-domaine)
    - [2.2 Paramètres Temporels](#22-paramètres-temporels)
    - [2.3 Substrats Simulés](#23-substrats-simulés)
      - [A. Oxygène (O₂)](#a-oxygène-o)
      - [B. Glucose (C₆H₁₂O₆)](#b-glucose-cho)
    - [2.4 Définition des Types Cellulaires](#24-définition-des-types-cellulaires)
      - [Type Unique: "cancer cell"](#type-unique-cancer-cell)
  - [3. Configuration des Conditions Initiales](#3-configuration-des-conditions-initiales)
    - [3.1 Population de Cellules Initiales](#31-population-de-cellules-initiales)
  - [4. Analyses de Sensibilité](#4-analyses-de-sensibilité)
    - [4.1 Méthodologie](#41-méthodologie)
    - [4.2 Attributs choisis](#42-attributs-choisis)
    - [4.3 Résultats](#43-résultats)
    - [4.4 Conclusions Préliminaires](#44-conclusions-préliminaires)
      - [Quel paramètre a le plus d'impact ?](#quel-paramètre-a-le-plus-dimpact-)
      - [Stabilité des résultats](#stabilité-des-résultats)
  - [5. Pistes d'amélioration](#5-pistes-damélioration)
  - [Références](#références)


---

## 1. Explication du modèle utilisé

### 1.1 Introduction

Le modèle utilisé est issu des fichiers template de Physicell, dont le nom est "cancer_biorobots". Il a été adapté pour retirer les "biorobots", qui sont des cellules biologiques qui s'attaquent au sphéroïde. Le but était uniquement de juger la croissance du sphéroide. Le nom qui lui a été donné est "spheroDvp".

### 1.1 Système Étudié

**Type de cellules cancéreuses :** U87;  
**Substrats simulés:** Oxygène et Glucose;
**Domaine spatial:** Domaine 1D de 1000 × 1000 µm.

### 2.2 Processus Cellulaires Modélisés

#### Cycle Cellulaire
- **Modèle simplifié:** Code 5 "live" (vivant, division, apoptose et mort)
- **Comportement:** Croissance continue tant que cellule viable

#### Mort Cellulaire
- **Apoptose:** 
  - Taux : **5.31667e-05 1/min**
  - Le taux basal d'apoptose (5.31667e-05 1/min) provient des valeurs de référence par défaut de PhysiCell (Ghaffarizadeh et al. 2018), calibrées pour des cellules cancéreuses génériques. Ce paramètre donne une durée moyenne de vie apoptotique de 313 heures (13 jours). Il n'est pas U87-spécifique.

#### Transport des Nutriments
- **Oxygène:** Diffuse depuis les frontières, consommé par cellules (uptake: 10 1/min)
- **Glucose:** Diffuse depuis les frontières, **PAS CONSOMMÉ** (uptake: 0.0 1/min)

---

## 2. Configuration PhysiCell Actuelle

### 2.1 Paramètres de Domaine

| Paramètre | Valeur | Unité | Justification |
|-----------|--------|-------|---------------|
| **Domaine X** | [-500, 500] | µm | Permet croissance 3D du sphéroïde |
| **Domaine Y** | [-500, 500] | µm | Domaine carré |
| **Domaine Z** | [-10, 10] | µm | Pseudo-3D (épaisseur) |
| **Résolution (dx)** | 20 | µm | Équilibre entre précision et temps calcul |
| **Type** | 2D | - | Visualisation en 2D |

### 2.2 Paramètres Temporels

| Paramètre | Valeur | Unité | Justification |
|-----------|--------|-------|---|
| **Temps maximum** | Variable (1440-7560) | min | En fonction du test, les valeurs dépendent. Idéalelent cela devrait être sur 10 jours, donc 1440*10h |
| **dt_diffusion** | 0.01 | min | Pas temporel pour la diffusion |
| **dt_mechanics** | 0.1 | min | Calcul des forces cellulaires |
| **dt_phenotype** | 6 | min | Mise à jour du phénotype cellulaire |

### 2.3 Substrats Simulés

#### A. Oxygène (O₂)

**Rôle biologique:** Essentiel pour la respiration des cellules cancéreuses

| Paramètre | Valeur | Unité |
|-----------|--------|-------|
| **Coefficient de diffusion** | 100000 | µm²/min |
| **Taux de dégradation** | 0.1 | 1/min |
| **Condition initiale** | 38 | mmHg |
| **Condition de Dirichlet** | 38 | mmHg (aux frontières) |
| **ID** | 0 | - |

**Interprétation:** L'oxygène est présent en grande quantité et se dégrade lentement. Cela fait que toutes les cellules peuvent s'en procurer.

#### B. Glucose (C₆H₁₂O₆)

**Rôle biologique:** Source d'énergie primaire via glycolyse et respiration

| Paramètre | Valeur | Unité |
|-----------|--------|--------|
| **Coefficient de diffusion** | 100000 | µm²/min |
| **Taux de dégradation** | 0.1 | 1/min |
| **Condition initiale** | 600 | unités |
| **Condition de Dirichlet** | 600 | unités (aux frontières) |
| **ID** | 1 | - |

**Interprétation:** Glucose en grande quantité par ses valeurs. De plus, les cellules ne consomment pas de glucose, ce qui fait que cela ajoute de l'optimisation, car c'est comme s'il y avait assez de glucose pour tout le monde.

### 2.4 Définition des Types Cellulaires

#### Type Unique: "cancer cell"

**Propriétés Générales:**
- Diamètre: 12 µm (d'après [Cytion](https://www.cytion.com/fr/A-propos-de-Cytion/Carrefour-de-connaissances/Apercu-des-lignees-cellulaires/Lignee-cellulaire-U87MG-Recherche-sur-le-glioblastome-a-l-aide-de-la-lignee-cellulaire-U87MG-et-son-impact-sur-les-etudes-sur-le-cancer-du-cerveau/))

**Consommation/Sécrétion:**

| Substrate | Secretion Rate | Uptake Rate | Justification |
|-----------|---|---|---|
| **Oxygène** | 0 | 10 1/min | Valeur donnée par Physicell |
| **Glucose** | 0 | **0.0 1/min** | Glucose IGNORÉ actuellement (simplification) |

**Mort (apoptose):**
- Taux basal: 5.31667e-05 1/min
- Modulation: La valeur actuelle est une valeur de référence dans Physicell. Après des calculs, cela représente une durée de vie de la cellule de ~314h30, soit 13 jours. Il n'a pas été trouvé de justification dans les papiers, et aucun document concret n'a donné de durée de vie stable pour les U87 sur lesquelles nous avons pu nous appuyer. Cette valeur avait l'air cohérehte cependant d'après Physicell.

**Mort subite (Nécrose):**
- La valeur est à 0. La raison est que cela requiert des conditions extrèmes de simulation et que les cellules sont dans un lieu sans manque d'oxygène ou de glucose et sans changement de température ou autre. Donc la nécrose n'a pas été jugée importante.

---

## 3. Configuration des Conditions Initiales

### 3.1 Population de Cellules Initiales

**Fichier:** `config/cells.csv`

```csv
0,0,0,0
```

- 1 cellule au centre (0, 0, 0)
- Type: cancer cell U87 (ID=0)

---

## 4. Analyses de Sensibilité

### 4.1 Méthodologie

L'un des principaux buts du projet était de juger la sensibilité des différents paramètres appliqués à la simulation, que ce soit sur les cellules ou sur l'environnement (mais surtout sur les cellules). Cela nous permet par la suite d'établir des conclusions plus ou moins grandes sur l'impact des attributs. Cependant, cela ne prend pas en compte les liens, car un changement d'attribut peut se répercuter sur un autre.

**Processus :** Pour effectuer la simulation, nous avons :
- Cherché les atttributs à faire varier;
- Appliqué des variations
  - Selon leurs valeurs de base provenant du template Physicell;
  - Selon un facteur multiplicateur (x0.5, x0.8, x1, x1.1, x1.5).
- Collecté les données et affiché les données dans un graphe
  - Axe des X : Temps de simulation
  - Axe des Y : Nombre de cellules

### 4.2 Attributs choisis

Les attributs choisis ont été :
- Agressivité (Onco Mean)
- Hétérogénéité (Onco SD)
- Rayon Initial
- Adhésion (Force)
- Adhésion (Distance)
- Répulsion (Pression)
- Consommation Oxygène
- Vitesse Cycle Base
- Taux de Mort

### 4.3 Résultats

Note : La simulation a été faite uniquement sur 2 jours (faute de performances)

- Agressivité (Onco Mean)
  - Plus grande est l'agressivité, plus rapide est l'augmentation des cellules. Nous avons une différence nette.
- Hétérogénéité (Onco SD)
  - Sur 2 jours, aucun changement tangible n'a été vu en changeant sa valeur. Peut-être qu'il faudrait la changer encore plus, ou peut-être que les changements pourraient se voir à partir de plus de 2 jours.
- Rayon Initial
  - Le rayon initial est important, car plus il est grand, plus cela signifie qu'i y a des cellules. Et plus il y a de cellules, plus le sphéroïde grandit vite.
- Adhésion (Force)
  - Sur deux jours nous ne voyons pas de nette différence. Une valeur plus basse a l'air de faire augmenter le nombre de cellules plus vite, mais cela n'est pas cohérent avec le reste des autres simulations. Cela doit sûrement dépendre des conditions initiales et du facteur aléatoire de la simulation.
- Adhésion (Distance)
  - Plus l'adhésion-distance est basse, plus le sphéroïde grandit vite.
- Répulsion (Pression)
  - Plus la pression est grande, plus le sphéroïde grandit vite.
- Consommation Oxygène
  - Nous voyons que la consommation change nettement la façon dont le sphéroïde grandit, même en seulement 2 jours. Si la consommation d'oxygène est réduite de moitié, le sphéroïde grandit très vite. Puis s'il augmente, nous voyons une certaine baisse, mais moins nette.
- Vitesse Cycle Base
  - Plus la vitesse de cycle est élevée, plus le sphéroïde grandit vite.
- Taux de Mort
  - Sur 2 jours le résultat n'est pas assez convaincant, mais nous voyons assez bien que si le taux de mort est réduit, nous avons plus de cellules, car leur apoptose dure plus longtemps.

Ces résultats montrent des tendances, et au vu du développement des cellules cancéreuses (quasi exponentiel), nous pouvons imaginer que les valeurs qui changent nettement l'apparence de la courbe en seulement un jour ont un impact non-négligeable sur 10 jours.

### 4.4 Conclusions Préliminaires

#### Quel paramètre a le plus d'impact ?

D'après les 9 paramètres choisis, voici leur classement en fonction de leur sensibilité. Les premiers étant ceux qui changent le plus le cours de la simulation : 
- Consommation Oxygène
- Vitesse Cycle Base
- Agressivité (Onco Mean)
- Rayon Initial
- Taux de Mort
- Répulsion (Pression)
- Adhésion (Distance)
- Adhésion (Force)
- Hétérogénéité (Onco SD)

#### Stabilité des résultats

Ces résultats sont soumis à l'aléatoire, ce qui signifie que plusieurs simulations peuvent donner des résultats différents dans les détails. Cependant, les tendances trouvées devraient être conservées d'une simulation à une autre.

---

## 5. Pistes d'amélioration 

- **Activer Glucose** - Vu que nous sommes partis sur un univers avec du glucose à volonté, nous avons mis la valeur de consommation de glucose à 0. La modifier pourrait changer le cours de la courbe;
- **Activer Nécrose** - Dans le cas où il y a un manque d'oxygène au centre du sphéroïde;
- Mesurer le **rayon du sphéroïde** au lieu du nombre de cellules;

## Références

- PhysiCell: Ghaffarizadeh et al., *PLoS Comput. Biol.* 14(2): e1005991 (2018)
- Cellules U87: [Lien Cytion](https://www.cytion.com/fr/A-propos-de-Cytion/Carrefour-de-connaissances/Apercu-des-lignees-cellulaires/Lignee-cellulaire-U87MG-Recherche-sur-le-glioblastome-a-l-aide-de-la-lignee-cellulaire-U87MG-et-son-impact-sur-les-etudes-sur-le-cancer-du-cerveau/)