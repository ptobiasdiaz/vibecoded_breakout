"""Formato versionado del catálogo y frontera de validación."""

from dataclasses import dataclass
import re
from typing import Callable, Generic, TypeVar


SCHEMA_VERSION = 1
_LEVEL_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
LevelData = TypeVar("LevelData", covariant=True)


@dataclass(frozen=True)
class LevelDefinition(Generic[LevelData]):
    id: str
    title: str
    data: LevelData


class InvalidLevelCatalog(ValueError):
    def __init__(self, path: str, reason: str) -> None:
        self.path = path
        self.reason = reason
        super().__init__(f"{path}: {reason}")


class UnsupportedLevelVersion(InvalidLevelCatalog):
    def __init__(self, version: int) -> None:
        self.version = version
        super().__init__("$.schema_version", f"versión no admitida ({version})")


def _require_fields(value: dict, expected: set[str], path: str) -> None:
    if value.keys() != expected:
        fields = ", ".join(sorted(expected))
        raise InvalidLevelCatalog(path, f"se requieren exactamente estos campos: {fields}")


def decode_level_catalog(
    document: object,
    decode_level_data: Callable[[dict[str, object]], LevelData],
) -> tuple[LevelDefinition[LevelData], ...]:
    """Valida un documento JSON ya leído y conserva el orden del catálogo."""
    if not isinstance(document, dict):
        raise InvalidLevelCatalog("$", "se esperaba un objeto")
    version = document.get("schema_version")
    if type(version) is not int:
        raise InvalidLevelCatalog("$.schema_version", "se esperaba un entero")
    if version != SCHEMA_VERSION:
        raise UnsupportedLevelVersion(version)
    _require_fields(document, {"schema_version", "levels"}, "$")

    entries = document["levels"]
    if not isinstance(entries, list) or not entries:
        raise InvalidLevelCatalog("$.levels", "se esperaba una lista no vacía")

    levels: list[LevelDefinition[LevelData]] = []
    level_ids: set[str] = set()
    for index, entry in enumerate(entries):
        path = f"$.levels[{index}]"
        if not isinstance(entry, dict):
            raise InvalidLevelCatalog(path, "se esperaba un objeto")
        _require_fields(entry, {"id", "title", "data"}, path)

        level_id = entry["id"]
        if not isinstance(level_id, str) or not _LEVEL_ID.fullmatch(level_id):
            raise InvalidLevelCatalog(f"{path}.id", "identificador inválido")
        if level_id in level_ids:
            raise InvalidLevelCatalog(f"{path}.id", "identificador repetido")
        title = entry["title"]
        if not isinstance(title, str) or not title.strip():
            raise InvalidLevelCatalog(f"{path}.title", "se esperaba un título no vacío")
        data = entry["data"]
        if not isinstance(data, dict):
            raise InvalidLevelCatalog(f"{path}.data", "se esperaba un objeto")
        try:
            decoded_data = decode_level_data(data)
        except ValueError as error:
            raise InvalidLevelCatalog(f"{path}.data", str(error)) from error
        levels.append(LevelDefinition(level_id, title, decoded_data))
        level_ids.add(level_id)

    return tuple(levels)
