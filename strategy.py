#Groupe: NAIT SLIMANI Maroua & ABID Ikram M1 DS
#Utilisation de LLM !!

from typing import List, Optional
from logic import GameState, Move, is_move_legal, apply_move
import random


class Strategy:
    def select_move(self, state: GameState, player: int, legal_moves: List[Move]) -> Optional[Move]:
        raise NotImplementedError
    

class RandomStrategy(Strategy):

    def select_move(self, state: GameState, player: int, legal_moves: List[Move]) -> Optional[Move]:
        if not legal_moves:
            return None
        return random.choice(legal_moves)


class GreedyMaxDegreeStrategy(Strategy):
    """
    Stratégie Greedy : choisit le coup qui maximise le nombre de voisins libres.
    """
    def _free_neighbors_after(self, state: GameState, player: int, move: Move) -> int:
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


# ====================================================================================
# STRATÉGIE 1 : MINIMAX AVEC ALPHA-BETA PRUNING
# ====================================================================================

class MinimaxAlphaBetaStrategy(Strategy):
    
    def __init__(self, depth: int = 3):
        self.depth = depth
    
    def _evaluate_state(self, state: GameState, player: int) -> float:
        opponent = 1 - player
        my_moves = self._count_legal_moves(state, player)
        opp_moves = self._count_legal_moves(state, opponent)
        
        if opp_moves == 0:
            return 10000
        if my_moves == 0:
            return -10000
        
        mobility = my_moves - opp_moves
        mobility_squared = mobility * abs(mobility) * 0.5
        length_diff = len(state.snakes[player]) - len(state.snakes[opponent])
        
        return mobility * 10 + mobility_squared + length_diff * 2
    
    def _count_legal_moves(self, state: GameState, player: int) -> int:
        endpoint = state.endpoints[player]
        if endpoint is None:
            return 0
        
        count = 0
        for neighbor in state.G[endpoint]:
            if neighbor not in state.occupied:
                move = Move(from_node=endpoint, to_node=neighbor)
                if is_move_legal(state, player, move):
                    count += 1
        return count
    
    def _get_legal_moves_list(self, state: GameState, player: int) -> List[Move]:
        endpoint = state.endpoints[player]
        if endpoint is None:
            return []
        
        moves = []
        for neighbor in state.G[endpoint]:
            if neighbor not in state.occupied:
                move = Move(from_node=endpoint, to_node=neighbor)
                if is_move_legal(state, player, move):
                    moves.append(move)
        return moves
    
    def _minimax_alpha_beta(self, state: GameState, depth: int, 
                           alpha: float, beta: float, 
                           is_maximizing: bool, player: int) -> float:
        
        if depth == 0:
            return self._evaluate_state(state, player)
        
        current_player = player if is_maximizing else (1 - player)
        legal_moves = self._get_legal_moves_list(state, current_player)
        
        if not legal_moves:
            if is_maximizing:
                return -10000
            else:
                return 10000 
        
        if is_maximizing:
            max_eval = float('-inf')
            
            for move in legal_moves:
                new_state = state.copy()
                apply_move(new_state, current_player, move)
                
                eval_score = self._minimax_alpha_beta(new_state, depth - 1, 
                                                     alpha, beta, False, player)
                
                max_eval = max(max_eval, eval_score)
                
                alpha = max(alpha, eval_score)
                
                if beta <= alpha:
                    break
            
            return max_eval
        
        else:
            min_eval = float('inf')
            
            for move in legal_moves:
                new_state = state.copy()
                apply_move(new_state, current_player, move)
                
                eval_score = self._minimax_alpha_beta(new_state, depth - 1, 
                                                     alpha, beta, True, player)
                
                min_eval = min(min_eval, eval_score)
                
                beta = min(beta, eval_score)
                
                if beta <= alpha:
                    break
            
            return min_eval
    
    def select_move(self, state: GameState, player: int, legal_moves: List[Move]) -> Optional[Move]:
       
        if not legal_moves:
            return None
        
        best_move = None
        best_score = float('-inf')
        alpha = float('-inf')
        beta = float('inf')
        
        for move in legal_moves:
            new_state = state.copy()
            apply_move(new_state, player, move)
            
            score = self._minimax_alpha_beta(new_state, self.depth - 1, 
                                           alpha, beta, False, player)
            
            if score > best_score:
                best_score = score
                best_move = move
            
            alpha = max(alpha, score)
        
        return best_move


# ====================================================================================
# STRATÉGIE 2 : MONTE CARLO 
# ====================================================================================

class ImprovedMonteCarloStrategy(Strategy):
    """
    Stratégie Monte Carlo avec des améliorations majeures inspiré du cours 
    de Métaheuristiques.
    
    On a gardé le principe de base :
    - Pour chaque coup possible, on simule N parties aléatoires
    - On compte combien de fois on gagne avec ce coup
    - On choisit le coup avec le meilleur taux de victoire
    
    LES idées qu'on a ajoutées:
    
    1. Au lieu de jouer purement aléatoirement, on utilise l'heuristique 
       (greedy) 70% du temps. Les simulations sont ainsi plus réalistes.
    
    2. Si un coup a un taux de victoire clairement inférieur aux autres après
       30 simulations, on arrête de le tester (économie de temps).
    
    3. On s'est inspiré de réactive GRASP qu'on a vu en Métaheuristiques 
      pour mieux choisir le nombre de simulations selon la situation :
       - Début de partie : moins de simulations
       - Fin de partie : plus de simulations (décisions critiques)
       - Peu de choix : plus de simulations par coup
       - Beaucoup de choix : moins de simulations par coup
    """
    
    def __init__(self, base_simulations: int = 100, max_depth: int = 200):
        self.base_simulations = base_simulations
        self.max_depth = max_depth
    
    def _heuristic_value(self, state: GameState, player: int, move: Move) -> float:
        sim_state = state.copy()
        apply_move(sim_state, player, move)
        
        endpoint = move.to_node
        free_neighbors = sum(
            1 for neighbor in sim_state.G[endpoint]
            if neighbor not in sim_state.occupied
        )
        
        return free_neighbors
    
    def _get_legal_moves_list(self, state: GameState, player: int) -> List[Move]:
        endpoint = state.endpoints[player]
        if endpoint is None:
            return []
        
        moves = []
        for neighbor in state.G[endpoint]:
            if neighbor not in state.occupied:
                move = Move(from_node=endpoint, to_node=neighbor)
                if is_move_legal(state, player, move):
                    moves.append(move)
        return moves
    
    def _smart_move_choice(self, state: GameState, player: int, 
                          legal_moves: List[Move]) -> Move:
        
        if random.random() < 0.3 or len(legal_moves) == 1:
            return random.choice(legal_moves)
        
        best_score = -1
        best_moves = []
        
        for move in legal_moves:
            score = self._heuristic_value(state, player, move)
            if score > best_score:
                best_score = score
                best_moves = [move]
            elif score == best_score:
                best_moves.append(move)
        
        return random.choice(best_moves)
    
    def _simulate_game(self, state: GameState, starting_player: int, 
                            original_player: int) -> int:
    
        sim_state = state.copy()
        current_player = starting_player
        depth = 0
        
        while depth < self.max_depth:
            legal_moves = self._get_legal_moves_list(sim_state, current_player)
            
            if not legal_moves:
                return 1 - current_player
            
            move = self._smart_move_choice(sim_state, current_player, legal_moves)
            
            apply_move(sim_state, current_player, move)
            
            current_player = 1 - current_player
            depth += 1
        
        len_p0 = len(sim_state.snakes[0])
        len_p1 = len(sim_state.snakes[1])
        
        if len_p0 > len_p1:
            return 0
        elif len_p1 > len_p0:
            return 1
        else:
            return original_player
    
    def _adaptive_simulations(self, state: GameState, num_moves: int) -> int:
        
        total_nodes = len(state.nodes)
        occupied = len(state.occupied)
        game_progress = occupied / total_nodes  
        
        base = int(self.base_simulations * (0.5 + game_progress))
        
        if num_moves <= 2:
            return int(base * 1.5)
        elif num_moves >= 5:
            return int(base * 0.8)
        else:
            return base
    
    def select_move(self, state: GameState, player: int, legal_moves: List[Move]) -> Optional[Move]:
       
        if not legal_moves:
            return None
        
        if len(legal_moves) == 1:
            return legal_moves[0]
        
        moves_with_heuristic = [
            (move, self._heuristic_value(state, player, move))
            for move in legal_moves
        ]
        moves_with_heuristic.sort(key=lambda x: x[1], reverse=True)
        sorted_moves = [m for m, _ in moves_with_heuristic]
        
        num_simulations = self._adaptive_simulations(state, len(legal_moves))
        
        move_stats = {}
        best_win_rate = 0.0
        
        for move in sorted_moves:
            wins = 0
            trials = 0
            
            for sim_num in range(num_simulations):
                sim_state = state.copy()
                apply_move(sim_state, player, move)
                
                opponent = 1 - player
                winner = self._simulate_game(sim_state, opponent, player)
                
                trials += 1
                if winner == player:
                    wins += 1
                
                if sim_num >= 30:
                    current_rate = wins / trials
                    if current_rate < best_win_rate - 0.2:
                        break
            
            win_rate = wins / trials if trials > 0 else 0
            move_stats[move] = {
                "wins": wins,
                "trials": trials,
                "win_rate": win_rate
            }
            
            best_win_rate = max(best_win_rate, win_rate)
        
        best_move = max(move_stats, key=lambda m: move_stats[m]["win_rate"])
        
        return best_move


# ====================================================================================
# REGISTRE DES STRATÉGIES
# ====================================================================================
STRATEGIES = {
    "random": RandomStrategy,
    "greedy": GreedyMaxDegreeStrategy,
    "minimax_ab": MinimaxAlphaBetaStrategy,      
    "montecarlo": ImprovedMonteCarloStrategy,
}