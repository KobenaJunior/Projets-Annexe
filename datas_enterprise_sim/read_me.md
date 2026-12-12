# Objectif: creer un simulateur de données d’entreprise (clients, produits, employés, ventes)
<!-- adapter les informations à vos données réelles -->

Fichiers « réels » produit en sortie au formats CSV

|fichiers|entête|
_____________________________________________________________________
|clients  | nom;ville;type            (type = B2B ou B2C, facultatif)
|produits | nom;prix;categorie        (categorie facultative)
|employes | nom;departement;poste;salaire

## Installation

- Seul python est réquis, aucune dépendance externe utilisé
- python 3.8+

## Exemples :
  python sim.py                                  # démo par défaut
  python sim.py --pays CI --secteur agro --ca 250000000 --masse-salariale 12000000
  python sim.py --reel-clients mes_clients.csv --reel-produits mes_produits.csv
  python sim.py --profil profil.json --formats csv json sqlite
  python sim.py --exemple-profil                 # crée un profil.json à adapter

## Evolution:
- Adapté le code à generer des données relative à differentes autres institution: Ecole, Administration...etc

