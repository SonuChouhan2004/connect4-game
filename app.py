from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Global variables for the game state
board = [[0 for _ in range(7)] for _ in range(6)]  # 6 rows by 7 columns board
current_player = 1  # Player 1 starts
scores = {1: 0, 2: 0}
player_names={1:"Player 1",2:"Player 2"}
lastWinner=None
game_won=False
# Check for a win condition
def check_winner(board, player):
    # Horizontal Check
    for row in board:
        for col in range(4):
            if row[col] == row[col+1] == row[col+2] == row[col+3] == player:
                return True
    # Vertical Check
    for col in range(7):
        for row in range(3):
            if board[row][col] == board[row+1][col] == board[row+2][col] == board[row+3][col] == player:
                return True
    # Diagonal Check (positive slope)
    for row in range(3):
        for col in range(4):
            if board[row][col] == board[row+1][col+1] == board[row+2][col+2] == board[row+3][col+3] == player:
                return True
    # Diagonal Check (negative slope)
    for row in range(3, 6):
        for col in range(4):
            if board[row][col] == board[row-1][col+1] == board[row-2][col+2] == board[row-3][col+3] == player:
                return True
    return False

# Place a piece in the selected column
def place_piece(board, column, player):
    for row in reversed(board):
        if row[column] == 0:
            row[column] = player
            return True
    return False

# Reset the game while keeping scores
@app.route('/reset', methods=['POST'])
def reset():
    global board, current_player,game_won
    winner = request.json.get('winner',None)
        
    board = [[0 for _ in range(7)] for _ in range(6)]  # Reset the board
    current_player = 1  # Player 1 starts again

    return jsonify({
        'board': board,
        'next_player': current_player,
        'scores': scores  # Keep the scores intact
    })

# Start a new game with new player names and reset scores
@app.route('/start', methods=['POST'])
def start():
    global board, current_player, scores, player_names
    board = [[0 for _ in range(7)] for _ in range(6)]  # Reset board
    current_player = 1  # Player 1 starts again
    player_names[1] = request.json['player1']
    player_names[2] = request.json['player2']
    scores = {1: 0, 2: 0}  # Reset scores for new game

    return jsonify({
        'board': board,
        'next_player': current_player,
        'scores': scores
        
    })

@app.route('/quit', methods=['POST'])
def quit():
    global board, current_player, scores, lastWinner, game_won

    # Reset the game state as the player quit
    board = [[0 for _ in range(7)] for _ in range(6)]
    current_player = 1
    lastWinner = None
    game_won = False

    return jsonify({
        'message': 'Game has been quit by one of the players.',
        'scores': scores
    })

# Handle a move
@app.route('/move', methods=['POST'])
def move():
    global board, current_player, scores

    data = request.json
    column = data['column']

    if column < 0 or column >= 7:
        return jsonify({'error': 'Invalid column!'}), 400

    # Try to place a piece
    if not place_piece(board, column, current_player):
        return jsonify({'error': 'Column is full!'}), 400

    # Check if the current player won
    if check_winner(board, current_player):
        winner = current_player
        scores[winner] += 1
        return jsonify({
            'board': board,
            'winner': winner,
            'scores': scores,
            'winner_name':player_names[winner]
        })

    # Switch player
    current_player = 1 if current_player == 2 else 2

    return jsonify({
        'board': board,
        'next_player': current_player,
        'scores': scores
    })

if __name__ == '__main__':
    app.run(debug=True)