import random
import unittest

from game import Game, WHITE, BLACK
from opponent import Queue, Stack, CheckersAI


class TestDataStructures(unittest.TestCase):
    def test_queue_is_fifo(self):
        q = Queue()
        for i in range(3):
            q.enqueue(i)
        self.assertEqual([q.dequeue() for _ in range(3)], [0, 1, 2])
        self.assertTrue(q.is_empty())
        with self.assertRaises(IndexError):
            q.dequeue()

    def test_stack_is_lifo(self):
        s = Stack()
        for i in range(3):
            s.push(i)
        self.assertEqual(s.to_list(), [0, 1, 2])
        self.assertEqual([s.pop() for _ in range(3)], [2, 1, 0])
        with self.assertRaises(IndexError):
            s.pop()


class TestGameRules(unittest.TestCase):
    def test_initial_position(self):
        g = Game()
        self.assertEqual(g.count(WHITE), (12, 0))
        self.assertEqual(g.count(BLACK), (12, 0))
        self.assertEqual(len(g.legal_moves()), 7)

    def test_capture_is_mandatory(self):
        g = Game.from_layout([
            "........", "........", "........", "........",
            "...b....", "..w.....", "........", "........"], WHITE)
        moves = g.legal_moves()
        self.assertTrue(all(m.is_capture for m in moves))

    def test_multi_jump(self):
        g = Game.from_layout([
            "........", "........", "........", "..b.....",
            "........", "..b.....", "...w....", "........"], WHITE)
        best = max(g.legal_moves(), key=lambda m: len(m.captures))
        self.assertEqual(len(best.captures), 2)

    def test_promotion(self):
        g = Game.from_layout([
            "........", ".w......", "........", "........",
            "........", "........", "........", ".....b.."], WHITE)
        g.apply(g.legal_moves()[0])
        self.assertTrue(any(p == "W" for p in g.board[0]))


class TestOpponent(unittest.TestCase):
    def test_takes_free_capture(self):
        g = Game.from_layout([
            "........", "........", "........", "..b.....",
            "...w....", "........", "........", "........"], BLACK)
        ai = CheckersAI(BLACK)
        self.assertEqual(len(ai.choose_move(g).captures), 1)

    def test_avoids_losing_a_piece(self):
        g = Game.from_layout([
            "........", "........", "........", "..b.....",
            "........", "....w...", "........", "........"], BLACK)
        ai = CheckersAI(BLACK, depth=3)
        for _ in range(10):
            self.assertEqual(ai.choose_move(g).end, (4, 1))

    def test_wrong_turn_raises(self):
        with self.assertRaises(ValueError):
            CheckersAI(BLACK).choose_move(Game())

    def test_history_uses_stack(self):
        g = Game()
        g.apply(g.legal_moves()[0])
        ai = CheckersAI(BLACK)
        move = ai.play_turn(g)
        self.assertEqual(ai.show_history(), [move])
        self.assertEqual(ai.undo_last_move(), move)
        self.assertIsNone(ai.undo_last_move())

    def test_ai_beats_random_player(self):
        random.seed(1)
        ai_wins = 0
        for _ in range(4):
            g, ai = Game(), CheckersAI(BLACK, depth=2)
            for _ in range(300):
                if g.winner() is not None:
                    break
                if g.turn == BLACK:
                    ai.play_turn(g)
                else:
                    g.apply(random.choice(g.legal_moves()))
            ai_wins += g.winner() == BLACK
        self.assertGreaterEqual(ai_wins, 3)


if __name__ == "__main__":
    unittest.main()
