import argparse
import random
from utils import random_erdos_renyi, hypercube, pick_random_start
from game import Game
from strategy import STRATEGIES


def build_graph(graph: str, n: int, p: float, d: int, seed: int):
    if graph == "erdos":
        return random_erdos_renyi(n, p, seed=seed)
    if graph == "cube":
        return hypercube(d)
    raise ValueError("graph must be 'erdos' or 'cube'")


def play_one(G, sA_cls, sB_cls, start_player: int, seed: int, verbose: bool = False) -> int:
    a, b = pick_random_start(G, seed=seed)
    game = Game(G, a, b)
    if start_player == 0:
        winner = game.play_game(sA_cls(), sB_cls(), verbose=verbose)
        return 0 if winner == 0 else 1
    else:
        winner = game.play_game(sB_cls(), sA_cls(), verbose=verbose)
        return 1 if winner == 0 else 0


def evaluate(s0_name: str, s1_name: str, graph: str, n: int, p: float, d: int,
             games: int, seed: int | None, verbose: bool):
    rnd = random.Random(seed)
    s0_cls = STRATEGIES[s0_name]
    s1_cls = STRATEGIES[s1_name]
    wins = {s0_name: 0, s1_name: 0}

    for i in range(games):
        g_seed = rnd.randrange(10**9)
        G = build_graph(graph, n, p, d, seed=g_seed)
        start_player = i % 2
        winner_idx = play_one(G, s0_cls, s1_cls, start_player, seed=g_seed, verbose=verbose)
        winner_name = s0_name if winner_idx == 0 else s1_name
        wins[winner_name] += 1
        if verbose:
            print(f"Game {i+1}/{games} – starter=P{start_player} – winner={winner_name}")

    total = games
    w0, w1 = wins[s0_name], wins[s1_name]
    r0 = w0 / total if total else 0.0
    r1 = w1 / total if total else 0.0

    print("\n=== Evaluation Summary ===")
    print(f"Graph       : {graph} (n={n}, p={p} | d={d})")
    print(f"Strategies  : {s0_name} vs {s1_name}")
    print(f"Games       : {games} (starter alterné)")
    print(f"Results     : {s0_name} {w0}/{total}  ({r0:.1%})")
    print(f"              {s1_name} {w1}/{total}  ({r1:.1%})")


def parse_args():
    ap = argparse.ArgumentParser(description="Evaluate strategies by running multiple games.")
    ap.add_argument("--s0", type=str, default="random", choices=STRATEGIES.keys(), help="Strategy for player A")
    ap.add_argument("--s1", type=str, default="greedy", choices=STRATEGIES.keys(), help="Strategy for player B")
    ap.add_argument("--graph", type=str, default="cube", choices=["erdos", "cube"], help="Graph type")
    ap.add_argument("--n", type=int, default=30, help="n for Erdos–Renyi")
    ap.add_argument("--p", type=float, default=0.08, help="p for Erdos–Renyi")
    ap.add_argument("--d", type=int, default=5, help="dimension for hypercube")
    ap.add_argument("--games", type=int, default=50, help="number of games")
    ap.add_argument("--seed", type=int, default=None, help="master seed (reproducibility)")
    ap.add_argument("--verbose", action="store_true", help="print per-game result")
    return ap.parse_args()


if __name__ == "__main__":
    args = parse_args()
    evaluate(
        s0_name=args.s0,
        s1_name=args.s1,
        graph=args.graph,
        n=args.n,
        p=args.p,
        d=args.d,
        games=args.games,
        seed=args.seed,
        verbose=args.verbose,
    )
