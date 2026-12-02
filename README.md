# Checkers - Computer Sciences I

**Semester 2026-III · Team 4**
Cubillos Gomez Jeronimo, Macias Acevedo Kevin Jair, Vargas Huertas Juan Manuel

Universidad Distrital Francisco José de Caldas

A two-player checkers game built with Python and Pygame. The human plays the
white pieces and the computer plays the black pieces. The computer opponent is
built on two data structures implemented from scratch: a **queue** and a
**stack**.

## Requirements

- Python 3.9 or higher
- Pygame

```
pip install pygame
```

No other external libraries are used.

## How to run

```
python main.py
```

## Game rules

- The board is 8x8 and pieces move diagonally on the dark squares.
- Regular pieces (men) move forward only; kings move in all four diagonals.
- Captures are done by jumping over an opponent piece into the empty square behind it.
- **Capturing is mandatory.** If any capture is available, you must take one.
- Multi-jumps are allowed: a piece keeps capturing in the same turn while it can.
- A man that reaches the opposite end of the board is promoted to king (and the turn ends).
- A player wins when the opponent has no pieces or no legal moves.
- The game is a draw after 40 consecutive moves without a capture or a promotion.

## Controls

| Input | Action |
|-------|--------|
| Left click on a piece | Select it |
| Left click on a highlighted square | Move there (click each square of a multi-jump) |
| `N` | New game |
| `1` | Easy level (random moves) |
| `2` | Normal level (AI with lookahead) |
| `Esc` | Quit |

## Data structures and algorithms

The opponent logic lives in `opponent.py`, separated from the game rules and the UI.

- **Queue (FIFO, linked nodes):** holds the candidate moves of each position and
  hands them out in breadth-first order. Enqueue and dequeue are O(1).
- **Stack (LIFO, linked nodes):** keeps track of the sequence of moves currently
  being simulated during lookahead (push when going deeper, pop when
  backtracking). It also stores the history of moves played by the AI. Push and
  pop are O(1).
- **Greedy evaluation:** each simulated position is scored from the AI's point of
  view using material (man = 100, king = 300), advancement toward promotion, and
  control of the center of the board.
- **Lookahead:** the AI simulates 3 plies, assuming the opponent also picks its
  best reply, and chooses the first move of the sequence with the best outcome.
  Faster wins and slower losses are preferred. Ties are broken randomly.

## Project structure

```
main.py       Entry point and game loop
game.py       Board state, rules, captures, promotion, win/draw conditions
opponent.py   Queue, Stack and the AI opponent (CheckersAI)
ui.py         Pygame rendering and information panel
tests.py      Unit tests for data structures, game rules and the AI
```

## Running the tests

```
python tests.py
```

## Notes

The opponent module only depends on `game.py` (`Game` and `Move`) and never on
Pygame, so it can be tested on its own.
