from typing import List, Optional
from logic import GameState, Move, is_move_legal, apply_move
import random


class Strategy:
    """Base class for all strategies."""
    def select_move(self, state: GameState, player: int, legal_moves: List[Move]) -> Optional[Move]:
        raise NotImplementedError


class RandomStrategy(Strategy):
    """Pick a random legal move."""
    def select_move(self, state: GameState, player: int, legal_moves: List[Move]) -> Optional[Move]:
        if not legal_moves:
            return None
        return random.choice(legal_moves)


class GreedyMaxDegreeStrategy(Strategy):
    """
    Pick the move that gives your endpoint the highest number
    of free neighbors after the move.
    """
    def _free_neighbors_after(self, state: GameState, player: int, move: Move) -> int:
        # Simule le coup pour évaluer la situation future
        st = state.copy()
        apply_move(st, player, move)
        cur = move.to_node
        return sum(
            1
            for w in st.G[cur]
            if w not in st.occupied and is_move_legal(st, player, Move(from_node=cur, to_node=w))
        )

    def select_move(self, state: GameState, player: int, legal_moves: List[Move]) -> Optional[Move]:
        if not legal_moves:
            return None
        best_score = -1
        best_moves = []
        for mv in legal_moves:
            score = self._free_neighbors_after(state, player, mv)
            if score > best_score:
                best_score = score
                best_moves = [mv]
            elif score == best_score:
                best_moves.append(mv)
        return random.choice(best_moves)


# Registry of available strategies
STRATEGIES = {
    "random": RandomStrategy,
    "greedy": GreedyMaxDegreeStrategy,
}
