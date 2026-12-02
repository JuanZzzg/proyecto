import pygame

from game import SIZE, WHITE, BLACK, DRAW, owner, is_king

CELL = 80
BOARD_PX = CELL * SIZE
PANEL_H = 140
WIDTH, HEIGHT = BOARD_PX, BOARD_PX + PANEL_H

LIGHT = (238, 217, 181)
DARK = (140, 94, 60)
BG = (30, 30, 34)
TEXT = (235, 235, 235)
HINT = (160, 160, 170)
SELECT = (80, 200, 120)
LAST = (230, 200, 70)
WHITE_PIECE = (240, 240, 240)
BLACK_PIECE = (35, 35, 35)


class Renderer:
    """
    Handles the visual representation of the checkers game.

    This class is responsible for drawing the board, pieces, information
    panel, possible moves, and game results using Pygame.
    """
    def __init__(self):
        """
        Initializes Pygame and creates the game window.

        Returns: None
        """

        pygame.init()
        pygame.display.set_caption("Checkers - Computer Sciences I")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.font = pygame.font.SysFont(None, 28)
        self.small = pygame.font.SysFont(None, 21)
        self.big = pygame.font.SysFont(None, 64)

    @staticmethod
    def square_at(pos):
        """
        Converts a pixel position into a board square.

        Args:
            pos: The mouse position in pixels (x, y).

        Returns:
            A tuple containing the row and column, or None if the
            position is outside the board.
        """
        x, y = pos
        if 0 <= x < BOARD_PX and 0 <= y < BOARD_PX:
            return y // CELL, x // CELL
        return None

    @staticmethod
    def _center(r, c):
        """
        Calculates the pixel coordinates of a square's center.

        Args:
            r: The row of the square.
            c: The column of the square.

        Returns:
            A tuple containing the center coordinates (x, y).
        """
        return c * CELL + CELL // 2, r * CELL + CELL // 2

    def draw(self, game, prefix, targets, last_move, status, ai_info,
             level_name, thinking, result):
            """
        Draws all visual elements of the current game state.

        Args:
            game: The current game object.
            prefix: The squares selected during the current move.
            targets: The available destination squares.
            last_move: The most recently completed move.
            status: The current game status message.
            ai_info: Information about the AI's last decision.
            level_name: The selected AI difficulty level.
            thinking: Indicates whether the AI is thinking.
            result: The game result, or None if the game is ongoing.

        Returns: None
        """
        self.screen.fill(BG)
        self._draw_board(last_move, prefix, targets)
        self._draw_pieces(game)
        self._draw_panel(game, status, ai_info, level_name, thinking)
        if result is not None:
            self._draw_result(result)
        pygame.display.flip()

    def _draw_board(self, last_move, prefix, targets):
        """
        Draws the checkers board and highlights relevant squares.

        Args:
            last_move: The most recently completed move.
            prefix: The squares selected during the current move.
            targets: The available destination squares.

        Returns: None
        """
        for r in range(SIZE):
            for c in range(SIZE):
                color = DARK if (r + c) % 2 else LIGHT
                pygame.draw.rect(self.screen, color, (c * CELL, r * CELL, CELL, CELL))
        if last_move is not None:
            for r, c in last_move.path:
                pygame.draw.rect(self.screen, LAST, (c * CELL, r * CELL, CELL, CELL), 4)
        for r, c in prefix:
            pygame.draw.rect(self.screen, SELECT, (c * CELL, r * CELL, CELL, CELL), 5)
        for r, c in targets:
            pygame.draw.circle(self.screen, SELECT, self._center(r, c), 12)

    def _draw_pieces(self, game):
        """
        Draws all pieces on the board.

        Args:
            game: The current game object containing the board state.

        Returns: None
        """
        for r in range(SIZE):
            for c in range(SIZE):
                p = game.board[r][c]
                if p is None:
                    continue
                fill = WHITE_PIECE if owner(p) == WHITE else BLACK_PIECE
                edge = (120, 120, 120) if owner(p) == WHITE else (200, 200, 200)
                cx, cy = self._center(r, c)
                pygame.draw.circle(self.screen, fill, (cx, cy), CELL // 2 - 10)
                pygame.draw.circle(self.screen, edge, (cx, cy), CELL // 2 - 10, 3)
                if is_king(p):
                    pygame.draw.circle(self.screen, (230, 190, 40), (cx, cy), CELL // 4, 4)

    def _draw_panel(self, game, status, ai_info, level_name, thinking):
        """
        Draws the information panel below the board.

        Args:
            game: The current game object.
            status: The current game status message.
            ai_info: Information about the AI's last decision.
            level_name: The selected AI difficulty level.
            thinking: Indicates whether the AI is thinking.

        Returns: None
        """
        y0 = BOARD_PX + 8
        wm, wk = game.count(WHITE)
        bm, bk = game.count(BLACK)
        self._text(status + ("  (thinking...)" if thinking else ""), 12, y0, self.font, TEXT)
        self._text(f"You (white): {wm} men, {wk} kings     "
                   f"Computer (black): {bm} men, {bk} kings", 12, y0 + 30, self.small, TEXT)
        if ai_info:
            self._text(f"AI [{level_name}]: {ai_info['nodes']} nodes, "
                       f"eval {ai_info['score']}", 12, y0 + 54, self.small, HINT)
        else:
            self._text(f"AI level: {level_name}", 12, y0 + 54, self.small, HINT)
        self._text("Click a piece, then its destination (click each square of a "
                   "multi-jump).", 12, y0 + 98, self.small, HINT)
        self._text("N: new game   1/2: easy/normal   Esc: quit",
                   12, y0 + 116, self.small, HINT)

    def _text(self, msg, x, y, font, color):
        """
        Renders and displays a text message on the screen.

        Args:
            msg: The text message to display.
            x: The horizontal position of the text.
            y: The vertical position of the text.
            font: The font used to render the message.
            color: The color of the text.

        Returns: None
        """
        self.screen.blit(font.render(msg, True, color), (x, y))

    def _draw_result(self, result):
        """
        Displays an overlay indicating the final game result.

        Args:
            result: The winner or draw result.

        Returns: None
        """
        overlay = pygame.Surface((BOARD_PX, BOARD_PX), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        msg = {WHITE: "You win!", BLACK: "Computer wins", DRAW: "Draw"}[result]
        surf = self.big.render(msg, True, (255, 255, 255))
        self.screen.blit(surf, surf.get_rect(center=(BOARD_PX // 2, BOARD_PX // 2 - 20)))
        sub = self.font.render("Press N for a new game", True, (220, 220, 220))
        self.screen.blit(sub, sub.get_rect(center=(BOARD_PX // 2, BOARD_PX // 2 + 30)))