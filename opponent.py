import random

from game import Game, WHITE, BLACK, SIZE, owner, is_king, opposite

WIN_SCORE = 100000
MAN_VALUE = 100
KING_VALUE = 300

class _Node:
    __slots__ = ("value", "next")

    def __init__(self, value, next_node=None):
        self.value = value
        self.next = next_node


class Queue:
    """FIFO queue: enqueue at the tail, dequeue from the head. O(1) each."""

    def __init__(self):
        self._head = None
        self._tail = None
        self._size = 0

    def enqueue(self, value):
        node = _Node(value)
        if self._tail is None:
            self._head = self._tail = node
        else:
            self._tail.next = node
            self._tail = node
        self._size += 1

    def dequeue(self):
        if self._head is None:
            raise IndexError("dequeue from empty queue")
        node = self._head
        self._head = node.next
        if self._head is None:
            self._tail = None
        self._size -= 1
        return node.value

    def peek(self):
        if self._head is None:
            raise IndexError("peek from empty queue")
        return self._head.value

    def is_empty(self):
        return self._size == 0

    def __len__(self):
        return self._size


class Stack:
    """LIFO stack: push/pop/peek at the top. O(1) each."""

    def __init__(self):
        self._top = None
        self._size = 0

    def push(self, value):
        self._top = _Node(value, self._top)
        self._size += 1

    def pop(self):
        if self._top is None:
            raise IndexError("pop from empty stack")
        node = self._top
        self._top = node.next
        self._size -= 1
        return node.value

    def peek(self):
        if self._top is None:
            raise IndexError("peek from empty stack")
        return self._top.value

    def is_empty(self):
        return self._size == 0

    def to_list(self):
        """Items from bottom to top (oldest first)."""
        items = []
        node = self._top
        while node is not None:
            items.append(node.value)
            node = node.next
        items.reverse()
        return items

    def __len__(self):
        return self._size

class CheckersAI:
    def __init__(self, player=BLACK, depth=3):
        self.player = player
        self.depth = depth             
        self.move_history = Stack()      
        self.last_info = None          
        self._nodes = 0

    def piece_value(self, piece):
        if piece is None:
            return 0
        return KING_VALUE if is_king(piece) else MAN_VALUE

    def evaluate(self, game):
        """Score of a position from the AI's point of view (higher = better)."""
        score = 0
        for r in range(SIZE):
            for c in range(SIZE):
                p = game.board[r][c]
                if p is None:
                    continue
                value = self.piece_value(p)
                if not is_king(p):
                    advance = (SIZE - 1 - r) if owner(p) == WHITE else r
                    value += advance * 4
                value += 3 - int(abs(r - 3.5) + abs(c - 3.5)) // 2
                score += value if owner(p) == self.player else -value
        return score
    def _enqueue_moves(self, game):
        queue = Queue()
        for move in game.legal_moves():
            queue.enqueue(move)
        return queue

    def _lookahead(self, game, depth, sequence):
        self._nodes += 1
        queue = self._enqueue_moves(game)
        if queue.is_empty():                      
            ply = len(sequence)
            return (-WIN_SCORE + ply) if game.turn == self.player \
                else (WIN_SCORE - ply)
        if depth == 0:
            return self.evaluate(game)

        maximizing = game.turn == self.player
        best = -float("inf") if maximizing else float("inf")
        while not queue.is_empty():
            move = queue.dequeue()
            child = game.copy()
            child.apply(move)
            sequence.push(move)
            score = self._lookahead(child, depth - 1, sequence)
            sequence.pop()
            best = max(best, score) if maximizing else min(best, score)
        return best

    def choose_move(self, game):
        if game.turn != self.player:
            raise ValueError("It is not the AI's turn.")

        queue = self._enqueue_moves(game)
        if queue.is_empty():
            return None

        self._nodes = 0
        best_score = -float("inf")
        best_moves = []
        sequence = Stack()
        while not queue.is_empty():
            move = queue.dequeue()
            child = game.copy()
            child.apply(move)
            sequence.push(move)
            score = self._lookahead(child, self.depth - 1, sequence)
            sequence.pop()
            if score > best_score:
                best_score, best_moves = score, [move]
            elif score == best_score:
                best_moves.append(move)

        self.last_info = {"nodes": self._nodes, "score": best_score}
        return random.choice(best_moves)

    def record_move(self, move):
        if move is not None:
            self.move_history.push(move)

    def undo_last_move(self):
        if self.move_history.is_empty():
            return None
        return self.move_history.pop()

    def show_history(self):
        return self.move_history.to_list()

    def play_turn(self, game):
        move = self.choose_move(game)
        if move is None:
            return None
        game.apply(move)
        self.record_move(move)
        return move
