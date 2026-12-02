import json

import pandas as pd
from pathlib import Path
from jsonschema import validate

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

def rename_files():
    dossier = Path(__file__).resolve().parent.parent / "assets" / "team"
    for file in Path(dossier).glob("*.png"):
        new_name = file.stem.replace(" ", "_").replace("-", "_") + file.suffix
        new_name=new_name.lower()
        new_path = file.with_name(new_name)
        file.rename(new_path)
        print(f"Renamed {file.name} to {new_name}")

def create_league_json():
    dossier = Path(__file__).resolve().parent.parent
    df_team = pd.read_csv(dossier / 'data_processing/chaincc-teams-2026-T1.csv')

    with open(dossier / 'schemas/league.schema.json', 'r', encoding='utf-8') as f:
            schema = json.load(f)

    for league, df_league in df_team.groupby('league'):
        total_games = len(df_league)//2 # Each game has two entries (one for each team)
        avg_duration_sec = round(float(df_league['gamelength'].mean()/60), 2)
        avg_kills_per_game = round(float(df_league['teamkills'].mean()), 2)
        avg_gold_at_15 = round(float(df_league[df_league['result'] == True]['golddiffat15'].mean()), 2)
        blue_side_winrate = round(float(len(df_league[(df_league['side'] == 'Blue') & (df_league['result'] == True)])) / total_games, 2)
        red_side_winrate = round(1.0 - blue_side_winrate, 2)
        picks_melted = df_league.melt(id_vars=['result'], value_vars=['pick1', 'pick2', 'pick3', 'pick4', 'pick5'], value_name='champion').dropna(subset=['champion'])
        top_picks_df = (
        picks_melted.groupby('champion', as_index=False)
        .agg(pick_count=('result', 'count'), wins=('result', 'sum'))
        .sort_values(by=['pick_count', 'wins'], ascending=False)
        .head(5)
        )
        bans_melted = (
        df_league.melt(id_vars=['result'], value_vars=['ban1', 'ban2', 'ban3', 'ban4', 'ban5'], value_name='champion')
        .dropna(subset=['champion'])
        )
        top_picks_df['winrate'] = (top_picks_df['wins'] / top_picks_df['pick_count']).round(2)
        top_picked = top_picks_df[['champion', 'pick_count', 'winrate']].to_dict(orient='records')

        top_bans_df = (
            bans_melted.groupby('champion', as_index=False)
            .agg(ban_count=('result', 'count'))
            .sort_values(by=['ban_count'], ascending=False)
            .head(5)
        )
        top_banned = top_bans_df[['champion', 'ban_count']].to_dict(orient='records')

        teams_list = []
        for team_name, df_team in df_league.groupby('team_name'):
            team_slug = df_team['team_name'].iloc[0].replace(" ", "_").replace("-", "_").lower()
            team_logo_url = f"/team/{team_slug}.png"
            team_winrate = len(df_team[df_team['result'] == True]) / len(df_team)
            teams_list.append({
                "team_name": team_name,
                "slug": team_slug,
                "logo_url": team_logo_url,
                "number_of_games": len(df_team),
                "winrate": round(team_winrate, 2)
            })
        
        league_data = {
            "league_id": str(league),
            "global_stats": {
                "total_games": total_games,
                "avg_duration_sec": avg_duration_sec,
                "blue_side_winrate": blue_side_winrate,
                "red_side_winrate": red_side_winrate,
                "avg_kills_per_game": avg_kills_per_game,
                "avg_gold_at_15": avg_gold_at_15,
                "top_picked": top_picked,
                "top_banned": top_banned
            },
            "teams": teams_list
        }
        validate(instance=league_data, schema=schema)
        output_file = dossier / f"final_data/leagues/{league}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(league_data, f, ensure_ascii=False, indent=2)

        print(f"Fichier généré et validé : {output_file.name}")
        
def create_team_json():
    dossier = Path(__file__).resolve().parent.parent
    df_team = pd.read_csv(dossier / 'data_processing/chaincc-teams-2026-T1.csv')
    df_players = pd.read_csv(dossier / 'data_processing/chaincc-players-2026-T1.csv')

    ROLE_ORDER = {"top": 0, "jng": 1, "mid": 2, "bot": 3, "sup": 4}

    with open(dossier / 'schemas/team.schema.json', 'r', encoding='utf-8') as f:
            schema = json.load(f)
    for team_name, df_team_group in df_team.groupby('team_name'):
        slug = team_name.replace(" ", "_").replace("-", "_").lower()
        logo_url = f"/team/{slug}.png"
        team_data={
            "team_name": team_name,
            "slug": slug,
            "logo_url": logo_url,
            "competitions": {}
        }
        for league, df_league in df_team_group.groupby('league'):
            df_player_league= df_players[(df_players['team_name'] == team_name) & (df_players['league'] == league)]
            roster = []
            for playername, df_player in df_player_league.groupby('playername'):
                position = df_player['position'].iloc[0]
                games_played = int(len(df_player))
                kills_sum = int(df_player['kills'].sum())
                deaths_sum = int(df_player['deaths'].sum())
                assists_sum = int(df_player['assists'].sum())
                kda_ratio = round((kills_sum+ assists_sum)/ max(1, deaths_sum), 2)

                top_picks_df= df_player.groupby('champion', as_index=False).agg(games=('champion', 'count'), wins=('result', 'sum')).sort_values(by=['games', 'wins'], ascending=False).head(5)
                top_picks = [
                    {
                        "champion": str(row['champion']),
                        "games": int(row['games']),
                        "winrate": round(float(row['wins'] / row['games']) * 100, 2)
                    }
                    for _, row in top_picks_df.iterrows()
                ]
                roster.append({
                    "playername": str(playername),
                    "position": str(position),
                    "games_played": games_played,
                    "kda_ratio": float(kda_ratio),
                    "total_kda": {
                        "kills": kills_sum,
                        "deaths": deaths_sum,
                        "assists": assists_sum
                    },
                    "avg_kda": {
                        "kills": round(float(df_player['kills'].mean()), 2),
                        "deaths": round(float(df_player['deaths'].mean()), 2),
                        "assists": round(float(df_player['assists'].mean()), 2)
                    },
                    "top_picks": top_picks
                })
            roster.sort(key=lambda p: (ROLE_ORDER.get(p["position"], 99), -p["games_played"]))
            if team_name == "Karmine Corp":
                print(f"Roster for {team_name} in league {league}:")
                print(roster)
                print("\n")
            splits=[]
            for split_name, df_split in df_league.groupby('split'):
                splits.append({
                     "split_name": str(split_name),
                     "series":[]
                })
            team_data["competitions"][str(league)] = {
                "roster": roster,
                "splits": splits
            }


            
create_team_json()