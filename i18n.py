from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class I18N:
    def __init__(self, language_dir: Path, default_locale: str = "ko_KR") -> None:
        self.language_dir = language_dir
        self.default_locale = default_locale
        self.locale = default_locale
        self._catalogs: dict[str, dict[str, Any]] = {}
        self.set_locale(default_locale)

    def available_locales(self) -> list[str]:
        locales = sorted(path.stem for path in self.language_dir.glob("*.json"))
        return locales or [self.default_locale]

    def set_locale(self, locale: str) -> None:
        if locale not in self._catalogs:
            self._catalogs[locale] = self._load(locale)
        self.locale = locale

    def display_name(self, locale: str) -> str:
        catalog = self._catalogs.get(locale) or self._load(locale)
        return str(catalog.get("language_name", locale))

    def t(self, key: str, **kwargs: object) -> str:
        value = self._lookup(self.locale, key)
        if value is None and self.locale != self.default_locale:
            value = self._lookup(self.default_locale, key)
        if value is None:
            value = key
        text = str(value)
        if kwargs:
            return text.format(**kwargs)
        return text

    def raw(self, key: str) -> Any:
        value = self._lookup(self.locale, key)
        if value is None and self.locale != self.default_locale:
            value = self._lookup(self.default_locale, key)
        return value

    def _load(self, locale: str) -> dict[str, Any]:
        path = self.language_dir / f"{locale}.json"
        if not path.exists():
            if locale == self.default_locale:
                return {}
            return self._load(self.default_locale)
        return json.loads(path.read_text(encoding="utf-8"))

    def _lookup(self, locale: str, key: str) -> Any:
        data: Any = self._catalogs.get(locale)
        if data is None:
            data = self._load(locale)
            self._catalogs[locale] = data
        for part in key.split("."):
            if not isinstance(data, dict) or part not in data:
                return None
            data = data[part]
        return data
