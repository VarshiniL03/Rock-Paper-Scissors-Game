import os
import random
import json
from groq import Groq
from dotenv import load_dotenv

# 1. Setup Environment
script_dir = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(script_dir, '.env')
load_dotenv(dotenv_path=env_path)

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def get_ai_referee_decision(user_input, bot_move, game_history, user_score, bot_score, is_final_turn=False):
    """
    AI Judge handles rule enforcement and provides turn-by-turn points.
    """
    system_prompt = f"""
    You are a strict Referee for 'Rock, Paper, Scissors, Bomb'.
    
    GAME STATE:
    - Previous Moves: {game_history}
    - Scores BEFORE this turn: USER: {user_score}, BOT: {bot_score}
    - Bot Move: {bot_move}
    - Final Turn: {is_final_turn}
    
    STRICT RULES:
    1. Rock > Scissors > Paper > Rock.
    2. Bomb beats Rock, Paper, and Scissors. Bomb vs Bomb = DRAW.
    3. ONE-BOMB LIMIT: Check the Previous Moves {game_history}. If 'bomb' is already present, any new 'bomb' move by the user is INVALID.
    4. SCORING FOR INVALID BOMB: If the user plays a second bomb, user_pts MUST be 0. If the Bot played a standard move (R,P,S) during this invalid turn, the Bot gets 1 point.
    
    OUTPUT JSON:
    {{
        "status": "VALID" | "INVALID" | "UNCLEAR" | "DIPLOMATIC",
        "recognized_move": "move name",
        "user_pts": 1 or 0,
        "bot_pts": 1 or 0,
        "explanation": "Result of this specific turn"
    }}
    """

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"User input: '{user_input}'"}
            ],
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        return {"status": "ERROR", "explanation": f"API Error: {str(e)}", "user_pts": 0, "bot_pts": 0}

def play_game():
    user_total = 0
    bot_total = 0
    history = []

    print("\n" + "="*45)
    print("--- THE AI-RPS GAME: JUDGMENT DAY ---")
    print("Rules: 3 Turns | 1 Bomb Limit | Highest Score Wins")
    print("="*45)

    for turn in range(1, 4):
        print(f"\n[Turn {turn}/3]")
        user_move = input("Enter your move: ").strip()
        bot_move = random.choice(["rock", "paper", "scissors", "bomb"])

        decision = get_ai_referee_decision(user_move, bot_move, history, user_total, bot_total, is_final_turn=(turn == 3))

        # 1. Update Score and History Immediately
        user_turn_pts = decision.get("user_pts", 0)
        bot_turn_pts = decision.get("bot_pts", 0)
        
        user_total += user_turn_pts
        bot_total += bot_turn_pts
        history.append(decision.get("recognized_move", "none"))

        # 2. Display Turn Feedback
        if decision.get("status") in ["UNCLEAR", "DIPLOMATIC"]:
            print("Action: Move ignored. Please choose Rock, Paper, Scissors, or Bomb.")
        elif decision.get("status") == "INVALID":
            print(f"INVALID: {decision.get('explanation')}")
        else:
            print(f"Move: {decision.get('recognized_move')} vs {bot_move}")
            print(f"Feedback: {decision.get('explanation')}")

        print(f"Scoreboard: You {user_total} | Bot {bot_total}")

        # 3. Final Summary (Strict Mathematical Logic)
        if turn == 3:
            print("         FINAL JUDGMENT         ")
            print("⭐")
            
            # This local logic overrides any AI confusion
            if user_total > bot_total:
                winner_announcement = "🏆 THE OVERALL WINNER IS: YOU!"
            elif bot_total > user_total:
                winner_announcement = "🤖 THE OVERALL WINNER IS: THE BOT!"
            else:
                winner_announcement = "🤝 THE GAME IS A DRAW!"
            
            print(winner_announcement)
            print(f"Final Score -> You: {user_total} | Bot: {bot_total}")
            print("⭐")

if __name__ == "__main__":
    play_game()