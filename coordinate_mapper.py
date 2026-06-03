from __future__ import annotations


class CoordinateMapper:
    """Single source of truth for MapForge 0-100 coordinates.

    MapForge stores image-derived layout positions in a 0-100 top-left coordinate
    grid. Preview rendering and XS generation both consume this mapper so the
    visible preview and the generated script do not drift apart.
    """

    def __init__(self, size: int = 900, padding: int = 50) -> None:
        self.size = size
        self.padding = padding

    def clamp_map(self, value: float, margin: float = 0.0) -> float:
        return max(margin, min(100.0 - margin, float(value)))

    def map_to_preview_x(self, x: float) -> float:
        return self.padding + self.clamp_map(x) / 100.0 * (self.size - self.padding * 2)

    def map_to_preview_y(self, y: float) -> float:
        return self.padding + self.clamp_map(y) / 100.0 * (self.size - self.padding * 2)

    def map_to_xs(self, value: float, margin: float = 2.0) -> str:
        return f"{self.clamp_map(value, margin) / 100.0:.3f}"

    def image_to_map(self, x: float, y: float, width: int, height: int) -> tuple[float, float]:
        safe_width = max(1, width - 1)
        safe_height = max(1, height - 1)
        return (self.clamp_map(x / safe_width * 100.0), self.clamp_map(y / safe_height * 100.0))
