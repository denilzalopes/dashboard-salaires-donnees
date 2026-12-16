# Tableau de bord des salaires dans les métiers de la donnée

Application Streamlit pour explorer des salaires annuels (en USD) dans les métiers de la donnée : filtres, indicateurs, graphiques interactifs et tableau détaillé.

## Origine du projet

Ce projet part d'un exercice de la formation Alura (Imersão Dados), qui fournit le jeu de données et une première version du tableau de bord. Je l'ai ensuite repris et modifié. Les données ne sont pas les miennes et je ne les ai pas collectées.

Modifications apportées par rapport à la version de la formation :

- correction d'un bug qui faisait planter l'application quand les filtres ne renvoyaient aucune ligne ;
- passage de tout le code et de l'interface en français (noms de variables, commentaires, libellés des données) ;
- ajout de la médiane et du nombre d'observations (les salaires sont très asymétriques, la moyenne seule est trompeuse) ;
- classements et carte limités aux groupes qui ont un effectif minimum réglable, pour ne pas comparer des médianes calculées sur quelques lignes ;
- avertissement quand le filtrage laisse moins de 30 observations ;
- option pour supprimer les lignes strictement identiques ;
- graphique de comparaison des salaires médians par séniorité et mode de travail ;
- chargement des données mis en cache, avec message d'erreur clair si le fichier est indisponible.

## Lancer l'application

```bash
pip install -r requirements.txt
streamlit run app.py
```

Les données sont téléchargées au démarrage depuis le dépôt GitHub public de la formation. Une connexion internet est donc nécessaire.

## Données

Fichier : `dados-imersao-final.csv` (133 339 lignes, 12 colonnes, années 2020 à 2025). Une ligne correspond à un salaire déclaré pour un poste.

| Colonne d'origine | Nom dans le code | Description |
|---|---|---|
| `ano` | `annee` | Année du salaire |
| `senioridade` | `seniorite` | Junior, Confirmé (`pleno`), Senior, Direction (`executivo`) |
| `contrato` | `contrat` | Temps plein, temps partiel, contractuel, freelance |
| `cargo` | `poste` | Intitulé du poste (en anglais) |
| `salario` | `salaire_local` | Salaire annuel en devise locale |
| `moeda` | `devise` | Devise du salaire local |
| `usd` | `salaire_usd` | Salaire annuel converti en USD |
| `residencia` | `residence` | Pays de résidence du salarié (code ISO à 2 lettres) |
| `remoto` | `mode_travail` | Présentiel, hybride ou télétravail |
| `empresa` | `pays_entreprise` | Pays de l'entreprise (code ISO à 2 lettres) |
| `tamanho_empresa` | `taille_entreprise` | Petite, moyenne ou grande |
| `residencia_iso3` | `residence_iso3` | Pays de résidence (code ISO à 3 lettres, utilisé pour la carte) |

## Limites à garder en tête

- **Concentration géographique** : environ 90 % des observations concernent des résidents des États-Unis. Les comparaisons entre pays reposent sur de petits effectifs, d'où le seuil d'effectif minimum.
- **Lignes identiques** : un peu plus de la moitié des lignes répètent à l'identique une ligne déjà présente. Sans identifiant, il est impossible de savoir s'il s'agit de doublons ou de postes distincts. Par défaut, les lignes sont conservées ; la case de la barre latérale permet de mesurer l'effet de ce choix (la médiane passe d'environ 146 000 $ à 139 000 $).
- **Années récentes dominantes** : plus de 90 % des lignes datent de 2024 et 2025. Les années 2020 à 2022 comptent très peu d'observations.
- **Analyse descriptive uniquement** : les écarts affichés (par exemple entre télétravail et présentiel) ne contrôlent ni le pays, ni l'entreprise, ni les compétences. Ils ne permettent aucune conclusion causale.
- **Origine des données non vérifiée** : je ne connais pas la méthode de collecte du jeu de données ni sa représentativité.

## Pistes d'amélioration

- Modèle de régression du log du salaire sur le mode de travail, la séniorité, l'année et le pays, pour isoler l'effet du télétravail.
- Tests automatiques du chargement et du filtrage des données.
