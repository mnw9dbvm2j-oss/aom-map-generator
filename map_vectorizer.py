from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from coordinate_mapper import CoordinateMapper
from map_schema import MapData, Zone


@dataclass
class VectorPolygon:
    kind: str
    name: str
    points: list[tuple[float, float]]
    center: tuple[float, float]
    radius: float


@dataclass
class VectorMap:
    polygons: list[VectorPolygon] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {"polygons": [asdict(poly) for poly in self.polygons], "notes": self.notes}


class MapVectorizer:
    def __init__(self) -> None:
        self.mapper = CoordinateMapper()

    def from_map_data(self, data: MapData) -> VectorMap:
        vectors = VectorMap(notes=["MapData zones converted into simple 8-point terrain polygons."])
        for zone in data.water + data.forests + data.terrain + data.chokepoints:
            vectors.polygons.append(self._zone_polygon(zone))
        return vectors

    def _zone_polygon(self, zone: Zone) -> VectorPolygon:
        offsets = [(-1, 0), (-0.7, -0.7), (0, -1), (0.7, -0.7), (1, 0), (0.7, 0.7), (0, 1), (-0.7, 0.7)]
        points = [
            (
                round(self.mapper.clamp_map(zone.x + dx * zone.radius), 2),
                round(self.mapper.clamp_map(zone.y + dy * zone.radius), 2),
            )
            for dx, dy in offsets
        ]
        return VectorPolygon(zone.kind, zone.name, points, (round(zone.x, 2), round(zone.y, 2)), round(zone.radius, 2))

    def write(self, vectors: VectorMap, output_path: Path) -> Path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(vectors.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        return output_path
