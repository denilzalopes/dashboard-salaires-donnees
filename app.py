"""Tableau de bord interactif des salaires dans les métiers de la donnée.

Projet issu de la formation Alura (Imersão Dados), repris et corrigé :
interface et code en français, médianes et effectifs affichés, gestion des
cas limites (filtres vides, groupes trop petits, données indisponibles).
"""

import pandas as pd
import plotly.express as px
import streamlit as st

# --- Constantes ---
URL_DONNEES = (
    "https://raw.githubusercontent.com/vqrca/dashboard_salarios_dados/"
    "refs/heads/main/dados-imersao-final.csv"
)
EFFECTIF_MINIMUM_PAR_DEFAUT = 30
SEUIL_PRUDENCE = 30

# Noms de colonnes d'origine (portugais) -> noms utilisés dans le code (français)
COLONNES = {
    "ano": "annee",
    "senioridade": "seniorite",
    "contrato": "contrat",
    "cargo": "poste",
    "salario": "salaire_local",
    "moeda": "devise",
    "usd": "salaire_usd",
    "residencia": "residence",
    "remoto": "mode_travail",
    "empresa": "pays_entreprise",
    "tamanho_empresa": "taille_entreprise",
    "residencia_iso3": "residence_iso3",
}

# Valeurs d'origine -> libellés affichés
LIBELLES = {
    "seniorite": {
        "junior": "Junior",
        "pleno": "Confirmé",
        "senior": "Senior",
        "executivo": "Direction",
    },
    "contrat": {
        "integral": "Temps plein",
        "parcial": "Temps partiel",
        "contrato": "Contractuel",
        "freelancer": "Freelance",
    },
    "mode_travail": {
        "presencial": "Présentiel",
        "hibrido": "Hybride",
        "remoto": "Télétravail",
    },
    "taille_entreprise": {
        "pequena": "Petite",
        "media": "Moyenne",
        "grande": "Grande",
    },
}

# Ordre logique d'affichage (plutôt que l'ordre alphabétique)
ORDRE_SENIORITE = ["Junior", "Confirmé", "Senior", "Direction"]
ORDRE_TAILLE = ["Petite", "Moyenne", "Grande"]

# --- Configuration de la page ---
st.set_page_config(
    page_title="Salaires dans les métiers de la donnée",
    page_icon="📊",
    layout="wide",
)


# --- Fonctions utilitaires ---
def formater_nombre(valeur: float) -> str:
    """Formate un nombre à la française : 157 619."""
    return f"{valeur:,.0f}".replace(",", "\u00a0")


def formater_usd(valeur: float) -> str:
    return f"{formater_nombre(valeur)}\u00a0$"


@st.cache_data(show_spinner="Chargement des données...")
def charger_donnees(url: str) -> pd.DataFrame:
    """Charge le CSV, renomme les colonnes et traduit les libellés."""
    donnees = pd.read_csv(url).rename(columns=COLONNES)
    for colonne, correspondance in LIBELLES.items():
        donnees[colonne] = donnees[colonne].replace(correspondance)
    return donnees


def statistiques_par_groupe(donnees: pd.DataFrame, colonnes) -> pd.DataFrame:
    """Médiane du salaire et effectif pour chaque groupe."""
    return (
        donnees.groupby(colonnes)["salaire_usd"]
        .agg(mediane="median", effectif="size")
        .reset_index()
    )


def filtre_multiselect(titre: str, colonne: str, ordre=None) -> list:
    """Crée un filtre multiselect dans la barre latérale (tout coché par défaut)."""
    valeurs = df[colonne].dropna().unique().tolist()
    if ordre:
        valeurs = [v for v in ordre if v in valeurs] + sorted(
            v for v in valeurs if v not in ordre
        )
    else:
        valeurs = sorted(valeurs)
    return st.sidebar.multiselect(titre, valeurs, default=valeurs)


# --- Chargement des données ---
try:
    df = charger_donnees(URL_DONNEES)
except Exception as erreur:  # réseau indisponible, URL modifiée, fichier invalide
    st.error(f"Impossible de charger les données : {erreur}")
    st.stop()

# --- Barre latérale (filtres) ---
st.sidebar.header("🔍 Filtres")

supprimer_doublons = st.sidebar.checkbox(
    "Supprimer les lignes strictement identiques",
    value=False,
    help=(
        "Le jeu de données contient beaucoup de lignes identiques. Sans "
        "identifiant, on ne peut pas savoir s'il s'agit de doublons ou de "
        "postes distincts aux caractéristiques identiques."
    ),
)
if supprimer_doublons:
    df = df.drop_duplicates()

annees_selectionnees = filtre_multiselect("Année", "annee")
seniorites_selectionnees = filtre_multiselect("Séniorité", "seniorite", ORDRE_SENIORITE)
contrats_selectionnes = filtre_multiselect("Type de contrat", "contrat")
tailles_selectionnees = filtre_multiselect("Taille de l'entreprise", "taille_entreprise", ORDRE_TAILLE)

effectif_minimum = st.sidebar.slider(
    "Effectif minimum par groupe",
    min_value=1,
    max_value=200,
    value=EFFECTIF_MINIMUM_PAR_DEFAUT,
    help=(
        "Les groupes (poste, pays, etc.) qui ont moins d'observations que ce "
        "seuil sont masqués des graphiques : une médiane calculée sur "
        "quelques lignes n'est pas fiable."
    ),
)

# --- Filtrage du jeu de données ---
df_filtre = df[
    df["annee"].isin(annees_selectionnees)
    & df["seniorite"].isin(seniorites_selectionnees)
    & df["contrat"].isin(contrats_selectionnes)
    & df["taille_entreprise"].isin(tailles_selectionnees)
]

# --- Contenu principal ---
st.title("🎲 Tableau de bord des salaires dans les métiers de la donnée")
st.markdown(
    "Explorez les salaires des métiers de la donnée ces dernières années. "
    "Utilisez les filtres à gauche pour affiner l'analyse."
)

if df_filtre.empty:
    st.warning("Aucune donnée ne correspond aux filtres sélectionnés. Élargissez la sélection.")
    st.stop()

# --- Indicateurs principaux ---
st.subheader("Indicateurs généraux (salaire annuel en USD)")

total_observations = df_filtre.shape[0]
salaire_moyen = df_filtre["salaire_usd"].mean()
salaire_median = df_filtre["salaire_usd"].median()
salaire_maximum = df_filtre["salaire_usd"].max()
poste_le_plus_frequent = df_filtre["poste"].mode()[0]

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Salaire moyen", formater_usd(salaire_moyen))
col2.metric("Salaire médian", formater_usd(salaire_median))
col3.metric("Salaire maximum", formater_usd(salaire_maximum))
col4.metric("Observations", formater_nombre(total_observations))
col5.metric("Poste le plus fréquent", poste_le_plus_frequent)

if total_observations < SEUIL_PRUDENCE:
    st.warning(
        f"Seulement {total_observations} observations correspondent aux filtres : "
        "les résultats sont à interpréter avec prudence."
    )
else:
    st.caption(
        "Les salaires sont très inégalement répartis : la médiane est plus "
        "représentative que la moyenne."
    )

st.markdown("---")

# --- Graphiques ---
st.subheader("Graphiques")

col_graf1, col_graf2 = st.columns(2)

with col_graf1:
    postes = statistiques_par_groupe(df_filtre, "poste")
    postes = postes[postes["effectif"] >= effectif_minimum]
    if postes.empty:
        st.info(
            f"Aucun poste n'a au moins {effectif_minimum} observations avec ces filtres. "
            "Baissez l'effectif minimum ou élargissez les filtres."
        )
    else:
        top_postes = postes.nlargest(10, "mediane").sort_values("mediane", ascending=True)
        graphique_postes = px.bar(
            top_postes,
            x="mediane",
            y="poste",
            orientation="h",
            title=f"Top 10 des postes par salaire médian (au moins {effectif_minimum} observations)",
            labels={
                "mediane": "Salaire annuel médian (USD)",
                "poste": "",
                "effectif": "Observations",
            },
            hover_data={"effectif": True},
        )
        graphique_postes.update_layout(title_x=0.1, yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(graphique_postes, use_container_width=True)

with col_graf2:
    graphique_histogramme = px.histogram(
        df_filtre,
        x="salaire_usd",
        nbins=30,
        title="Distribution des salaires annuels",
        labels={"salaire_usd": "Salaire annuel (USD)"},
    )
    graphique_histogramme.add_vline(
        x=salaire_median,
        line_dash="dash",
        annotation_text="Médiane",
        annotation_position="top right",
    )
    graphique_histogramme.update_layout(title_x=0.1, yaxis_title="Nombre d'observations")
    st.plotly_chart(graphique_histogramme, use_container_width=True)

col_graf3, col_graf4 = st.columns(2)

with col_graf3:
    repartition_travail = df_filtre["mode_travail"].value_counts().reset_index()
    repartition_travail.columns = ["mode_travail", "quantite"]
    graphique_travail = px.pie(
        repartition_travail,
        names="mode_travail",
        values="quantite",
        title="Répartition des modes de travail",
        hole=0.5,
    )
    graphique_travail.update_traces(textinfo="percent+label")
    graphique_travail.update_layout(title_x=0.1)
    st.plotly_chart(graphique_travail, use_container_width=True)

with col_graf4:
    df_data_scientist = df_filtre[df_filtre["poste"] == "Data Scientist"]
    pays = statistiques_par_groupe(df_data_scientist, "residence_iso3")
    pays = pays[pays["effectif"] >= effectif_minimum]
    if pays.empty:
        st.info(
            f"Aucun pays n'a au moins {effectif_minimum} observations de Data Scientist "
            "avec ces filtres. Baissez l'effectif minimum ou élargissez les filtres."
        )
    else:
        graphique_pays = px.choropleth(
            pays,
            locations="residence_iso3",
            color="mediane",
            color_continuous_scale="RdYlGn",
            title=f"Salaire médian des Data Scientists par pays (au moins {effectif_minimum} observations)",
            labels={
                "mediane": "Salaire médian (USD)",
                "residence_iso3": "Pays",
                "effectif": "Observations",
            },
            hover_data={"effectif": True},
        )
        graphique_pays.update_layout(title_x=0.1)
        st.plotly_chart(graphique_pays, use_container_width=True)

# Comparaison à séniorité égale : le mode de travail seul ne dit pas tout,
# car la répartition des séniorités diffère selon les modes de travail.
st.subheader("Mode de travail et séniorité")
comparaison = statistiques_par_groupe(df_filtre, ["seniorite", "mode_travail"])
comparaison = comparaison[comparaison["effectif"] >= effectif_minimum]
if comparaison.empty:
    st.info(
        f"Aucune combinaison séniorité / mode de travail n'a au moins {effectif_minimum} "
        "observations avec ces filtres."
    )
else:
    graphique_comparaison = px.bar(
        comparaison,
        x="seniorite",
        y="mediane",
        color="mode_travail",
        barmode="group",
        category_orders={"seniorite": ORDRE_SENIORITE},
        title=f"Salaire médian par séniorité et mode de travail (au moins {effectif_minimum} observations)",
        labels={
            "seniorite": "Séniorité",
            "mediane": "Salaire annuel médian (USD)",
            "mode_travail": "Mode de travail",
            "effectif": "Observations",
        },
        hover_data={"effectif": True},
    )
    graphique_comparaison.update_layout(title_x=0.1)
    st.plotly_chart(graphique_comparaison, use_container_width=True)

# --- Tableau détaillé ---
st.subheader("Données détaillées")
st.dataframe(df_filtre, use_container_width=True)

# --- À propos des données ---
with st.expander("À propos des données et de leurs limites"):
    part_usa = (df["residence_iso3"] == "USA").mean()
    part_doublons = df.duplicated().mean()
    st.markdown(
        f"""
- **Source** : jeu de données public utilisé dans la formation Alura (Imersão Dados),
  chargé depuis {URL_DONNEES}. Les salaires sont des salaires annuels convertis en USD.
- **Concentration géographique** : {part_usa:.0%} des observations concernent des
  résidents des États-Unis. Les comparaisons entre pays reposent donc sur de petits effectifs.
- **Lignes identiques** : {part_doublons:.0%} des lignes répètent à l'identique une ligne
  déjà présente. Il n'y a pas d'identifiant pour trancher entre doublons et observations
  distinctes ; la case « Supprimer les lignes strictement identiques » permet de mesurer
  l'effet de ce choix.
- **Pas de contrôle causal** : les écarts affichés sont descriptifs. Ils ne tiennent pas
  compte du pays, de l'entreprise ou des compétences.
        """
    )
