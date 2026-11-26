SIZE = 8
WHITE = "w"   
BLACK = "b"   
DRAW = "draw"
MAX_QUIET_PLIES = 80


def opposite(player):
    return BLACK if player == WHITE else WHITE


def owner(piece):
    return piece.lower()


def is_king(piece):
    return piece.isupper()


def promotion_row(player):
    return 0 if player == WHITE else SIZE - 1


def inside(r, c):
    return 0 <= r < SIZE and 0 <= c < SIZE


def directions(piece):
    if is_king(piece):
        return ((-1, -1), (-1, 1), (1, -1), (1, 1))
    dr = -1 if owner(piece) == WHITE else 1
    return ((dr, -1), (dr, 1))


class Move:
    __slots__ = ("path", "captures")

    def __init__(self, path, captures=()):
        self.path = tuple(path)
        self.captures = tuple(captures)

    @property
    def start(self):
        return self.path[0]

    @property
    def end(self):
        return self.path[-1]

    @property
    def is_capture(self):
        return len(self.captures) > 0

    def __eq__(self, other):
        return isinstance(other, Move) and self.path == other.path \
            and self.captures == other.captures

    def __hash__(self):
        return hash((self.path, self.captures))

    def __repr__(self):
        return "Move(" + " -> ".join(f"({r},{c})" for r, c in self.path) + ")"

class Game:
    def __init__(self, board=None, turn=WHITE, quiet_plies=0):
        self.board = board if board is not None else self._initial_board()
        self.turn = turn
        self.quiet_plies = quiet_plies
    @staticmethod
    def _initial_board():
        board = [[None] * SIZE for _ in range(SIZE)]
        for r in range(SIZE):
            for c in range(SIZE):
                if (r + c) % 2 == 1:
                    if r < 3:
                        board[r][c] = BLACK
                    elif r > 4:
                        board[r][c] = WHITE
        return board

    @classmethod
    def from_layout(cls, rows, turn=WHITE):
        board = [[None if ch == "." else ch for ch in row] for row in rows]
        return cls(board, turn)

    def copy(self):
        return Game([row[:] for row in self.board], self.turn, self.quiet_plies)

    def count(self, player):
        men = kings = 0
        for row in self.board:
            for p in row:
                if p is not None and owner(p) == player:
                    if is_king(p):
                        kings += 1
                    else:
                        men += 1
        return men, kings
    def legal_moves(self):
        jumps, steps = [], []
        for r in range(SIZE):
            for c in range(SIZE):
                p = self.board[r][c]
                if p is None or owner(p) != self.turn:
                    continue
                jumps.extend(self._jump_moves(r, c))
                if not jumps:
                    steps.extend(self._step_moves(r, c))
        return jumps if jumps else steps
    def _step_moves(self, r, c):
        piece = self.board[r][c]
        moves = []
        for dr, dc in directions(piece):
            nr, nc = r + dr, c + dc
            if inside(nr, nc) and self.board[nr][nc] is None:
                moves.append(Move([(r, c), (nr, nc)]))
        return moves
    def _jump_moves(self, r, c):
        piece = self.board[r][c]
        results = []
        self.board[r][c] = None        
        try:
            self._dfs(r, c, piece, [(r, c)], [], results)
        finally:
            self.board[r][c] = piece
        return results
    def _dfs(self, r, c, piece, path, caps, results):
        extended = False
        for dr, dc in directions(piece):
            mr, mc = r + dr, c + dc
            lr, lc = r + 2 * dr, c + 2 * dc
            if not inside(lr, lc):
                continue
            mid = self.board[mr][mc]
            if mid is None or owner(mid) == owner(piece) or (mr, mc) in caps:
                continue
            if self.board[lr][lc] is not None:
                continue
            extended = True
            new_path, new_caps = path + [(lr, lc)], caps + [(mr, mc)]
            crowned = (not is_king(piece)) and lr == promotion_row(owner(piece))
            if crowned:                
                results.append(Move(new_path, new_caps))
            else:
                self._dfs(lr, lc, piece, new_path, new_caps, results)
        if not extended and len(path) > 1:
            results.append(Move(path, caps))
    def apply(self, move):
        sr, sc = move.start
        er, ec = move.end
        piece = self.board[sr][sc]
        was_man = not is_king(piece)
        self.board[sr][sc] = None
        for cr, cc in move.captures:
            self.board[cr][cc] = None
        crowned = was_man and er == promotion_row(owner(piece))
        self.board[er][ec] = piece.upper() if crowned else piece
        if move.is_capture or crowned or was_man:
            self.quiet_plies = 0
        else:
            self.quiet_plies += 1
        self.turn = opposite(self.turn)

    def winner(self):
        if not self.legal_moves():
            return opposite(self.turn)
        if self.quiet_plies >= MAX_QUIET_PLIES:
            return DRAW
        return None