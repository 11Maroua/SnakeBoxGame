"""
Script de benchmark pour comparer les différentes stratégies.

Usage:
    python benchmark.py

Compare toutes les stratégies entre elles sur plusieurs parties.
"""

from game import Game
from strategy import STRATEGIES
from utils import random_erdos_renyi, pick_random_start
import time


def benchmark_matchup(strategy1_name, strategy2_name, num_games=20, graph_size=30, edge_prob=0.08):
    """
    Fait jouer deux stratégies l'une contre l'autre plusieurs fois.
    
    :param strategy1_name: Nom de la première stratégie
    :param strategy2_name: Nom de la deuxième stratégie
    :param num_games: Nombre de parties à jouer
    :param graph_size: Taille du graphe
    :param edge_prob: Probabilité d'arête (Erdos-Renyi)
    :return: Tuple (victoires_s1, victoires_s2, temps_moyen)
    """
    strategy1 = STRATEGIES[strategy1_name]()
    strategy2 = STRATEGIES[strategy2_name]()
    
    wins_s1 = 0
    wins_s2 = 0
    total_time = 0
    
    print(f"\n{'='*60}")
    print(f"Match: {strategy1_name} vs {strategy2_name}")
    print(f"Parties: {num_games}, Graphe: {graph_size} sommets, p={edge_prob}")
    print(f"{'='*60}")
    
    for i in range(num_games):
        # Génère un graphe aléatoire différent pour chaque partie
        G = random_erdos_renyi(graph_size, edge_prob, seed=i)
        a, b = pick_random_start(G, seed=i)
        
        game = Game(G, a, b)
        
        start_time = time.time()
        winner = game.play_game(strategy1, strategy2, verbose=False)
        elapsed = time.time() - start_time
        
        total_time += elapsed
        
        if winner == 0:
            wins_s1 += 1
            result = "✓"
        else:
            wins_s2 += 1
            result = "✗"
        
        # Affiche le progrès
        if (i + 1) % 5 == 0 or i == 0:
            print(f"  Partie {i+1:2d}: {result} (durée: {elapsed:.2f}s)")
    
    avg_time = total_time / num_games
    win_rate_s1 = (wins_s1 / num_games) * 100
    win_rate_s2 = (wins_s2 / num_games) * 100
    
    print(f"\n{'-'*60}")
    print(f"RÉSULTATS:")
    print(f"  {strategy1_name:12s}: {wins_s1:2d}/{num_games} ({win_rate_s1:.1f}%)")
    print(f"  {strategy2_name:12s}: {wins_s2:2d}/{num_games} ({win_rate_s2:.1f}%)")
    print(f"  Temps moyen: {avg_time:.2f}s par partie")
    print(f"{'-'*60}")
    
    return wins_s1, wins_s2, avg_time


def full_tournament(strategies, num_games=10):
    """
    Fait un tournoi complet : chaque stratégie contre chaque autre.
    
    :param strategies: Liste des noms de stratégies à comparer
    :param num_games: Nombre de parties par match
    """
    print("\n" + "="*70)
    print(" "*20 + "TOURNOI COMPLET")
    print("="*70)
    
    # Matrice de résultats
    results = {s: {"wins": 0, "losses": 0, "total_time": 0} for s in strategies}
    
    # Chaque stratégie contre chaque autre
    for i, s1 in enumerate(strategies):
        for j, s2 in enumerate(strategies):
            if i < j:  # Évite les doublons et les matchs contre soi-même
                wins_s1, wins_s2, avg_time = benchmark_matchup(s1, s2, num_games)
                
                results[s1]["wins"] += wins_s1
                results[s1]["losses"] += wins_s2
                results[s1]["total_time"] += avg_time * num_games
                
                results[s2]["wins"] += wins_s2
                results[s2]["losses"] += wins_s1
                results[s2]["total_time"] += avg_time * num_games
    
    # Affiche le classement final
    print("\n" + "="*70)
    print(" "*25 + "CLASSEMENT FINAL")
    print("="*70)
    print(f"{'Stratégie':<15} {'Victoires':<10} {'Défaites':<10} {'Win Rate':<12} {'Temps moy.'}")
    print("-"*70)
    
    # Trie par taux de victoire
    sorted_results = sorted(results.items(), 
                          key=lambda x: x[1]["wins"] / (x[1]["wins"] + x[1]["losses"]) if x[1]["wins"] + x[1]["losses"] > 0 else 0,
                          reverse=True)
    
    for strategy, stats in sorted_results:
        total_games = stats["wins"] + stats["losses"]
        win_rate = (stats["wins"] / total_games * 100) if total_games > 0 else 0
        avg_time = stats["total_time"] / total_games if total_games > 0 else 0
        
        print(f"{strategy:<15} {stats['wins']:<10} {stats['losses']:<10} {win_rate:>5.1f}%       {avg_time:>6.2f}s")
    
    print("="*70)


def quick_test():
    """
    Test rapide pour vérifier que tout fonctionne.
    Compare chaque stratégie contre random sur 5 parties.
    """
    print("\n" + "="*60)
    print(" "*20 + "TEST RAPIDE")
    print("="*60)
    
    strategies = ["random", "greedy", "minimax", "montecarlo"]
    
    for strategy in strategies:
        if strategy == "random":
            continue
        benchmark_matchup(strategy, "random", num_games=5, graph_size=20, edge_prob=0.1)


if __name__ == "__main__":
    import sys
    
    # Choix du mode selon l'argument
    if len(sys.argv) > 1 and sys.argv[1] == "full":
        # Tournoi complet (peut être long !)
        strategies = ["random", "greedy", "minimax", "montecarlo"]
        full_tournament(strategies, num_games=10)
    elif len(sys.argv) > 1 and sys.argv[1] == "quick":
        # Test rapide
        quick_test()
    else:
        # Par défaut : quelques matchs intéressants
        print("\n🎮 Benchmark des stratégies Snake-in-the-Box")
        print("=" * 60)
        print("Usage:")
        print("  python benchmark.py         → Matchs sélectionnés")
        print("  python benchmark.py quick   → Test rapide")
        print("  python benchmark.py full    → Tournoi complet")
        print("=" * 60)
        
        # Quelques matchs intéressants
        benchmark_matchup("greedy", "random", num_games=15)
        benchmark_matchup("minimax", "greedy", num_games=15)
        benchmark_matchup("montecarlo", "greedy", num_games=15)
        benchmark_matchup("montecarlo", "minimax", num_games=10)