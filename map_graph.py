from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from math import hypot
from pathlib import Path
from typing import Any

from map_schema import MapData
from map_structure_extractor import MapStructure


@dataclass
class MapGraphNode:
    id: str
    kind: str
    x: float
    y: float
    label: str


@dataclass
class MapGraphEdge:
    source: str
    target: str
    kind: str
    distance: float
    notes: str = ""


@dataclass
class MapGraph:
    nodes: list[MapGraphNode] = field(default_factory=list)
    edges: list[MapGraphEdge] = field(default_factory=list)
    metrics: dict[str, float | int | str] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "nodes": [asdict(node) for node in self.nodes],
            "edges": [asdict(edge) for edge in self.edges],
            "metrics": self.metrics,
            "notes": self.notes,
        }


class MapGraphBuilder:
    def build(self, data: MapData, structure: MapStructure | None = None) -> MapGraph:
        graph = MapGraph(notes=["Map graph describes starts, resources, hubs, and playable connections."])
        for start in data.player_starts:
            graph.nodes.append(MapGraphNode(f"start_{start.player}", "start", start.x, start.y, f"Player {start.player}"))
        for index, point in enumerate(data.settlements, start=1):
            graph.nodes.append(MapGraphNode(f"settlement_{index}", "settlement", point.x, point.y, point.name))
        for index, point in enumerate(data.gold_mines, start=1):
            graph.nodes.append(MapGraphNode(f"gold_{index}", "gold", point.x, point.y, point.name))
        for index, point in enumerate(data.relics, start=1):
            graph.nodes.append(MapGraphNode(f"relic_{index}", "relic", point.x, point.y, point.name))
        if structure is not None:
            for index, hub in enumerate(structure.central_hubs, start=1):
                graph.nodes.append(MapGraphNode(f"hub_{index}", "central_hub", hub.x, hub.y, hub.name))
            for index, bridge in enumerate(structure.bridges, start=1):
                graph.nodes.append(MapGraphNode(f"bridge_{index}", "bridge", bridge.x, bridge.y, bridge.name))

        self._connect_starts_to_nearest(graph, "settlement", "land")
        self._connect_starts_to_nearest(graph, "gold", "land")
        self._connect_to_hubs(graph)
        self._connect_bridges(graph)
        graph.metrics = self._metrics(graph, structure)
        return graph

    def write(self, graph: MapGraph, output_path: Path) -> Path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(graph.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        return output_path

    def _connect_starts_to_nearest(self, graph: MapGraph, target_kind: str, edge_kind: str) -> None:
        starts = [node for node in graph.nodes if node.kind == "start"]
        targets = [node for node in graph.nodes if node.kind == target_kind]
        for start in starts:
            nearest = sorted(targets, key=lambda node: self._distance(start, node))[:2]
            for target in nearest:
                graph.edges.append(MapGraphEdge(start.id, target.id, edge_kind, round(self._distance(start, target), 2)))

    def _connect_to_hubs(self, graph: MapGraph) -> None:
        starts = [node for node in graph.nodes if node.kind == "start"]
        hubs = [node for node in graph.nodes if node.kind == "central_hub"]
        for hub in hubs:
            for start in starts:
                graph.edges.append(MapGraphEdge(start.id, hub.id, "land", round(self._distance(start, hub), 2), "central access"))

    def _connect_bridges(self, graph: MapGraph) -> None:
        bridges = [node for node in graph.nodes if node.kind == "bridge"]
        hubs = [node for node in graph.nodes if node.kind == "central_hub"]
        starts = [node for node in graph.nodes if node.kind == "start"]
        for bridge in bridges:
            for target in hubs or starts:
                if self._distance(bridge, target) <= 35:
                    graph.edges.append(MapGraphEdge(bridge.id, target.id, "bridge", round(self._distance(bridge, target), 2), "bridge connection"))

    def _metrics(self, graph: MapGraph, structure: MapStructure | None) -> dict[str, float | int | str]:
        waterway_count = len(structure.waterways) if structure else 0
        bridge_count = len(structure.bridges) if structure else len([node for node in graph.nodes if node.kind == "bridge"])
        chokepoint_count = len(structure.chokepoints) if structure else 0
        hub_count = len([node for node in graph.nodes if node.kind == "central_hub"])
        starts = [node for node in graph.nodes if node.kind == "start"]
        symmetry_score = self._symmetry_score(starts)
        return {
            "node_count": len(graph.nodes),
            "edge_count": len(graph.edges),
            "waterway_count": waterway_count,
            "bridge_count": bridge_count,
            "chokepoint_count": chokepoint_count,
            "central_hub_count": hub_count,
            "symmetry_score": symmetry_score,
            "symmetry": structure.symmetry if structure else "unknown",
        }

    def _symmetry_score(self, starts: list[MapGraphNode]) -> float:
        if len(starts) < 2:
            return 0.5
        distances = [hypot(node.x - 50.0, node.y - 50.0) for node in starts]
        return round(max(0.0, 1.0 - (max(distances) - min(distances)) / 50.0), 3)

    def _distance(self, left: MapGraphNode, right: MapGraphNode) -> float:
        return hypot(left.x - right.x, left.y - right.y)
