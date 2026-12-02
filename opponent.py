import random

from game import Game, WHITE, BLACK, SIZE, owner, is_king, opposite

WIN_SCORE = 100000
MAN_VALUE = 100
KING_VALUE = 300

class _Node:
    """
    Represents a single node used in the implementation of the Stack and Queue.

    Attributes:
    value: The data stored inside the node.
    next: A reference to the next node in the structure.
    """
    __slots__ = ("value", "next")

    def __init__(self, value, next_node=None):
        """
        Initializes a new node.

        Args:
        value: The information stored in the node.
        next_node: The next node in the linked structure. Defaults to None.

        Returns: None.
        """
        self.value = value
        self.next = next_node


class Queue:
    """
    Implements a FIFO (First In, First Out) queue using linked nodes.

    Attributes:
    _head: The first node in the queue.
    _tail: The last node in the queue.
    _size: The number of elements stored in the queue.

    All main operations have O(1) time complexity.
    """
    def __init__(self):
        """
        Initializes an empty queue.

        Returns: None.
        """
        self._head = None
        self._tail = None
        self._size = 0

    def enqueue(self, value):
        """
        Adds a new element to the end of the queue.

        Args:
        value: The element that will be inserted.

        Returns: None.
        """
        node = _Node(value)
        if self._tail is None:
            self._head = self._tail = node
        else:
            self._tail.next = node
            self._tail = node
        self._size += 1

    def dequeue(self):
        """
        Removes and returns the first element of the queue.

        Args: None.

        Returns:
        The value stored in the first node.

        Raises:
        IndexError: If the queue is empty.
        """
        if self._head is None:
            raise IndexError("dequeue from empty queue")
        node = self._head
        self._head = node.next
        if self._head is None:
            self._tail = None
        self._size -= 1
        return node.value

    def peek(self):
        """
        Returns the first element without removing it.

        Args: None.

        Returns:
        The value stored at the front of the queue.

        Raises:
        IndexError: If the queue is empty.
        """
        if self._head is None:
            raise IndexError("peek from empty queue")
        return self._head.value

    def is_empty(self):
        """
        Checks whether the queue has any elements.

        Args: None.

        Returns:
        True if the queue is empty, otherwise False.
        """
        return self._size == 0

    def __len__(self):
        """
        Gets the current number of elements in the queue.

        Returns:
        An integer representing the queue size.
        """
        return self._size


class Stack:
    """
    Implements a LIFO (Last In, First Out) stack using linked nodes.

    Attributes:
    _top: The node located at the top of the stack.
    _size: The number of elements stored in the stack.

    All main operations have O(1) time complexity.
    """
    def __init__(self):
        """
        Initializes an empty stack.

        Returns: None.
        """
        self._top = None
        self._size = 0

    def push(self, value):
        """
        Adds a new element to the top of the stack.

        Args:
        value: The element that will be inserted.

        Returns: None.
        """
        self._top = _Node(value, self._top)
        self._size += 1

    def pop(self):
        """
        Removes and returns the element at the top of the stack.

        Args: None.

        Returns:
        The value stored in the top node.

        Raises:
        IndexError: If the stack is empty.
        """
        if self._top is None:
            raise IndexError("pop from empty stack")
        node = self._top
        self._top = node.next
        self._size -= 1
        return node.value

    def peek(self):
        """
        Returns the top element without removing it.

        Args: None.

        Returns:
        The value stored at the top of the stack.

        Raises:
        IndexError: If the stack is empty.
        """
        if self._top is None:
            raise IndexError("peek from empty stack")
        return self._top.value

    def is_empty(self):
        """
        Checks whether the stack contains any elements.

        Args: None.

        Returns:
        True if the stack is empty, otherwise False.
        """
        return self._size == 0

    def to_list(self):
        """
        Converts the stack elements into a regular Python list.

        Args: None.

        Returns:
        A list containing the elements from bottom to top,
        with the oldest element appearing first.
        """
        items = []
        node = self._top
        while node is not None:
            items.append(node.value)
            node = node.next
        items.reverse()
        return items

    def __len__(self):
        """
        Gets the current number of elements in the stack.

        Returns:
        An integer representing the stack size.
        """
        return self._size

class CheckersAI:
    """
    Implements an artificial intelligence system for the checkers game.

    The AI uses a Minimax search algorithm to analyze possible movements
    and select the best available move.

    Attributes:
    player: The color controlled by the artificial intelligence.
    depth: The number of future movement levels analyzed.
    move_history: A Stack containing the movements performed by the AI.
    last_info: Information about the last search, including nodes and score.
    _nodes: Counter used to track the number of analyzed positions.
    """
    def __init__(self, player=BLACK, depth=3):
        """
        Initializes the checkers artificial intelligence.

        Args:
        player: The color controlled by the AI. Black is the default player.
        depth: The number of search levels used by the Minimax algorithm.

        Returns: None.
        """
        self.player = player
        self.depth = depth             
        self.move_history = Stack()      
        self.last_info = None          
        self._nodes = 0

    def piece_value(self, piece):
        """
        Assigns a numerical value to a game piece.

        Args:
        piece: The character representing a regular piece or a king.

        Returns:
        0 if the position is empty.
        KING_VALUE if the piece is a king.
        MAN_VALUE if the piece is a regular piece.
        """
        if piece is None:
            return 0
        return KING_VALUE if is_king(piece) else MAN_VALUE

    def evaluate(self, game):
        """
        Evaluates the current board position from the AI's point of view.

        Args:
        game: The current Game instance containing the board configuration.

        Returns:
        An integer representing the position score.
        Positive scores favor the AI, while negative scores favor the opponent.
        """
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
        """
        Generates a queue containing all legal movements for the current player.

        Args:
        game: The current Game instance.

        Returns:
        A Queue containing all legal movements available in the position.
        """
        queue = Queue()
        for move in game.legal_moves():
            queue.enqueue(move)
        return queue

    def _lookahead(self, game, depth, sequence):
        """
        Recursively analyzes future movements using the Minimax algorithm.

        Args:
        game: The simulated game position being evaluated.
        depth: The number of remaining search levels.
        sequence: A Stack storing the current sequence of analyzed movements.

        Returns:
        A numerical score representing the quality of the position.
        Winning positions receive a high score, while losing positions
        receive a low score.
        """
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
        """
        Selects the best legal movement for the artificial intelligence.

        Args:
        game: The current Game instance.

        Returns:
        The best Move instance selected by the AI.
        None if no legal movements are available.

        Raises:
        ValueError: If it is not the AI's turn.
        """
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
        """
        Stores a movement in the AI's movement history.

        Args:
        move: The movement that must be recorded.

        Returns: None.
        """
        if move is not None:
            self.move_history.push(move)

    def undo_last_move(self):
        """
        Removes and returns the last movement stored in the history.

        Args: None.

        Returns:
        The most recently recorded movement.
        None if the movement history is empty.
        """
        if self.move_history.is_empty():
            return None
        return self.move_history.pop()

    def show_history(self):
        """
        Retrieves the complete movement history of the AI.

        Args: None.

        Returns:
        A list containing the recorded movements from oldest to newest.
        """
        return self.move_history.to_list()

    def play_turn(self, game):
        """
        Executes a complete turn for the artificial intelligence.

        Args:
        game: The current Game instance.

        Returns:
        The movement selected and executed by the AI.
        None if no legal movement is available.
        """
        move = self.choose_move(game)
        if move is None:
            return None
        game.apply(move)
        self.record_move(move)
        return move
