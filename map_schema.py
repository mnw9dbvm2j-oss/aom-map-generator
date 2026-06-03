from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class Zone:
    name: str
    x: float
    y: float
    radius: float = 6.0
    kind: str = "generic"
    notes: str = ""


@dataclass
class ObjectPoint:
    name: str
    x: float
    y: float
    count: int = 1
    owner: int = 0
    notes: str = ""


@dataclass
class PlayerStart:
    player: int
    x: float
    y: float


@dataclass
class MapData:
    map_name: str = "custom_map"
    players: int = 2
    balance_mode: str = "1v1"
    player_starts: list[PlayerStart] = field(default_factory=list)
    terrain: list[Zone] = field(default_factory=list)
    water: list[Zone] = field(default_factory=list)
    forests: list[Zone] = field(default_factory=list)
    gold_mines: list[ObjectPoint] = field(default_factory=list)
    animals: list[ObjectPoint] = field(default_factory=list)
    settlements: list[ObjectPoint] = field(default_factory=list)
    relics: list[ObjectPoint] = field(default_factory=list)
    chokepoints: list[Zone] = field(default_factory=list)
    design_notes: list[str] = field(default_factory=list)
    balance_rules: list[str] = field(default_factory=list)
    source_features: dict[str, Any] = field(default_factory=dict)
    corrections: list[str] = field(default_factory=list)
    validation: dict[str, Any] = field(default_factory=dict)
    similarity: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "MapData":
        return cls(
            map_name=data.get("map_name", "custom_map"),
            players=int(data.get("players", 2)),
            balance_mode=data.get("balance_mode", "1v1"),
            player_starts=[PlayerStart(**item) for item in data.get("player_starts", [])],
            terrain=[Zone(**item) for item in data.get("terrain", [])],
            water=[Zone(**item) for item in data.get("water", [])],
            forests=[Zone(**item) for item in data.get("forests", [])],
            gold_mines=[ObjectPoint(**item) for item in data.get("gold_mines", [])],
            animals=[ObjectPoint(**item) for item in data.get("animals", [])],
            settlements=[ObjectPoint(**item) for item in data.get("settlements", [])],
            relics=[ObjectPoint(**item) for item in data.get("relics", [])],
            chokepoints=[Zone(**item) for item in data.get("chokepoints", [])],
            design_notes=list(data.get("design_notes", [])),
            balance_rules=list(data.get("balance_rules", [])),
            source_features=dict(data.get("source_features", {})),
            corrections=list(data.get("corrections", [])),
            validation=dict(data.get("validation", {})),
            similarity=dict(data.get("similarity", {})),
        )
