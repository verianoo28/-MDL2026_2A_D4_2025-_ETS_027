import textwrap

import matplotlib.pyplot as plt
import networkx as nx


class SimpleGraphVisualizer:

    def __init__(self, graph: nx.DiGraph):
        self.graph = graph
        # Ambil posisi node dari attribute 'pos' di YAML
        self.pos = nx.get_node_attributes(graph, "pos")
        # Jika pos tidak didefinisikan, gunakan spring layout otomatis
        if not self.pos:
            self.pos = nx.spring_layout(graph)

    @staticmethod
    def _fmt(w) -> str:
        return "inf" if w == float("inf") else f"{w:g}"

    def draw_snapshot(
        self, title: str, active_path=None, highlighted_edge=None
    ):
        """Menggambar snapshot kondisi graf saat ini."""
        plt.figure(figsize=(16, 9))
        plt.title(title, fontsize=13, fontweight="bold")
        G, pos = self.graph, self.pos

        # Edge dua arah (u->v dan v->u) digambar melengkung supaya tidak menumpuk
        curved = {(u, v) for u, v in G.edges if G.has_edge(v, u)}
        straight = [e for e in G.edges if e not in curved]
        rad = "arc3,rad=0.18"

        # 1. Node: hanya nomor di dalam lingkaran
        nx.draw_networkx_nodes(
            G, pos, node_size=650, node_color="lightblue", edgecolors="black"
        )
        nx.draw_networkx_labels(
            G, pos, labels={n: str(n) for n in G.nodes}, font_size=10, font_weight="bold"
        )

        # Nama tempat di bawah node, dipotong per ~12 karakter agar tidak bertabrakan
        ys = [p[1] for p in pos.values()]
        dy = 0.07 * (max(ys) - min(ys) + 1)
        for n, data in G.nodes(data=True):
            x, y = pos[n]
            name = textwrap.fill(data.get("label", ""), 12)
            plt.text(x, y - dy, name, ha="center", va="top", fontsize=8,
                     bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.8))

        # 2. Semua edge (abu-abu)
        nx.draw_networkx_edges(G, pos, edgelist=straight, edge_color="gray",
                               arrows=True, arrowsize=15, node_size=650)
        nx.draw_networkx_edges(G, pos, edgelist=sorted(curved), edge_color="gray",
                               arrows=True, arrowsize=15, node_size=650,
                               connectionstyle=rad)

        # 3. Edge yang tertutup (merah tebal)
        if highlighted_edge:
            style = rad if tuple(highlighted_edge) in curved else "arc3,rad=0"
            nx.draw_networkx_edges(
                G, pos, edgelist=[tuple(highlighted_edge)], edge_color="red",
                width=3, arrows=True, arrowsize=20, node_size=650,
                connectionstyle=style,
            )

        # 4. Rute hasil algoritma (hijau tebal)
        if active_path and len(active_path) > 1:
            path_edges = list(zip(active_path[:-1], active_path[1:]))
            for e in path_edges:
                style = rad if e in curved else "arc3,rad=0"
                nx.draw_networkx_edges(
                    G, pos, edgelist=[e], edge_color="green", width=4,
                    arrows=True, arrowsize=20, node_size=650, connectionstyle=style,
                )

        # 5. Label bobot DIGAMBAR PALING AKHIR supaya tidak tertimpa garis hijau/merah
        labels = {e: self._fmt(w) for e, w in nx.get_edge_attributes(G, "weight").items()}
        bbox = dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.9)
        nx.draw_networkx_edge_labels(
            G, pos, edge_labels={e: labels[e] for e in straight}, font_size=9,
            rotate=False, bbox=bbox,
        )
        nx.draw_networkx_edge_labels(
            G, pos, edge_labels={e: labels[e] for e in curved}, font_size=9,
            rotate=False, bbox=bbox, connectionstyle=rad,
        )

        plt.axis("off")
        plt.tight_layout()
        plt.show()