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

def _minimax(self, state: GameState, depth: int, is_maximizing: bool, player: int) -> float:
    # ARRÊT 1 : Profondeur 0 atteinte
    if depth == 0:
        return self._evaluate_state(state, player)
    
    current_player = player if is_maximizing else (1 - player)
    legal_moves = self._get_legal_moves_list(state, current_player)
    
    # ARRÊT 2 : Pas de coups légaux = fin de partie
    if not legal_moves:
        if is_maximizing:
            return -10000  # On perd
        else:
            return 10000   # Adversaire perd = on gagne
    
    # NIVEAU MAX : Notre tour
    if is_maximizing:
        max_eval = float('-inf')
        for move in legal_moves:
            # Simule le coup
            new_state = state.copy()
            apply_move(new_state, current_player, move)
            
            # Évalue récursivement (tour de l'adversaire = MIN)
            eval_score = self._minimax(new_state, depth - 1, False, player)
            
            # Garde le meilleur score
            max_eval = max(max_eval, eval_score)
        return max_eval
    
    # NIVEAU MIN : Tour de l'adversaire
    else:
        min_eval = float('inf')
        for move in legal_moves:
            # Simule le coup adverse
            new_state = state.copy()
            apply_move(new_state, current_player, move)
            
            # Évalue récursivement (retour à notre tour = MAX)
            eval_score = self._minimax(new_state, depth - 1, True, player)
            
            # L'adversaire choisit le pire pour nous
            min_eval = min(min_eval, eval_score)
        return min_eval


# Registry of available strategies
STRATEGIES = {
    "random": RandomStrategy,
    "greedy": GreedyMaxDegreeStrategy,
}
