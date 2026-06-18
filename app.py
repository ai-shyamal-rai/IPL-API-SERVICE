from flask import Flask,jsonify,request
import ipl
import ipl1

app = Flask(__name__)

@app.route('/')
def home():
    return 'Hello World!'

# ROUTE FOR 1ST API
@app.route('/api/teams') # when someone write this '/api/teams' after website name then below function gets trigged.
def teams():
    teams = ipl.teamsAPI()
    return jsonify(teams) # convert teams dictionary in to json object using jsonify function

# ROUTE FOR 2ND API
@app.route('/api/teamvteam')  # this expecting inputs from user in url after writing '/api/teamvteam' ?team1 = team1&team2 = team2
def teamVteam():
    team1= (request.args.get('team1')) # gets in team 1 user writes input using this
    team2= (request.args.get('team2')) # gets in team 2 user writes input using this

    response = ipl.teamVteamAPI(team1,team2)
    return jsonify(response)



# USING ipl1.py FILE

# ROUTE FOR 1ST API - team_record

@app.route('/api/team-record')
def team_record():
    team_name = (request.args.get('team')) # gets in team user writes input using this
    response = ipl1.teamAPI(team_name)
    return response  # no need of jsonify as output is already in json in ipl1.py

# ROUTE FOR 2ND API - batsman_record

@app.route('/api/batsman-record')
def batsman_record():
    batsman_name = (request.args.get('batsman')) # gets in team user writes input using this
    response = ipl1.batsmanAPI(batsman_name)
    return response


# ROUTE FOR 3rd API - bowling_record

@app.route('/api/bowling-record')
def bowling_record():
    bowler_name = (request.args.get('bowler')) # gets in team user writes input using this
    response = ipl1.bowlerAPI(bowler_name)
    return response



# ROUTE FOR 4TH API - team vs team record
@app.route('/api/team-vs-team')
def team_vs_team():
    team1 = request.args.get('team1')
    team2 = request.args.get('team2')
    response = ipl1.team1vsteam2API(team1, team2)  # use API version, not helper
    return response

app.run(debug=True)