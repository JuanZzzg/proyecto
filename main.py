import random
import sys

import pygame

from game import Game, WHITE, BLACK
from opponent import CheckersAI
from ui import Renderer

FPS = 60
AI_DELAY_MS = 500
LEVELS = {1: "easy", 2: "normal"}


class App:
    """
    Manages the main application and the interaction between the game,
    the artificial intelligence and the graphical interface.

    Attributes:
    renderer: Responsible for drawing the game interface.
    clock: Controls the game's frame rate.
    level: Stores the selected difficulty level.
    game: The current checkers game instance.
    ai: The artificial intelligence opponent.
    prefix: Stores the positions selected during a movement.
    last_move: Stores the most recently executed movement.
    result: Stores the result when the game ends.
    ai_info: Stores information about the AI search.
    ai_ready_at: Stores the time when the AI can execute its next move.
    """
    def __init__(self):
        """
        Initializes the main game application.

        Args: None.

        Returns: None.
        """
        self.renderer = Renderer()
        self.clock = pygame.time.Clock()
        self.level = 2
        self.new_game()

    def new_game(self):
        """
        Creates a new game and resets all application variables.

        Args: None.

        Returns: None.
        """
        self.game = Game()
        self.ai = CheckersAI(player=BLACK)
        self.prefix = []         
        self.last_move = None
        self.result = None
        self.ai_info = None
        self.ai_ready_at = None  

    def handle_click(self, pos):
        """
        Processes mouse clicks made by the human player.

        Args:
        pos: A tuple containing the x and y coordinates of the mouse click.

        Returns:
        None. Updates the selected movement path or executes a valid movement.
        """
        if self.result is not None or self.game.turn != WHITE:
            return

        square = Renderer.square_at(pos)
        if square is None:
            self.prefix = []
            return

        moves = self.game.legal_moves()

        if not self.prefix:
            if any(m.start == square for m in moves):
                self.prefix = [square]
            return

        n = len(self.prefix)
        candidates = [m for m in moves if list(m.path[:n]) == self.prefix]
        matching = [m for m in candidates
                    if len(m.path) > n and m.path[n] == square]

        if matching:
            self.prefix.append(square)
            finished = [m for m in matching if len(m.path) == len(self.prefix)]
            if finished:
                self.play_human(finished[0])
            return

        if any(m.start == square for m in moves):
            self.prefix = [square]
        else:
            self.prefix = []

    def play_human(self, move):
        """
        Executes a movement selected by the human player.

        Args:
        move: The Move instance selected by the human player.

        Returns:
        None. Updates the game board and prepares the next turn.
        """
        self.game.apply(move)
        self.last_move = move
        self.prefix = []
        self.after_move()

    def ai_step(self):
        """
        Executes one movement for the artificial intelligence.

        Args: None.

        Returns:
        None. Updates the game board using the selected AI movement.
        """
        if self.level == 1:
            move = random.choice(self.game.legal_moves())
            self.game.apply(move)
            self.ai.record_move(move)
        else:
            move = self.ai.play_turn(self.game)
            self.ai_info = self.ai.last_info

        self.last_move = move
        self.after_move()

    def after_move(self):
        """
        Updates the application state after a movement is executed.

        Args: None.

        Returns:
        None. Updates the game result and the AI execution timer.
        """
        self.result = self.game.winner()
        if self.result is None and self.game.turn == BLACK:
            self.ai_ready_at = pygame.time.get_ticks() + AI_DELAY_MS
        else:
            self.ai_ready_at = None

    def update(self):
        """
        Updates the game logic and checks whether the AI can execute its turn.

        Args: None.

        Returns:
        None. Executes the AI movement when the scheduled time is reached.
        """
        if (self.result is None and self.game.turn == BLACK
                and self.ai_ready_at is not None
                and pygame.time.get_ticks() >= self.ai_ready_at):
            self.ai_step()

    def targets(self):
        """
        Gets all possible destination squares for the current movement selection.

        Args: None.

        Returns:
        A sorted list of board positions that the selected piece can reach next.
        Returns an empty list if no movement is currently selected.
        """
        if not self.prefix:
            return []
        n = len(self.prefix)
        found = set()
        for m in self.game.legal_moves():
            if list(m.path[:n]) == self.prefix and len(m.path) > n:
                found.add(m.path[n])
        return sorted(found)

    def status(self):
        """
        Gets the current game status as a text message.

        Args: None.

        Returns:
        A string indicating whether the game has ended,
        it is the human player's turn or it is the computer's turn.
        """
        if self.result is not None:
            return "Game over"
        if self.game.turn == WHITE:
            return "Your turn (white)"
        return "Computer's turn (black)"

    def draw(self):
        """
        Draws the current game state using the graphical renderer.

        Args: None.

        Returns:
        None. Updates the graphical interface.
        """
        self.renderer.draw(
            self.game,
            self.prefix,
            self.targets(),
            self.last_move,
            self.status(),
            self.ai_info if self.level == 2 else None,
            LEVELS[self.level],
            self.ai_ready_at is not None,
            self.result,
        )

    def run(self):
        """
        Starts and maintains the main game loop.

        Args: None.

        Returns:
        None. Continues running until the user closes the application
        or presses the Escape key.
        """
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_n:
                        self.new_game()
                    elif event.key == pygame.K_1:
                        self.level = 1
                    elif event.key == pygame.K_2:
                        self.level = 2
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.handle_click(event.pos)

            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    App().run()