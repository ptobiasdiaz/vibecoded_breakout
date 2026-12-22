"""Vibecoded Breakout."""

from importlib.resources import files


def main() -> None:
    """Muestra el título incluido en la distribución."""
    title = files(__package__).joinpath("resources", "title.txt")
    print(title.read_text(encoding="utf-8").strip())
