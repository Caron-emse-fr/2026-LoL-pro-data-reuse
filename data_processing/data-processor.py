import pandas as pd
from pathlib import Path

def make_sub_csv():
    dossier = Path(__file__).resolve().parent

    df_players = pd.read_csv(dossier / 'chaincc-players-2026.csv')
    df_team = pd.read_csv(dossier / 'chaincc-teams-2026.csv')

    Ligues_T1 = ["LCP", "LCS", "LEC", "LCK", "LPL","CBLOL","WLDs","MSI","FST","DCGI","AC","KeSPA Cup"]
    est_ligue_T1 = df_players['league'].isin(Ligues_T1)
    est_ligue_T1_team = df_team['league'].isin(Ligues_T1)

    est_EWC_principal_players =(df_players["league"] == "EWC") & (pd.to_datetime(df_players["date"]).dt.month == 7)
    est_EWC_principal_teams =(df_team["league"] == "EWC") & (pd.to_datetime(df_team["date"]).dt.month == 7)

    df_players = df_players[est_ligue_T1 | est_EWC_principal_players]
    df_team = df_team[est_ligue_T1_team | est_EWC_principal_teams]

    df_team_final = df_team[["game_id","date","league","split","playoffs","side","team_name","opponent_team_name","result","gamelength","ban1","ban2","ban3","ban4","ban5","pick1","pick2","pick3","pick4","pick5","teamkills","teamdeaths","goldat15","golddiffat15"]]
    df_players_final = df_players[["game_id","date","league","split","playoffs","team_name","opponent_team_name","side","position","playername","champion","result","gamelength","kills","deaths","assists"]]
    
    df_players_final.to_csv(dossier / 'chaincc-players-2026-T1.csv', index=False)
    print("Players OK")
    df_team_final.to_csv(dossier / 'chaincc-teams-2026-T1.csv', index=False)
    print("Teams OK")

def team_per_league():
    dossier = Path(__file__).resolve().parent

    df_team = pd.read_csv(dossier / 'chaincc-teams-2026-T1.csv')
    
    df_teams_per_league = df_team.groupby('league', as_index=False)['team_name'].unique()
    for league, teams in zip(df_teams_per_league['league'], df_teams_per_league['team_name']):
        print(f"{league} : {teams}")

make_sub_csv()