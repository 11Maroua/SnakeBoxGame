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


class MinimaxStrategy(Strategy):
    """
    Stratégie Minimax avec profondeur 2.
    
    PRINCIPE :
    - Pour chaque coup possible, on simule ce qui se passerait si :
      1. Je joue ce coup (niveau MAX)
      2. L'adversaire répond avec son meilleur coup (niveau MIN)
    - On évalue chaque scénario avec une fonction d'évaluation
    - On choisit le coup qui nous garantit le meilleur score même si 
      l'adversaire joue parfaitement contre nous
    
    FONCTION D'ÉVALUATION :
    Score = (mes_options - options_adversaire)
    où options = nombre de coups légaux disponibles
    
    Plus j'ai d'options et moins l'adversaire en a, mieux c'est !
    """
    
    def __init__(self, depth: int = 2):
        """
        :param depth: Profondeur de recherche (2 = je joue puis adversaire répond)
        """
        self.depth = depth
    
    def _evaluate_state(self, state: GameState, player: int) -> float:
        """
        Évalue un état du jeu du point de vue du joueur.
        
        :param state: État du jeu à évaluer
        :param player: Le joueur pour qui on évalue (nous)
        :return: Score positif = bon pour nous, négatif = bon pour adversaire
        """
        opponent = 1 - player
        
        # Compte les coups légaux pour chaque joueur
        my_moves = self._count_legal_moves(state, player)
        opp_moves = self._count_legal_moves(state, opponent)
        
        # Si l'adversaire n'a plus de coups, on a gagné !
        if opp_moves == 0:
            return 10000
        
        # Si je n'ai plus de coups, j'ai perdu
        if my_moves == 0:
            return -10000
        
        # Sinon, on privilégie avoir plus d'options que l'adversaire
        return my_moves - opp_moves
    
    def _count_legal_moves(self, state: GameState, player: int) -> int:
        """
        Compte le nombre de coups légaux pour un joueur.
        
        :param state: État du jeu
        :param player: Le joueur
        :return: Nombre de coups légaux
        """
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
        """
        Génère la liste des coups légaux pour un joueur.
        
        :param state: État du jeu
        :param player: Le joueur
        :return: Liste des coups légaux
        """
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
    
    def _minimax(self, state: GameState, depth: int, is_maximizing: bool, player: int) -> float:
        """
        Algorithme Minimax récursif.
        
        :param state: État actuel du jeu
        :param depth: Profondeur restante à explorer
        :param is_maximizing: True si c'est notre tour (MAX), False si c'est l'adversaire (MIN)
        :param player: Le joueur pour qui on optimise (toujours le même = nous)
        :return: Score évalué
        """
        # Condition d'arrêt : profondeur 0 ou partie terminée
        if depth == 0:
            return self._evaluate_state(state, player)
        
        current_player = player if is_maximizing else (1 - player)
        legal_moves = self._get_legal_moves_list(state, current_player)
        
        # Si pas de coups légaux, le joueur actuel perd
        if not legal_moves:
            # Si c'est nous qui perdons, score très négatif
            if is_maximizing:
                return -10000
            # Si c'est l'adversaire qui perd, score très positif
            else:
                return 10000
        
        if is_maximizing:
            # Niveau MAX : on cherche à maximiser le score
            max_eval = float('-inf')
            for move in legal_moves:
                # Simule le coup
                new_state = state.copy()
                apply_move(new_state, current_player, move)
                
                # Évalue récursivement (c'est maintenant au tour de l'adversaire = MIN)
                eval_score = self._minimax(new_state, depth - 1, False, player)
                max_eval = max(max_eval, eval_score)
            
            return max_eval
        else:
            # Niveau MIN : l'adversaire cherche à minimiser notre score
            min_eval = float('inf')
            for move in legal_moves:
                # Simule le coup de l'adversaire
                new_state = state.copy()
                apply_move(new_state, current_player, move)
                
                # Évalue récursivement (retour à notre tour = MAX)
                eval_score = self._minimax(new_state, depth - 1, True, player)
                min_eval = min(min_eval, eval_score)
            
            return min_eval
    
    def select_move(self, state: GameState, player: int, legal_moves: List[Move]) -> Optional[Move]:
        """
        Sélectionne le meilleur coup en utilisant Minimax.
        
        :param state: État actuel du jeu
        :param player: Notre numéro de joueur
        :param legal_moves: Liste des coups légaux
        :return: Le meilleur coup trouvé
        """
        if not legal_moves:
            return None
        
        best_move = None
        best_score = float('-inf')
        
        # Évalue chaque coup possible
        for move in legal_moves:
            # Simule le coup
            new_state = state.copy()
            apply_move(new_state, player, move)
            
            # Évalue ce coup en supposant que l'adversaire joue optimalement
            # depth-1 car on a déjà joué un coup
            score = self._minimax(new_state, self.depth - 1, False, player)
            
            # Garde le meilleur coup
            if score > best_score:
                best_score = score
                best_move = move
        
        return best_move


# Registry of available strategies
STRATEGIES = {
    "random": RandomStrategy,
    "greedy": GreedyMaxDegreeStrategy,
    "minimax": MinimaxStrategy,
}