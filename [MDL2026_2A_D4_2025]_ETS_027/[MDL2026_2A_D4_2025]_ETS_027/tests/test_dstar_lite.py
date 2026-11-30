import random
from pathlib import Path

import networkx as nx
import pytest

from algorithms.pathfinding.dstar_lite import DStarLite
from algorithms.pathfinding.static_dijkstra import StaticDijkstra
from cases.scenario_loader import ScenarioLoader
from config.settings import CASES_DIR
from core.graph_model import SpatialGraphModel
from tests.test_scaffolding import SOTAScaffoldingAuditor

CASE = CASES_DIR / "case_03_pohon_tumbang.yaml"
INFEASIBLE = CASES_DIR / "advanced" / "case_03_pohon_tumbang_infeasible.yaml"


def _load(path):
    loader = ScenarioLoader(path)
    return loader.build_graph_model(), loader.get_execution_plan()


def test_graph_has_at_least_20_vertices():
    model, _ = _load(CASE)
    assert model.nx_graph.number_of_nodes() >= 20


def test_dijkstra_ground_truth_case_03():
    model, plan = _load(CASE)
    path, cost = StaticDijkstra(model).run(plan["start_node"], plan["goal_node"])
    assert path == [0, 7, 8, 9, 11, 13, 14, 15]
    assert cost == 15


def test_dstar_matches_dijkstra_on_all_events():
    m1, plan = _load(CASE)
    m2, _ = _load(CASE)
    dij, dst = StaticDijkstra(m1), DStarLite(m2)
    s, g = plan["start_node"], plan["goal_node"]
    assert dij.run(s, g) == dst.run(s, g)
    for ev in plan["events"]:
        data = {"edge": tuple(ev["target_edge"]), "new_weight": ev["new_weight"], "start": s, "goal": g}
        assert dij.handle_dynamic_event(dict(data)) == dst.handle_dynamic_event(dict(data))


def test_closure_forces_nasional_corridor():
    model, plan = _load(CASE)
    solver = DStarLite(model)
    s, g = plan["start_node"], plan["goal_node"]
    solver.run(s, g)
    ev = plan["events"][0]
    path, cost = solver.handle_dynamic_event(
        {"edge": tuple(ev["target_edge"]), "new_weight": ev["new_weight"], "start": s, "goal": g}
    )
    assert path == [0, 3, 4, 5, 6, 11, 13, 14, 15]
    assert cost == 22


def test_infeasible_case_returns_empty_and_inf_for_both():
    for cls in (StaticDijkstra, DStarLite):
        model, plan = _load(INFEASIBLE)
        solver = cls(model)
        s, g = plan["start_node"], plan["goal_node"]
        solver.run(s, g)
        last = None
        for ev in plan["events"]:
            last = solver.handle_dynamic_event(
                {"edge": tuple(ev["target_edge"]), "new_weight": ev["new_weight"], "start": s, "goal": g}
            )
        assert last == ([], float("inf")), cls.__name__


def test_random_fuzz_dstar_equals_dijkstra_cost():
    rng = random.Random(2026)
    for _ in range(60):
        n = 12
        G = nx.gnp_random_graph(n, 0.3, seed=rng.randint(0, 10**6), directed=True)
        if G.number_of_edges() < 5:
            continue
        for u, v in G.edges:
            G[u][v]["weight"] = float(rng.randint(1, 15))
        m1, m2 = SpatialGraphModel(G.copy()), SpatialGraphModel(G.copy())
        dij, dst = StaticDijkstra(m1), DStarLite(m2)
        s, g = 0, n - 1
        assert dij.run(s, g)[1] == dst.run(s, g)[1]
        edges = list(G.edges)
        for _ in range(8):
            u, v = rng.choice(edges)
            w = rng.choice([1.0, 3.0, 9.0, 40.0, float("inf")])
            d = {"edge": (u, v), "new_weight": w, "start": s, "goal": g}
            assert dij.handle_dynamic_event(dict(d))[1] == dst.handle_dynamic_event(dict(d))[1]


def test_scaffolding_audit_dstar():
    assert SOTAScaffoldingAuditor(DStarLite, str(CASE)).run_full_diagnostic() is True


def test_rejects_non_positive_weight_and_missing_edge():
    model, plan = _load(CASE)
    solver = DStarLite(model)
    s, g = plan["start_node"], plan["goal_node"]
    solver.run(s, g)
    with pytest.raises(ValueError):
        solver.handle_dynamic_event({"edge": (0, 7), "new_weight": 0.0, "start": s, "goal": g})
    with pytest.raises(ValueError):
        solver.handle_dynamic_event({"edge": (0, 15), "new_weight": 3.0, "start": s, "goal": g})
