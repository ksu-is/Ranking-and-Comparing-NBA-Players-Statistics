
from nba_api.stats.static import players
from nba_api.stats.endpoints import playercareerstats

all_players = players.get_players()



def get_player_stats(player_name):
    found = None

    while found is None:
        search = input(f"Enter player name for {player_name}: ")

        for p in all_players:
            if p['full_name'].lower() == search.strip().lower():
                found = p
                break

        if found is None:
            print("Player not found. Try again:", search)

    print(f"Player found: {found['full_name']}")
    career = playercareerstats.PlayerCareerStats(player_id=found['id'], per_mode36="PerGame")

    stats = career.get_data_frames()[0]          # season by season
    print(stats[['SEASON_ID', 'TEAM_ABBREVIATION', 'GP', 'PTS', 'REB', 'AST', 'TOV', 'FG_PCT']])

    career_avg = career.get_data_frames()[1]     # career averages
    return found['full_name'], stats, career_avg

def choose_stats(player_label, seasons, career):
    while True:
        choice = input(f"Which season for {player_label}? Type a season like 2024-25, or 'career': ").strip().lower()

        if choice == "career":
            return career

        rows = seasons[seasons['SEASON_ID'] == choice]   # keep only rows for that season

        if len(rows) == 0:
            print("That season wasn't found for this player. Try again.")
        elif len(rows) > 1:
            # traded mid-season: one row per team, plus a 'TOT' row for the whole season
            return rows[rows['TEAM_ABBREVIATION'] == 'TOT']
        else:
            return rows


def get_value(table, column):
    values = list(table[column])
    return values[0]

def show_stats(name, row):
    pts = get_value(row, 'PTS')
    ast = get_value(row, 'AST')
    reb = get_value(row, 'REB')
    fg = round(get_value(row, 'FG_PCT') * 100, 1)
    tov = get_value(row, 'TOV')
    print(name, "- PTS:", pts, " AST:", ast, " REB:", reb, " FG%:", fg, " TOV:", tov)

# Get both players, then let the user pick a season or career for each
player1_name, player1_seasons, player1_career = get_player_stats("Player 1")
player2_name, player2_seasons, player2_career = get_player_stats("Player 2")

player1_stats = choose_stats(player1_name, player1_seasons, player1_career)
player2_stats = choose_stats(player2_name, player2_seasons, player2_career)

print()
print("Stats being compared:")
show_stats(player1_name, player1_stats)
show_stats(player2_name, player2_stats)
print()


# Grade Scale
Grading_scale = ""

while Grading_scale not in ["default", "custom"]:
    Grading_scale = input("Would you like to use the default grading scale or create your own? (default/custom): ").strip().lower()
    if Grading_scale not in ["default", "custom"]:
        print("Invalid input. Try again.")
if Grading_scale == "custom":
    points_c = input("Enter the weight for Points (e.g., 0.2): ")
    Points = float(points_c)
    assists_c = input("Enter the weight for Assists (e.g., 0.35): ")
    Assists = float(assists_c)
    rebounds_c = input("Enter the weight for Rebounds (e.g., 0.35): ")
    Rebounds = float(rebounds_c)
    field_goal_percentage_c = input("Enter the weight for Field Goal Percentage (e.g., 7): ")
    FieldGoalPercentage = float(field_goal_percentage_c)
    turnovers_c = input("Enter how many points to subtract per turnover (e.g., 1): ")
    Turnovers = float(turnovers_c)
elif Grading_scale == "default":
    Points = 0.2
    Assists = 0.35
    Rebounds = 0.35
    FieldGoalPercentage = 7
    Turnovers = 1


# Initialize grade points
total_points_player1 = 0
total_points_player2 = 0

# Player 1 grade points
total_points_player1 += player1_stats['PTS'].iloc[0] * Points
total_points_player1 += player1_stats['AST'].iloc[0] * Assists
total_points_player1 += player1_stats['REB'].iloc[0] * Rebounds
total_points_player1 += player1_stats['FG_PCT'].iloc[0] * FieldGoalPercentage
total_points_player1 -= player1_stats['TOV'].iloc[0] * Turnovers

# Player 2 grade points
total_points_player2 += player2_stats['PTS'].iloc[0] * Points
total_points_player2 += player2_stats['AST'].iloc[0] * Assists
total_points_player2 += player2_stats['REB'].iloc[0] * Rebounds
total_points_player2 += player2_stats['FG_PCT'].iloc[0] * FieldGoalPercentage
total_points_player2 -= player2_stats['TOV'].iloc[0] * Turnovers


print("Player 1 grade points:", round(total_points_player1, 2))
print("Player 2 grade points:", round(total_points_player2, 2))

# Superstar check (only on the default scale, since 11 points means "superstar" on that scale)
if Grading_scale == "default":
    if total_points_player1 >= 11:
        print("Player 1 is a superstar!")
    if total_points_player2 >= 11:
        print("Player 2 is a superstar!")

if total_points_player1 > total_points_player2:
    print("Player 1 has the higher grade")
elif total_points_player2 > total_points_player1:
    print("Player 2 has the higher grade")
else:
    print("It's a tie!", "We will judge based upon the players points per game")
    if player1_stats['PTS'].iloc[0] > player2_stats['PTS'].iloc[0]:
        print("Player 1 has the higher points per game")
    elif player2_stats['PTS'].iloc[0] > player1_stats['PTS'].iloc[0]:
        print("Player 2 has the higher points per game")
    else:
        print("They're tied in points per game too!")

categories = ['PTS', 'AST', 'REB', 'FG_PCT', 'TOV']
player1_wins = 0
player2_wins = 0

print()
print("Category winners:")
for stat in categories:
    value1 = get_value(player1_stats, stat)
    value2 = get_value(player2_stats, stat)

    if stat == 'TOV':                  # fewer turnovers is better
        if value1 < value2:
            winner = player1_name
            player1_wins += 1
        elif value2 < value1:
            winner = player2_name
            player2_wins += 1
        else:
            winner = "Tie"
    else:                              # higher is better
        if value1 > value2:
            winner = player1_name
            player1_wins += 1
        elif value2 > value1:
            winner = player2_name
            player2_wins += 1
        else:
            winner = "Tie"

    print(stat, ":", value1, "vs", value2, "->", winner)

print(player1_name, "won", player1_wins, "categories")
print(player2_name, "won", player2_wins, "categories")
print()