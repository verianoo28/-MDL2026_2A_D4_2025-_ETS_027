"""Benchmark Dijkstra vs D* Lite pada satu skenario (bagian 4 video).

Metrik: simpul yang diproses (expansions), waktu (ms, rata-rata N ulangan), path, cost.
Pakai:  python -m scripts.compare_dijkstra_dstar [path.yaml] [--repeat 2000]
"""
import argparse
import time
from pathlib import Path

from algorithms.pathfinding.dstar_lite import DStarLite
from algorithms.pathfinding.static_dijkstra import StaticDijkstra
from cases.scenario_loader import ScenarioLoader
from config.settings import CASES_DIR


def run_once(cls, path):
    loader = ScenarioLoader(path)
    model, plan = loader.build_graph_model(), loader.get_execution_plan()
    s, g = plan["start_node"], plan["goal_node"]
    solver = cls(model)
    rows = []
    t = time.perf_counter()
    p, c = solver.run(s, g)
    rows.append(("awal", p, c, solver.last_expansions, (time.perf_counter() - t) * 1000))
    for i, ev in enumerate(plan["events"], 1):
        t = time.perf_counter()
        p, c = solver.handle_dynamic_event(
            {"edge": tuple(ev["target_edge"]), "new_weight": ev["new_weight"], "start": s, "goal": g}
        )
        rows.append((f"event {i}", p, c, solver.last_expansions, (time.perf_counter() - t) * 1000))
    return rows, solver, loader.build_graph_model().nx_graph


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scenario", nargs="?", default=str(CASES_DIR / "case_03_pohon_tumbang.yaml"))
    ap.add_argument("--repeat", type=int, default=2000)
    a = ap.parse_args()
    path = Path(a.scenario)

    results = {}
    for cls in (StaticDijkstra, DStarLite):
        rows, solver, G = run_once(cls, path)
        # rata-rata waktu dari banyak ulangan (satu eksekusi ~ mikrodetik, terlalu kecil untuk 1x ukur)
        acc = [0.0] * len(rows)
        for _ in range(a.repeat):
            r, _, _ = run_once(cls, path)
            for i, row in enumerate(r):
                acc[i] += row[4]
        rows = [(r[0], r[1], r[2], r[3], acc[i] / a.repeat) for i, r in enumerate(rows)]
        results[cls.__name__] = rows

    print(f"Graf: {G.number_of_nodes()} simpul, {G.number_of_edges()} edge | ulangan: {a.repeat}")
    print(f"{'Tahap':<9}{'Algoritma':<15}{'Expansi':>8}{'ms(rata2)':>11}{'Cost':>8}  Rute")
    print("-" * 100)
    for i in range(len(results["StaticDijkstra"])):
        for name in ("StaticDijkstra", "DStarLite"):
            tahap, p, c, e, ms = results[name][i]
            print(f"{tahap:<9}{name:<15}{e:>8}{ms:>11.4f}{c:>8}  {p}")
        print()
    tot = {n: (sum(r[3] for r in rows), sum(r[4] for r in rows)) for n, rows in results.items()}
    for n, (e, ms) in tot.items():
        print(f"TOTAL {n:<15} expansi={e:<4} waktu={ms:.4f} ms")


if __name__ == "__main__":
    main()
