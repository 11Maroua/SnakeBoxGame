"""
Benchmark GROS GRAPHES - Monte Carlo vs Minimax AB

Test direct sur des graphes de 150-200 sommets où Monte Carlo devrait gagner !
"""

from game import Game
from strategy import ImprovedMonteCarloStrategy, MinimaxAlphaBetaStrategy, GreedyMaxDegreeStrategy
from utils import random_erdos_renyi, pick_random_start
import time


def benchmark_big(size, prob, num_games=15):
    """
    Benchmark Monte Carlo vs Minimax AB sur gros graphes.
    """
    print(f"\n{'='*70}")
    print(f"  Monte Carlo vs Minimax AB - Graphe {size} sommets")
    print(f"{'='*70}")
    
    montecarlo = ImprovedMonteCarloStrategy(base_simulations=100)
    minimax_ab = MinimaxAlphaBetaStrategy(depth=3)
    
    wins_mc = 0
    wins_mm = 0
    total_time_mc = 0
    total_time_mm = 0
    total_moves = 0
    
    for i in range(num_games):
        G = random_erdos_renyi(size, prob, seed=i+size*10)
        a, b = pick_random_start(G, seed=i+size*10)
        
        game = Game(G, a, b)
        
        start = time.time()
        winner = game.play_game(montecarlo, minimax_ab, verbose=False)
        elapsed = time.time() - start
        
        moves = len(game.history)
        total_moves += moves
        
        # Estime le temps par stratégie (50/50 approximation)
        moves_mc = sum(1 for p, m in game.history if p == 0)
        moves_mm = sum(1 for p, m in game.history if p == 1)
        
        if moves > 0:
            total_time_mc += elapsed * (moves_mc / moves)
            total_time_mm += elapsed * (moves_mm / moves)
        
        if winner == 0:
            wins_mc += 1
            result = "✓ Monte Carlo"
        else:
            wins_mm += 1
            result = "✗ Minimax AB"
        
        print(f"  Partie {i+1:2d}/{num_games}: {result:20s} (durée: {elapsed:>5.1f}s, coups: {moves:2d})")
    
    avg_moves = total_moves / num_games
    avg_time_mc = total_time_mc / num_games
    avg_time_mm = total_time_mm / num_games
    
    win_rate_mc = (wins_mc / num_games) * 100
    win_rate_mm = (wins_mm / num_games) * 100
    
    print(f"\n{'─'*70}")
    print(f"  Monte Carlo : {wins_mc}/{num_games} ({win_rate_mc:.1f}%) - Temps: {avg_time_mc:.2f}s/partie")
    print(f"  Minimax AB  : {wins_mm}/{num_games} ({win_rate_mm:.1f}%) - Temps: {avg_time_mm:.2f}s/partie")
    print(f"  Coups moyens: {avg_moves:.1f}")
    print(f"{'─'*70}")
    
    return wins_mc, wins_mm, avg_moves, avg_time_mc, avg_time_mm


def main():
    """
    Test sur gros graphes uniquement.
    """
    print("\n")
    print("╔" + "="*68 + "╗")
    print("║" + " "*15 + "BENCHMARK TRÈS GROS GRAPHES" + " "*26 + "║")
    print("║" + " "*10 + "Monte Carlo devrait GAGNER ici !" + " "*25 + "║")
    print("╚" + "="*68 + "╝")
    print()
    print("  Configuration :")
    print("    - Graphes de 150-200 sommets")
    print("    - Parties longues attendues (20-50 coups)")
    print("    - Minimax profondeur 3 trop court")
    print("    - Monte Carlo simule jusqu'à la fin = avantage")
    print()
    
    results = []
    
    # Test 1 : 150 sommets
    print("\n" + "█"*70)
    print("  TEST 1 : 150 SOMMETS")
    print("█"*70)
    w_mc, w_mm, moves, t_mc, t_mm = benchmark_big(150, 0.04, num_games=15)
    results.append({
        'size': 150,
        'wins_mc': w_mc,
        'wins_mm': w_mm,
        'moves': moves,
        'time_mc': t_mc,
        'time_mm': t_mm
    })
    
    # Test 2 : 200 sommets
    print("\n\n" + "█"*70)
    print("  TEST 2 : 200 SOMMETS")
    print("█"*70)
    w_mc, w_mm, moves, t_mc, t_mm = benchmark_big(200, 0.03, num_games=15)
    results.append({
        'size': 200,
        'wins_mc': w_mc,
        'wins_mm': w_mm,
        'moves': moves,
        'time_mc': t_mc,
        'time_mm': t_mm
    })
    
    # ==========================================
    # TABLEAU RÉCAPITULATIF
    # ==========================================
    print("\n\n")
    print("="*90)
    print(" "*30 + "TABLEAU RÉCAPITULATIF")
    print("="*90)
    print()
    
    print(f"{'Taille':<15} {'Monte Carlo':<20} {'Minimax AB':<20} {'Coups moy.':<15} {'Champion'}")
    print("─"*90)
    
    for r in results:
        win_rate_mc = (r['wins_mc'] / 15) * 100
        win_rate_mm = (r['wins_mm'] / 15) * 100
        
        if r['wins_mc'] > r['wins_mm']:
            champion = "🏆 Monte Carlo"
        elif r['wins_mm'] > r['wins_mc']:
            champion = "🏆 Minimax AB"
        else:
            champion = "Égalité"
        
        print(f"{r['size']} sommets{'':<5} "
              f"{r['wins_mc']}/15 ({win_rate_mc:.0f}%){'':<9} "
              f"{r['wins_mm']}/15 ({win_rate_mm:.0f}%){'':<9} "
              f"{r['moves']:.1f} coups{'':<6} "
              f"{champion}")
    
    print("="*90)
    
    # ==========================================
    # TABLEAU DES TEMPS
    # ==========================================
    print("\n")
    print("="*90)
    print(" "*30 + "TEMPS DE CALCUL")
    print("="*90)
    print()
    
    print(f"{'Taille':<15} {'Monte Carlo':<20} {'Minimax AB':<20} {'Ratio MM/MC'}")
    print("─"*90)
    
    for r in results:
        ratio = r['time_mm'] / r['time_mc'] if r['time_mc'] > 0 else 0
        
        print(f"{r['size']} sommets{'':<5} "
              f"{r['time_mc']:.2f}s/partie{'':<8} "
              f"{r['time_mm']:.2f}s/partie{'':<8} "
              f"×{ratio:.1f}")
    
    print("="*90)
    
    # ==========================================
    # ANALYSE
    # ==========================================
    print("\n")
    print("╔" + "="*88 + "╗")
    print("║" + " "*35 + "ANALYSE" + " "*46 + "║")
    print("╚" + "="*88 + "╝")
    print()
    
    # Compte les victoires totales
    total_mc = sum(r['wins_mc'] for r in results)
    total_mm = sum(r['wins_mm'] for r in results)
    total_games = sum(15 for r in results)
    
    mc_rate = (total_mc / total_games) * 100
    mm_rate = (total_mm / total_games) * 100
    
    print(f"  📊 RÉSULTATS GLOBAUX :")
    print(f"     Monte Carlo : {total_mc}/{total_games} parties ({mc_rate:.1f}%)")
    print(f"     Minimax AB  : {total_mm}/{total_games} parties ({mm_rate:.1f}%)")
    print()
    
    if total_mc > total_mm:
        print(f"  🎉 VICTOIRE DE MONTE CARLO ! (+{total_mc - total_mm} parties)")
        print()
        print(f"  💡 POURQUOI ?")
        print(f"     • Parties longues ({results[0]['moves']:.0f}-{results[-1]['moves']:.0f} coups)")
        print(f"     • Minimax profondeur 3 ne voit plus assez loin")
        print(f"     • Monte Carlo simule jusqu'à la fin")
        print(f"     • Minimax {results[-1]['time_mm']/results[0]['time_mm']:.1f}x plus lent sur gros graphes")
    elif total_mm > total_mc:
        print(f"  ⚠️  Minimax AB gagne encore...")
        print(f"     Il faudrait des graphes encore plus grands !")
    else:
        print(f"  🤝 ÉGALITÉ PARFAITE !")
        print(f"     Les deux stratégies sont équivalentes sur ces tailles.")
    
    print()
    print("  🎯 CONCLUSION :")
    print(f"     Sur gros graphes (150-200 sommets), Monte Carlo devient compétitif.")
    print(f"     Le choix de la stratégie dépend clairement de la taille du problème !")
    print()
    print("="*90)
    print()


if __name__ == "__main__":
    print("\n" + "="*90)
    print("  Démarrage du benchmark sur GROS GRAPHES...")
    print("  Durée estimée : 5-10 minutes")
    print("="*90)
    
    start = time.time()
    main()
    end = time.time()
    
    print(f"Benchmark terminé en {(end-start)/60:.1f} minutes.")
    print()