import json

import jsonschema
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

    df_team['dt'] = pd.to_datetime(df_team['date'])
    df_team['split'] = df_team['split'].fillna('Main')
    team_game_lookup = df_team.set_index(['game_id', 'team_name']).to_dict(orient='index')

    BAN_COLS = ['ban1', 'ban2', 'ban3', 'ban4', 'ban5']
    PICK_COLS = ['pick1', 'pick2', 'pick3', 'pick4', 'pick5']
    ROLE_ORDER = {"top": 0, "jng": 1, "mid": 2, "bot": 3, "sup": 4}

    with open(dossier / 'schemas/team.schema.json', 'r', encoding='utf-8') as f:
        schema = json.load(f)

    output_dir = dossier / 'final_data/teams'
    output_dir.mkdir(parents=True, exist_ok=True)

    for team_name, df_team_group in df_team.groupby('team_name'):
        slug = str(team_name).replace(" ", "_").replace("-", "_").lower()
        logo_url = f"/team/{slug}.png"
        team_data = {
            "team_name": str(team_name),
            "slug": slug,
            "logo_url": logo_url,
            "competitions": {}
        }

        for league, df_league in df_team_group.groupby('league'):
            df_player_league = df_players[
                (df_players['team_name'] == team_name) & (df_players['league'] == league)
            ]

            roster = []
            for playername, df_player in df_player_league.groupby('playername'):
                position = df_player['position'].iloc[0]
                games_played = int(len(df_player))
                kills_sum = int(df_player['kills'].sum())
                deaths_sum = int(df_player['deaths'].sum())
                assists_sum = int(df_player['assists'].sum())
                kda_ratio = round((kills_sum + assists_sum) / max(1, deaths_sum), 2)

                top_picks_df = (
                    df_player.groupby('champion', as_index=False)
                    .agg(games=('champion', 'count'), wins=('result', 'sum'))
                    .sort_values(by=['games', 'wins'], ascending=False)
                    .head(5)
                )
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

            splits = []
            for split_name, df_split in df_league.groupby('split'):
                df_split = df_split.sort_values('dt').copy()
                new_series = (
                    (df_split['opponent_team_name'] != df_split['opponent_team_name'].shift(1))
                    | (df_split['playoffs'] != df_split['playoffs'].shift(1))
                    | ((df_split['dt'] - df_split['dt'].shift(1)).dt.total_seconds() > 4 * 3600)
                )
                df_split['series_idx'] = new_series.cumsum()

                series_list = []
                for _, df_series in df_split.groupby('series_idx'):
                    first_row = df_series.iloc[0]
                    opp_name = str(first_row['opponent_team_name'])
                    opp_slug = opp_name.replace(" ", "_").replace("-", "_").lower()

                    games_list = []
                    team_wins = 0
                    opp_wins = 0

                    for game_idx, (_, g_row) in enumerate(df_series.iterrows(), start=1):
                        g_win = bool(g_row['result'])
                        if g_win:
                            team_wins += 1
                        else:
                            opp_wins += 1

                        opp_row = team_game_lookup.get((g_row['game_id'], opp_name), {})
                        team_gold15 = int(g_row['goldat15'])
                        diff_gold15 = int(g_row['golddiffat15'])
                        opp_gold15 = int(opp_row['goldat15']) if 'goldat15' in opp_row else (team_gold15 - diff_gold15)

                        games_list.append({
                            "game_number": game_idx,
                            "duration_sec": int(g_row['gamelength']),
                            "win": g_win,
                            "side": str(g_row['side']),
                            "kills": {
                                "team": int(g_row['teamkills']),
                                "opponent": int(g_row['teamdeaths'])
                            },
                            "gold_at_15": {
                                "team": team_gold15,
                                "opponent": opp_gold15,
                                "diff": diff_gold15
                            },
                            "bans": {
                                "team": [str(g_row[c]) for c in BAN_COLS if pd.notna(g_row[c]) and str(g_row[c]).strip() != ""],
                                "opponent": [str(opp_row[c]) for c in BAN_COLS if opp_row and pd.notna(opp_row.get(c)) and str(opp_row[c]).strip() != ""]
                            },
                            "picks": {
                                "team": [str(g_row[c]) for c in PICK_COLS if pd.notna(g_row[c]) and str(g_row[c]).strip() != ""],
                                "opponent": [str(opp_row[c]) for c in PICK_COLS if opp_row and pd.notna(opp_row.get(c)) and str(opp_row[c]).strip() != ""]
                            }
                        })

                    series_list.append({
                        "date": first_row['dt'].strftime('%Y-%m-%d'),
                        "is_playoffs": bool(first_row['playoffs']),
                        "opponent": {
                            "team_name": opp_name,
                            "slug": opp_slug,
                            "logo_url": f"/team/{opp_slug}.png"
                        },
                        "score": f"{team_wins}-{opp_wins}",
                        "win": bool(team_wins > opp_wins),
                        "games": games_list
                    })

                splits.append({
                    "split_name": str(split_name),
                    "series": series_list
                })

            team_data["competitions"][str(league)] = {
                "roster": roster,
                "splits": splits
            }

        validate(instance=team_data, schema=schema)
        with open(output_dir / f"{slug}.json", "w", encoding="utf-8") as out_f:
            json.dump(team_data, out_f, ensure_ascii=False, indent=2)

create_team_json()