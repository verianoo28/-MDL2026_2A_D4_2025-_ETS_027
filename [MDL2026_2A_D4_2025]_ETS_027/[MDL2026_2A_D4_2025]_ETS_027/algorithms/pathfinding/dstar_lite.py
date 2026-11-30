"""D* Lite (Koenig & Likhachev, 2002) - pencarian inkremental untuk graf dinamis.

Ide inti (bandingkan dengan Dijkstra):
  - Pencarian dilakukan MUNDUR dari goal ke start.
  - Tiap simpul punya dua nilai: g (nilai terbaik yang sudah "diakui") dan
    rhs (one-step lookahead: min over successor dari w(u,s') + g(s')).
  - Simpul "inkonsisten" (g != rhs) masuk priority queue U. Hanya simpul
    inkonsisten yang diproses -> saat bobot sebuah edge berubah, cukup
    memperbarui simpul yang terdampak, tidak menghitung ulang dari nol.
Heuristik h = 0 (koordinat 'pos' hanya skematik, jadi tidak dipakai).
"""
import heapq
import math
from typing import Any, Dict, List, Tuple

from algorithms.registry import AlgorithmRegistry
from core.base_algorithm import BaseGraphAlgorithm

INF = float("inf")


class DStarLite(BaseGraphAlgorithm):

    SUPPORTED_EVENT_TYPES = frozenset({"DYNAMIC_EDGE_WEIGHT"})

    def __init__(self, graph_model):
        super().__init__(graph_model)
        self.g: Dict[int, float] = {}
        self.rhs: Dict[int, float] = {}
        self.km = 0.0
        self.start = None
        self.goal = None
        self._heap: List[Tuple[float, float, int, int]] = []
        self._queued: Dict[int, Tuple[float, float]] = {}
        self._counter = 0
        self.expansions = 0        # total simpul diproses (semua pemanggilan)
        self.last_expansions = 0   # simpul diproses pada pemanggilan terakhir

    # ------------------------------------------------------------------ util
    def _h(self, a: int, b: int) -> float:
        return 0.0

    def _cost(self, u: int, v: int) -> float:
        return self.graph[u][v].get("weight", 1)

    def _key(self, s: int) -> Tuple[float, float]:
        m = min(self.g[s], self.rhs[s])
        return (m + self._h(self.start, s) + self.km, m)

    def _push(self, s: int) -> None:
        k = self._key(s)
        self._queued[s] = k
        self._counter += 1
        heapq.heappush(self._heap, (k[0], k[1], self._counter, s))

    def _top_key(self) -> Tuple[float, float]:
        while self._heap:
            k1, k2, _, s = self._heap[0]
            if self._queued.get(s) == (k1, k2):
                return (k1, k2)
            heapq.heappop(self._heap)  # entri basi (lazy deletion)
        return (INF, INF)

    def _pop(self) -> Tuple[Tuple[float, float], int]:
        self._top_key()
        k1, k2, _, s = heapq.heappop(self._heap)
        del self._queued[s]
        return (k1, k2), s

    def _update_vertex(self, u: int) -> None:
        if u != self.goal:
            self.rhs[u] = min(
                (self._cost(u, s) + self.g[s] for s in self.graph.successors(u)),
                default=INF,
            )
        self._queued.pop(u, None)  # keluarkan dari U bila ada
        if self.g[u] != self.rhs[u]:
            self._push(u)

    # ---------------------------------------------------------------- inti
    def _compute_shortest_path(self) -> None:
        while self._top_key() < self._key(self.start) or self.rhs[self.start] != self.g[self.start]:
            k_old, u = self._pop()
            k_new = self._key(u)
            self.expansions += 1
            self.last_expansions += 1
            if k_old < k_new:
                self._push(u)
                kind = "REINSERT"
            elif self.g[u] > self.rhs[u]:           # overconsistent
                self.g[u] = self.rhs[u]
                for p in self.graph.predecessors(u):
                    self._update_vertex(p)
                kind = "EXPAND_OVER"
            else:                                    # underconsistent
                self.g[u] = INF
                for p in list(self.graph.predecessors(u)) + [u]:
                    self._update_vertex(p)
                kind = "EXPAND_UNDER"
            self.log_step(kind, {
                "node": u,
                "key": list(k_old),
                "g": self.g[u],
                "rhs": self.rhs[u],
                "queue_size": len(self._queued),
            })

    def _extract_path(self) -> Tuple[List[int], float]:
        if self.g[self.start] == INF:
            return [], INF
        path, cur, seen = [self.start], self.start, {self.start}
        while cur != self.goal:
            best, best_val = None, INF
            for s in self.graph.successors(cur):
                val = self._cost(cur, s) + self.g[s]
                if val < best_val:
                    best, best_val = s, val
            if best is None or best in seen:
                return [], INF
            path.append(best)
            seen.add(best)
            cur = best
        return path, self.g[self.start]

    # ------------------------------------------------------------ interface
    def run(self, start_node: int, goal_node: int):
        # Batasan D* Lite pada implementasi ini: semua bobot harus > 0
        # (siklus berbobot 0 membuat _extract_path gagal menyusun rute).
        if any(d.get("weight", 1) <= 0 for _, _, d in self.graph.edges(data=True)):
            raise ValueError("D* Lite: semua bobot edge harus > 0")
        self.start, self.goal = start_node, goal_node
        self.last_expansions = 0
        self.km = 0.0
        self._heap, self._queued, self._counter = [], {}, 0
        self.g = {n: INF for n in self.graph.nodes}
        self.rhs = {n: INF for n in self.graph.nodes}
        self.rhs[goal_node] = 0.0
        self._push(goal_node)

        self.log_step("INITIALIZATION", {
            "start_node": start_node, "goal_node": goal_node,
            "km": self.km, "queue_size": len(self._queued),
        })
        self._compute_shortest_path()
        path, cost = self._extract_path()
        self.log_step("PATH_FOUND", {
            "active_path": path, "total_cost": cost,
            "expansions_this_call": self.last_expansions,
        })
        return path, cost

    def handle_dynamic_event(self, event_data: Dict[str, Any]):
        u, v = event_data["edge"]
        new_weight = event_data["new_weight"]
        if not self.graph.has_edge(u, v):
            raise ValueError(f"D* Lite: edge {u}->{v} tidak ada di graf")
        if new_weight <= 0:
            raise ValueError("D* Lite: bobot baru harus > 0")
        if self.start is None:  # belum pernah run()
            return self.run(event_data["start"], event_data["goal"])

        self.last_expansions = 0
        old_weight = self._cost(u, v)
        self.graph[u][v]["weight"] = new_weight
        self.log_step("UPDATE_WEIGHT_EVENT", {
            "target_edge": [u, v], "old_weight": old_weight, "new_weight": new_weight,
        })
        # Start tidak bergerak -> km += h(s_last, start) = 0
        self.km += self._h(self.start, event_data["start"])
        self.start = event_data["start"]
        if old_weight != new_weight:
            self._update_vertex(u)  # hanya ujung edge yang terdampak
        self._compute_shortest_path()
        path, cost = self._extract_path()
        self.log_step("PATH_FOUND", {
            "active_path": path, "total_cost": cost,
            "expansions_this_call": self.last_expansions,
        })
        return path, cost


AlgorithmRegistry.register("dstar_lite", DStarLite)
AlgorithmRegistry.register_alias("dstar", "dstar_lite")
