
import random
from queue import Queue


class CheckersAI:

    def __init__(self, player="b"):
        self.player = player
        self.move_history = []
        self.move_queue = Queue()

    def piece_value(self, piece):
        if piece is None:
            return 0

        return 3 if piece.isupper() else 1

    def calculate_capture_loss(self, game, move):
        simulated_game = game.copy()
        simulated_game.apply(move)

        opponent_moves = simulated_game.legal_moves()

        opponent_captures = [
            m for m in opponent_moves
            if m.is_capture
        ]

        if not opponent_captures:
            return 0

        possible_losses = []

        for opponent_move in opponent_captures:
            loss = 0

            for r, c in opponent_move.captures:
                piece = simulated_game.board[r][c]
                loss += self.piece_value(piece)

            possible_losses.append(loss)

        return max(possible_losses)

    def choose_move(self, game):
        if game.turn != self.player:
            raise ValueError("No es el turno de la IA.")

        legal_moves = game.legal_moves()

        if not legal_moves:
            return None

        self.move_queue = Queue()

        for move in legal_moves:
            self.move_queue.put(move)

        candidates = []

        while not self.move_queue.empty():
            candidates.append(self.move_queue.get())

        evaluated_moves = []

        for move in candidates:
            captures = len(move.captures)
            loss = self.calculate_capture_loss(game, move)

            evaluated_moves.append((move, captures, loss))

        safe_moves = [
            move for move, captures, loss in evaluated_moves
            if loss == 0
        ]

        if safe_moves:
            return random.choice(safe_moves)

        minimum_loss = min(
            loss for move, captures, loss in evaluated_moves
        )

        best_moves = [
            move for move, captures, loss in evaluated_moves
            if loss == minimum_loss
        ]

        return random.choice(best_moves)

    def record_move(self, move):
        if move is not None:
            self.move_history.append(move)

    def undo_last_move(self):
        if not self.move_history:
            return None

        return self.move_history.pop()

    def show_history(self):
        return self.move_history.copy()

    def play_turn(self, game):
        move = self.choose_move(game)

        if move is None:
            return None

        game.apply(move)
        self.record_move(move)

        return move