from flask import Flask, render_template, request, jsonify, session
import random
import os

app = Flask(__name__)
app.secret_key = os.urandom(24)

LEADERBOARD = []

RANGES = {
    "1": (0, 10),
    "2": (11, 30),
    "3": (31, 50),
    "4": (61, 80),
    "5": (81, 100)
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/start', methods=['POST'])
def start_game():
    data = request.json
    player_name = data.get('name', 'Anonymous')
    range_choice = str(data.get('range_choice', '1'))

    low, high = RANGES.get(range_choice, (0, 10))
    secret_number = random.randint(low, high)

    session['player_name'] = player_name
    session['secret_number'] = secret_number
    session['attempts'] = 0
    session['range_str'] = f"{low} to {high}"

    return jsonify({
        "status": "success",
        "message": f"Game started! Guess a number between {low} and {high}.",
        "range_str": f"{low} - {high}"
    })

@app.route('/guess', methods=['POST'])
def make_guess():
    if 'secret_number' not in session:
        return jsonify({"status": "error", "message": "Pehle game start karo!"})

    data = request.json
    try:
        user_guess = int(data.get('guess'))
    except (TypeError, ValueError):
        return jsonify({"status": "error", "message": "Kripya valid number dalein!"})

    session['attempts'] += 1
    secret = session['secret_number']
    attempts = session['attempts']

    if user_guess < secret:
        return jsonify({"status": "hint", "message": "📉 Too Low! Bada number guess karo.", "attempts": attempts})
    elif user_guess > secret:
        return jsonify({"status": "hint", "message": "📈 Too High! Chhota number guess karo.", "attempts": attempts})
    else:
        player_name = session.get('player_name', 'Player')
        range_str = session.get('range_str', 'Custom')

        LEADERBOARD.append({
            "name": player_name,
            "attempts": attempts,
            "range": range_str
        })
        LEADERBOARD.sort(key=lambda x: x['attempts'])
        session.pop('secret_number', None)

        return jsonify({
            "status": "win",
            "message": f"🎉 Congratulations {player_name}! Aapne {attempts} attempts mein sahi guess kar liya!",
            "attempts": attempts,
            "leaderboard": LEADERBOARD[:10]
        })

@app.route('/leaderboard', methods=['GET'])
def get_leaderboard():
    return jsonify({"leaderboard": LEADERBOARD[:10]})

if __name__ == '__main__':
    app.run(debug=True)