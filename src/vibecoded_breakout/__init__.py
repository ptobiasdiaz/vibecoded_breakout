"""Vibecoded Breakout."""

from importlib.resources import files


def asset_files():
    """Return the traversable directory containing the packaged assets."""
    return files(__package__).joinpath("assets")
