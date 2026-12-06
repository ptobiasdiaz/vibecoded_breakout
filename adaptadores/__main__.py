"""Comando de inspección del catálogo instalado."""

from argparse import ArgumentParser

from contracts.levels import InvalidLevelCatalog

from .niveles import PackagedLevelRepository, decode_campaign_map


def main() -> int:
    parser = ArgumentParser(description="Valida y enumera los niveles de la campaña.")
    parser.parse_args()
    try:
        catalog = PackagedLevelRepository(decode_campaign_map).load_catalog()
    except InvalidLevelCatalog as error:
        parser.exit(1, f"{error}\n")
    for level in catalog:
        print(f"{level.id}\t{level.title}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
