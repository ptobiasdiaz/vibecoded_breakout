"""Persistencia local de una instantánea de puntuaciones."""

from collections.abc import Iterable
from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile


@dataclass(frozen=True)
class Score:
    level_id: str
    player: str
    points: int

    def __post_init__(self) -> None:
        if not isinstance(self.level_id, str) or not self.level_id.strip():
            raise ValueError("level_id debe ser un texto no vacío")
        if not isinstance(self.player, str) or not self.player.strip():
            raise ValueError("player debe ser un texto no vacío")
        if type(self.points) is not int:
            raise ValueError("points debe ser un entero")


def user_data_dir() -> Path:
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        configured = Path(os.environ.get("XDG_DATA_HOME", ""))
        base = configured if configured.is_absolute() else Path.home() / ".local" / "share"
    return base / "campana-local"


class JsonScoreRepository:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path if path is not None else user_data_dir() / "scores.json"

    def load(self) -> tuple[Score, ...]:
        try:
            content = self.path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return ()
        except UnicodeError as error:
            raise ValueError(f"{self.path}: {error}") from error

        try:
            document = json.loads(content)
            if (
                not isinstance(document, dict)
                or document.keys() != {"schema_version", "scores"}
                or type(document["schema_version"]) is not int
                or document["schema_version"] != 1
                or not isinstance(document["scores"], list)
            ):
                raise ValueError("formato de puntuaciones desconocido")
            return tuple(Score(**entry) for entry in document["scores"])
        except (TypeError, ValueError) as error:
            raise ValueError(f"{self.path}: {error}") from error

    def save(self, scores: Iterable[Score]) -> None:
        document = {"schema_version": 1, "scores": [asdict(score) for score in scores]}
        content = json.dumps(document, ensure_ascii=False, indent=2) + "\n"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = None
        try:
            with NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=self.path.parent, delete=False
            ) as temporary:
                temporary_path = Path(temporary.name)
                temporary.write(content)
                temporary.flush()
                os.fsync(temporary.fileno())
            os.replace(temporary_path, self.path)
            temporary_path = None
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)
