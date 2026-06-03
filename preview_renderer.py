from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from coordinate_mapper import CoordinateMapper
from map_schema import MapData, ObjectPoint, PlayerStart, Zone


class PreviewRenderer:
    SIZE = 900
    PADDING = 50

    def __init__(self) -> None:
        self.mapper = CoordinateMapper(self.SIZE, self.PADDING)

    def render(self, data: MapData, output_path: Path) -> Path:
        image = Image.new("RGB", (self.SIZE, self.SIZE), "#d8c98c")
        draw = ImageDraw.Draw(image)
        font = self._font(18)
        small = self._font(14)

        self._grid(draw)
        for zone in data.terrain:
            self._zone(draw, zone, "#b79f6d", "#6e5a36")
        for zone in data.water:
            self._zone(draw, zone, "#4d93c8", "#1b4f78")
        for zone in data.forests:
            self._zone(draw, zone, "#2e7d32", "#145214")
        for zone in data.chokepoints:
            self._zone(draw, zone, "#d7b35a", "#86631d", outline_width=3)

        for point in data.gold_mines:
            self._point(draw, point, "#f5c542", "G", small)
        for point in data.animals:
            self._point(draw, point, "#9b6b3d", "H", small)
        for point in data.settlements:
            self._point(draw, point, "#ffffff", "S", small)
        for point in data.relics:
            self._point(draw, point, "#b388ff", "R", small)
        for start in data.player_starts:
            self._start(draw, start, font)

        draw.text((20, 14), f"AoM MapForge Preview - {data.map_name}", fill="#1f1f1f", font=font)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        image.save(output_path)
        return output_path

    def render_comparison(self, data: MapData, source_image: Path | None, preview_path: Path, output_path: Path) -> Path:
        if not preview_path.exists():
            self.render(data, preview_path)
        preview = Image.open(preview_path).convert("RGB").resize((self.SIZE, self.SIZE))
        source = self._source_or_blank(source_image).resize((self.SIZE, self.SIZE))
        diff = self._diff_image(source, preview)
        canvas = Image.new("RGB", (self.SIZE * 3, self.SIZE + 54), "#f4f1e8")
        canvas.paste(source, (0, 54))
        canvas.paste(preview, (self.SIZE, 54))
        canvas.paste(diff, (self.SIZE * 2, 54))
        draw = ImageDraw.Draw(canvas)
        font = self._font(22)
        draw.text((20, 15), "Original", fill="#1f1f1f", font=font)
        draw.text((self.SIZE + 20, 15), "Generated", fill="#1f1f1f", font=font)
        draw.text((self.SIZE * 2 + 20, 15), "Difference", fill="#1f1f1f", font=font)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(output_path)
        return output_path

    def _source_or_blank(self, source_image: Path | None) -> Image.Image:
        if source_image and source_image.exists():
            try:
                return Image.open(source_image).convert("RGB")
            except Exception:
                pass
        image = Image.new("RGB", (self.SIZE, self.SIZE), "#d8c98c")
        draw = ImageDraw.Draw(image)
        draw.text((40, 40), "No source image", fill="#1f1f1f", font=self._font(28))
        return image

    def _diff_image(self, source: Image.Image, preview: Image.Image) -> Image.Image:
        diff = Image.new("RGB", source.size, "#202020")
        pixels = []
        for a, b in zip(source.getdata(), preview.getdata()):
            delta = sum(abs(a[i] - b[i]) for i in range(3)) // 3
            if delta > 60:
                pixels.append((220, 45, 45))
            elif delta > 25:
                pixels.append((245, 190, 60))
            else:
                pixels.append((45, 120, 65))
        diff.putdata(pixels)
        return diff

    def _grid(self, draw: ImageDraw.ImageDraw) -> None:
        left = self.PADDING
        top = self.PADDING
        right = self.SIZE - self.PADDING
        bottom = self.SIZE - self.PADDING
        draw.rectangle((left, top, right, bottom), outline="#574d35", width=2)
        for value in range(0, 101, 10):
            x = self._x(value)
            y = self._y(value)
            draw.line((x, top, x, bottom), fill="#c8b878")
            draw.line((left, y, right, y), fill="#c8b878")

    def _zone(self, draw: ImageDraw.ImageDraw, zone: Zone, fill: str, outline: str, outline_width: int = 2) -> None:
        x = self._x(zone.x)
        y = self._y(zone.y)
        r = zone.radius / 100 * (self.SIZE - self.PADDING * 2)
        draw.ellipse((x - r, y - r, x + r, y + r), fill=fill, outline=outline, width=outline_width)

    def _point(self, draw: ImageDraw.ImageDraw, point: ObjectPoint, fill: str, label: str, font: ImageFont.ImageFont) -> None:
        x = self._x(point.x)
        y = self._y(point.y)
        draw.ellipse((x - 11, y - 11, x + 11, y + 11), fill=fill, outline="#1f1f1f", width=2)
        draw.text((x - 5, y - 9), label, fill="#111111", font=font)

    def _start(self, draw: ImageDraw.ImageDraw, start: PlayerStart, font: ImageFont.ImageFont) -> None:
        x = self._x(start.x)
        y = self._y(start.y)
        draw.rectangle((x - 16, y - 16, x + 16, y + 16), fill="#e53935", outline="#111111", width=2)
        draw.text((x - 8, y - 13), str(start.player), fill="#ffffff", font=font)

    def _x(self, value: float) -> float:
        return self.mapper.map_to_preview_x(value)

    def _y(self, value: float) -> float:
        return self.mapper.map_to_preview_y(value)

    def _font(self, size: int) -> ImageFont.ImageFont:
        for name in ["malgun.ttf", "arial.ttf"]:
            try:
                return ImageFont.truetype(name, size)
            except OSError:
                continue
        return ImageFont.load_default()
