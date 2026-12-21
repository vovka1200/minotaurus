#!/usr/bin/env python3
"""
Генератор датапака minotaurus (Minecraft Java 26.4.1, формат датапака 129).

Скрипт собирает готовый датапак в папке dist/:
    dist/pack.mcmeta
    dist/data/minotaurus/function/maze.mcfunction

Папку dist/ можно скопировать в saves/<мир>/datapacks.
В игре: /reload, затем /function minotaurus:maze.

Пока функция minotaurus:maze — заглушка, которая выводит версию генератора.

Использование:
    python3 minotaurus.py                  # собрать датапак в папку dist/
    python3 minotaurus.py --datapack DIR   # собрать датапак в указанную папку
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

# --- Настройки ---------------------------------------------------------------
VERSION = "0.1"                  # версия генератора (выводится в чат Minecraft)
MC_VERSION = "26.4.1"            # версия Minecraft Java, под которую собирается датапак
NAMESPACE = "minotaurus"         # пространство имён датапака
FUNCTION_NAME = "maze"           # команда в игре: /function minotaurus:maze
PACK_FORMAT = 129                # формат датапаков Minecraft Java 26.4.1
DEFAULT_DATAPACK_DIR = Path(__file__).resolve().parent / "dist"


def snbt_string(text: str) -> str:
    """Строка в кавычках для SNBT (экранирование обратного слэша и кавычек)."""
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def pack_mcmeta(description: str) -> str:
    """Содержимое pack.mcmeta для Minecraft Java 26.4.1."""
    return json.dumps(
        {
            "pack": {
                "pack_format": PACK_FORMAT,
                "description": description,
                "min_format": PACK_FORMAT,
                "max_format": PACK_FORMAT,
            }
        },
        ensure_ascii=False,
        indent=2,
    ) + "\n"


def generate_commands() -> list[str]:
    """Возвращает строки функции minotaurus:maze (пока заглушка с версией)."""
    version_text = f"Minotaurus: версия {VERSION} (заглушка)"
    version_msg = "{text:" + snbt_string(version_text) + ',color:"gold"}'
    return [
        f"# Заглушка {NAMESPACE}:{FUNCTION_NAME}, версия генератора {VERSION}",
        f"tellraw @a {version_msg}",
    ]


def write_datapack(datapack_dir: Path) -> list[Path]:
    """Создаёт готовый к установке датапак и возвращает пути к его файлам."""
    meta_path = datapack_dir / "pack.mcmeta"
    function_path = (
        datapack_dir / "data" / NAMESPACE / "function" / f"{FUNCTION_NAME}.mcfunction"
    )
    function_path.parent.mkdir(parents=True, exist_ok=True)
    meta_path.write_text(
        pack_mcmeta(f"Minotaurus v{VERSION}"), encoding="utf-8"
    )
    function_path.write_text(
        "\n".join(generate_commands()) + "\n", encoding="utf-8"
    )
    return [meta_path, function_path]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Генератор датапака minotaurus для Minecraft 26.4.1"
    )
    parser.add_argument(
        "--datapack",
        type=Path,
        default=None,
        metavar="DIR",
        help="папка датапака (по умолчанию dist/ рядом со скриптом)",
    )
    args = parser.parse_args()
    datapack_dir = args.datapack or DEFAULT_DATAPACK_DIR

    print(
        f"Minotaurus v{VERSION} | Minecraft Java {MC_VERSION} "
        f"| формат датапака {PACK_FORMAT}"
    )
    paths = write_datapack(datapack_dir)
    functions_count = sum(1 for p in paths if p.suffix == ".mcfunction")
    print("Готово:")
    for path in paths:
        print(f"       {path}")
    print(f"Добавлено функций: {functions_count}")
    if args.datapack is None:
        print(f"Скопируйте папку {datapack_dir} в saves/<мир>/datapacks.")
    print(f"В игре: /reload, затем /function {NAMESPACE}:{FUNCTION_NAME}")


if __name__ == "__main__":
    main()
