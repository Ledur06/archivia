# ArchivIA

[![Démo vérifiée](https://github.com/Ledur06/archivia/actions/workflows/ci.yml/badge.svg)](https://github.com/Ledur06/archivia/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Hors ligne](https://img.shields.io/badge/fonctionne-hors%20ligne-success)

**Transformer un fonds d'archives papier en données exploitables.**

Les convertisseurs PDF vers Excel supposent des documents propres. Les archives réelles ne le sont pas : pages posées de travers, encre pâle, photocopies de photocopies, tableaux qui se poursuivent sur quinze pages. ArchivIA est conçu pour ce cas-là.

En entrée, un PDF natif ou scanné. En sortie, un classeur Excel où chaque ligne garde sa page d'origine, avec un contrôle qualité qui signale les zones incertaines au lieu de faire semblant d'être sûr.

![Quinze pages scannées deviennent un seul tableau Excel, avec la page source de chaque ligne et la liste des pages à vérifier](docs/avant_apres.png)

## La démo

Un registre de courrier fictif : 300 lignes sur 15 pages, imprimées, inclinées, bruitées. La page 11 est volontairement presque effacée.

| Fichier | Contenu |
|---|---|
| [`demo/registre_scanne.pdf`](demo/registre_scanne.pdf) | Le document d'entrée : des images, aucun texte |
| [`demo/registre_extrait.xlsx`](demo/registre_extrait.xlsx) | Le classeur produit par ArchivIA, sans retouche |
| [`demo/verite_terrain.csv`](demo/verite_terrain.csv) | Ce qui est réellement écrit sur chaque page |
| [`demo/generer_registre.py`](demo/generer_registre.py) | Le script qui a fabriqué ce faux registre |

Résultat, comparé case par case à la vérité :

- **un seul tableau** reconstitué à partir des 14 pages lisibles, en-têtes répétés supprimés ;
- **280 lignes sur 280** retrouvées sur ces pages, chacune avec sa bonne page d'origine ;
- **1 399 cases exactes sur 1 400** ; la seule erreur (`112-500` au lieu de `112 500`) est signalée ;
- **page 11** : déclarée à peine lisible et à rescanner. Aucune ligne de tableau inventée ; le texte brut, très abîmé, est gardé dans une feuille à part.

Ces chiffres valent pour ce document fabriqué, plus régulier qu'une vraie photocopie ancienne. Ils montrent le comportement de l'outil, pas un taux garanti sur toute archive.

Pour les vérifier soi-même :

```bash
pip install pytest openpyxl
pytest -v
```

La CI relance ces contrôles à chaque modification du dépôt.

## Ce qui distingue ArchivIA

- **Tableaux longs** : un tableau étalé sur quinze pages redevient un tableau continu, même si une page est illisible au milieu.
- **Traçabilité** : chaque ligne exportée porte sa page source. Pour une administration, pouvoir remonter au papier compte autant que le résultat.
- **Aveu d'incertitude** : pages illisibles et cases douteuses sont listées dans la feuille `Controle_qualite`, avec quoi faire.
- **Détection de grille par traitement d'image** sur les scans, là où regrouper les mots selon leur position échoue.
- **Hors ligne** : par défaut, aucun document ne quitte l'ordinateur. Un mode en ligne existe, il faut l'activer soi-même.

## D'où vient le projet

En stage, la structuration d'archives se faisait encore à la main. ArchivIA a été conçu à partir de documents administratifs réels rencontrés en stage, dont aucun n'est diffusé avec le projet.

## État du projet

L'outil fonctionne en ligne de commande : traitement par lot, reprise d'une extraction, export Excel et JSON. Des documents de plus de 200 pages ont été traités. Il n'a pas encore d'interface web.

Limites connues : l'écriture manuscrite n'est pas prise en charge, et sur un scan très abîmé, deux colonnes voisines peuvent être fusionnées.

**Le moteur n'est pas dans ce dépôt.** Il est développé dans un dépôt privé, avec ses propres tests automatisés. Pour une démonstration, un essai sur vos documents ou un partenariat : hsameledoux@gmail.com.

## Auteur

Henri Ledoux Junior SAME DIKONGUE, Yaoundé. [Profil GitHub](https://github.com/Ledur06)

Tous droits réservés, voir [LICENSE](LICENSE).
