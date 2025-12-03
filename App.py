import streamlit as st
import pandas as pd
import requests
from itertools import combinations

# =========================
# CLÉ API - à remplacer par la tienne
API_KEY = "TA_CLE_API_ICI"
API_URL = "https://api.the-odds-api.com/v4/sports/upcoming/odds/"

# =========================
# Fonctions
def fetch_matches():
    """Récupère les matchs en direct ou à venir avec les cotes."""
    headers = {"Authorization": f"Bearer {API_KEY}"}
    params = {"regions": "au,us,eu", "markets": "h2h", "oddsFormat": "decimal"}
    
    response = requests.get(API_URL, headers=headers, params=params)
    
    if response.status_code != 200:
        st.error(f"Erreur API : {response.status_code}")
        return []
    
    return response.json()

def best_odds(match):
    """Choisit la meilleure cote par match parmi tous les bookmakers."""
    outcomes = {}
    for bookmaker in match.get("bookmakers", []):
        for market in bookmaker.get("markets", []):
            if market["key"] == "h2h":
                for outcome in market.get("outcomes", []):
                    name = outcome["name"]
                    price = outcome["price"]
                    if name not in outcomes or price > outcomes[name]:
                        outcomes[name] = price
    return outcomes

def generate_combinations(matches, comb_len=3):
    """Génère toutes les combinaisons possibles et calcule leur probabilité simple."""
    all_combos = []
    for combo in combinations(matches, comb_len):
        combo_dict = {}
        total_odds = 1
        for match in combo:
            outcomes = best_odds(match)
            # Choix du plus sûr (cote la plus faible)
            selected_team = min(outcomes, key=outcomes.get)
            selected_odds = outcomes[selected_team]
            combo_dict[match["home_team"] + " vs " + match["away_team"]] = f"{selected_team} ({selected_odds})"
            total_odds *= selected_odds
        combo_dict["Total odds"] = round(total_odds, 2)
        all_combos.append(combo_dict)
    return all_combos

# =========================
# Interface Streamlit
st.title("Générateur de Combinés Sportifs")

matches = fetch_matches()

if not matches:
    st.warning("Aucun match disponible pour le moment.")
else:
    st.write(f"{len(matches)} matchs récupérés")
    comb_len = st.selectbox("Nombre de matchs par combiné", [3, 4])
    
    combos = generate_combinations(matches, comb_len)
    
    df = pd.DataFrame(combos)
    st.dataframe(df)
    
    # Télécharger en CSV
    csv = df.to_csv(index=False)
    st.download_button("Télécharger les combinés CSV", csv, file_name="combinés.csv", mime="text/csv")
