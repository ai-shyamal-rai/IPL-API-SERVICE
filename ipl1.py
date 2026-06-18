import pandas as pd
import numpy as np
import json

# ─────────────────────────────────────────────
# JSON ENCODER - handles numpy types that default
# json module can't serialize (int64, float64, ndarray)
# ─────────────────────────────────────────────
class NpEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        if isinstance(obj, np.floating):
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        return super(NpEncoder, self).default(obj)


# ─────────────────────────────────────────────
# DATA LOADING
# Loading IPL matches and ball-by-ball data
# from Google Sheets published as CSV
# ─────────────────────────────────────────────
ipl_matches = "https://docs.google.com/spreadsheets/d/e/2PACX-1vRy2DUdUbaKx_Co9F0FSnIlyS-8kp4aKv_I0-qzNeghiZHAI_hw94gKG22XTxNJHMFnFVKsO4xWOdIs/pub?gid=1655759976&single=true&output=csv"
matches = pd.read_csv(ipl_matches)

ipl_ball = "https://docs.google.com/spreadsheets/d/e/2PACX-1vRu6cb6Pj8C9elJc5ubswjVTObommsITlNsFy5X0EiBY7S-lsHEUqx3g_M16r50Ytjc0XQCdGDyzE_Y/pub?output=csv"
balls = pd.read_csv(ipl_ball)


# ─────────────────────────────────────────────
# DATA PREPARATION
# Merging ball-by-ball data with match data on ID
# Then deriving BowlingTeam by removing BattingTeam
# from the concatenation of Team1+Team2
# ─────────────────────────────────────────────
ball_withmatch = balls.merge(matches, on='ID', how='inner').copy()
ball_withmatch['BowlingTeam'] = ball_withmatch.Team1 + ball_withmatch.Team2
ball_withmatch['BowlingTeam'] = ball_withmatch[['BowlingTeam', 'BattingTeam']].apply(
    lambda x: x.values[0].replace(x.values[1], ''), axis=1)

# batter_data keeps only ball columns + BowlingTeam + Player_of_Match
batter_data = ball_withmatch[np.append(balls.columns.values, ['BowlingTeam', 'Player_of_Match'])]


# ─────────────────────────────────────────────
# HELPER - HEAD TO HEAD
# Returns win/loss/no-result record between
# two specific teams (used inside teamAPI)
# ─────────────────────────────────────────────
def team1vsteam2(team, team2):
    df = matches[((matches['Team1'] == team) & (matches['Team2'] == team2)) | (
                (matches['Team2'] == team) & (matches['Team1'] == team2))].copy()
    mp = df.shape[0]
    won = df[df.WinningTeam == team].shape[0]
    nr = df[df.WinningTeam.isnull()].shape[0]
    loss = mp - won - nr

    return {'matchesplayed': mp,
            'won': won,
            'loss': loss,
            'noResult': nr}


# ─────────────────────────────────────────────
# HELPER - OVERALL TEAM RECORD
# Returns overall stats for a team including
# titles won (Final matches) (used inside teamAPI)
# ─────────────────────────────────────────────
def allRecord(team):
    df = matches[(matches['Team1'] == team) | (matches['Team2'] == team)].copy()
    mp = df.shape[0]
    won = df[df.WinningTeam == team].shape[0]
    nr = df[df.WinningTeam.isnull()].shape[0]
    loss = mp - won - nr
    nt = df[(df.MatchNumber == 'Final') & (df.WinningTeam == team)].shape[0]
    return {'matchesplayed': mp,
            'won': won,
            'loss': loss,
            'noResult': nr,
            'title': nt}


# ─────────────────────────────────────────────
# API 1 - TEAM RECORD
# Returns overall record + head to head record
# against every other team
# usage: teamAPI('Mumbai Indians')
# ─────────────────────────────────────────────
def teamAPI(team, matches=matches):
    df = matches[(matches['Team1'] == team) | (matches['Team2'] == team)].copy()
    self_record = allRecord(team)
    TEAMS = matches.Team1.unique()
    against = {team2: team1vsteam2(team, team2) for team2 in TEAMS}
    data = {team: {'overall': self_record,
                   'against': against}}
    return json.dumps(data, cls=NpEncoder)


# ─────────────────────────────────────────────
# HELPER - BATSMAN STATS CALCULATOR
# Calculates all batting stats for a batsman
# from a given dataframe (used inside batsmanAPI)
# ─────────────────────────────────────────────
def batsmanRecord(batsman, df):
    if df.empty:
        return np.nan
    out = df[df.player_out == batsman].shape[0]
    df = df[df['batter'] == batsman]
    inngs = df.ID.unique().shape[0]
    runs = df.batsman_run.sum()
    fours = df[(df.batsman_run == 4) & (df.non_boundary == 0)].shape[0]
    sixes = df[(df.batsman_run == 6) & (df.non_boundary == 0)].shape[0]

    # avg = inf if never dismissed
    if out:
        avg = runs / out
    else:
        avg = np.inf

    # strike rate excludes wides (no ball faced)
    nballs = df[~(df.extra_type == 'wides')].shape[0]
    if nballs:
        strike_rate = runs / nballs * 100
    else:
        strike_rate = 0

    # group by match to calculate fifties/hundreds
    gb = df.groupby('ID').sum()
    fifties = gb[(gb.batsman_run >= 50) & (gb.batsman_run < 100)].shape[0]
    hundreds = gb[gb.batsman_run >= 100].shape[0]

    # highest score - appends * if not out
    try:
        highest_score = gb.batsman_run.sort_values(ascending=False).head(1).values[0]
        hsindex = gb.batsman_run.sort_values(ascending=False).head(1).index[0]
        if (df[df.ID == hsindex].player_out == batsman).any():
            highest_score = str(highest_score)
        else:
            highest_score = str(highest_score) + '*'
    except:
        highest_score = gb.batsman_run.max()

    not_out = inngs - out
    mom = df[df.Player_of_Match == batsman].drop_duplicates('ID', keep='first').shape[0]

    data = {
        'innings': inngs,
        'runs': runs,
        'fours': fours,
        'sixes': sixes,
        'avg': avg,
        'strikeRate': strike_rate,
        'fifties': fifties,
        'hundreds': hundreds,
        'highestScore': highest_score,
        'notOut': not_out,
        'mom': mom
    }
    return data


# ─────────────────────────────────────────────
# HELPER - BATSMAN VS SPECIFIC TEAM
# Filters df to only that bowling team
# then calls batsmanRecord (used inside batsmanAPI)
# ─────────────────────────────────────────────
def batsmanVsTeam(batsman, team, df):
    df = df[df.BowlingTeam == team].copy()
    return batsmanRecord(batsman, df)


# ─────────────────────────────────────────────
# API 2 - BATSMAN RECORD
# Returns overall batting stats + stats
# against every team
# usage: batsmanAPI('V Kohli')
# ─────────────────────────────────────────────
def batsmanAPI(batsman, balls=batter_data):
    df = balls[balls.innings.isin([1, 2])]  # Excluding Super overs
    self_record = batsmanRecord(batsman, df=df)
    TEAMS = matches.Team1.unique()
    against = {team: batsmanVsTeam(batsman, team, df) for team in TEAMS}
    data = {
        batsman: {'all': self_record,
                  'against': against}
    }
    return json.dumps(data, cls=NpEncoder)


# ─────────────────────────────────────────────
# BOWLER DATA PREPARATION
# Copy of batter_data with two extra columns:
# bowler_run - runs conceded by bowler
#   (excludes legbyes, byes, penalty)
# isBowlerWicket - only wickets credited to bowler
#   (excludes run outs)
# ─────────────────────────────────────────────
bowler_data = batter_data.copy()

def bowlerRun(x):
    # legbyes/byes/penalty not charged to bowler
    if x['extra_type'] in ['penalty', 'legbyes', 'byes']:
        return 0
    else:
        return x['total_run']

bowler_data['bowler_run'] = bowler_data[['extra_type', 'total_run']].apply(bowlerRun, axis=1)

def bowlerWicket(x):
    # only these dismissal types are credited to bowler
    if x['kind'] in ['caught', 'caught and bowled', 'bowled', 'stumped', 'lbw', 'hit wicket']:
        return x['isWicketDelivery']
    else:
        return 0

bowler_data['isBowlerWicket'] = bowler_data[['kind', 'isWicketDelivery']].apply(bowlerWicket, axis=1)


# ─────────────────────────────────────────────
# HELPER - BOWLER STATS CALCULATOR
# Calculates all bowling stats for a bowler
# from a given dataframe (used inside bowlerAPI)
# ─────────────────────────────────────────────
def bowlerRecord(bowler, df):
    df = df[df['bowler'] == bowler]
    inngs = df.ID.unique().shape[0]

    # balls bowled excludes wides and noballs
    nballs = df[~(df.extra_type.isin(['wides', 'noballs']))].shape[0]
    runs = df['bowler_run'].sum()

    # economy = runs per over
    if nballs:
        eco = runs / nballs * 6
    else:
        eco = 0

    fours = df[(df.batsman_run == 4) & (df.non_boundary == 0)].shape[0]
    sixes = df[(df.batsman_run == 6) & (df.non_boundary == 0)].shape[0]

    wicket = df.isBowlerWicket.sum()

    # avg = inf if no wickets taken
    if wicket:
        avg = runs / wicket
    else:
        avg = np.inf

    # strike rate = balls per wicket
    if wicket:
        strike_rate = nballs / wicket * 100
    else:
        strike_rate = np.nan

    # group by match to find 3-wicket hauls and best figure
    gb = df.groupby('ID').sum()
    w3 = gb[(gb.isBowlerWicket >= 3)].shape[0]

    best_wicket = gb.sort_values(['isBowlerWicket', 'bowler_run'], ascending=[False, True])[
        ['isBowlerWicket', 'bowler_run']].head(1).values
    if best_wicket.size > 0:
        best_figure = f'{best_wicket[0][0]}/{best_wicket[0][1]}'
    else:
        best_figure = np.nan

    mom = df[df.Player_of_Match == bowler].drop_duplicates('ID', keep='first').shape[0]

    data = {
        'innings': inngs,
        'wicket': wicket,
        'economy': eco,
        'average': avg,
        'avg': avg,
        'strikeRate': strike_rate,
        'fours': fours,
        'sixes': sixes,
        'best_figure': best_figure,
        '3+W': w3,
        'mom': mom
    }
    return data


# ─────────────────────────────────────────────
# HELPER - BOWLER VS SPECIFIC TEAM
# Filters df to only that batting team
# then calls bowlerRecord (used inside bowlerAPI)
# ─────────────────────────────────────────────
def bowlerVsTeam(bowler, team, df):
    df = df[df.BattingTeam == team].copy()
    return bowlerRecord(bowler, df)


# ─────────────────────────────────────────────
# API 3 - BOWLER RECORD
# Returns overall bowling stats + stats
# against every team
# usage: bowlerAPI('JJ Bumrah')
# ─────────────────────────────────────────────
def bowlerAPI(bowler, balls=bowler_data):
    df = balls[balls.innings.isin([1, 2])]  # Excluding Super overs
    self_record = bowlerRecord(bowler, df=df)
    TEAMS = matches.Team1.unique()
    against = {team: bowlerVsTeam(bowler, team, df) for team in TEAMS}
    data = {
        bowler: {'all': self_record,
                 'against': against}
    }
    return json.dumps(data, cls=NpEncoder)


# ─────────────────────────────────────────────
# API 4 - TEAM VS TEAM
# Returns head to head record between two teams
# usage: team1vsteam2API('Mumbai Indians', 'Chennai Super Kings')
# ─────────────────────────────────────────────
def team1vsteam2API(team, team2):
    data = team1vsteam2(team, team2)
    return json.dumps(data, cls=NpEncoder)