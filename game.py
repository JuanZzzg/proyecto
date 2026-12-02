SIZE = 8
WHITE = "w"   
BLACK = "b"   
DRAW = "draw"
MAX_QUIET_PLIES = 40


def opposite(player):
    """
    Returns the opponent of the given player.

    Args:
    player: The current player, represented by "w" for White or "b" for Black.

    Returns:
    The opponent's color.
    """
    return BLACK if player == WHITE else WHITE


def owner(piece):
    """
    Determines the owner of a piece regardless of whether it is a king or a regular piece.

    Args:
    piece: A character representing a game piece.

    Returns:
    A lowercase character representing the owner of the piece.
    """
    return piece.lower()


def is_king(piece):
    """
    Checks whether a piece is a king.

    Args:
    piece: A character representing a game piece.

    Returns:
    True if the piece is a king, otherwise False.
    """
    return piece.isupper()


def promotion_row(player):
    """
    Determines the row where a regular piece becomes a king.

    Args:
    player: The player who owns the piece.

    Returns:
    The row index where the piece must arrive to be promoted.
    """
    return 0 if player == WHITE else SIZE - 1


def inside(r, c):
    """
    Checks whether a position is inside the game board.

    Args:
    r: The row index of the position.
    c: The column index of the position.

    Returns:
    True if the position is within the board boundaries, otherwise False.
    """
    return 0 <= r < SIZE and 0 <= c < SIZE


def directions(piece):
    """
    Gets the possible movement directions for a given piece.

    Args:
    piece: The piece whose movement directions must be determined.

    Returns:
    A tuple containing the possible row and column movement directions.
    Kings can move in all four diagonal directions, while regular pieces
    can only move forward diagonally.
    """
    if is_king(piece):
        return ((-1, -1), (-1, 1), (1, -1), (1, 1))
    dr = -1 if owner(piece) == WHITE else 1
    return ((dr, -1), (dr, 1))


class Move:
    """
    Represents a movement performed by a piece on the game board.

    Attributes:
    path: A tuple containing all positions visited during the movement.
    captures: A tuple containing the positions of the captured pieces.
    """
    __slots__ = ("path", "captures")

    def __init__(self, path, captures=()):
        """
        Initializes a new movement.

        Args:
        path: A list of positions representing the movement path.
        captures: An optional list of positions containing captured pieces.
        """
        self.path = tuple(path)
        self.captures = tuple(captures)

    @property
    def start(self):
        """
        Gets the initial position of the movement.

        Returns:
        A tuple containing the starting row and column.
        """
        return self.path[0]

    @property
    def end(self):
        """
        Gets the final position of the movement.

        Returns:
        A tuple containing the ending row and column.
        """
        return self.path[-1]

    @property
    def is_capture(self):
        """
        Checks whether the movement captures any opponent pieces.

        Returns:
        True if at least one piece is captured, otherwise False.
        """
        return len(self.captures) > 0

    def __eq__(self, other):
        """
        Compares two movements to determine whether they are equal.

        Args:
        other: Another object to compare with the current movement.

        Returns:
        True if both objects are Move instances with the same path and captures.
        """
        return isinstance(other, Move) and self.path == other.path \
            and self.captures == other.captures

    def __hash__(self):
        """
        Generates a hash value for the movement.

        Returns:
        An integer hash based on the movement path and captured positions.
        """
        return hash((self.path, self.captures))

    def __repr__(self):
        """
        Creates a readable string representation of the movement.

        Returns:
        A string showing all positions connected by arrows.
        """
        return "Move(" + " -> ".join(f"({r},{c})" for r, c in self.path) + ")"

class Game:
    """
    Manages the state and rules of the checkers game.

    Attributes:
    board: The game board containing all pieces.
    turn: The player whose turn it is.
    quiet_plies: The number of consecutive moves without captures or promotions.
    """
    def __init__(self, board=None, turn=WHITE, quiet_plies=0):
        """
        Initializes a new game.

        Args:
        board: An optional board configuration. If None, the default board is created.
        turn: The player who starts the game. White is the default player.
        quiet_plies: The initial number of consecutive moves without captures or promotions.
        """
        self.board = board if board is not None else self._initial_board()
        self.turn = turn
        self.quiet_plies = quiet_plies
    @staticmethod
    def _initial_board():
        """
        Creates the initial configuration of the checkers board.

        Returns:
        An 8x8 matrix with the black and white pieces in their starting positions.
        """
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
        """
        Creates a game using a custom board configuration.

        Args:
        rows: A list of strings representing the board layout.
              A period represents an empty square.
        turn: The player who will make the first move.

        Returns:
        A new Game instance with the specified board configuration.
        """
        board = [[None if ch == "." else ch for ch in row] for row in rows]
        return cls(board, turn)

    def copy(self):
        """
        Creates an independent copy of the current game.

        Returns:
        A new Game instance containing the same board, turn and quiet move counter.
        """
        return Game([row[:] for row in self.board], self.turn, self.quiet_plies)

    def count(self, player):
        """
        Counts the regular pieces and kings belonging to a player.

        Args:
        player: The player whose pieces must be counted.

        Returns:
        A tuple containing the number of regular pieces and kings, respectively.
        """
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
        """
        Finds all legal movements available to the current player.

        Returns:
        A list of legal movements.
        Capturing movements have priority over regular movements.
        """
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
        """
        Generates all regular movements for a piece.

        Args:
        r: The current row of the piece.
        c: The current column of the piece.

        Returns:
        A list of possible movements to adjacent empty diagonal squares.
        """
        piece = self.board[r][c]
        moves = []
        for dr, dc in directions(piece):
            nr, nc = r + dr, c + dc
            if inside(nr, nc) and self.board[nr][nc] is None:
                moves.append(Move([(r, c), (nr, nc)]))
        return moves
    def _jump_moves(self, r, c):
        """
        Generates all possible capturing sequences for a piece.

        Args:
        r: The current row of the piece.
        c: The current column of the piece.

        Returns:
        A list containing all possible capturing movements.
        """
        piece = self.board[r][c]
        results = []
        self.board[r][c] = None         
        try:
            self._dfs(r, c, piece, [(r, c)], [], results)
        finally:
            self.board[r][c] = piece
        return results
    def _dfs(self, r, c, piece, path, caps, results):
        """
        Uses Depth-First Search (DFS) to find consecutive capturing movements.

        Args:
        r: The current row of the moving piece.
        c: The current column of the moving piece.
        piece: The piece performing the captures.
        path: The sequence of positions visited during the movement.
        caps: The positions of the pieces already captured.
        results: The list where completed capturing sequences are stored.

        Returns:
        None. The function modifies the results list directly.
        """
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
        """
        Applies a movement to the board and updates the game state.

        Args:
        move: A Move instance containing the starting position, ending position
              and captured pieces.

        Returns:
        None. The board, current turn and quiet move counter are modified directly.
        """
        sr, sc = move.start
        er, ec = move.end
        piece = self.board[sr][sc]
        was_man = not is_king(piece)
        self.board[sr][sc] = None
        for cr, cc in move.captures:
            self.board[cr][cc] = None
        crowned = was_man and er == promotion_row(owner(piece))
        self.board[er][ec] = piece.upper() if crowned else piece
        if move.is_capture or crowned:
            self.quiet_plies = 0
        else:
            self.quiet_plies += 1
        self.turn = opposite(self.turn)

    def winner(self):
        """
        Determines whether the game has ended and identifies the result.

        Returns:
        The winning player's color if a player has no legal movements.
        DRAW if the maximum number of consecutive quiet moves is reached.
        None if the game is still in progress.
        """
        if not self.legal_moves():
            return opposite(self.turn)
        if self.quiet_plies >= MAX_QUIET_PLIES:
            return DRAW
        return None