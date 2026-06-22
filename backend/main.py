from nba_api.stats.endpoints import leaguestandings
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from nba_api.stats.static import teams
import ollama

app = FastAPI()

# Allow frontend (Next.js) to connect to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------------
# HOME ROUTE
# -----------------------------------
@app.get("/")
def home():
    return {"message": "AI NBA Analyst Backend Running"}

# -----------------------------------
# NBA TEAMS ROUTE
# -----------------------------------
@app.get("/teams")
def get_teams():
    return teams.get_teams()

# -----------------------------------
# AI NBA ANALYST ROUTE
# -----------------------------------
@app.get("/ask")
def ask_ai(question: str):

    try:

        # Get current NBA standings
        standings = leaguestandings.LeagueStandings().get_data_frames()[0]

        # Get top 5 teams
        top_teams = standings[['TeamName', 'WINS', 'LOSSES']].head(5)

        standings_text = ""

        for _, row in top_teams.iterrows():
            standings_text += f"{row['TeamName']}: {row['WINS']}-{row['LOSSES']}\n"

        # AI response
        response = ollama.chat(
            model="llama3",
            messages=[
                {
                    "role": "user",
                    "content": f"""
You are an NBA front office executive and elite basketball analyst.

Current NBA standings:
{standings_text}

Use this REAL current NBA information when answering.

Question:
{question}
"""
                }
            ]
        )

        return {
            "response": response["message"]["content"]
        }

    except Exception as e:
        return {
            "error": str(e)
        }
@app.get("/predict")
def predict_game(
    team1_name: str,
    team2_name: str,
    team1_ppg: float,
    team2_ppg: float,
    team1_def_rating: float,
    team2_def_rating: float,
    home_team: str,
    team1_injuries: int,
    team2_injuries: int
):

    team1_score = 0
    team2_score = 0

    # -------------------------
    # OFFENSIVE SCORING
    # Higher PPG is better
    # -------------------------
    if team1_ppg > team2_ppg:
        team1_score += 1
    else:
        team2_score += 1

    # -------------------------
    # DEFENSIVE RATING
    # LOWER defensive rating is better
    # -------------------------
    if team1_def_rating < team2_def_rating:
        team1_score += 1
    else:
        team2_score += 1

    # -------------------------
    # HOME COURT ADVANTAGE
    # -------------------------
    if home_team == team1_name:
        team1_score += 1

    elif home_team == team2_name:
        team2_score += 1

    # -------------------------
    # INJURY LOGIC
    # Fewer injuries is better
    # -------------------------
    if team1_injuries < team2_injuries:
        team1_score += 1

    elif team2_injuries < team1_injuries:
        team2_score += 1

    # -------------------------
    # FINAL WINNER
    # -------------------------
    if team1_score > team2_score:
        winner = team1_name

    else:
        winner = team2_name

    # -------------------------
    # AI ANALYSIS
    # -------------------------
    prompt = f"""
You are an elite NBA analyst.

Analyze this matchup and explain WHY the predicted winner is likely to win.

MATCHUP:
{team1_name} vs {team2_name}

TEAM STATS:

{team1_name}
- Points Per Game: {team1_ppg}
- Defensive Rating: {team1_def_rating}
- Injuries: {team1_injuries}

{team2_name}
- Points Per Game: {team2_ppg}
- Defensive Rating: {team2_def_rating}
- Injuries: {team2_injuries}

Home Team:
{home_team}

Predicted Winner:
{winner}

Give a detailed basketball explanation using:
- offense
- defense
- matchups
- pace
- injuries
- overall team strengths
"""

    try:

        response = ollama.chat(
            model="llama3",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        analysis = response["message"]["content"]

    except Exception as e:

        analysis = f"AI analysis failed: {str(e)}"

    # -------------------------
    # RETURN RESULTS
    # -------------------------
    return {
        "predicted_winner": winner,
        "team1_score": team1_score,
        "team2_score": team2_score,
        "analysis": analysis
    }