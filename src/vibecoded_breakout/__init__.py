"""Vibecoded Breakout."""

import argparse


def main() -> None:
    parser = argparse.ArgumentParser(description="Vibecoded Breakout")
    parser.add_argument("--frames", type=int, help="Salir tras N fotogramas")
    args = parser.parse_args()
    if args.frames is not None and args.frames < 1:
        parser.error("--frames debe ser positivo")

    from .frontend import play

    play(args.frames)
