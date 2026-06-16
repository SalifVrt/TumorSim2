# Journal de Bord de PIDR / RUSSO Nicolas - VÉRET Salif


## Utilisation du Journal de Bord
Ce journal a pour but de répertorier de manière concise les points d'avancement sur le projet, afin de mieux se coordonner dans le groupe et de suivre 
de manière régulière l'avancement de chacun. Il est préférable qu'il soit rempli le plus fréquemment possible, et chaque entrée ne nécessite pas beaucoup de détails.

Le format d'une entrée est le suivant:

#### Entrée n
**Date / Auteur:**

**Objectif:**

**Résultat:**

**Conclusion:**


## Journal de Bord

#### Entrée 1
**Date / Auteur:** 01/03/2026 / Salif

**Objectif:** Rapatrier la dernière version de Physicell et tester la compatibilité avec le code d'Aymeric.

**Résultat:** Branche `physicell-latest` créée, mais l'architecture différente de la nouvelle version entraîne des conflits.

**Conclusion:** Il sera préférable de créer un groupe sur le Gitlab, avec 2 dépôts: le projet d'Aymeric et le projet "adapté" avec la dernière version de Physicell


#### Entrée 2
**Date / Auteur:** 04/03/2026 / Salif

**Objectif:** Créer le groupe et les dépôts git puis récupérer les fichiers intéressants du projet d'Aymeric.

**Résultat:** Nous n'avons pas les droits nécessaires pour créer des dépôts/groupes, mais la structure est organisée en local.
 
**Conclusion:** Nous allons envoyer un mail à Rémi Pannequin demain matin pour avoir les droits nécessaires, puis organiser les dépôts.

#### Entrée 3
**Date / Auteur:** 04/03/2026 / Salif

**Objectif:** Défricher l'article Cell et déterminer les éléments importants pour comprendre la modélisation.

**Résulat:** Vue globale de l'article (et des sections maths), il faudra entrer dans le détail en s'intéressant particulièrement aux sections "Star Methods" et "Supplementary Material"

**Conclusion:** Il faudra creuser dans les 2 sections énoncées ci-dessus, à commencer par le solveur BioFVM.

#### Entrée 4
**Date / Auteur:** 05/03/2026 / Salif

**Objectif:** Créer le groupe et le nouveau dépôt git à configurer proprement avec la dernière version de Physicell.

**Résultat:** Groupe et dépôt avec structure de base créé.

**Conclusion:** L'architecture du projet commence à être plus propre, il faut à présent inclure le code d'Aymeric, l'adapter et travailler dessus.
En termes de documentation, il faut compléter le Makefile, organiser un wiki et éventuellement voir pour les licences.
*Ne pas hésiter à contacter M. Pannequin en cas de soucis avec git.*

#### Entrée 5
**Date / Auteur:** 11/03/2026 / Nicolas

**Objectif:** Setup le nouveau repository avec les fichiers importants

**Résultat:** Projet fonctionnel, exécutable depuis un makefile et un README documenté.

**Conclusion:** Le projet est désormais une bonne base pour créer des nouveaux projets au besoin, changer des variables et optimiser le code du développement des cellules cancéreuses.

#### Entrée 6
**Date / Auteur:** 11/03/2026 / Nicolas

**Objectif:** Ajouter un projet de développement de cellules cancéreuses avec l'oxygène et le glucose

**Résultat:** Projet fonctionnel dans le répertoire spheroDev.

**Conclusion:** Il est désormais possible d'avoir un projet que l'on lance et modifie via le fichier XML ou via l'interface Studio.