"""Lectura del catálogo de campaña distribuido con el juego."""

from dataclasses import dataclass
from importlib.resources import files
import json
from typing import Callable, Generic, TypeVar

from contracts.levels import InvalidLevelCatalog, LevelDefinition, decode_level_catalog


LevelData = TypeVar("LevelData")
CAMPAIGN_RESOURCE = "recursos/campana.json"


class PackagedLevelRepository(Generic[LevelData]):
    def __init__(
        self,
        decode_data: Callable[[dict[str, object]], LevelData],
        resource: str = CAMPAIGN_RESOURCE,
    ) -> None:
        self.decode_data = decode_data
        self.resource = resource

    def load_catalog(self) -> tuple[LevelDefinition[LevelData], ...]:
        resource_name = f"adaptadores/{self.resource}"
        try:
            resource = files("adaptadores")
            for part in self.resource.split("/"):
                resource = resource.joinpath(part)
            document = json.loads(resource.read_text(encoding="utf-8"))
            return decode_level_catalog(document, self.decode_data)
        except InvalidLevelCatalog as error:
            raise InvalidLevelCatalog(f"{resource_name}:{error.path}", error.reason) from error
        except (OSError, ValueError) as error:
            raise InvalidLevelCatalog(resource_name, str(error)) from error


@dataclass(frozen=True)
class CampaignMap:
    rows: tuple[str, ...]


def decode_campaign_map(data: dict[str, object]) -> CampaignMap:
    if data.keys() != {"rows"}:
        raise ValueError("se requiere exactamente el campo rows")
    rows = data["rows"]
    if not isinstance(rows, list) or not rows or any(
        not isinstance(row, str) or not row for row in rows
    ):
        raise ValueError("rows debe ser una lista no vacía de cadenas no vacías")
    width = len(rows[0])
    if any(len(row) != width for row in rows):
        raise ValueError("el mapa debe ser rectangular")
    tiles = "".join(rows)
    if set(tiles) - {"#", ".", "S", "E"}:
        raise ValueError("el mapa contiene símbolos desconocidos")
    if tiles.count("S") != 1 or tiles.count("E") != 1:
        raise ValueError("el mapa requiere exactamente un inicio S y una salida E")
    return CampaignMap(tuple(rows))
