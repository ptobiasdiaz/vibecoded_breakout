"""Comprueba las tres rutas de instalación en GNU/Linux."""

import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic
import tomllib

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "vibecoded_breakout"

# Se ejecuta con el intérprete de cada instalación, sin importar desde src/.
CHECK_RENDER = """
from importlib.resources import files
import pygame
from vibecoded_breakout.frontend import Scene
from vibecoded_breakout.state import GameState

pygame.display.init()
try:
    scene = Scene()
    svg = files("vibecoded_breakout").joinpath("resources", "paddle.svg")
    with svg.open("rb") as stream:
        paddle = pygame.image.load(stream, "paddle.svg").convert_alpha()
    expected = scene.background.copy()
    expected.blit(paddle, ((expected.get_width() - paddle.get_width()) // 2, 440))
    scene.render(GameState())
    def pixels(surface):
        return pygame.image.tobytes(surface, "RGB")
    if pixels(expected) == pixels(scene.background) or pixels(scene.screen) != pixels(expected):
        raise RuntimeError("La pala del SVG no aparece centrada en la escena")
finally:
    pygame.display.quit()
"""


def validate(tmp: Path) -> None:
    deadline = monotonic() + 300
    source = tmp / "source"
    source.mkdir()
    for name in ("pyproject.toml", "README.md", "LICENSE"):
        shutil.copy(ROOT / name, source)
    shutil.copytree(ROOT / "src", source / "src",
                    ignore=shutil.ignore_patterns("*.egg-info", "__pycache__"))
    dist = tmp / "dist"
    dist.mkdir()
    outside = tmp / "run"
    outside.mkdir()
    env = dict(os.environ, TMPDIR=str(tmp), PIP_CACHE_DIR=str(tmp / "cache"),
               PIP_DISABLE_PIP_VERSION_CHECK="1", SDL_VIDEODRIVER="dummy",
               SDL_AUDIODRIVER="dummy", PYTHONNOUSERSITE="1", PIP_CONFIG_FILE=os.devnull)
    for key in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "PIP_TARGET",
                "PIP_PREFIX", "PIP_ROOT", "PIP_USER", "PIP_PYTHON"):
        env.pop(key, None)

    def run(*args, cwd=outside, timeout=120):
        remaining = deadline - monotonic()
        if remaining <= 0:
            raise TimeoutError("Se agotaron los 300 segundos de validación")
        with subprocess.Popen(args, cwd=cwd, env=env, start_new_session=True) as proc:
            try:
                status = proc.wait(timeout=min(remaining, timeout))
            except BaseException:
                # También detiene los procesos de construcción lanzados por pip.
                os.killpg(proc.pid, signal.SIGKILL)
                raise
            if status:
                raise subprocess.CalledProcessError(status, args)

    def create_env(name):
        directory = tmp / name
        run(sys.executable, "-I", "-m", "venv", directory)
        return directory / "bin" / "python"

    print("Construyendo wheel y sdist", flush=True)
    builder = create_env("builder")
    config = tomllib.loads((source / "pyproject.toml").read_text(encoding="utf-8"))
    run(builder, "-m", "pip", "install", *config["build-system"]["requires"])
    run(builder, "-c", "from setuptools import build_meta as backend; "
        "backend.build_sdist('../dist'); backend.build_wheel('../dist')", cwd=source)
    wheel, = dist.glob("*.whl")
    sdist, = dist.glob("*.tar.gz")

    for name, target in (("local", "."), ("wheel", wheel), ("sdist", sdist)):
        print(f"Validando instalación {name}", flush=True)
        python = create_env(name)
        run(python, "-m", "pip", "install", target, cwd=source if target == "." else outside)
        run(python.with_name("vibecoded-breakout"), "--frames", "3", timeout=10)
        run(python, "-I", "-m", PACKAGE, "--frames", "3", timeout=10)
        run(python, "-I", "-c", CHECK_RENDER, timeout=10)


if __name__ == "__main__":
    with TemporaryDirectory(prefix="breakout-", dir="/tmp") as directory:
        validate(Path(directory))
    print("Las tres instalaciones funcionan correctamente.")
