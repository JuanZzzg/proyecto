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
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Checkers - Computer Sciences I")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.font = pygame.font.SysFont(None, 28)
        self.small = pygame.font.SysFont(None, 21)
        self.big = pygame.font.SysFont(None, 64)

    @staticmethod
    def square_at(pos):
        x, y = pos
        if 0 <= x < BOARD_PX and 0 <= y < BOARD_PX:
            return y // CELL, x // CELL
        return None

    @staticmethod
    def _center(r, c):
        return c * CELL + CELL // 2, r * CELL + CELL // 2

    def draw(self, game, prefix, targets, last_move, status, ai_info,
             level_name, thinking, result):
        self.screen.fill(BG)
        self._draw_board(last_move, prefix, targets)
        self._draw_pieces(game)
        self._draw_panel(game, status, ai_info, level_name, thinking)
        if result is not None:
            self._draw_result(result)
        pygame.display.flip()

    def _draw_board(self, last_move, prefix, targets):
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
        y0 = BOARD_PX + 8
        wm, wk = game.count(WHITE)
        bm, bk = game.count(BLACK)
        self._text(status + ("  (thinking...)" if thinking else ""), 12, y0, self.font, TEXT)
        self._text(f"You (white): {wm} men, {wk} kings     "
                   f"Computer (black): {bm} men, {bk} kings", 12, y0 + 30, self.small, TEXT)
        if ai_info:
            line = " > ".join(f"{m.path[0]}-{m.path[-1]}" for m in ai_info["line"][:3])
            self._text(f"AI [{level_name}]: {ai_info['nodes']} nodes, "
                       f"eval {ai_info['score']}", 12, y0 + 54, self.small, HINT)
            self._text(f"Best line: {line}", 12, y0 + 74, self.small, HINT)
        else:
            self._text(f"AI level: {level_name}", 12, y0 + 54, self.small, HINT)
        self._text("Click a piece, then its destination (click each square of a "
                   "multi-jump).", 12, y0 + 98, self.small, HINT)
        self._text("N: new game   1/2/3: easy/normal/hard   Esc: quit",
                   12, y0 + 116, self.small, HINT)

    def _text(self, msg, x, y, font, color):
        self.screen.blit(font.render(msg, True, color), (x, y))

    def _draw_result(self, result):
        overlay = pygame.Surface((BOARD_PX, BOARD_PX), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        msg = {WHITE: "You win!", BLACK: "Computer wins", DRAW: "Draw"}[result]
        surf = self.big.render(msg, True, (255, 255, 255))
        self.screen.blit(surf, surf.get_rect(center=(BOARD_PX // 2, BOARD_PX // 2 - 20)))
        sub = self.font.render("Press N for a new game", True, (220, 220, 220))
        self.screen.blit(sub, sub.get_rect(center=(BOARD_PX // 2, BOARD_PX // 2 + 30)))