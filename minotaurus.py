#!/usr/bin/env python3
"""
Генератор датапака minotaurus (Minecraft Java 26.4.1, формат датапака 129).

Скрипт собирает готовый датапак в папке dist/minotaurus/:
    dist/minotaurus/pack.mcmeta
    dist/minotaurus/data/minotaurus/function/maze.mcfunction
    dist/minotaurus/data/minotaurus/function/bedroom.mcfunction
    dist/minotaurus/data/minotaurus/function/corridor_type1.mcfunction
    dist/minotaurus/data/minotaurus/function/corridor_type2.mcfunction
    dist/minotaurus/data/minotaurus/function/corridor_type3.mcfunction
    dist/minotaurus/data/minotaurus/function/corridor_type4.mcfunction
    dist/minotaurus/data/minotaurus/function/library.mcfunction
    dist/minotaurus/data/minotaurus/function/living_room.mcfunction
    dist/minotaurus/data/minotaurus/function/demaze.mcfunction

Папку dist/minotaurus/ можно скопировать в saves/<мир>/datapacks.
В игре: /reload, затем /function minotaurus:maze, /function minotaurus:demaze,
/function minotaurus:bedroom, /function minotaurus:corridor_type1,
/function minotaurus:corridor_type2, /function minotaurus:corridor_type3,
/function minotaurus:corridor_type4, /function minotaurus:library
или /function minotaurus:living_room.

Функция minotaurus:maze строит связный лабиринт: входной коридор типа 1,
затем --rooms случайных комнат (по умолчанию минимально необходимых — 7,
по одной каждого типа: спальня, библиотека, коридор типа 1, коридор типа 2,
коридор типа 3, коридор типа 4, гостиная), затем выходной коридор типа 1.
Входной и выходной коридоры в --rooms не входят; комнаты соединяются по
своим дверям/проёмам.
Лабиринт ориентируется по направлению взгляда игрока и строится сразу от
якоря — блока тропинки (dirt_path), который maze ставит под ногами игрока
(для повторного запуска).
Функция minotaurus:demaze удаляет построенный лабиринт (блоки и сущности)
в том же направлении взгляда, оставляя блок тропинки (dirt_path) на месте.
Варианты по направлениям взгляда встроены прямо в maze/demaze (отдельных
функций по сторонам света нет).
Функция minotaurus:bedroom строит спальню в заданной стороне от игрока
(по умолчанию восточнее, --face east|south|west|north).
Функция minotaurus:corridor_type1 строит коридор типа 1 в той же стороне.
Функция minotaurus:corridor_type2 строит коридор типа 2 (3x3x4, стены с проёмами).
Функция minotaurus:corridor_type3 строит коридор типа 3 (как тип 1, с дверью
по середине одной из длинных стен).
Функция minotaurus:corridor_type4 строит коридор типа 4 (ширина 5, длина
6/8/10, двойная дверь на длинной стене, фонари в углах и картины на стене
напротив двери).
Функция minotaurus:library строит библиотеку размером 5..10 x 5..10 x 4.
Функция minotaurus:living_room строит гостиную от 10x10x5 с двойной дверью,
столом, фонарями на цепях, флагами у окон и большими картинами на стенах
без окон; вместо одного окна может быть двойная дверь.

Использование:
    python3 minotaurus.py                  # собрать датапак в папку dist/minotaurus/
    python3 minotaurus.py --datapack DIR   # собрать датапак в указанную папку
    python3 minotaurus.py --face north     # спальня и коридоры севернее игрока
    python3 minotaurus.py --rooms 8        # 8 случайных комнат лабиринта
    python3 minotaurus.py --color red      # цвет флагов в гостиных (иначе случайный)
"""
from __future__ import annotations

import argparse
import itertools
import json
import random
from pathlib import Path

# --- Настройки ---------------------------------------------------------------
VERSION = "0.1"                  # версия генератора (выводится в чат Minecraft)
MC_VERSION = "26.4.1"            # версия Minecraft Java, под которую собирается датапак
NAMESPACE = "minotaurus"         # пространство имён датапака
FUNCTION_NAME = "maze"           # команда в игре: /function minotaurus:maze
PACK_FORMAT = 129                # формат датапаков Minecraft Java 26.4.1
DEFAULT_DATAPACK_DIR = Path(__file__).resolve().parent / "dist" / "minotaurus"
BEDROOM_FUNCTION_NAME = "bedroom"   # команда в игре: /function minotaurus:bedroom
CORRIDOR_FUNCTION_NAME = "corridor_type1"  # /function minotaurus:corridor_type1
CORRIDOR2_FUNCTION_NAME = "corridor_type2"  # /function minotaurus:corridor_type2
CORRIDOR3_FUNCTION_NAME = "corridor_type3"  # /function minotaurus:corridor_type3
CORRIDOR4_FUNCTION_NAME = "corridor_type4"  # /function minotaurus:corridor_type4
LIBRARY_FUNCTION_NAME = "library"  # /function minotaurus:library
LIVING_ROOM_FUNCTION_NAME = "living_room"  # /function minotaurus:living_room
DEMAZE_FUNCTION_NAME = "demaze"    # /function minotaurus:demaze
MAZE_ENTITY_TAG = "minotaurus_maze"  # тег сущностей, созданных maze
CORRIDOR_MIN_LENGTH = 3
CORRIDOR_MAX_LENGTH = 15
LIBRARY_MIN_SIZE = 5
LIBRARY_MAX_SIZE = 10
# Гостиная: интерьер от 10x10x5; ширина и длина чётные, чтобы двойные
# двери и окна 2x3 стояли ровно посередине стены.
LIVING_ROOM_MIN_SIZE = 10
LIVING_ROOM_MAX_SIZE = 12
LIVING_ROOM_SIZES = tuple(
    range(LIVING_ROOM_MIN_SIZE, LIVING_ROOM_MAX_SIZE + 1, 2)
)
LIVING_ROOM_HEIGHT = 5
LIVING_ROOM_WALLS = ("far", "left", "right")
LIVING_ROOM_EXTRA_DOOR_CHANCE = 0.5
LIVING_ROOM_TABLE_LENGTH = 5
LIVING_ROOM_TABLE_WIDTH = 3
# Цвета флагов (штор) в гостиных; один цвет на весь лабиринт.
BANNER_COLORS = (
    "white",
    "orange",
    "magenta",
    "light_blue",
    "yellow",
    "lime",
    "pink",
    "gray",
    "light_gray",
    "cyan",
    "purple",
    "blue",
    "brown",
    "green",
    "red",
    "black",
)
LIVING_ROOM_BANNER_Y = 3
LIVING_ROOM_BANNER_WINDOW_GAP = 1
# Большие картины (вариант, ширина, высота в блоках): 3+ блока хотя бы
# по одной стороне, не меньше 2x2.
BIG_PAINTINGS = (
    ("backyard", 3, 4),
    ("bouquet", 3, 3),
    ("burning_skull", 4, 4),
    ("cavebird", 3, 3),
    ("changing", 4, 2),
    ("cotan", 3, 3),
    ("dennis", 3, 3),
    ("donkey_kong", 4, 3),
    ("endboss", 3, 3),
    ("fern", 3, 3),
    ("fighters", 4, 2),
    ("finding", 4, 2),
    ("lowmist", 4, 2),
    ("orb", 4, 4),
    ("owlemons", 3, 3),
    ("passage", 4, 2),
    ("pigscene", 4, 4),
    ("pointer", 4, 4),
    ("pond", 3, 4),
    ("skeleton", 4, 3),
    ("sunflowers", 3, 3),
    ("tides", 3, 3),
    ("unpacked", 4, 4),
)
LIVING_ROOM_TABLE_POT_MIN = 2
LIVING_ROOM_TABLE_POT_MAX = 5
LIVING_ROOM_TABLE_FOOD_FRAME_MIN = 1
LIVING_ROOM_TABLE_FOOD_FRAME_MAX = 3
LIVING_ROOM_TABLE_FOODS = (
    "bread",
    "apple",
    "golden_apple",
    "cooked_beef",
    "cooked_porkchop",
    "cooked_chicken",
    "cooked_mutton",
    "baked_potato",
    "carrot",
    "golden_carrot",
    "cookie",
    "pumpkin_pie",
    "sweet_berries",
    "melon_slice",
    "beetroot",
    "cake",
)
# Смещение лежащей на столе рамки (Facing: up) внутри блока над столом.
TABLE_FRAME_CENTER_OFFSET = (0.5, 0.03125, 0.5)
TABLE_FRAME_FACING_BYTE = 1  # Direction.UP
CHAIR_STAIRS = "dark_oak_stairs"
CHAIR_CUSHION_COLOR = "green"
# Центр подушки-сущности на сиденье ступени (внутри блока стула, y=0.5).
CHAIR_CUSHION_CENTER_OFFSET = (0.5, 0.5, 0.5)

# Цвета свечей Minecraft (первый — обычная, без красителя).
CANDLE_TYPES = (
    "candle",
    "white_candle",
    "orange_candle",
    "magenta_candle",
    "light_blue_candle",
    "yellow_candle",
    "lime_candle",
    "pink_candle",
    "gray_candle",
    "light_gray_candle",
    "cyan_candle",
    "purple_candle",
    "blue_candle",
    "brown_candle",
    "green_candle",
    "red_candle",
    "black_candle",
)

# Цвета кроватей Minecraft.
BED_TYPES = (
    "white_bed",
    "orange_bed",
    "magenta_bed",
    "light_blue_bed",
    "yellow_bed",
    "lime_bed",
    "pink_bed",
    "gray_bed",
    "light_gray_bed",
    "cyan_bed",
    "purple_bed",
    "blue_bed",
    "brown_bed",
    "green_bed",
    "red_bed",
    "black_bed",
)

# Стороны света для --face и векторы (вперёд, вправо) в координатах мира.
# "восток" по умолчанию: вперёд = +X, вправо = +Z (юг).
FACE_NAMES = ("east", "south", "west", "north")
FACE_VECTORS = {
    "east": (1, 0, 0, 1),    # forward (dx, dz) = (1, 0),  right (dx, dz) = (0, 1)
    "south": (0, 1, -1, 0),  # forward = юг (+Z),          right = запад (-X)
    "west": (-1, 0, 0, -1),  # forward = запад (-X),       right = север (-Z)
    "north": (0, -1, 1, 0),  # forward = север (-Z),       right = восток (+X)
}
FACING_ROTATION = {
    "east": {"east": "east", "south": "south", "west": "west", "north": "north"},
    "south": {"east": "south", "south": "west", "west": "north", "north": "east"},
    "west": {"east": "west", "south": "north", "west": "east", "north": "south"},
    "north": {"east": "north", "south": "east", "west": "south", "north": "west"},
}
# Yaw стойки брони лицом к выходу для каждой стороны --face.
ARMOR_STAND_YAWS = {"east": 90, "south": 180, "west": 270, "north": 0}
# Направление «вправо» (в сторону внутренней стороны левой стены) для --face.
RIGHT_DIRECTIONS = {"east": "south", "south": "west", "west": "north", "north": "east"}
DIR_VECTORS = {
    "east": (1, 0),
    "south": (0, 1),
    "west": (-1, 0),
    "north": (0, -1),
}
# Порядок сторон света по часовой стрелке (для поворота плана лабиринта).
DIR_ORDER = ("east", "south", "west", "north")
DIR_INDEX = {direction: index for index, direction in enumerate(DIR_ORDER)}
# Лабиринт начинается сразу от якоря (dirt_path под ногами игрока): первая
# стена входного коридора стоит вплотную к якорю, без промежутка.
MAZE_LOOK_OFFSET = 0
# Диапазоны yaw игрока (yaw 0 — юг, 90 — запад, ±180 — север, -90 — восток).
MAZE_YAW_RANGES = {
    "south": ("-45..44.999999",),
    "west": ("45..134.999999",),
    "north": ("135..180", "-180..-135"),
    "east": ("-134.999999..-45.000001",),
}
OPPOSITE_DIRECTIONS = {
    "east": "west",
    "west": "east",
    "south": "north",
    "north": "south",
}
LEFT_DIRECTIONS = {
    face: OPPOSITE_DIRECTIONS[RIGHT_DIRECTIONS[face]] for face in FACE_NAMES
}
MAZE_ROOM_TYPES = (
    "bedroom",
    "library",
    "corridor_type1",
    "corridor_type2",
    "corridor_type3",
    "corridor_type4",
    "living_room",
)
MAZE_ROOM_TYPES_TEXT = (
    "спальня, библиотека, коридор типа 1, коридор типа 2, коридор типа 3, "
    "коридор типа 4, гостиная"
)
MAZE_DEAD_END_TYPES = ("bedroom", "library")
MAZE_DOUBLE_DOOR_ROOM_TYPES = ("living_room",)
MAZE_MIN_ROOMS = len(MAZE_ROOM_TYPES)  # минимум случайных комнат: по одной каждого типа
CORRIDOR3_DOOR_SIDES = ("left", "right")  # длинная стена с дверью у коридора типа 3
CORRIDOR4_WIDTH = 5  # внутренняя ширина коридора типа 4
CORRIDOR4_LENGTHS = (6, 8, 10)  # внутренние длины коридора типа 4
CORRIDOR4_DOOR_SIDES = CORRIDOR3_DOOR_SIDES  # сторона длинной стены с дверью
CORRIDOR4_PAINTING_HEIGHTS = (1, 2)  # высота картины в блоках
CORRIDOR4_PAINTING_Y = 2  # высота нижнего блока картины
CORRIDOR4_PAINTING_CORNER_GAP = 1  # минимум блоков от угла до картины
CORRIDOR4_PAINTING_GAP = 2  # блоков между картинами
# Варианты картин (id из minecraft:painting/variant) по высоте в блоках.
PAINTING_VARIANTS_BY_HEIGHT = {
    1: (
        "kebab",
        "aztec",
        "alban",
        "aztec2",
        "bomb",
        "plant",
        "wasteland",
        "meditative",
    ),
    2: ("wanderer", "graham", "prairie_ride"),
}
# Числовые id направления у painting (поле facing): 0 юг, 1 запад, 2 север, 3 восток.
PAINTING_FACING_BYTE_IDS = {"south": 0, "west": 1, "north": 2, "east": 3}
# Входной и выходной коридоры типа 1 добавляются всегда сверх --rooms.
# Числовые id направлений для поля Facing у item_frame (Direction.LEGACY_ID_CODEC).
FACING_BYTE_IDS = {"north": 2, "south": 3, "west": 4, "east": 5}
# Смещение центра рамки внутри блока (от угла блока) для направления Facing:
# центр блока ± 0.46875 (0.5 - 0.46875 = 0.03125, 0.5 + 0.46875 = 0.96875).
FRAME_CENTER_OFFSETS = {
    "south": (0.5, 0.5, 0.03125),
    "north": (0.5, 0.5, 0.96875),
    "east": (0.03125, 0.5, 0.5),
    "west": (0.96875, 0.5, 0.5),
}


def rel(
    face: str,
    forward: int,
    up: int,
    right: int,
    origin: tuple[int, int] = (0, 0),
) -> str:
    """Относительные координаты (~ ~ ~) с учётом стороны света face.

    origin — смещение комнаты (x, z) относительно игрока (для комнат лабиринта).
    """
    fx, fz, rx, rz = FACE_VECTORS[face]
    x = origin[0] + forward * fx + right * rx
    z = origin[1] + forward * fz + right * rz
    return f"~{x} ~{up} ~{z}"


def _fmt_coord(value: float) -> str:
    """Компактная запись дробной координаты без потери точности (.03125)."""
    return f"{value:.5f}".rstrip("0").rstrip(".")


def rel_block_center(
    face: str,
    forward: int,
    up: int,
    right: int,
    offset: tuple[float, float, float],
    origin: tuple[int, int] = (0, 0),
) -> str:
    """Центр блока со смещением внутри него относительно выровненной позиции.

    Используется после align xyz: отсчёт идёт от угла блока игрока, затем
    добавляются целые смещения блока и offset внутри блока.
    """
    fx, fz, rx, rz = FACE_VECTORS[face]
    x = origin[0] + forward * fx + right * rx + offset[0]
    y = up + offset[1]
    z = origin[1] + forward * fz + right * rz + offset[2]
    return f"~{_fmt_coord(x)} ~{_fmt_coord(y)} ~{_fmt_coord(z)}"


def rel_centered(
    face: str,
    forward: int,
    up: int,
    right: int,
    origin: tuple[int, int] = (0, 0),
) -> str:
    """Центр блока (смещение +0.5 по X и Z) относительно игрока."""
    fx, fz, rx, rz = FACE_VECTORS[face]
    x = origin[0] + forward * fx + right * rx + 0.5
    z = origin[1] + forward * fz + right * rz + 0.5
    return f"~{_fmt_coord(x)} ~{up} ~{_fmt_coord(z)}"


def rotate_facing(face: str, direction: str) -> str:
    """Поворачивает направление (facing) под сторону света face."""
    return FACING_ROTATION[face][direction]


# Верхние углы комнаты для паутины: (бит маски, (вперёд, вправо)).
COBWEB_CORNERS = (
    (1, (2, -1)),
    (2, (2, 1)),
    (4, (4, -1)),
    (8, (4, 1)),
)
# Маски из 1–3 углов: паутина ставится в случайный набор из 1–3 верхних углов.
COBWEB_MASKS = tuple(
    mask for mask in range(1, 16) if 1 <= bin(mask).count("1") <= 3
)

# Комплекты брони: (шлем, нагрудник, поножи, ботинки).
ARMOR_SETS = (
    ("leather_helmet", "leather_chestplate", "leather_leggings", "leather_boots"),
    ("chainmail_helmet", "chainmail_chestplate", "chainmail_leggings", "chainmail_boots"),
    ("iron_helmet", "iron_chestplate", "iron_leggings", "iron_boots"),
    ("golden_helmet", "golden_chestplate", "golden_leggings", "golden_boots"),
    ("diamond_helmet", "diamond_chestplate", "diamond_leggings", "diamond_boots"),
    ("netherite_helmet", "netherite_chestplate", "netherite_leggings", "netherite_boots"),
)

# Оружие для сундуков спален.
CHEST_WEAPONS = (
    "wooden_sword",
    "stone_sword",
    "iron_sword",
    "golden_sword",
    "diamond_sword",
    "netherite_sword",
    "wooden_axe",
    "stone_axe",
    "iron_axe",
    "golden_axe",
    "diamond_axe",
    "netherite_axe",
    "bow",
    "crossbow",
)
# Еда для сундуков спален: (предмет, максимальное количество в стаке).
CHEST_FOODS = (
    ("bread", 5),
    ("apple", 4),
    ("golden_apple", 2),
    ("cooked_beef", 5),
    ("cooked_porkchop", 5),
    ("cooked_chicken", 4),
    ("cooked_mutton", 5),
    ("baked_potato", 5),
    ("carrot", 5),
    ("golden_carrot", 3),
    ("cookie", 8),
    ("pumpkin_pie", 3),
    ("sweet_berries", 6),
    ("melon_slice", 6),
)


def roll_chest_loot(rng: random.Random) -> tuple[str, str, int]:
    """Случайный набор для сундука спальни: (оружие, еда, количество еды)."""
    weapon = rng.choice(CHEST_WEAPONS)
    food, max_count = rng.choice(CHEST_FOODS)
    return weapon, food, rng.randint(1, max_count)


def chest_items_snbt(loot: tuple[str, str, int]) -> str:
    """SNBT предметов сундука: оружие в слоте 0, еда в слоте 1."""
    weapon, food, food_count = loot
    return (
        "{Items:["
        f'{{id:"minecraft:{weapon}",count:1,Slot:0b}},'
        f'{{id:"minecraft:{food}",count:{food_count},Slot:1b}}'
        "]}"
    )


def _stats_entry(stats: dict | None, source: str) -> dict:
    """Запись статистики источника (maze/bedroom) в словаре stats."""
    assert stats is not None
    return stats.setdefault(
        source,
        {
            "chests": 0,
            "chest_items": {},
            "armor_stands": 0,
            "armor_items": {},
            "libraries": 0,
            "chiseled_shelves": 0,
            "library_items": {},
        },
    )


def _record_chest_stats(
    stats: dict | None, source: str, loot: tuple[str, str, int]
) -> None:
    """Учитывает содержимое сундука спальни в статистике генерации."""
    if stats is None:
        return
    entry = _stats_entry(stats, source)
    entry["chests"] += 1
    weapon, food, food_count = loot
    for item, count in ((weapon, 1), (food, food_count)):
        entry["chest_items"][item] = entry["chest_items"].get(item, 0) + count


def roll_armor_loot(rng: random.Random) -> tuple[tuple[str, ...], int]:
    """Случайный набор для стойки брони: (комплект, битовая маска слотов)."""
    return rng.choice(ARMOR_SETS), rng.randint(1, 15)


def armor_loot_items(
    loot: tuple[tuple[str, ...], int],
) -> list[tuple[str, int]]:
    """Предметы на стойке по набору (комплект, битовая маска)."""
    armor, bits = loot
    # (бит маски, индекс предмета в комплекте armor)
    slots = ((8, 3), (4, 2), (2, 1), (1, 0))
    return [
        (armor[item_index], 1)
        for bit, item_index in slots
        if bits & bit
    ]


def _record_armor_stats(
    stats: dict | None,
    source: str,
    loot: tuple[tuple[str, ...], int],
) -> None:
    """Учитывает экипировку стойки брони в статистике генерации."""
    if stats is None:
        return
    entry = _stats_entry(stats, source)
    entry["armor_stands"] += 1
    for item, count in armor_loot_items(loot):
        entry["armor_items"][item] = entry["armor_items"].get(item, 0) + count


def _record_library_stats(
    stats: dict | None, source: str, layout: dict
) -> None:
    """Учитывает книги зачарования на резных полках библиотеки."""
    if stats is None:
        return
    entry = _stats_entry(stats, source)
    entry["libraries"] += 1
    for shelf in layout["chiseled"]:
        entry["chiseled_shelves"] += 1
        books = len(shelf["slots"])
        entry["library_items"]["enchanted_book"] = (
            entry["library_items"].get("enchanted_book", 0) + books
        )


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


def generate_commands(
    seed: int | None = None,
    face: str = "east",
    rooms_count: int | None = None,
) -> list[str]:
    """Возвращает строки функции minotaurus:maze (лабиринт из комнат)."""
    return generate_maze_commands(seed, face, rooms_count)


def bedroom_structure_commands(
    face: str = "east",
    origin: tuple[int, int] = (0, 0),
    chest_loot: tuple[str, str, int] | None = None,
) -> list[str]:
    """Строит саму спальню: оболочку, дверь, окно и мебель.

    Координаты относительны игрока и повёрнуты по стороне света face:
    вперёд — направление от игрока, вправо — по часовой стрелке от него.
    Внутри комнаты forward=2..4, right=-1..1, высота y=0..3 (4 блока).
    chest_loot — (оружие, еда, количество еды) для сундука.
    """
    door_facing = rotate_facing(face, "east")
    exit_facing = rotate_facing(face, "west")
    p = lambda f, u, r: rel(face, f, u, r, origin)  # noqa: E731
    chest = (
        f"setblock {p(4, 0, 1)} "
        f"minecraft:chest[facing={exit_facing},type=single,waterlogged=false]"
    )
    if chest_loot is not None:
        chest += chest_items_snbt(chest_loot)
    chest_comment = "# Справа от кровати — сундук лицом к выходу"
    if chest_loot is not None:
        weapon, food, food_count = chest_loot
        chest_comment += f" ({weapon}, {food} x{food_count})"
    return [
        f"# Спальня в направлении {face} от игрока: интерьер 3x3, высота 4",
        "# Подпол, основание и стены (каменный кирпич), деревянный пол, потолок",
        f"fill {p(1, -2, -2)} {p(5, -2, 2)} minecraft:stone_bricks",
        f"fill {p(1, -1, -2)} {p(5, -1, 2)} minecraft:stone_bricks",
        f"fill {p(2, -1, -1)} {p(4, -1, 1)} minecraft:oak_planks",
        f"fill {p(1, 0, -2)} {p(5, 3, 2)} minecraft:stone_bricks",
        f"fill {p(2, 0, -1)} {p(4, 3, 1)} minecraft:air",
        f"fill {p(1, 4, -2)} {p(5, 4, 2)} minecraft:stone_bricks",
        "# Дверь посередине ближней стены",
        f"setblock {p(1, 0, 0)} minecraft:oak_door[half=lower,facing={door_facing},hinge=left,open=false,powered=false]",
        f"setblock {p(1, 1, 0)} minecraft:oak_door[half=upper,facing={door_facing},hinge=left,open=false,powered=false]",
        "# Факел снаружи справа от двери",
        f"setblock {p(0, 1, 1)} minecraft:wall_torch[facing={exit_facing}]",
        "# Окно из решёток напротив двери, высотой 2 блока",
        f"setblock {p(5, 1, 0)} minecraft:iron_bars[waterlogged=false]",
        f"setblock {p(5, 2, 0)} minecraft:iron_bars[waterlogged=false]",
        "# Слева от кровати — блок берёзовых досок (свечи сверху)",
        f"setblock {p(4, 0, -1)} minecraft:birch_planks",
        chest_comment,
        chest,
    ]


def bedroom_cobweb_commands(
    rng: random.Random | None = None,
    face: str = "east",
    origin: tuple[int, int] = (0, 0),
) -> list[str]:
    """Вешает 1–3 паутины в случайных верхних углах комнаты (высота y=3)."""
    def mask_commands(mask: int) -> list[str]:
        return [
            f"setblock {rel(face, fwd, 3, right, origin)} minecraft:cobweb"
            for bit, (fwd, right) in COBWEB_CORNERS
            if mask & bit
        ]

    if rng is not None:
        mask = rng.choice(COBWEB_MASKS)
        return ["# Паутина в верхних углах"] + mask_commands(mask)
    storage = f"{NAMESPACE}:{BEDROOM_FUNCTION_NAME}"
    commands = [
        "# Паутина в верхних углах",
        f"execute store result storage {storage} cobweb_mask int 1 "
        f"run random value 1..{len(COBWEB_MASKS)} {NAMESPACE}:bedroom_cobweb_mask",
    ]
    for mask_index, mask in enumerate(COBWEB_MASKS, start=1):
        # Для каждого индекса маски может быть несколько углов — вставляем их
        # отдельными командами с тем же условием.
        for bit, (fwd, right) in COBWEB_CORNERS:
            if mask & bit:
                commands.append(
                    f"execute if data storage {storage} "
                    f"{{cobweb_mask:{mask_index}}} "
                    f"run setblock {rel(face, fwd, 3, right, origin)} minecraft:cobweb"
                )
    return commands


def bedroom_clock_commands(
    rng: random.Random | None = None,
    face: str = "east",
    origin: tuple[int, int] = (0, 0),
    entity_tag: str | None = None,
) -> list[str]:
    """Ставит на левой стене часы в рамке с вероятностью 0.5.

    Рамка — сущность item_frame. Чтобы не использовать макро-функцию,
    summon выполняется в точном центре нужного блока после align xyz,
    а в NBT передаётся фиктивный block_pos [0,0,0], совпадающий с
    начальной позицией сущности при загрузке (иначе Minecraft ругается на
    недопустимую позицию). После загрузки summon сам переносит рамку в
    точку вызова, и Minecraft пересчитывает её block_pos и привязку к стене.
    """
    storage = f"{NAMESPACE}:{BEDROOM_FUNCTION_NAME}"
    facing = RIGHT_DIRECTIONS[face]
    facing_byte = FACING_BYTE_IDS[facing]
    center = rel_block_center(
        face, 3, 2, -1, FRAME_CENTER_OFFSETS[facing], origin
    )
    tags = f',Tags:["{entity_tag}"]' if entity_tag else ""
    summon = (
        f"execute align xyz positioned {center} run "
        "summon minecraft:item_frame ~ ~ ~ "
        "{block_pos:[I;0,0,0],"
        f"Facing:{facing_byte}b,"
        f'Item:{{id:"minecraft:clock",count:1}}{tags}}}'
    )
    commands = [f"# Часы в рамке на левой стене (Facing: {facing})"]
    if rng is not None:
        if rng.random() < 0.5:
            commands.append(summon)
        else:
            commands.append("# (seed: часы в рамке не ставятся)")
        return commands
    commands += [
        f"execute store result storage {storage} clock int 1 "
        f"run random value 1..2 {NAMESPACE}:bedroom_clock",
        "# Вероятность 0.5: рамка ставится при clock = 1",
        f"execute if data storage {storage} {{clock:1}} run {summon}",
    ]
    return commands


def bedroom_bed_commands(
    rng: random.Random | None = None,
    face: str = "east",
    origin: tuple[int, int] = (0, 0),
) -> list[str]:
    """Ставит кровать у дальней стены случайного цвета, изголовьем к окну.

    Если передан rng (--seed), цвет выбирается при сборке датапака,
    иначе — в игре командой random value.
    """
    bed_facing = rotate_facing(face, "east")
    foot = rel(face, 3, 0, 0, origin)
    head = rel(face, 4, 0, 0, origin)
    if rng is not None:
        bed = rng.choice(BED_TYPES)
        return [
            f"# Кровать у дальней стены, изголовьем к окну (цвет: {bed})",
            f"setblock {foot} minecraft:{bed}[part=foot,facing={bed_facing},occupied=false]",
            f"setblock {head} minecraft:{bed}[part=head,facing={bed_facing},occupied=false]",
        ]
    storage = f"{NAMESPACE}:{BEDROOM_FUNCTION_NAME}"
    commands = [
        "# Случайного цвета кровать у дальней стены, изголовьем к окну",
        f"execute store result storage {storage} bed_color int 1 "
        f"run random value 1..{len(BED_TYPES)} {NAMESPACE}:bedroom_bed_color",
    ]
    for color_index, bed in enumerate(BED_TYPES, start=1):
        commands.append(
            f"execute if data storage {storage} {{bed_color:{color_index}}} "
            f"run setblock {foot} minecraft:{bed}[part=foot,facing={bed_facing},occupied=false]"
        )
        commands.append(
            f"execute if data storage {storage} {{bed_color:{color_index}}} "
            f"run setblock {head} minecraft:{bed}[part=head,facing={bed_facing},occupied=false]"
        )
    return commands


def bedroom_candles_commands(
    rng: random.Random | None = None,
    face: str = "east",
    origin: tuple[int, int] = (0, 0),
) -> list[str]:
    """Ставит на берёзовый блок случайные свечи (цвет и количество 1–4)."""
    pos = rel(face, 4, 1, -1, origin)
    if rng is not None:
        candle = rng.choice(CANDLE_TYPES)
        count = rng.randint(1, 4)
        return [
            f"# Свечи на берёзовом блоке ({candle}, {count} шт.)",
            f"setblock {pos} minecraft:{candle}[candles={count},lit=true]",
        ]
    storage = f"{NAMESPACE}:{BEDROOM_FUNCTION_NAME}"
    commands = [
        "# Случайные свечи на берёзовом блоке",
        f"execute store result storage {storage} candle_color int 1 "
        f"run random value 1..{len(CANDLE_TYPES)} {NAMESPACE}:bedroom_candle_color",
        f"execute store result storage {storage} candle_count int 1 "
        f"run random value 1..4 {NAMESPACE}:bedroom_candle_count",
    ]
    for color_index, candle in enumerate(CANDLE_TYPES, start=1):
        for count in range(1, 5):
            commands.append(
                f"execute if data storage {storage} "
                f"{{candle_color:{color_index},candle_count:{count}}} "
                f"run setblock {pos} minecraft:{candle}[candles={count},lit=true]"
            )
    return commands


def armor_stand_nbt(
    armor: tuple[str, ...], bits: int, yaw: int = 90, entity_tag: str | None = None
) -> str:
    """SNBT стойки брони с предметами из комплекта armor по битовой маске.

    В Minecraft 26.4.1 экипировка сущностей хранится в поле equipment
    (слоты head, chest, legs, feet), а не в устаревшем ArmorItems.
    """
    # (бит маски, слот equipment, индекс предмета в комплекте armor)
    slots = (
        (8, "feet", 3),
        (4, "legs", 2),
        (2, "chest", 1),
        (1, "head", 0),
    )
    items = ",".join(
        f'{slot}:{{id:"minecraft:{armor[item_index]}",count:1}}'
        for bit, slot, item_index in slots
        if bits & bit
    )
    tags = f',Tags:["{entity_tag}"]' if entity_tag else ""
    return (
        f"{{PersistenceRequired:1b,Rotation:[{yaw}f,0f],"
        f"equipment:{{{items}}}{tags}}}"
    )


def bedroom_armor_commands(
    rng: random.Random | None = None,
    face: str = "east",
    origin: tuple[int, int] = (0, 0),
    entity_tag: str | None = None,
    loot: tuple[tuple[str, ...], int] | None = None,
) -> list[str]:
    """Ставит стойку для брони в углу справа от входа со случайной бронёй.

    loot — (комплект, битовая маска слотов), выбранный при сборке.
    Если loot не задан, а rng задан — выбирает при сборке; иначе
    выбирает в игре командами random value.
    """
    # align xyz выравнивает позицию по сетке блоков, positioned — по центру
    # блока: иначе summon использует дробную позицию игрока и стойка съезжает.
    pos = rel_centered(face, 2, 0, 1, origin)
    summon = f"execute align xyz positioned {pos} run summon minecraft:armor_stand ~ ~ ~"
    yaw = ARMOR_STAND_YAWS[face]
    if loot is not None or rng is not None:
        if loot is None:
            loot = roll_armor_loot(rng)
        armor, bits = loot
        return [
            "# Стойка со случайной бронёй в углу справа от входа",
            f"{summon} {armor_stand_nbt(armor, bits, yaw, entity_tag)}",
        ]
    storage = f"{NAMESPACE}:{BEDROOM_FUNCTION_NAME}"
    commands = [
        "# Стойка со случайной бронёй в углу справа от входа",
        f"execute store result storage {storage} armor_set int 1 "
        f"run random value 1..{len(ARMOR_SETS)} {NAMESPACE}:bedroom_armor_set",
        f"execute store result storage {storage} armor_bits int 1 "
        f"run random value 1..15 {NAMESPACE}:bedroom_armor_bits",
    ]
    for set_index, armor in enumerate(ARMOR_SETS, start=1):
        for bits in range(1, 16):
            nbt = armor_stand_nbt(armor, bits, yaw, entity_tag)
            commands.append(
                f"execute align xyz positioned {pos} "
                f"if data storage {storage} "
                f"{{armor_set:{set_index},armor_bits:{bits}}} "
                f"run summon minecraft:armor_stand ~ ~ ~ {nbt}"
            )
    return commands


def corridor_cobweb_commands(
    face: str,
    length: int,
    rng: random.Random | None = None,
    origin: tuple[int, int] = (0, 0),
    storage_name: str = CORRIDOR_FUNCTION_NAME,
    random_prefix: str = "corridor",
) -> list[str]:
    """Паутина в верхних углах коридора: случайно 0–3 штуки.

    Количество 0–3 выбирается равновероятно, затем случайный набор углов.
    Углы — на высоте y=3 по четырём углам интерьера (forward=2/end, right=±1).
    """
    end = length + 1
    corners = (
        (2, -1),
        (2, 1),
        (end, -1),
        (end, 1),
    )
    masks_by_count = {
        count: tuple(m for m in range(16) if bin(m).count("1") == count)
        for count in range(4)
    }
    storage = f"{NAMESPACE}:{storage_name}"

    def mask_commands(mask: int) -> list[str]:
        return [
            f"setblock {rel(face, fwd, 3, right, origin)} minecraft:cobweb"
            for bit, (fwd, right) in enumerate(corners)
            if mask & (1 << bit)
        ]

    if rng is not None:
        count = rng.randint(0, 3)
        mask = rng.choice(masks_by_count[count])
        return ["# Паутина в верхних углах (0–3)"] + mask_commands(mask)

    commands = [
        "# Паутина в верхних углах: случайно 0–3",
        f"execute store result storage {storage} cobweb_count int 1 "
        f"run random value 0..3 {NAMESPACE}:{random_prefix}_cobweb_count",
    ]
    for count in range(1, 4):
        masks = masks_by_count[count]
        commands.append(
            f"execute if data storage {storage} {{cobweb_count:{count}}} "
            f"run execute store result storage {storage} cobweb_pick int 1 "
            f"run random value 1..{len(masks)} "
            f"{NAMESPACE}:{random_prefix}_cobweb_pick"
        )
        for pick_index, mask in enumerate(masks, start=1):
            for bit, (fwd, right) in enumerate(corners):
                if mask & (1 << bit):
                    commands.append(
                        f"execute if data storage {storage} "
                        f"{{cobweb_count:{count},cobweb_pick:{pick_index}}} "
                        f"run setblock {rel(face, fwd, 3, right, origin)} minecraft:cobweb"
                    )
    return commands


def corridor_door_forward(length: int) -> int:
    """Координата forward двери в середине длинной стены коридора."""
    return 2 + (length - 1) // 2


def corridor_shell_commands(
    face: str,
    length: int,
    origin: tuple[int, int] = (0, 0),
    half_width: int = 1,
) -> list[str]:
    """Строит оболочку коридора: подпол, пол, стены, потолок, проёмы и факелы.

    Внутренняя ширина — 2*half_width + 1 (3 блока при half_width=1,
    5 блоков при half_width=2), длина внутри length блоков, высота 4.
    Внутри коридора forward=2..length+1, right=-half_width..half_width,
    высота y=0..3. Вход и выход — проёмы по центру узких стен (1 блок
    шириной, 2 высотой) с факелами внутри над ними.
    """
    end = length + 1
    outer_far = length + 2
    r_in = half_width
    r_out = half_width + 1
    enter_torch_facing = rotate_facing(face, "east")
    exit_torch_facing = rotate_facing(face, "west")
    p = lambda f, u, r: rel(face, f, u, r, origin)  # noqa: E731
    return [
        f"fill {p(1, -2, -r_out)} {p(outer_far, -2, r_out)} minecraft:stone_bricks",
        f"fill {p(1, -1, -r_out)} {p(outer_far, -1, r_out)} minecraft:stone_bricks",
        f"fill {p(2, -1, -r_in)} {p(end, -1, r_in)} minecraft:oak_planks",
        f"fill {p(1, 0, -r_out)} {p(outer_far, 3, r_out)} minecraft:stone_bricks",
        f"fill {p(2, 0, -r_in)} {p(end, 3, r_in)} minecraft:air",
        f"fill {p(1, 4, -r_out)} {p(outer_far, 4, r_out)} minecraft:stone_bricks",
        f"setblock {p(1, 0, 0)} minecraft:air",
        f"setblock {p(1, 1, 0)} minecraft:air",
        f"setblock {p(outer_far, 0, 0)} minecraft:air",
        f"setblock {p(outer_far, 1, 0)} minecraft:air",
        "# Факелы внутри над проёмами (на стенах над проёмами)",
        f"setblock {p(2, 2, 0)} minecraft:wall_torch[facing={enter_torch_facing}]",
        f"setblock {p(end, 2, 0)} minecraft:wall_torch[facing={exit_torch_facing}]",
    ]


def corridor_structure_commands(
    face: str,
    length: int,
    origin: tuple[int, int] = (0, 0),
    door_side: str | None = None,
) -> list[str]:
    """Строит коридор типа 1 (или типа 3 при заданной door_side).

    Ширина внутри 3, длина внутри length блоков. Координаты относительны
    игрока и повёрнуты по стороне света face: вперёд — направление от
    игрока, вправо — по часовой стрелке от него. Внутри коридора
    forward=2..length+1, right=-1..1, высота y=0..3. Пол, стены, потолок,
    основание и подпол — как у спальни. Вход и выход — проёмы по центру
    узких стен (1 блок шириной, 2 высотой). Если door_side задана
    ("left" или "right"), в середине соответствующей длинной стены
    ставится дверь (коридор типа 3).
    """
    p = lambda f, u, r: rel(face, f, u, r, origin)  # noqa: E731
    commands = corridor_shell_commands(face, length, origin, half_width=1)
    if door_side is not None:
        door_r = 2 if door_side == "right" else -2
        door_f = corridor_door_forward(length)
        # facing двери направлен из стены внутрь коридора.
        door_facing = rotate_facing(
            face, "north" if door_side == "right" else "south"
        )
        commands += [
            f"# Дверь посередине {'правой' if door_side == 'right' else 'левой'} "
            "длинной стены",
            f"setblock {p(door_f, 0, door_r)} "
            f"minecraft:oak_door[half=lower,facing={door_facing},hinge=left,open=false,powered=false]",
            f"setblock {p(door_f, 1, door_r)} "
            f"minecraft:oak_door[half=upper,facing={door_facing},hinge=left,open=false,powered=false]",
        ]
    return commands


def corridor_type4_door_forwards(length: int) -> tuple[int, int]:
    """Две клетки forward в середине длинной стены для двойной двери."""
    door_f = 1 + length // 2
    return door_f, door_f + 1


def corridor_type4_door_facing(face: str, door_side: str) -> str:
    """Направление створок двери на длинной стене: из стены внутрь."""
    return rotate_facing(
        face, "north" if door_side == "right" else "south"
    )


def corridor_type4_door_hinges(face: str, door_side: str) -> tuple[str, str]:
    """Петли двух створок двойной двери: (нижняя по forward, верхняя).

    Петли разносятся к внешним краям двойной двери.
    """
    door_facing = corridor_type4_door_facing(face, door_side)
    fwd = DIR_VECTORS[face]
    if fwd == DIR_VECTORS[LEFT_DIRECTIONS[door_facing]]:
        return "right", "left"
    return "left", "right"


def corridor_type4_structure_commands(
    face: str,
    length: int,
    origin: tuple[int, int] = (0, 0),
    door_side: str = "right",
) -> list[str]:
    """Строит коридор типа 4: ширина 5, высота 4, двойная дверь, фонари.

    Двери — по центру одной из длинных стен (2 блока шириной, 2 высотой).
    В четырёх верхних углах интерьера (y=3) свисают фонари.
    """
    half_width = CORRIDOR4_WIDTH // 2
    door_r = half_width + 1 if door_side == "right" else -(half_width + 1)
    end = length + 1
    door_f1, door_f2 = corridor_type4_door_forwards(length)
    door_facing = corridor_type4_door_facing(face, door_side)
    hinge1, hinge2 = corridor_type4_door_hinges(face, door_side)
    p = lambda f, u, r: rel(face, f, u, r, origin)  # noqa: E731
    commands = corridor_shell_commands(
        face, length, origin, half_width=half_width
    )
    commands += [
        "# Фонари свисают в четырёх верхних углах",
    ]
    for f in (2, end):
        for r in (-half_width, half_width):
            commands.append(
                f"setblock {p(f, 3, r)} "
                "minecraft:lantern[hanging=true,waterlogged=false]"
            )
    commands += [
        f"# Двойная дверь посередине "
        f"{'правой' if door_side == 'right' else 'левой'} длинной стены",
    ]
    for door_f, hinge in ((door_f1, hinge1), (door_f2, hinge2)):
        commands += [
            f"setblock {p(door_f, 0, door_r)} "
            f"minecraft:oak_door[half=lower,facing={door_facing},hinge={hinge},open=false,powered=false]",
            f"setblock {p(door_f, 1, door_r)} "
            f"minecraft:oak_door[half=upper,facing={door_facing},hinge={hinge},open=false,powered=false]",
        ]
    return commands


def corridor_type4_painting_slots(length: int) -> tuple[int, int]:
    """Число картин на стене и свободный сдвиг ряда по длине стены.

    Между картинами ровно CORRIDOR4_PAINTING_GAP блоков, от каждого угла
    не ближе CORRIDOR4_PAINTING_CORNER_GAP блоков. Сдвиг (0..slack)
    распределяет остаток свободного места между краями.
    """
    allowed = length - 2 * CORRIDOR4_PAINTING_CORNER_GAP
    count = (allowed - 1) // (CORRIDOR4_PAINTING_GAP + 1) + 1
    used = 1 + (CORRIDOR4_PAINTING_GAP + 1) * (count - 1)
    return count, allowed - used


def roll_corridor4_paintings(
    rng: random.Random, length: int
) -> list[dict]:
    """Случайный ряд картин: позиции, высоты и варианты."""
    count, slack = corridor_type4_painting_slots(length)
    shift = rng.randint(0, slack)
    first_f = 2 + CORRIDOR4_PAINTING_CORNER_GAP + shift
    paintings = []
    for index in range(count):
        height = rng.choice(CORRIDOR4_PAINTING_HEIGHTS)
        variant = rng.choice(PAINTING_VARIANTS_BY_HEIGHT[height])
        paintings.append(
            {
                "f": first_f + index * (1 + CORRIDOR4_PAINTING_GAP),
                "height": height,
                "variant": variant,
            }
        )
    return paintings


def corridor_type4_painting_commands(
    face: str,
    door_side: str,
    paintings: list[dict],
    origin: tuple[int, int] = (0, 0),
    entity_tag: str | None = None,
) -> list[str]:
    """Картины на стене напротив двери на высоте CORRIDOR4_PAINTING_Y."""
    half_width = CORRIDOR4_WIDTH // 2
    # Стена напротив двери: дверь справа -> картины на левой стене и наоборот.
    wall_side = "left" if door_side == "right" else "right"
    wall_r = half_width if wall_side == "right" else -half_width
    facing = (
        LEFT_DIRECTIONS[face]
        if wall_side == "right"
        else RIGHT_DIRECTIONS[face]
    )
    facing_byte = PAINTING_FACING_BYTE_IDS[facing]
    tags = f',Tags:["{entity_tag}"]' if entity_tag else ""
    commands = ["# Картины на стене напротив двери (высота 2)"]
    for painting in paintings:
        f = painting["f"]
        variant = painting["variant"]
        center = rel_block_center(
            face,
            f,
            CORRIDOR4_PAINTING_Y,
            wall_r,
            FRAME_CENTER_OFFSETS[facing],
            origin,
        )
        commands.append(
            f"# Картина {variant}, высота {painting['height']} блока(ов)"
        )
        commands.append(
            f"execute align xyz positioned {center} run "
            "summon minecraft:painting ~ ~ ~ "
            "{block_pos:[I;0,0,0],"
            f"facing:{facing_byte}b,"
            f'variant:"minecraft:{variant}"{tags}}}'
        )
    return commands


def generate_corridor_commands(
    seed: int | None = None, face: str = "east"
) -> list[str]:
    """Возвращает строки функции minotaurus:corridor_type1.

    Длина внутри выбирается случайно от 3 до 15 блоков. Без seed — в игре
    командой random value, с seed — детерминированно при сборке датапака.
    """
    rng = random.Random(seed) if seed is not None else None
    commands = [
        f"# Коридор типа 1 {NAMESPACE}:{CORRIDOR_FUNCTION_NAME}, "
        f"версия генератора {VERSION}",
        f"# Face: {face}",
    ]
    if seed is not None:
        commands.append(f"# Seed: {seed}")
        length = rng.randint(CORRIDOR_MIN_LENGTH, CORRIDOR_MAX_LENGTH)
        commands.append(f"# Длина внутри: {length}")
        commands += corridor_structure_commands(face, length)
        commands += corridor_cobweb_commands(face, length, rng)
        return commands
    storage = f"{NAMESPACE}:{CORRIDOR_FUNCTION_NAME}"
    commands += [
        f"# Случайная длина внутри {CORRIDOR_MIN_LENGTH}..{CORRIDOR_MAX_LENGTH}",
        f"execute store result storage {storage} length int 1 "
        f"run random value {CORRIDOR_MIN_LENGTH}..{CORRIDOR_MAX_LENGTH} "
        f"{NAMESPACE}:corridor_type1_length",
    ]
    for length in range(CORRIDOR_MIN_LENGTH, CORRIDOR_MAX_LENGTH + 1):
        commands.append(f"# Длина {length}")
        for cmd in corridor_structure_commands(face, length):
            if not cmd.startswith("#"):
                commands.append(
                    f"execute if data storage {storage} {{length:{length}}} run {cmd}"
                )
        for cmd in corridor_cobweb_commands(face, length):
            if not cmd.startswith("#"):
                commands.append(
                    f"execute if data storage {storage} {{length:{length}}} run {cmd}"
                )
    return commands


def corridor_type2_structure_commands(
    face: str = "east", origin: tuple[int, int] = (0, 0)
) -> list[str]:
    """Строит коридор типа 2: 3x3x4 со стенами и проёмами 1x2 в каждой стене.

    Внутренний объём forward=2..4, right=-1..1, высота y=0..3 (4 блока).
    Подпол (y=-2) и основание под стенами (y=-1) — каменный кирпич,
    пол внутри (y=-1) — дубовые доски, стены (forward=1/5, right=±2,
    y=0..3) и потолок (y=4) — каменный кирпич.
    В середине каждой из четырёх стен — проём 1 блок шириной и 2 высотой.
    """
    p = lambda f, u, r: rel(face, f, u, r, origin)  # noqa: E731
    return [
        f"# Коридор типа 2 в направлении {face}: 3x3x4 со стенами",
        "# Подпол, основание, стены и потолок (каменный кирпич)",
        f"fill {p(1, -2, -2)} {p(5, -2, 2)} minecraft:stone_bricks",
        f"fill {p(1, -1, -2)} {p(5, -1, 2)} minecraft:stone_bricks",
        f"fill {p(2, -1, -1)} {p(4, -1, 1)} minecraft:oak_planks",
        f"fill {p(1, 0, -2)} {p(5, 3, 2)} minecraft:stone_bricks",
        f"fill {p(2, 0, -1)} {p(4, 3, 1)} minecraft:air",
        f"fill {p(1, 4, -2)} {p(5, 4, 2)} minecraft:stone_bricks",
        "# Проёмы 1x2 по середине каждой из четырёх стен",
        f"setblock {p(1, 0, 0)} minecraft:air",
        f"setblock {p(1, 1, 0)} minecraft:air",
        f"setblock {p(5, 0, 0)} minecraft:air",
        f"setblock {p(5, 1, 0)} minecraft:air",
        f"setblock {p(3, 0, -2)} minecraft:air",
        f"setblock {p(3, 1, -2)} minecraft:air",
        f"setblock {p(3, 0, 2)} minecraft:air",
        f"setblock {p(3, 1, 2)} minecraft:air",
    ]


def corridor_type2_cobweb_commands(
    rng: random.Random | None = None,
    face: str = "east",
    origin: tuple[int, int] = (0, 0),
) -> list[str]:
    """Паутина на потолке: случайно 0–2 штуки, не по середине потолка.

    Кандидаты — 8 клеток потолка (все, кроме центральной forward=3, right=0),
    расположенные на уровне y=3 под потолочными блоками.
    """
    storage = f"{NAMESPACE}:{CORRIDOR2_FUNCTION_NAME}"
    cells = [
        (fwd, right)
        for fwd in (2, 3, 4)
        for right in (-1, 0, 1)
        if (fwd, right) != (3, 0)
    ]
    combinations: dict[int, list[tuple[tuple[int, int], ...]]] = {
        1: [tuple(c) for c in itertools.combinations(cells, 1)],
        2: [tuple(c) for c in itertools.combinations(cells, 2)],
    }

    def place(picks: tuple[tuple[int, int], ...]) -> list[str]:
        return [
            f"setblock {rel(face, fwd, 3, right, origin)} minecraft:cobweb"
            for fwd, right in picks
        ]

    if rng is not None:
        count = rng.randint(0, 2)
        picks = tuple(rng.sample(cells, count))
        return ["# Паутина на потолке (0–2, не по середине)"] + place(picks)

    commands = [
        "# Паутина на потолке: случайно 0–2, не по середине",
        f"execute store result storage {storage} cobweb_count int 1 "
        f"run random value 0..2 {NAMESPACE}:corridor_type2_cobweb_count",
    ]
    for count in (1, 2):
        options = combinations[count]
        commands.append(
            f"execute if data storage {storage} {{cobweb_count:{count}}} "
            f"run execute store result storage {storage} cobweb_pick int 1 "
            f"run random value 1..{len(options)} "
            f"{NAMESPACE}:corridor_type2_cobweb_pick"
        )
        for pick_index, picks in enumerate(options, start=1):
            for cmd in place(picks):
                commands.append(
                    f"execute if data storage {storage} "
                    f"{{cobweb_count:{count},cobweb_pick:{pick_index}}} run {cmd}"
                )
    return commands


def corridor_type2_lantern_commands(
    rng: random.Random | None = None,
    face: str = "east",
    origin: tuple[int, int] = (0, 0),
) -> list[str]:
    """Вешает фонарь по середине потолка с вероятностью 0.5."""
    storage = f"{NAMESPACE}:{CORRIDOR2_FUNCTION_NAME}"
    pos = rel(face, 3, 3, 0, origin)
    lantern = (
        f"setblock {pos} "
        "minecraft:lantern[hanging=true,waterlogged=false]"
    )
    commands = ["# Фонарь по середине потолка (вероятность 0.5)"]
    if rng is not None:
        if rng.random() < 0.5:
            commands.append(lantern)
        else:
            commands.append("# (seed: фонарь не ставится)")
        return commands
    commands += [
        f"execute store result storage {storage} lantern int 1 "
        f"run random value 1..2 {NAMESPACE}:corridor_type2_lantern",
        "# Вероятность 0.5: фонарь ставится при lantern = 1",
        f"execute if data storage {storage} {{lantern:1}} run {lantern}",
    ]
    return commands


def generate_corridor_type3_commands(
    seed: int | None = None, face: str = "east"
) -> list[str]:
    """Возвращает строки функции minotaurus:corridor_type3.

    Коридор как типа 1, но с дверью посередине одной из длинных стен
    (левой или правой). Длина внутри и сторона двери выбираются случайно:
    с seed — детерминированно при сборке датапака, без seed — в игре
    командами random value.
    """
    rng = random.Random(seed) if seed is not None else None
    commands = [
        f"# Коридор типа 3 {NAMESPACE}:{CORRIDOR3_FUNCTION_NAME}, "
        f"версия генератора {VERSION}",
        f"# Face: {face}",
    ]
    if seed is not None:
        commands.append(f"# Seed: {seed}")
        length = rng.randint(CORRIDOR_MIN_LENGTH, CORRIDOR_MAX_LENGTH)
        door_side = rng.choice(CORRIDOR3_DOOR_SIDES)
        commands.append(
            f"# Длина внутри: {length}, дверь: {door_side}"
        )
        commands += corridor_structure_commands(
            face, length, door_side=door_side
        )
        commands += corridor_cobweb_commands(
            face,
            length,
            rng,
            storage_name=CORRIDOR3_FUNCTION_NAME,
            random_prefix="corridor_type3",
        )
        return commands
    storage = f"{NAMESPACE}:{CORRIDOR3_FUNCTION_NAME}"
    commands += [
        f"# Случайная длина внутри {CORRIDOR_MIN_LENGTH}..{CORRIDOR_MAX_LENGTH} "
        "и сторона двери",
        f"execute store result storage {storage} length int 1 "
        f"run random value {CORRIDOR_MIN_LENGTH}..{CORRIDOR_MAX_LENGTH} "
        f"{NAMESPACE}:corridor_type3_length",
        f"execute store result storage {storage} door_side int 1 "
        f"run random value 1..{len(CORRIDOR3_DOOR_SIDES)} "
        f"{NAMESPACE}:corridor_type3_door_side",
    ]
    for length in range(CORRIDOR_MIN_LENGTH, CORRIDOR_MAX_LENGTH + 1):
        for side_index, door_side in enumerate(CORRIDOR3_DOOR_SIDES, start=1):
            condition = f"{{length:{length},door_side:{side_index}}}"
            commands.append(f"# Длина {length}, дверь: {door_side}")
            for cmd in corridor_structure_commands(
                face, length, door_side=door_side
            ):
                if not cmd.startswith("#"):
                    commands.append(
                        f"execute if data storage {storage} {condition} run {cmd}"
                    )
            for cmd in corridor_cobweb_commands(
                face,
                length,
                None,
                storage_name=CORRIDOR3_FUNCTION_NAME,
                random_prefix="corridor_type3",
            ):
                if not cmd.startswith("#"):
                    commands.append(
                        f"execute if data storage {storage} {condition} run {cmd}"
                    )
    return commands


def generate_corridor_type4_commands(
    seed: int | None = None, face: str = "east"
) -> list[str]:
    """Возвращает строки функции minotaurus:corridor_type4.

    Ширина внутри 5 блоков, длина 6, 8 или 10 блоков. На одной из длинных
    стен — двойная дверь, в углах свисают фонари, на стене напротив двери —
    картины на высоте 2 (высотой 1 или 2 блока, не ближе 1 блока к углу и
    с 2 блоками между картинами). С seed длина, сторона двери и картины
    выбираются детерминированно при сборке датапака; без seed длина и
    сторона двери — случайно в игре, картины — при сборке датапака.
    """
    rng = random.Random(seed) if seed is not None else random.Random()
    commands = [
        f"# Коридор типа 4 {NAMESPACE}:{CORRIDOR4_FUNCTION_NAME}, "
        f"версия генератора {VERSION}",
        f"# Face: {face}",
    ]
    if seed is not None:
        commands.append(f"# Seed: {seed}")
        length = rng.choice(CORRIDOR4_LENGTHS)
        door_side = rng.choice(CORRIDOR4_DOOR_SIDES)
        commands.append(
            f"# Длина внутри: {length}, двойная дверь: {door_side}"
        )
        commands += corridor_type4_structure_commands(
            face, length, door_side=door_side
        )
        commands += corridor_type4_painting_commands(
            face,
            door_side,
            roll_corridor4_paintings(rng, length),
        )
        return commands
    storage = f"{NAMESPACE}:{CORRIDOR4_FUNCTION_NAME}"
    commands += [
        "# Случайная длина (6, 8 или 10) и сторона двойной двери",
        f"execute store result storage {storage} length_index int 1 "
        f"run random value 1..{len(CORRIDOR4_LENGTHS)} "
        f"{NAMESPACE}:corridor_type4_length",
        f"execute store result storage {storage} door_side int 1 "
        f"run random value 1..{len(CORRIDOR4_DOOR_SIDES)} "
        f"{NAMESPACE}:corridor_type4_door_side",
    ]
    for length_index, length in enumerate(CORRIDOR4_LENGTHS, start=1):
        for side_index, door_side in enumerate(
            CORRIDOR4_DOOR_SIDES, start=1
        ):
            condition = f"{{length_index:{length_index},door_side:{side_index}}}"
            commands.append(f"# Длина {length}, двойная дверь: {door_side}")
            body = corridor_type4_structure_commands(
                face, length, door_side=door_side
            ) + corridor_type4_painting_commands(
                face,
                door_side,
                roll_corridor4_paintings(rng, length),
            )
            for cmd in body:
                if not cmd.startswith("#"):
                    commands.append(
                        f"execute if data storage {storage} {condition} run {cmd}"
                    )
    return commands


def generate_corridor_type2_commands(
    seed: int | None = None, face: str = "east"
) -> list[str]:
    """Возвращает строки функции minotaurus:corridor_type2."""
    rng = random.Random(seed) if seed is not None else None
    commands = [
        f"# Коридор типа 2 {NAMESPACE}:{CORRIDOR2_FUNCTION_NAME}, "
        f"версия генератора {VERSION}",
        f"# Face: {face}",
    ]
    if seed is not None:
        commands.append(f"# Seed: {seed}")
    commands += corridor_type2_structure_commands(face)
    commands += corridor_type2_cobweb_commands(rng, face)
    commands += corridor_type2_lantern_commands(rng, face)
    return commands


def library_r_extents(width: int) -> tuple[int, int]:
    """Границы интерьера библиотеки по оси right (дверь — в клетке right=0)."""
    rmin = -(width // 2)
    return rmin, rmin + width - 1


def library_center(length: int, width: int) -> tuple[int, int]:
    """Центральная клетка интерьера библиотеки (forward, right)."""
    rmin, _ = library_r_extents(width)
    return 2 + (length - 1) // 2, rmin + (width - 1) // 2


def _library_shelf_facing(
    face: str, f: int, r: int, length: int, width: int
) -> str:
    """Направление лицевой стороны шкафа/резной полки к центру комнаты."""
    rmin, rmax = library_r_extents(width)
    outer_far = length + 2
    if f == 2:
        return face
    if f == outer_far - 1:
        return OPPOSITE_DIRECTIONS[face]
    if r == rmin:
        return RIGHT_DIRECTIONS[face]
    return LEFT_DIRECTIONS[face]


def _library_direction_to_center(
    face: str, f: int, r: int, length: int, width: int
) -> str:
    """Направление от клетки (f, r) к центру комнаты."""
    center_f, center_r = library_center(length, width)
    df = center_f - f
    dr = center_r - r
    if abs(df) >= abs(dr) and df != 0:
        return face if df > 0 else OPPOSITE_DIRECTIONS[face]
    if dr > 0:
        return RIGHT_DIRECTIONS[face]
    return LEFT_DIRECTIONS[face]


def chiseled_bookshelf_nbt(slots: list[int]) -> str:
    """SNBT резной полки с книгами зачарования в указанных слотах 0–5."""
    items = ",".join(
        f'{{id:"minecraft:enchanted_book",count:1,Slot:{slot}b}}'
        for slot in slots
    )
    return f"{{Items:[{items}]}}"


def chiseled_bookshelf_states(slots: list[int]) -> str:
    """Свойства блока резной полки: занятые слоты slot_N_occupied=true.

    Без этих свойств полка отображается пустой: видимость книг в модели
    определяется состояниями блока, а не только содержимым инвентаря.
    """
    states = [f"slot_{slot}_occupied=true" for slot in sorted(slots)]
    return ",".join(states)


def roll_library_layout(
    rng: random.Random, width: int, length: int
) -> dict:
    """Планирует внутреннее оформление библиотеки (относительные клетки)."""
    rmin, rmax = library_r_extents(width)
    outer_far = length + 2
    center_f, center_r = library_center(length, width)
    center = (center_f, center_r)

    # Окна из решёток: 0–3, по одному в центре стены (кроме стены с дверью).
    window_count = rng.randint(0, 3)
    windows = rng.sample(["far", "left", "right"], window_count)

    # Книжные шкафы вдоль всех стен до потолка; не загораживают дверь и окна.
    skip_front = {(2, 0)}
    if "far" in windows:
        skip_front.add((outer_far - 1, 0))
    if "left" in windows:
        skip_front.add((center_f, rmin))
    if "right" in windows:
        skip_front.add((center_f, rmax))
    shelf_cells: list[tuple[int, int]] = []
    for f in range(2, outer_far):
        for r in range(rmin, rmax + 1):
            if f in (2, outer_far - 1) or r in (rmin, rmax):
                if (f, r) not in skip_front:
                    shelf_cells.append((f, r))
    shelf_set = set(shelf_cells)

    # Паутина в верхних углах между шкафами: 0–5 штук.
    corners = [
        (2, rmin),
        (2, rmax),
        (outer_far - 1, rmin),
        (outer_far - 1, rmax),
    ]
    cobweb_candidates = [
        (f, y, r) for y in (3, 2) for f, r in corners
    ]
    cobweb_count = rng.randint(0, 5)
    cobwebs = sorted(rng.sample(cobweb_candidates, cobweb_count))
    cobweb_cells = {(f, y, r) for f, y, r in cobwebs}

    # Резные полки среди книжных шкафов: минимум 1 на комнату.
    # Угловые шкафы исключаем: их лицевую сторону заслоняют соседние шкафы.
    corner_cells = {(f, r) for f, r in corners}
    all_shelf_blocks = [
        (f, r, y)
        for f, r in shelf_cells
        if (f, r) not in corner_cells
        for y in range(4)
        if (f, y, r) not in cobweb_cells
    ]
    max_chiseled = max(1, min(6, len(all_shelf_blocks) // 12))
    chiseled_count = rng.randint(1, max_chiseled)
    chiseled_cells = sorted(rng.sample(all_shelf_blocks, chiseled_count))
    chiseled = []
    for f, r, y in chiseled_cells:
        book_count = rng.randint(1, 5)
        slots = sorted(rng.sample(range(6), book_count))
        chiseled.append({"f": f, "r": r, "y": y, "slots": slots})

    # Кандидаты на полу: не шкафы, не перед дверью и не центр.
    floor_cells = [
        (f, r)
        for f in range(2, outer_far)
        for r in range(rmin, rmax + 1)
        if (f, r) not in shelf_set
        and (f, r) != (2, 0)
        and (f, r) != center
    ]

    def distance_to_shelf(cell: tuple[int, int]) -> int:
        f, r = cell
        return min(abs(f - sf) + abs(r - sr) for sf, sr in shelf_set)

    def near_first(cells: list[tuple[int, int]]) -> list[tuple[int, int]]:
        shuffled = list(cells)
        rng.shuffle(shuffled)
        return sorted(shuffled, key=distance_to_shelf)

    adjacent = [
        (f, r)
        for f, r in floor_cells
        if any(
            (f + df, r + dr) in shelf_set
            for df, dr in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )
    ]
    # Кафедры (лектерны): 1–3 около шкафов.
    lectern_candidates = near_first(adjacent or floor_cells)
    max_lecterns = min(3, len(lectern_candidates))
    lectern_count = rng.randint(1, max_lecterns)
    lecterns = lectern_candidates[:lectern_count]
    lectern_set = set(lecterns)

    # Свечи: 0–5 на полу ближе к шкафам, свободные от кафедр.
    candle_candidates = near_first(
        [cell for cell in floor_cells if cell not in lectern_set]
    )
    candle_count = rng.randint(0, min(5, len(candle_candidates)))
    candles = []
    if candle_count:
        candle_types = rng.sample(CANDLE_TYPES, candle_count)
        for (f, r), candle_type in zip(
            candle_candidates[:candle_count], candle_types
        ):
            candles.append(
                {
                    "f": f,
                    "r": r,
                    "type": candle_type,
                    "count": rng.randint(1, 4),
                }
            )

    return {
        "width": width,
        "length": length,
        "windows": windows,
        "shelf_cells": shelf_cells,
        "chiseled": chiseled,
        "enchanting_table": rng.random() < 0.5,
        "lecterns": lecterns,
        "candles": candles,
        "cobwebs": cobwebs,
    }


def library_structure_commands(
    face: str,
    origin: tuple[int, int],
    layout: dict,
) -> list[str]:
    """Строит библиотеку по готовому плану layout в направлении face."""
    width = layout["width"]
    length = layout["length"]
    rmin, rmax = library_r_extents(width)
    rw_min, rw_max = rmin - 1, rmax + 1
    outer_far = length + 2
    center_f, center_r = library_center(length, width)
    door_facing = rotate_facing(face, "east")
    p = lambda f, u, r: rel(face, f, u, r, origin)  # noqa: E731

    commands = [
        f"# Библиотека в направлении {face}: интерьер {width}x{length}, высота 4",
        "# Подпол, основание, стены (каменный кирпич), деревянный пол, потолок",
        f"fill {p(1, -2, rw_min)} {p(outer_far, -2, rw_max)} minecraft:stone_bricks",
        f"fill {p(1, -1, rw_min)} {p(outer_far, -1, rw_max)} minecraft:stone_bricks",
        f"fill {p(2, -1, rmin)} {p(outer_far - 1, -1, rmax)} minecraft:oak_planks",
        f"fill {p(1, 0, rw_min)} {p(outer_far, 3, rw_max)} minecraft:stone_bricks",
        f"fill {p(2, 0, rmin)} {p(outer_far - 1, 3, rmax)} minecraft:air",
        f"fill {p(1, 4, rw_min)} {p(outer_far, 4, rw_max)} minecraft:stone_bricks",
        "# Дверь посередине ближней стены (единственный вход)",
        f"setblock {p(1, 0, 0)} minecraft:oak_door[half=lower,facing={door_facing},hinge=left,open=false,powered=false]",
        f"setblock {p(1, 1, 0)} minecraft:oak_door[half=upper,facing={door_facing},hinge=left,open=false,powered=false]",
    ]

    # Окна из решёток в центре выбранных стен.
    windows = set(layout["windows"])
    window_cells: list[tuple[int, int]] = []
    if "far" in windows:
        window_cells.append((outer_far, 0))
    if "left" in windows:
        window_cells.append((center_f, rw_min))
    if "right" in windows:
        window_cells.append((center_f, rw_max))
    if window_cells:
        commands.append("# Окна из решёток (1x2 в центре стен)")
        for f, r in window_cells:
            commands.append(
                f"setblock {p(f, 1, r)} minecraft:iron_bars[waterlogged=false]"
            )
            commands.append(
                f"setblock {p(f, 2, r)} minecraft:iron_bars[waterlogged=false]"
            )

    # Книжные шкафы до потолка вдоль стен.
    commands.append("# Книжные шкафы вдоль стен до потолка")
    for f, r in layout["shelf_cells"]:
        commands.append(
            f"fill {p(f, 0, r)} {p(f, 3, r)} minecraft:bookshelf"
        )
    # Резные полки с книгами зачарования.
    if layout["chiseled"]:
        commands.append("# Резные полки с книгами зачарования")
        for shelf in layout["chiseled"]:
            f, r, y = shelf["f"], shelf["r"], shelf["y"]
            facing = _library_shelf_facing(face, f, r, length, width)
            nbt = chiseled_bookshelf_nbt(shelf["slots"])
            states = chiseled_bookshelf_states(shelf["slots"])
            commands.append(
                f"setblock {p(f, y, r)} "
                f"minecraft:chiseled_bookshelf[facing={facing},{states}]{nbt}"
            )
    # Стол зачарования в центре (может отсутствовать).
    if layout["enchanting_table"]:
        commands.append("# Стол зачарования в центре комнаты")
        commands.append(
            f"setblock {p(center_f, 0, center_r)} minecraft:enchanting_table"
        )
    # Кафедры около шкафов.
    if layout["lecterns"]:
        commands.append("# Кафедры около книжных шкафов")
        for f, r in layout["lecterns"]:
            facing = _library_direction_to_center(
                face, f, r, length, width
            )
            commands.append(
                f"setblock {p(f, 0, r)} "
                f"minecraft:lectern[facing={facing},has_book=false,powered=false]"
            )
    # Свечи на полу около шкафов.
    if layout["candles"]:
        commands.append("# Свечи на полу около книжных шкафов")
        for candle in layout["candles"]:
            commands.append(
                f"setblock {p(candle['f'], 0, candle['r'])} "
                f"minecraft:{candle['type']}"
                f"[candles={candle['count']},lit=true]"
            )
    # Фонарь по середине потолка.
    commands.append("# Фонарь по середине потолка")
    commands.append(
        f"setblock {p(center_f, 3, center_r)} "
        "minecraft:lantern[hanging=true,waterlogged=false]"
    )
    # Паутина в верхних углах между шкафами.
    if layout["cobwebs"]:
        commands.append("# Паутина в верхних углах между шкафами")
        for f, y, r in layout["cobwebs"]:
            commands.append(f"setblock {p(f, y, r)} minecraft:cobweb")
    return commands


def generate_library_commands(
    seed: int | None = None,
    face: str = "east",
    stats: dict | None = None,
) -> list[str]:
    """Возвращает строки функции minotaurus:library."""
    rng = random.Random(seed) if seed is not None else random.Random()
    width = rng.randint(LIBRARY_MIN_SIZE, LIBRARY_MAX_SIZE)
    length = rng.randint(LIBRARY_MIN_SIZE, LIBRARY_MAX_SIZE)
    layout = roll_library_layout(rng, width, length)
    _record_library_stats(stats, LIBRARY_FUNCTION_NAME, layout)
    commands = [
        f"# Библиотека {NAMESPACE}:{LIBRARY_FUNCTION_NAME}, "
        f"версия генератора {VERSION}",
        f"# Face: {face}",
        f"# Размер интерьера: {width}x{length}x4",
    ]
    if seed is not None:
        commands.append(f"# Seed: {seed}")
    commands += library_structure_commands(face, (0, 0), layout)
    return commands


def living_room_r_extents(width: int) -> tuple[int, int]:
    """Границы интерьера гостиной по оси right (двойная дверь — у right=0)."""
    rmin = -(width // 2)
    return rmin, rmin + width - 1


def living_room_center(length: int, width: int) -> tuple[int, int]:
    """Центральная клетка гостиной (forward, right)."""
    rmin, _ = living_room_r_extents(width)
    return (length + 3) // 2, rmin + (width - 1) // 2


def living_room_wall_centers(
    length: int, width: int
) -> dict[str, list[tuple[int, int]]]:
    """Две центральные клетки каждой стены дальше входной (far/left/right).

    Возвращает клетки (forward, right) на плоскости стены.
    """
    rmin, rmax = living_room_r_extents(width)
    rw_min, rw_max = rmin - 1, rmax + 1
    outer_far = length + 2
    r_a = rmin + width // 2 - 1
    f_a = 1 + length // 2
    return {
        "far": [(outer_far, r_a), (outer_far, r_a + 1)],
        "left": [(f_a, rw_min), (f_a + 1, rw_min)],
        "right": [(f_a, rw_max), (f_a + 1, rw_max)],
    }


def double_door_hinges(
    door_facing: str, tangent_dir: str
) -> tuple[str, str]:
    """Петли двух створок двойной двери для клеток вдоль tangent_dir.

    Петли разносятся к внешним краям двойной двери: первая створка
    (в начале направления tangent_dir) получает свою петлю, вторая — свою.
    """
    if tangent_dir == LEFT_DIRECTIONS[door_facing]:
        return "right", "left"
    return "left", "right"


def living_room_wall_facing(face: str, wall: str) -> str:
    """Направление лицевой стороны украшения стены внутрь комнаты."""
    if wall == "near":
        return face
    if wall == "far":
        return OPPOSITE_DIRECTIONS[face]
    if wall == "left":
        return RIGHT_DIRECTIONS[face]
    return LEFT_DIRECTIONS[face]


def roll_living_room_layout(
    rng: random.Random,
    width: int,
    length: int,
    flag_color: str | None = None,
) -> dict:
    """Планирует окна, дверь, свечи, горшки, рамки, флаги и картины."""
    if flag_color is None:
        flag_color = rng.choice(BANNER_COLORS)
    window_count = rng.choice((2, 3))
    walls = rng.sample(list(LIVING_ROOM_WALLS), window_count)
    extra_door = None
    if rng.random() < LIVING_ROOM_EXTRA_DOOR_CHANCE:
        extra_door = rng.choice(walls)
        walls.remove(extra_door)

    # Свечи обычного цвета: 0–2 штуки, по 1–4 в блоке, на двух
    # центральных еловых досках стола.
    cf, cr = living_room_center(length, width)
    plank_cells = [(cf, cr), (cf + 1, cr)]
    candle_count = rng.randint(0, 2)
    if candle_count == 0:
        chosen_cells: list[tuple[int, int]] = []
    elif candle_count == 1:
        chosen_cells = [rng.choice(plank_cells)]
    else:
        chosen_cells = plank_cells
    candles = [
        {"f": f, "r": r, "count": rng.randint(1, 4)}
        for f, r in chosen_cells
    ]

    # Рамки с едой лежат на столе напротив стульев: по одной клетке
    # стола перед каждым из 8 стульев.
    candle_cells = set(chosen_cells)
    chair_opposite_cells = [
        (cf - 2, cr - 1),
        (cf, cr - 1),
        (cf + 2, cr - 1),
        (cf - 2, cr + 1),
        (cf, cr + 1),
        (cf + 2, cr + 1),
        (cf - 2, cr),
        (cf + 2, cr),
    ]
    frame_candidates = [
        cell for cell in chair_opposite_cells if cell not in candle_cells
    ]
    rng.shuffle(frame_candidates)
    table_frame_count = rng.randint(
        LIVING_ROOM_TABLE_FOOD_FRAME_MIN, LIVING_ROOM_TABLE_FOOD_FRAME_MAX
    )
    table_food_frames = [
        {"f": f, "r": r, "item": rng.choice(LIVING_ROOM_TABLE_FOODS)}
        for f, r in frame_candidates[:table_frame_count]
    ]

    # Горшки без цветов на оставшихся свободных клетках стола.
    used_cells = candle_cells | {
        (frame["f"], frame["r"]) for frame in table_food_frames
    }
    table_cells = [
        (f, r)
        for f in range(cf - 2, cf + 3)
        for r in range(cr - 1, cr + 2)
        if (f, r) not in used_cells
    ]
    rng.shuffle(table_cells)
    pot_count = rng.randint(
        LIVING_ROOM_TABLE_POT_MIN, LIVING_ROOM_TABLE_POT_MAX
    )
    table_pots = [
        {"f": f, "r": r} for f, r in table_cells[:pot_count]
    ]

    # Флаги у окон: на стене с окном по 2 флага на расстоянии
    # LIVING_ROOM_BANNER_WINDOW_GAP блоков от окна.
    rmin, rmax = living_room_r_extents(width)
    rw_min, rw_max = rmin - 1, rmax + 1
    outer_far = length + 2
    r_a = rmin + width // 2 - 1
    f_a = 1 + length // 2
    gap = LIVING_ROOM_BANNER_WINDOW_GAP
    banners: list[dict] = []
    for wall in walls:
        if wall == "far":
            for r in (r_a - 1 - gap, r_a + 2 + gap):
                banners.append(
                    {"wall": wall, "f": outer_far - 1, "r": r}
                )
        elif wall == "left":
            for f in (f_a - 1 - gap, f_a + 2 + gap):
                banners.append({"wall": wall, "f": f, "r": rmin})
        else:
            for f in (f_a - 1 - gap, f_a + 2 + gap):
                banners.append({"wall": wall, "f": f, "r": rmax})

    # На стенах без окон и дверей — по большой картине по центру стены.
    plain_walls = [
        wall
        for wall in LIVING_ROOM_WALLS
        if wall not in walls and wall != extra_door
    ]
    paintings: list[dict] = []
    for wall in plain_walls:
        variant, pw, ph = rng.choice(BIG_PAINTINGS)
        bottom = (LIVING_ROOM_HEIGHT - ph) // 2 + 1
        anchor_y = bottom + (ph - 1) // 2
        if wall == "far":
            paintings.append(
                {
                    "wall": wall,
                    "f": outer_far - 1,
                    "r": r_a,
                    "y": anchor_y,
                    "variant": variant,
                    "width": pw,
                    "height": ph,
                }
            )
        elif wall == "left":
            paintings.append(
                {
                    "wall": wall,
                    "f": f_a,
                    "r": rmin,
                    "y": anchor_y,
                    "variant": variant,
                    "width": pw,
                    "height": ph,
                }
            )
        else:
            # Для правой стены ширина картины (чётная/нечётная)
            # отсчитывается в направлении CCW от facing = -forward,
            # поэтому якорь — вторая из двух центральных клеток.
            paintings.append(
                {
                    "wall": wall,
                    "f": f_a + 1,
                    "r": rmax,
                    "y": anchor_y,
                    "variant": variant,
                    "width": pw,
                    "height": ph,
                }
            )

    return {
        "width": width,
        "length": length,
        "windows": walls,
        "extra_door": extra_door,
        "flag_color": flag_color,
        "candles": candles,
        "table_pots": table_pots,
        "table_food_frames": table_food_frames,
        "banners": banners,
        "paintings": paintings,
    }


def living_room_structure_commands(
    face: str,
    origin: tuple[int, int],
    layout: dict,
    entity_tag: str | None = None,
) -> list[str]:
    """Строит гостиную по готовому плану layout в направлении face.

    Интерьер width x length x 5: пол из дубовых досок, стены, потолок,
    основание и подпол из каменного кирпича. Двойная дверь посередине
    ближней стены; на остальных стенах окна 2x3 из решёток, а вместо
    одного окна может быть двойная дверь. По центру — стол 3x5 из
    перевёрнутых еловых ступеней, повёрнутых навстречу друг другу, с
    двумя еловыми досками посередине; над столом на цепях висят 2 фонаря.
    На стенах с окнами — по 2 флага в 1 блоке от окна (цвет флага
    один на весь лабиринт), на стенах без окон и дверей — большие
    картины. На столе — 2–5 пустых горшков, лежащие напротив стульев
    рамки с едой и свечи; вокруг стола — 8 стульев из тёмных дубовых
    ступеней с зелёной подушкой.
    """
    width = layout["width"]
    length = layout["length"]
    rmin, rmax = living_room_r_extents(width)
    rw_min, rw_max = rmin - 1, rmax + 1
    outer_far = length + 2
    center_f, center_r = living_room_center(length, width)
    wall_centers = living_room_wall_centers(length, width)
    p = lambda f, u, r: rel(face, f, u, r, origin)  # noqa: E731

    commands = [
        f"# Гостиная в направлении {face}: "
        f"интерьер {width}x{length}x{LIVING_ROOM_HEIGHT}",
        "# Подпол, основание, стены (каменный кирпич), деревянный пол, потолок",
        f"fill {p(1, -2, rw_min)} {p(outer_far, -2, rw_max)} minecraft:stone_bricks",
        f"fill {p(1, -1, rw_min)} {p(outer_far, -1, rw_max)} minecraft:stone_bricks",
        f"fill {p(2, -1, rmin)} {p(outer_far - 1, -1, rmax)} minecraft:oak_planks",
        f"fill {p(1, 0, rw_min)} {p(outer_far, LIVING_ROOM_HEIGHT - 1, rw_max)} "
        "minecraft:stone_bricks",
        f"fill {p(2, 0, rmin)} {p(outer_far - 1, LIVING_ROOM_HEIGHT - 1, rmax)} "
        "minecraft:air",
        f"fill {p(1, LIVING_ROOM_HEIGHT, rw_min)} "
        f"{p(outer_far, LIVING_ROOM_HEIGHT, rw_max)} minecraft:stone_bricks",
    ]

    def add_double_door(wall: str, label: str) -> None:
        if wall == "near":
            cells = [(1, -1), (1, 0)]
            door_facing = face
            tangent = RIGHT_DIRECTIONS[face]
        elif wall == "far":
            cells = wall_centers["far"]
            door_facing = OPPOSITE_DIRECTIONS[face]
            tangent = RIGHT_DIRECTIONS[face]
        elif wall == "left":
            cells = wall_centers["left"]
            door_facing = RIGHT_DIRECTIONS[face]
            tangent = face
        else:
            cells = wall_centers["right"]
            door_facing = LEFT_DIRECTIONS[face]
            tangent = face
        hinge1, hinge2 = double_door_hinges(door_facing, tangent)
        commands.append(f"# Двойная дверь посередине {label} стены")
        for (f, r), hinge in zip(cells, (hinge1, hinge2)):
            commands.append(
                f"setblock {p(f, 0, r)} "
                f"minecraft:oak_door[half=lower,facing={door_facing},"
                f"hinge={hinge},open=false,powered=false]"
            )
            commands.append(
                f"setblock {p(f, 1, r)} "
                f"minecraft:oak_door[half=upper,facing={door_facing},"
                f"hinge={hinge},open=false,powered=false]"
            )

    add_double_door("near", "ближней")
    wall_labels = {"far": "дальней", "left": "левой", "right": "правой"}
    if layout["extra_door"] is not None:
        add_double_door(
            layout["extra_door"], wall_labels[layout["extra_door"]]
        )

    # Окна из решёток 2x3 в центре выбранных стен.
    if layout["windows"]:
        commands.append("# Окна из решёток 2x3 по середине стен")
        for wall in layout["windows"]:
            for f, r in wall_centers[wall]:
                for y in (1, 2, 3):
                    commands.append(
                        f"setblock {p(f, y, r)} "
                        "minecraft:iron_bars[waterlogged=false]"
                    )

    # Стол 3x5 из перевёрнутых еловых ступеней, повёрнутых друг к другу.
    commands.append(
        "# Стол 3x5 из перевёрнутых еловых ступеней (по центру 2 доски)"
    )
    table_left_r = center_r - 1
    table_right_r = center_r + 1
    for f in range(center_f - 2, center_f + 3):
        commands.append(
            f"setblock {p(f, 0, table_left_r)} "
            f"minecraft:spruce_stairs[half=top,facing={RIGHT_DIRECTIONS[face]}]"
        )
        commands.append(
            f"setblock {p(f, 0, table_right_r)} "
            f"minecraft:spruce_stairs[half=top,facing={LEFT_DIRECTIONS[face]}]"
        )
    for f in (center_f - 2, center_f - 1):
        commands.append(
            f"setblock {p(f, 0, center_r)} "
            f"minecraft:spruce_stairs[half=top,facing={face}]"
        )
    commands.append(
        f"setblock {p(center_f + 2, 0, center_r)} "
        f"minecraft:spruce_stairs[half=top,facing={OPPOSITE_DIRECTIONS[face]}]"
    )
    for f in (center_f, center_f + 1):
        commands.append(
            f"setblock {p(f, 0, center_r)} minecraft:spruce_planks"
        )

    # Свечи обычного цвета на столе по центру (0–2 штуки).
    if layout["candles"]:
        commands.append("# Свечи обычного цвета на столе по центру")
        for candle in layout["candles"]:
            commands.append(
                f"setblock {p(candle['f'], 1, candle['r'])} "
                f"minecraft:candle[candles={candle['count']},lit=true]"
            )

    # Два фонаря на цепях над столом.
    commands.append("# Два фонаря на цепях над столом")
    for f in (center_f - 1, center_f + 1):
        commands.append(
            f"setblock {p(f, 4, center_r)} "
            "minecraft:iron_chain[axis=y,waterlogged=false]"
        )
        commands.append(
            f"setblock {p(f, 3, center_r)} "
            "minecraft:lantern[hanging=true,waterlogged=false]"
        )

    # Горшки без цветов на столе (2–5 штук).
    table_pots = layout.get("table_pots", [])
    if table_pots:
        commands.append("# Горшки без цветов на столе (2–5 шт.)")
        for pot in table_pots:
            commands.append(
                f"setblock {p(pot['f'], 1, pot['r'])} minecraft:flower_pot"
            )

    # Лежащие на столе рамки со случайной едой.
    table_food_frames = layout.get("table_food_frames", [])
    if table_food_frames:
        tags = f',Tags:["{entity_tag}"]' if entity_tag else ""
        commands.append("# Рамки со случайной едой лежат на столе")
        for frame in table_food_frames:
            center = rel_block_center(
                face,
                frame["f"],
                1,
                frame["r"],
                TABLE_FRAME_CENTER_OFFSET,
                origin,
            )
            commands.append(f"# Еда в рамке: {frame['item']}")
            commands.append(
                f"execute align xyz positioned {center} run "
                "summon minecraft:item_frame ~ ~ ~ "
                "{block_pos:[I;0,0,0],"
                f"Facing:{TABLE_FRAME_FACING_BYTE}b,"
                f'Item:{{id:"minecraft:{frame["item"]}",count:1}}{tags}}}'
            )

    # Восемь стульев из тёмного дуба с зелёной подушкой вокруг стола.
    commands.append(
        "# Восемь стульев из тёмных дубовых ступеней с зелёной подушкой"
    )
    tags = f',Tags:["{entity_tag}"]' if entity_tag else ""
    chair_cells = [
        # Длинные стороны стола: по 3 стула.
        *[
            (f, center_r - 2, LEFT_DIRECTIONS[face])
            for f in (center_f - 2, center_f, center_f + 2)
        ],
        *[
            (f, center_r + 2, RIGHT_DIRECTIONS[face])
            for f in (center_f - 2, center_f, center_f + 2)
        ],
        # Торцы стола: по 1 стулу.
        (center_f - 3, center_r, OPPOSITE_DIRECTIONS[face]),
        (center_f + 3, center_r, face),
    ]
    for f, r, facing in chair_cells:
        commands.append(
            f"setblock {p(f, 0, r)} "
            f"minecraft:{CHAIR_STAIRS}[half=bottom,facing={facing}]"
        )
        # Подушка — сущность minecraft:cushion, на ней можно сидеть.
        center = rel_block_center(
            face,
            f,
            0,
            r,
            CHAIR_CUSHION_CENTER_OFFSET,
            origin,
        )
        commands.append(
            f"execute align xyz positioned {center} run "
            "summon minecraft:cushion ~ ~ ~ "
            "{block_pos:[I;0,0,0],"
            f'color:"{CHAIR_CUSHION_COLOR}"{tags}}}'
        )

    # Флаги (шторы) на стенах с окнами: по 2 на расстоянии 1 блока от окна.
    banners = layout.get("banners", [])
    if banners:
        flag_color = layout["flag_color"]
        commands.append(
            "# Флаги у окон: по 2 флага на расстоянии 1 блока от окна"
        )
        for banner in banners:
            facing = living_room_wall_facing(face, banner["wall"])
            commands.append(
                f"setblock {p(banner['f'], LIVING_ROOM_BANNER_Y, banner['r'])} "
                f"minecraft:{flag_color}_wall_banner[facing={facing}]"
            )

    # Большие картины на стенах без окон.
    paintings = layout.get("paintings", [])
    if paintings:
        tags = f',Tags:["{entity_tag}"]' if entity_tag else ""
        commands.append("# Большие картины на стенах без окон")
        for painting in paintings:
            facing = living_room_wall_facing(face, painting["wall"])
            facing_byte = PAINTING_FACING_BYTE_IDS[facing]
            center = rel_block_center(
                face,
                painting["f"],
                painting["y"],
                painting["r"],
                FRAME_CENTER_OFFSETS[facing],
                origin,
            )
            commands.append(
                f"# Картина {painting['variant']} "
                f"({painting['width']}x{painting['height']})"
            )
            commands.append(
                f"execute align xyz positioned {center} run "
                "summon minecraft:painting ~ ~ ~ "
                "{block_pos:[I;0,0,0],"
                f"facing:{facing_byte}b,"
                f'variant:"minecraft:{painting["variant"]}"{tags}}}'
            )
    return commands


def generate_living_room_commands(
    seed: int | None = None,
    face: str = "east",
    flag_color: str | None = None,
) -> list[str]:
    """Возвращает строки функции minotaurus:living_room."""
    rng = random.Random(seed) if seed is not None else random.Random()
    width = rng.choice(LIVING_ROOM_SIZES)
    length = rng.choice(LIVING_ROOM_SIZES)
    if flag_color is None:
        flag_color = rng.choice(BANNER_COLORS)
    layout = roll_living_room_layout(rng, width, length, flag_color)
    commands = [
        f"# Гостиная {NAMESPACE}:{LIVING_ROOM_FUNCTION_NAME}, "
        f"версия генератора {VERSION}",
        f"# Face: {face}",
        f"# Размер интерьера: {width}x{length}x{LIVING_ROOM_HEIGHT}",
    ]
    if seed is not None:
        commands.append(f"# Seed: {seed}")
    commands += living_room_structure_commands(face, (0, 0), layout)
    return commands


def _room_geometry(
    room_type: str,
    face: str,
    origin: tuple[int, int],
    length: int | None = None,
    width: int | None = None,
    door_side: str | None = None,
    living_layout: dict | None = None,
) -> dict:
    """Геометрия комнаты в мировых координатах (сетка x,z, y не учитывается).

    face — направление от ближней стены (входа) к дальней.
    door_side — для corridor_type3/4: длинная стена ("left"/"right") с дверью.
    living_layout — план гостиной (размер, окна и возможная вторая дверь).
    Возвращает словарь с дверями (клетка стены и наружное направление),
    множествами клеток стен/пола (footprint) и интерьера (interior).
    """
    if room_type in ("corridor_type3", "corridor_type4") and door_side is None:
        door_side = "right"
    if room_type in ("corridor_type1", "corridor_type3"):
        outer_far = length + 2
        rmin, rmax = -1, 1
        rw_min, rw_max = -2, 2
    elif room_type == "corridor_type4":
        outer_far = length + 2
        rmin, rmax = -2, 2
        rw_min, rw_max = -3, 3
    elif room_type == "library":
        outer_far = length + 2
        rmin, rmax = library_r_extents(width)
        rw_min, rw_max = rmin - 1, rmax + 1
    elif room_type == "living_room":
        if living_layout is not None:
            width = living_layout["width"]
            length = living_layout["length"]
        outer_far = length + 2
        rmin, rmax = living_room_r_extents(width)
        rw_min, rw_max = rmin - 1, rmax + 1
    else:
        outer_far = 5
        rmin, rmax = -1, 1
        rw_min, rw_max = -2, 2
    fx, fz = DIR_VECTORS[face]
    rx, rz = DIR_VECTORS[RIGHT_DIRECTIONS[face]]

    def cell(f: int, r: int) -> tuple[int, int]:
        return (origin[0] + f * fx + r * rx, origin[1] + f * fz + r * rz)

    near_wall_range = range(rw_min, rw_max + 1)
    near_door = {
        "cell": cell(1, 0),
        "dir": OPPOSITE_DIRECTIONS[face],
        "wall": {cell(1, r) for r in near_wall_range},
        "used": False,
        "role": None,
    }
    if room_type == "living_room":
        # Вторая створка двойной двери ближней стены.
        near_door["extra_cells"] = [cell(1, -1)]
    doors = [near_door]
    if room_type in ("corridor_type1", "corridor_type3", "corridor_type4"):
        doors.append(
            {
                "cell": cell(outer_far, 0),
                "dir": face,
                "wall": {cell(outer_far, r) for r in near_wall_range},
                "used": False,
                "role": None,
            }
        )
    if room_type in ("corridor_type3", "corridor_type4"):
        half_width = 2 if room_type == "corridor_type4" else 1
        side_r = half_width + 1 if door_side == "right" else -(half_width + 1)
        side_dir = (
            RIGHT_DIRECTIONS[face]
            if door_side == "right"
            else LEFT_DIRECTIONS[face]
        )
        side_wall = {cell(f, side_r) for f in range(1, outer_far + 1)}
        if room_type == "corridor_type4":
            door_f, door_f2 = corridor_type4_door_forwards(length)
            side_door = {
                "cell": cell(door_f, side_r),
                "dir": side_dir,
                "wall": side_wall,
                "used": False,
                "role": None,
                # Вторая створка двойной двери: пристраиваемая комната
                # закладывает её своей стеной, неиспользованная дверь — кирпичом.
                "extra_cells": [cell(door_f2, side_r)],
            }
        else:
            side_door = {
                "cell": cell(corridor_door_forward(length), side_r),
                "dir": side_dir,
                "wall": side_wall,
                "used": False,
                "role": None,
            }
        doors.append(side_door)
    elif room_type == "living_room":
        extra_wall = (
            living_layout["extra_door"] if living_layout is not None else None
        )
        if extra_wall is not None:
            wall_centers = living_room_wall_centers(length, width)
            extra_cells = wall_centers[extra_wall]
            if extra_wall == "far":
                extra_dir = face
                extra_wall_cells = {
                    cell(outer_far, r) for r in near_wall_range
                }
            elif extra_wall == "left":
                extra_dir = LEFT_DIRECTIONS[face]
                extra_wall_cells = {
                    cell(f, rw_min) for f in range(1, outer_far + 1)
                }
            else:
                extra_dir = RIGHT_DIRECTIONS[face]
                extra_wall_cells = {
                    cell(f, rw_max) for f in range(1, outer_far + 1)
                }
            doors.append(
                {
                    "cell": cell(*extra_cells[0]),
                    "dir": extra_dir,
                    "wall": extra_wall_cells,
                    "used": False,
                    "role": None,
                    "extra_cells": [cell(*extra_cells[1])],
                }
            )
    elif room_type == "corridor_type2":
        doors.append(
            {
                "cell": cell(5, 0),
                "dir": face,
                "wall": {cell(5, r) for r in range(-2, 3)},
                "used": False,
                "role": None,
            }
        )
        doors.append(
            {
                "cell": cell(3, -2),
                "dir": LEFT_DIRECTIONS[face],
                "wall": {cell(f, -2) for f in range(1, 6)},
                "used": False,
                "role": None,
            }
        )
        doors.append(
            {
                "cell": cell(3, 2),
                "dir": RIGHT_DIRECTIONS[face],
                "wall": {cell(f, 2) for f in range(1, 6)},
                "used": False,
                "role": None,
            }
        )
    footprint = {
        cell(f, r)
        for f in range(1, outer_far + 1)
        for r in range(rw_min, rw_max + 1)
    }
    interior = {
        cell(f, r)
        for f in range(2, outer_far)
        for r in range(rmin, rmax + 1)
    }
    # Клетки стен, которые нельзя перекрывать стенами других комнат:
    # окно спальни на дальней стене, центры стен библиотеки (возможные окна).
    protected: set[tuple[int, int]] = set()
    if room_type == "bedroom":
        protected.add(cell(5, 0))
    elif room_type == "library":
        center_f, _ = library_center(length, width)
        protected.update(
            {
                cell(outer_far, 0),
                cell(center_f, rw_min),
                cell(center_f, rw_max),
            }
        )
    elif room_type == "living_room" and living_layout is not None:
        wall_centers = living_room_wall_centers(length, width)
        for wall in living_layout["windows"]:
            protected.update(cell(f, r) for f, r in wall_centers[wall])
    return {
        "type": room_type,
        "face": face,
        "origin": origin,
        "length": length,
        "width": width,
        "door_side": (
            door_side
            if room_type in ("corridor_type3", "corridor_type4")
            else None
        ),
        "outer_far": outer_far,
        "doors": doors,
        "footprint": footprint,
        "interior": interior,
        "protected": protected,
    }


def _door_cells(door: dict) -> list[tuple[int, int]]:
    """Все клетки дверного проёма (две для двойной двери)."""
    return [door["cell"], *door.get("extra_cells", [])]


def _can_place_room(
    new_room: dict,
    placements: list[dict],
    parent: dict,
    shared_door: dict,
) -> bool:
    """Проверяет, что комната не конфликтует с уже поставленными."""
    shared_cells = set(_door_cells(shared_door))
    existing_door_cells: set[tuple[int, int]] = set()
    existing_footprint: set[tuple[int, int]] = set()
    for room in placements:
        existing_footprint |= room["footprint"]
        for door in room["doors"]:
            existing_door_cells.update(_door_cells(door))
    for room in placements:
        if new_room["interior"] & room["footprint"]:
            return False
        if new_room["footprint"] & room["interior"]:
            return False
        overlap = new_room["footprint"] & room["footprint"]
        if room is parent:
            # Допустимо совпадение стен, но не защищённых клеток (окно).
            if overlap & room["protected"] - shared_door["wall"]:
                return False
        else:
            # Стены соседних комнат могут совпадать (общие углы/стены),
            # но не перекрывать окна и другие защищённые клетки.
            if overlap & room["protected"]:
                return False
    # Новые стены не должны закрывать чужие дверные проёмы (кроме общего).
    for door_cell in existing_door_cells:
        if door_cell not in shared_cells and door_cell in new_room["footprint"]:
            return False
    # Новые проёмы (кроме общего) не должны упираться в чужие блоки.
    for door in new_room["doors"]:
        for door_cell in _door_cells(door):
            if (
                door_cell not in shared_cells
                and door_cell in existing_footprint
            ):
                return False
    # Окно новой спальни не должно оказаться в стене другой комнаты.
    if new_room["protected"] & existing_footprint:
        return False
    return True


def _attach_candidate(
    parent: dict,
    door_index: int,
    room_type: str,
    length: int | None,
    placements: list[dict],
    width: int | None = None,
    door_side: str | None = None,
    living_layout: dict | None = None,
) -> dict | None:
    """Пытается построить комнату снаружи от двери parent[door_index]."""
    door = parent["doors"][door_index]
    outward = door["dir"]
    parent_cells = _door_cells(door)
    # Локальные клетки входа новой комнаты относительно её origin.
    local_cells = (
        [(1, -1), (1, 0)] if room_type == "living_room" else [(1, 0)]
    )
    fx, fz = DIR_VECTORS[outward]
    rx, rz = DIR_VECTORS[RIGHT_DIRECTIONS[outward]]
    origin_x = (
        sum(c[0] for c in parent_cells) / len(parent_cells)
        - sum(f * fx + r * rx for f, r in local_cells) / len(local_cells)
    )
    origin_z = (
        sum(c[1] for c in parent_cells) / len(parent_cells)
        - sum(f * fz + r * rz for f, r in local_cells) / len(local_cells)
    )
    origin = (round(origin_x), round(origin_z))
    new_room = _room_geometry(
        room_type,
        outward,
        origin,
        length,
        width,
        door_side,
        living_layout=living_layout,
    )
    if set(_door_cells(new_room["doors"][0])) != set(parent_cells):
        return None
    if not _can_place_room(new_room, placements, parent, door):
        return None
    return new_room


def _commit_room(
    placements: list[dict],
    parent_index: int,
    door_index: int,
    new_room: dict,
) -> int:
    """Фиксирует комнату и соединение с родительской дверью."""
    placements[parent_index]["doors"][door_index]["used"] = True
    new_room["doors"][0]["used"] = True
    placements.append(new_room)
    return len(placements) - 1


def _try_plan_maze(
    rooms_count: int,
    face: str,
    rng: random.Random,
    flag_color: str | None = None,
) -> list[dict] | None:
    """Одна попытка сгенерировать связный лабиринт.

    rooms_count — число случайных комнат между входным и выходным
    коридорами типа 1 (они добавляются всегда сверх этого числа).
    Каждый тип комнаты среди случайных встречается хотя бы раз.
    """
    middle_types = list(MAZE_ROOM_TYPES)
    for _ in range(rooms_count - len(MAZE_ROOM_TYPES)):
        middle_types.append(rng.choice(MAZE_ROOM_TYPES))

    def dead_end_count() -> int:
        return sum(
            middle_types.count(t) for t in MAZE_DEAD_END_TYPES
        )

    # У спальни и библиотеки один вход (тупик), поэтому они вешаются
    # только на боковые двери коридора типа 2 (2 штуки) и коридора типа 3
    # (1 штука). Двойная дверь коридора типа 4 соединяется только с
    # помещениями с двойными дверьми (гостиная).
    while dead_end_count() > (
        2 * middle_types.count("corridor_type2")
        + middle_types.count("corridor_type3")
    ):
        idx = next(
            i
            for i, t in enumerate(middle_types)
            if t in MAZE_DEAD_END_TYPES and middle_types.count(t) > 1
        )
        middle_types[idx] = "corridor_type2"
    # Каждая гостиная занимает одну двойную дверь коридора типа 4.
    while middle_types.count("living_room") > middle_types.count("corridor_type4"):
        idx = next(
            i
            for i, t in enumerate(middle_types)
            if t == "living_room" and middle_types.count(t) > 1
        )
        middle_types[idx] = "corridor_type4"
    rng.shuffle(middle_types)
    # Переставляем типы так, чтобы к моменту появления тупика уже была
    # свободная боковая дверь, а к моменту появления гостиной — свободная
    # двойная дверь коридора типа 4.
    side_avail = 0
    double_avail = 0
    i = 0
    while i < len(middle_types):
        t = middle_types[i]
        if t == "corridor_type2":
            side_avail += 2
        elif t == "corridor_type3":
            side_avail += 1
        elif t == "corridor_type4":
            double_avail += 1
        elif t in MAZE_DEAD_END_TYPES:
            if side_avail == 0:
                j = next(
                    (
                        k
                        for k in range(i + 1, len(middle_types))
                        if middle_types[k] in ("corridor_type2", "corridor_type3")
                    ),
                    None,
                )
                if j is None:
                    return None
                middle_types[i], middle_types[j] = middle_types[j], middle_types[i]
                continue
            side_avail -= 1
        elif t in MAZE_DOUBLE_DOOR_ROOM_TYPES:
            if double_avail == 0:
                j = next(
                    (
                        k
                        for k in range(i + 1, len(middle_types))
                        if middle_types[k] == "corridor_type4"
                    ),
                    None,
                )
                if j is None:
                    return None
                middle_types[i], middle_types[j] = middle_types[j], middle_types[i]
                continue
            double_avail -= 1
        i += 1

    start_length = rng.randint(CORRIDOR_MIN_LENGTH, CORRIDOR_MAX_LENGTH)
    start = _room_geometry("corridor_type1", face, (0, 0), start_length)
    start["doors"][0]["role"] = "entrance"
    placements: list[dict] = [start]
    main_door = (0, 1)  # дальний проём стартового коридора типа 1
    side_open: list[tuple[int, int]] = []
    double_open: list[tuple[int, int]] = []

    def place_corridor1(parent_index: int, door_index: int) -> int | None:
        lengths = list(range(CORRIDOR_MIN_LENGTH, CORRIDOR_MAX_LENGTH + 1))
        rng.shuffle(lengths)
        for length in lengths:
            candidate = _attach_candidate(
                placements[parent_index],
                door_index,
                "corridor_type1",
                length,
                placements,
            )
            if candidate is not None:
                return _commit_room(placements, parent_index, door_index, candidate)
        return None

    def place_corridor3(parent_index: int, door_index: int) -> int | None:
        lengths = list(range(CORRIDOR_MIN_LENGTH, CORRIDOR_MAX_LENGTH + 1))
        rng.shuffle(lengths)
        sides = list(CORRIDOR3_DOOR_SIDES)
        rng.shuffle(sides)
        for length in lengths:
            for door_side in sides:
                candidate = _attach_candidate(
                    placements[parent_index],
                    door_index,
                    "corridor_type3",
                    length,
                    placements,
                    door_side=door_side,
                )
                if candidate is not None:
                    return _commit_room(
                        placements, parent_index, door_index, candidate
                    )
        return None

    def place_corridor4(parent_index: int, door_index: int) -> int | None:
        lengths = list(CORRIDOR4_LENGTHS)
        rng.shuffle(lengths)
        sides = list(CORRIDOR4_DOOR_SIDES)
        rng.shuffle(sides)
        for length in lengths:
            for door_side in sides:
                candidate = _attach_candidate(
                    placements[parent_index],
                    door_index,
                    "corridor_type4",
                    length,
                    placements,
                    door_side=door_side,
                )
                if candidate is not None:
                    return _commit_room(
                        placements, parent_index, door_index, candidate
                    )
        return None

    def place_fixed(
        parent_index: int, door_index: int, room_type: str
    ) -> int | None:
        candidate = _attach_candidate(
            placements[parent_index], door_index, room_type, None, placements
        )
        if candidate is None:
            return None
        return _commit_room(placements, parent_index, door_index, candidate)

    def place_library(parent_index: int, door_index: int) -> int | None:
        sizes = [
            (width, length)
            for width in range(LIBRARY_MIN_SIZE, LIBRARY_MAX_SIZE + 1)
            for length in range(LIBRARY_MIN_SIZE, LIBRARY_MAX_SIZE + 1)
        ]
        rng.shuffle(sizes)
        for width, length in sizes:
            candidate = _attach_candidate(
                placements[parent_index],
                door_index,
                "library",
                length,
                placements,
                width,
            )
            if candidate is not None:
                idx = _commit_room(
                    placements, parent_index, door_index, candidate
                )
                placements[idx]["library"] = roll_library_layout(
                    rng, width, length
                )
                return idx
        return None

    def place_living_room(parent_index: int, door_index: int) -> int | None:
        sizes = [
            (width, length)
            for width in LIVING_ROOM_SIZES
            for length in LIVING_ROOM_SIZES
        ]
        rng.shuffle(sizes)
        for width, length in sizes:
            layout = roll_living_room_layout(
                rng, width, length, flag_color
            )
            candidate = _attach_candidate(
                placements[parent_index],
                door_index,
                "living_room",
                length,
                placements,
                width,
                living_layout=layout,
            )
            if candidate is not None:
                idx = _commit_room(
                    placements, parent_index, door_index, candidate
                )
                placements[idx]["living_room"] = layout
                return idx
        return None

    for room_type in middle_types:
        if room_type == "corridor_type1":
            idx = place_corridor1(*main_door)
            if idx is None:
                return None
            main_door = (idx, 1)
        elif room_type == "corridor_type3":
            idx = place_corridor3(*main_door)
            if idx is None:
                return None
            # Двери коридора типа 3: 0 — вход, 1 — дальний проём, 2 — боковая дверь.
            side_open.append((idx, 2))
            main_door = (idx, 1)
        elif room_type == "corridor_type4":
            idx = place_corridor4(*main_door)
            if idx is None:
                return None
            # Двери коридора типа 4: 0 — вход, 1 — дальний проём, 2 — двойная дверь.
            double_open.append((idx, 2))
            main_door = (idx, 1)
        elif room_type == "corridor_type2":
            idx = place_fixed(*main_door, "corridor_type2")
            if idx is None:
                return None
            # Двери коридора типа 2: 0 — вход, 1 — дальняя, 2 — левая, 3 — правая.
            exits = [1, 2, 3]
            main_exit = rng.choice(exits)
            main_door = (idx, main_exit)
            for door_idx in exits:
                if door_idx != main_exit:
                    side_open.append((idx, door_idx))
        elif room_type in MAZE_DOUBLE_DOOR_ROOM_TYPES:
            # Гостиная соединяется только с помещениями с двойными дверьми,
            # но не с другой гостиной: встаёт за двойную дверь коридора
            # типа 4. Её вторая дверь в лабиринте остаётся заложенной.
            choices = list(double_open)
            rng.shuffle(choices)
            placed = False
            for parent_index, door_index in choices:
                idx = place_living_room(parent_index, door_index)
                if idx is not None:
                    double_open.remove((parent_index, door_index))
                    placed = True
                    break
            if not placed:
                return None
        else:  # bedroom / library (тупик с одной дверью)
            choices = list(side_open)
            rng.shuffle(choices)
            placed = False
            for parent_index, door_index in choices:
                if room_type == "library":
                    idx = place_library(parent_index, door_index)
                else:
                    idx = place_fixed(parent_index, door_index, room_type)
                if idx is not None:
                    side_open.remove((parent_index, door_index))
                    placed = True
                    break
            if not placed:
                return None
    # Последняя комната лабиринта — коридор типа 1.
    end_idx = place_corridor1(*main_door)
    if end_idx is None:
        return None
    placements[end_idx]["doors"][1]["role"] = "exit"
    return placements


def _plan_maze(
    rooms_count: int,
    face: str,
    rng: random.Random,
    attempts: int = 500,
    flag_color: str | None = None,
) -> list[dict]:
    if rooms_count < MAZE_MIN_ROOMS:
        raise ValueError(
            f"Для лабиринта нужно минимум {MAZE_MIN_ROOMS} случайных комнат "
            f"(по одной каждого типа: {MAZE_ROOM_TYPES_TEXT}); "
            "входной и выходной коридоры типа 1 добавляются отдельно"
        )
    for _ in range(attempts):
        placements = _try_plan_maze(rooms_count, face, rng, flag_color)
        if placements is not None:
            return placements
    raise RuntimeError(
        f"Не удалось разместить лабиринт из {rooms_count} комнат; "
        "попробуйте другое --seed или меньшее --rooms"
    )


def _room_build_commands(
    placement: dict, rng: random.Random | None
) -> list[str]:
    """Команды постройки одной комнаты лабиринта в её координатах."""
    room_type = placement["type"]
    face = placement["face"]
    origin = placement["origin"]
    if room_type == "bedroom":
        return (
            bedroom_structure_commands(
                face, origin, placement.get("chest_loot")
            )
            + bedroom_cobweb_commands(rng, face, origin)
            + bedroom_clock_commands(rng, face, origin, MAZE_ENTITY_TAG)
            + bedroom_bed_commands(rng, face, origin)
            + bedroom_candles_commands(rng, face, origin)
            + bedroom_armor_commands(
                rng, face, origin, MAZE_ENTITY_TAG, placement.get("armor_loot")
            )
        )
    if room_type == "library":
        return library_structure_commands(
            face, origin, placement["library"]
        )
    if room_type == "living_room":
        return living_room_structure_commands(
            face, origin, placement["living_room"], MAZE_ENTITY_TAG
        )
    if room_type == "corridor_type1":
        length = placement["length"]
        return corridor_structure_commands(
            face, length, origin
        ) + corridor_cobweb_commands(face, length, rng, origin)
    if room_type == "corridor_type3":
        length = placement["length"]
        return corridor_structure_commands(
            face, length, origin, placement.get("door_side")
        ) + corridor_cobweb_commands(
            face,
            length,
            rng,
            origin,
            storage_name=CORRIDOR3_FUNCTION_NAME,
            random_prefix="corridor_type3",
        )
    if room_type == "corridor_type4":
        length = placement["length"]
        door_side = placement.get("door_side") or "right"
        layout_rng = rng if rng is not None else random.Random()
        return corridor_type4_structure_commands(
            face, length, origin, door_side
        ) + corridor_type4_painting_commands(
            face,
            door_side,
            roll_corridor4_paintings(layout_rng, length),
            origin,
            MAZE_ENTITY_TAG,
        )
    return (
        corridor_type2_structure_commands(face, origin)
        + corridor_type2_cobweb_commands(rng, face, origin)
        + corridor_type2_lantern_commands(rng, face, origin)
    )


def _cell_coord(cell: tuple[int, int]) -> str:
    return f"~{cell[0]} ~0 ~{cell[1]}"


def _plan_maze_for_build(
    seed: int | None,
    face: str,
    rooms_count: int | None,
    flag_color: str | None = None,
) -> tuple[list[dict], int]:
    """Планирует канонический лабиринт и возвращает (комнаты, число комнат)."""
    if rooms_count is None:
        rooms_count = MAZE_MIN_ROOMS
    layout_rng = random.Random(seed) if seed is not None else random.Random()
    # Цвет флагов один на весь лабиринт: из --color или случайный.
    resolved_flag_color = (
        flag_color
        if flag_color is not None
        else layout_rng.choice(BANNER_COLORS)
    )
    placements = _plan_maze(
        rooms_count, face, layout_rng, flag_color=resolved_flag_color
    )
    # Содержимое сундуков спален выбирается при сборке, поэтому оно
    # одинаково во всех вариантах по сторонам света и попадает в статистику.
    chest_rng = (
        random.Random(f"{seed}:maze_chest_loot")
        if seed is not None
        else random.Random()
    )
    armor_rng = (
        random.Random(f"{seed}:maze_armor_loot")
        if seed is not None
        else random.Random()
    )
    for placement in placements:
        if placement["type"] == "bedroom":
            placement["chest_loot"] = roll_chest_loot(chest_rng)
            placement["armor_loot"] = roll_armor_loot(armor_rng)
    return placements, rooms_count


def _rotate_cell(cell: tuple[int, int], steps: int) -> tuple[int, int]:
    """Поворачивает клетку сетки (x, z) на steps*90° по часовой стрелке."""
    x, z = cell
    steps %= 4
    if steps == 1:
        return (-z, x)
    if steps == 2:
        return (-x, -z)
    if steps == 3:
        return (z, -x)
    return (x, z)


def _rotate_direction(direction: str, steps: int) -> str:
    return DIR_ORDER[(DIR_INDEX[direction] + steps) % 4]


def _transform_placements(
    placements: list[dict],
    canonical_face: str,
    target_face: str,
    shift: tuple[int, int],
) -> list[dict]:
    """Поворачивает план от canonical_face к target_face и сдвигает клетки."""
    steps = (DIR_INDEX[target_face] - DIR_INDEX[canonical_face]) % 4

    def tr(cell: tuple[int, int]) -> tuple[int, int]:
        x, z = _rotate_cell(cell, steps)
        return (x + shift[0], z + shift[1])

    transformed = []
    for placement in placements:
        doors = [
            {
                "cell": tr(door["cell"]),
                "dir": _rotate_direction(door["dir"], steps),
                "wall": {tr(cell) for cell in door["wall"]},
                "used": door["used"],
                "role": door["role"],
                "extra_cells": [
                    tr(cell) for cell in door.get("extra_cells", [])
                ],
            }
            for door in placement["doors"]
        ]
        transformed.append(
            {
                "type": placement["type"],
                "face": _rotate_direction(placement["face"], steps),
                "origin": tr(placement["origin"]),
                "length": placement["length"],
                "width": placement.get("width"),
                "door_side": placement.get("door_side"),
                "outer_far": placement["outer_far"],
                "doors": doors,
                "footprint": {tr(cell) for cell in placement["footprint"]},
                "interior": {tr(cell) for cell in placement["interior"]},
                "protected": {tr(cell) for cell in placement["protected"]},
                "chest_loot": placement.get("chest_loot"),
                "armor_loot": placement.get("armor_loot"),
                "library": placement.get("library"),
                "living_room": placement.get("living_room"),
            }
        )
    return transformed


def _maze_room_commands(
    placements: list[dict], decor_rng: random.Random | None
) -> list[str]:
    commands: list[str] = []
    for index, placement in enumerate(placements, start=1):
        origin = placement["origin"]
        commands.append(
            f"# Комната {index}: {placement['type']} "
            f"(face {placement['face']}, origin {origin[0]},{origin[1]})"
        )
        commands += _room_build_commands(placement, decor_rng)
    # Закладываем неиспользованные проёмы, кроме входа и выхода.
    for placement in placements:
        for door in placement["doors"]:
            if door["used"] or door["role"] in ("entrance", "exit"):
                continue
            for cell in [door["cell"], *door.get("extra_cells", [])]:
                for y in (0, 1):
                    commands.append(
                        f"setblock ~{cell[0]} ~{y} ~{cell[1]} "
                        "minecraft:stone_bricks"
                    )
    return commands


def _maze_variant_commands(
    placements: list[dict],
    seed: int | None,
    target_face: str,
    rooms_count: int,
) -> list[str]:
    commands = [
        f"# Лабиринт {NAMESPACE}:{FUNCTION_NAME}_{target_face}, "
        f"версия генератора {VERSION}",
        f"# Направление: {target_face}",
        f"# Случайных комнат: {rooms_count} "
        f"(всего {rooms_count + 2}: входной и выходной коридоры типа 1)",
    ]
    if seed is not None:
        commands.append(f"# Seed: {seed}")
    decor_rng = random.Random(seed) if seed is not None else None
    commands += _maze_room_commands(placements, decor_rng)
    return commands


# Смещение по Y для привязки к блоку под ногами: на dirt_path (высота 15/16)
# ноги игрока опускаются на 1/16 блока, и без выравнивания относительные
# координаты (~) съезжали бы на блок вниз, а координаты округлялись бы вниз.
ANCHOR_Y_OFFSET = 0.5


def _anchor_prefix() -> str:
    """Привязывает выполнение к целым координатам блока под ногами игрока."""
    return f"positioned ~ ~{ANCHOR_Y_OFFSET} ~ align xyz"


def _inline_yaw_commands(variants: dict[str, list[str]]) -> list[str]:
    """Встраивает команды вариантов в одну функцию с выбором по yaw."""
    commands = ["# Выбор варианта по направлению взгляда игрока (yaw)"]
    for direction in DIR_ORDER:
        body = [
            cmd for cmd in variants[direction] if not cmd.lstrip().startswith("#")
        ]
        for yaw_range in MAZE_YAW_RANGES[direction]:
            commands.append(
                f"# Направление {direction}: y_rotation={yaw_range}"
            )
            for cmd in body:
                commands.append(
                    f"execute if entity @s[y_rotation={yaw_range}] "
                    f"{_anchor_prefix()} run {cmd}"
                )
    return commands


def _build_maze_variants(
    seed: int | None,
    canonical_face: str,
    rooms_count: int | None,
    flag_color: str | None = None,
) -> tuple[int, dict[str, list[dict]]]:
    """Строит размещения комнат для всех 4 направлений взгляда."""
    base_placements, planned_rooms = _plan_maze_for_build(
        seed, canonical_face, rooms_count, flag_color
    )
    variants: dict[str, list[dict]] = {}
    for target_face in DIR_ORDER:
        dx, dz = DIR_VECTORS[target_face][:2]
        shift = (dx * MAZE_LOOK_OFFSET, dz * MAZE_LOOK_OFFSET)
        variants[target_face] = _transform_placements(
            base_placements, canonical_face, target_face, shift
        )
    return planned_rooms, variants


def _maze_commands(
    seed: int | None,
    canonical_face: str,
    rooms_count: int | None,
    stats: dict | None = None,
    flag_color: str | None = None,
) -> tuple[list[str], int]:
    """Возвращает (команды maze.mcfunction, N)."""
    planned_rooms, variants = _build_maze_variants(
        seed, canonical_face, rooms_count, flag_color
    )
    for placement in variants[canonical_face]:
        if placement["type"] == "bedroom":
            _record_chest_stats(stats, "maze", placement["chest_loot"])
            _record_armor_stats(stats, "maze", placement["armor_loot"])
        elif placement["type"] == "library":
            _record_library_stats(stats, "maze", placement["library"])
    commands = [
        f"# Лабиринт {NAMESPACE}:{FUNCTION_NAME}, версия генератора {VERSION}",
        f"# Базовое направление (--face): {canonical_face}",
        f"# Случайных комнат: {planned_rooms} "
        f"(всего {planned_rooms + 2}: входной и выходной коридоры типа 1)",
    ]
    if seed is not None:
        commands.append(f"# Seed: {seed}")
    commands += [
        "# Тропинка под ногами игрока — якорь для повторного запуска maze/demaze",
        f"execute {_anchor_prefix()} run setblock ~ ~-1 ~ minecraft:dirt_path",
        "# Лабиринт строится сразу от якоря (dirt_path под ногами игрока)",
    ]
    variant_commands = {
        direction: _maze_variant_commands(
            variants[direction], seed, direction, planned_rooms
        )
        for direction in DIR_ORDER
    }
    commands += _inline_yaw_commands(variant_commands)
    return commands, planned_rooms


def _demaze_commands(
    seed: int | None,
    canonical_face: str,
    rooms_count: int | None,
    flag_color: str | None = None,
) -> tuple[list[str], int]:
    """Возвращает (команды demaze.mcfunction, N)."""
    planned_rooms, variants = _build_maze_variants(
        seed, canonical_face, rooms_count, flag_color
    )
    commands = [
        f"# Удаление лабиринта {NAMESPACE}:{DEMAZE_FUNCTION_NAME}, "
        f"версия генератора {VERSION}",
        f"# Базовое направление (--face): {canonical_face}",
        f"# Случайных комнат: {planned_rooms}",
    ]
    if seed is not None:
        commands.append(f"# Seed: {seed}")
    commands += [
        "# Удаляем сущности, созданные maze",
        f"kill @e[type=minecraft:item_frame,tag={MAZE_ENTITY_TAG}]",
        f"kill @e[type=minecraft:painting,tag={MAZE_ENTITY_TAG}]",
        f"kill @e[type=minecraft:armor_stand,tag={MAZE_ENTITY_TAG}]",
        f"kill @e[type=minecraft:cushion,tag={MAZE_ENTITY_TAG}]",
        "# Тропинку (dirt_path) под ногами игрока не трогаем (якорь)",
    ]
    variant_commands: dict[str, list[str]] = {}
    for direction in DIR_ORDER:
        body = ["# Очищаем объём каждой комнаты лабиринта (y=-2..4, гостиные y=5)"]
        for placement in variants[direction]:
            xs = [cell[0] for cell in placement["footprint"]]
            zs = [cell[1] for cell in placement["footprint"]]
            top_y = 5 if placement["type"] == "living_room" else 4
            body.append(
                f"fill ~{min(xs)} ~-2 ~{min(zs)} "
                f"~{max(xs)} ~{top_y} ~{max(zs)} minecraft:air"
            )
        variant_commands[direction] = body
    commands += _inline_yaw_commands(variant_commands)
    return commands, planned_rooms


def generate_maze_commands(
    seed: int | None = None,
    face: str = "east",
    rooms_count: int | None = None,
    flag_color: str | None = None,
) -> list[str]:
    """Возвращает строки корневой функции minotaurus:maze."""
    commands, _ = _maze_commands(
        seed, face, rooms_count, flag_color=flag_color
    )
    return commands


def generate_bedroom_commands(
    seed: int | None = None,
    face: str = "east",
    stats: dict | None = None,
) -> list[str]:
    """Возвращает строки функции minotaurus:bedroom.

    seed — если задан, случайные элементы (кровать, свечи, броня)
    выбираются детерминированно при сборке датапака.
    face — сторона света, в которой от игрока строится спальня.
    stats — словарь статистики генерации (сундуки спален).
    """
    rng = random.Random(seed) if seed is not None else None
    # Содержимое сундука выбирается при сборке, чтобы попасть в статистику.
    chest_rng = (
        random.Random(f"{seed}:bedroom_chest_loot")
        if seed is not None
        else random.Random()
    )
    chest_loot = roll_chest_loot(chest_rng)
    _record_chest_stats(stats, "bedroom", chest_loot)
    armor_rng = (
        random.Random(f"{seed}:bedroom_armor_loot")
        if seed is not None
        else random.Random()
    )
    armor_loot = roll_armor_loot(armor_rng)
    _record_armor_stats(stats, "bedroom", armor_loot)
    commands = [
        f"# Спальня {NAMESPACE}:{BEDROOM_FUNCTION_NAME}, "
        f"версия генератора {VERSION}",
        f"# Face: {face}",
    ]
    if seed is not None:
        commands.append(f"# Seed: {seed}")
    commands += bedroom_structure_commands(face, chest_loot=chest_loot)
    commands += bedroom_cobweb_commands(rng, face)
    commands += bedroom_clock_commands(rng, face)
    commands += bedroom_bed_commands(rng, face)
    commands += bedroom_candles_commands(rng, face)
    commands += bedroom_armor_commands(rng, face, loot=armor_loot)
    return commands


def write_datapack(
    datapack_dir: Path,
    seed: int | None = None,
    face: str = "east",
    rooms_count: int | None = None,
    stats: dict | None = None,
    flag_color: str | None = None,
) -> list[Path]:
    """Создаёт готовый к установке датапак и возвращает пути к его файлам.

    stats — необязательный словарь, в который записывается статистика
    сундуков спален по источникам (maze, bedroom).
    """
    meta_path = datapack_dir / "pack.mcmeta"
    function_dir = datapack_dir / "data" / NAMESPACE / "function"
    maze_path = function_dir / f"{FUNCTION_NAME}.mcfunction"
    demaze_path = function_dir / f"{DEMAZE_FUNCTION_NAME}.mcfunction"
    bedroom_path = function_dir / f"{BEDROOM_FUNCTION_NAME}.mcfunction"
    corridor_path = function_dir / f"{CORRIDOR_FUNCTION_NAME}.mcfunction"
    corridor2_path = function_dir / f"{CORRIDOR2_FUNCTION_NAME}.mcfunction"
    corridor3_path = function_dir / f"{CORRIDOR3_FUNCTION_NAME}.mcfunction"
    corridor4_path = function_dir / f"{CORRIDOR4_FUNCTION_NAME}.mcfunction"
    library_path = function_dir / f"{LIBRARY_FUNCTION_NAME}.mcfunction"
    living_room_path = function_dir / f"{LIVING_ROOM_FUNCTION_NAME}.mcfunction"
    function_dir.mkdir(parents=True, exist_ok=True)
    # Устаревшая вспомогательная макро-функция: удаляем, если осталась.
    (function_dir / f"{BEDROOM_FUNCTION_NAME}_clock.mcfunction").unlink(
        missing_ok=True
    )
    # Устаревшие функции по сторонам света: удаляем, если остались.
    for direction in DIR_ORDER:
        for name in (FUNCTION_NAME, DEMAZE_FUNCTION_NAME):
            (function_dir / f"{name}_{direction}.mcfunction").unlink(
                missing_ok=True
            )
    meta_path.write_text(
        pack_mcmeta(f"Minotaurus v{VERSION}"), encoding="utf-8"
    )
    maze_commands, planned_rooms = _maze_commands(
        seed, face, rooms_count, stats, flag_color
    )
    demaze_commands, _ = _demaze_commands(
        seed, face, rooms_count, flag_color
    )
    maze_path.write_text(
        "\n".join(maze_commands) + "\n", encoding="utf-8"
    )
    demaze_path.write_text(
        "\n".join(demaze_commands) + "\n", encoding="utf-8"
    )
    paths = [meta_path, maze_path, demaze_path]
    bedroom_path.write_text(
        "\n".join(generate_bedroom_commands(seed, face, stats)) + "\n",
        encoding="utf-8",
    )
    corridor_path.write_text(
        "\n".join(generate_corridor_commands(seed, face)) + "\n",
        encoding="utf-8",
    )
    corridor2_path.write_text(
        "\n".join(generate_corridor_type2_commands(seed, face)) + "\n",
        encoding="utf-8",
    )
    corridor3_path.write_text(
        "\n".join(generate_corridor_type3_commands(seed, face)) + "\n",
        encoding="utf-8",
    )
    corridor4_path.write_text(
        "\n".join(generate_corridor_type4_commands(seed, face)) + "\n",
        encoding="utf-8",
    )
    library_path.write_text(
        "\n".join(generate_library_commands(seed, face, stats)) + "\n",
        encoding="utf-8",
    )
    living_room_path.write_text(
        "\n".join(
            generate_living_room_commands(seed, face, flag_color)
        ) + "\n",
        encoding="utf-8",
    )
    paths += [
        bedroom_path,
        corridor_path,
        corridor2_path,
        corridor3_path,
        corridor4_path,
        library_path,
        living_room_path,
    ]
    return paths


def _format_items(items: dict[str, int], indent: str = "    ") -> list[str]:
    """Строки статистики: каждый предмет с количеством на отдельной строке."""
    if not items:
        return [f"{indent}пусто"]
    return [
        f"{indent}{item} x{count}"
        for item, count in sorted(items.items())
    ]


def _format_chest_stats(stats: dict) -> list[str]:
    """Строки статистики вещей в комнатах (спальни и библиотеки)."""
    lines = ["Статистика вещей в комнатах:"]
    total_chests = 0
    total_chest_items: dict[str, int] = {}
    total_stands = 0
    total_armor_items: dict[str, int] = {}
    total_libraries = 0
    total_chiseled_shelves = 0
    total_library_items: dict[str, int] = {}
    for source in ("maze", "bedroom", LIBRARY_FUNCTION_NAME):
        entry = stats.get(source)
        if not entry:
            continue
        total_chests += entry["chests"]
        for item, count in entry["chest_items"].items():
            total_chest_items[item] = total_chest_items.get(item, 0) + count
        total_stands += entry["armor_stands"]
        for item, count in entry["armor_items"].items():
            total_armor_items[item] = total_armor_items.get(item, 0) + count
        total_libraries += entry["libraries"]
        total_chiseled_shelves += entry["chiseled_shelves"]
        for item, count in entry["library_items"].items():
            total_library_items[item] = total_library_items.get(item, 0) + count
        lines.append(f"  {source}:")
        if entry["chests"] or entry["armor_stands"]:
            lines.append(f"    сундуки (шт. {entry['chests']}):")
            lines += _format_items(entry["chest_items"], "      ")
            lines.append(f"    стойки брони (шт. {entry['armor_stands']}):")
            lines += _format_items(entry["armor_items"], "      ")
        if entry["libraries"]:
            lines.append(f"    библиотеки (шт. {entry['libraries']}):")
            lines.append(
                f"      резные полки (шт. {entry['chiseled_shelves']}):"
            )
            lines += _format_items(entry["library_items"], "        ")
    lines.append(f"  Всего в сундуках спален (шт. {total_chests}):")
    lines += _format_items(total_chest_items, "    ")
    lines.append(f"  Всего на стойках брони спален (шт. {total_stands}):")
    lines += _format_items(total_armor_items, "    ")
    lines.append(
        f"  Всего в библиотеках (шт. {total_libraries}, "
        f"резных полок шт. {total_chiseled_shelves}):"
    )
    lines += _format_items(total_library_items, "    ")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Генератор датапака minotaurus для Minecraft 26.4.1"
    )
    parser.add_argument(
        "--datapack",
        type=Path,
        default=None,
        metavar="DIR",
        help="папка датапака (по умолчанию dist/minotaurus/ рядом со скриптом)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        metavar="INT",
        help=(
            "зерно случайности: план лабиринта и случайные элементы комнат "
            "выбираются детерминированно при сборке (без него план лабиринта "
            "случаен при сборке, а декор комнат — случайный в игре)"
        ),
    )
    parser.add_argument(
        "--face",
        choices=FACE_NAMES,
        default="east",
        help=(
            "базовое направление для bedroom, corridor_type1, corridor_type2, "
            "corridor_type3, corridor_type4, library, living_room и канонического плана maze (сам maze в игре "
            "ориентируется по взгляду игрока; по умолчанию east)"
        ),
    )
    parser.add_argument(
        "--color",
        choices=BANNER_COLORS,
        default=None,
        help=(
            "цвет флагов у окон в гостиных (один на весь лабиринт; "
            "по умолчанию случайный)"
        ),
    )
    parser.add_argument(
        "--rooms",
        type=int,
        default=None,
        metavar="N",
        help=(
            "число случайных комнат лабиринта (по умолчанию минимально "
            f"необходимое — {MAZE_MIN_ROOMS}); каждый тип комнаты встречается "
            "хотя бы раз; входной и выходной коридоры типа 1 добавляются "
            "сверху"
        ),
    )
    args = parser.parse_args()
    if args.rooms is not None and args.rooms < MAZE_MIN_ROOMS:
        parser.error(
            f"--rooms должно быть не меньше {MAZE_MIN_ROOMS} "
            f"(по одной комнате каждого типа: {MAZE_ROOM_TYPES_TEXT}); "
            "входной и выходной коридоры типа 1 добавляются отдельно"
        )
    datapack_dir = args.datapack or DEFAULT_DATAPACK_DIR

    print(
        f"Minotaurus v{VERSION} | Minecraft Java {MC_VERSION} "
        f"| формат датапака {PACK_FORMAT}"
    )
    if args.seed is not None:
        print(f"Seed: {args.seed}")
    print(f"Face: {args.face}")
    if args.color is not None:
        print(f"Цвет флагов: {args.color}")
    rooms_count = args.rooms if args.rooms is not None else MAZE_MIN_ROOMS
    print(
        f"Rooms: {rooms_count} случайных "
        f"(+ входной и выходной коридоры типа 1, всего {rooms_count + 2})"
    )
    stats: dict = {}
    paths = write_datapack(
        datapack_dir,
        args.seed,
        args.face,
        rooms_count,
        stats,
        args.color,
    )
    functions_count = sum(1 for p in paths if p.suffix == ".mcfunction")
    print("Готово:")
    for path in paths:
        print(f"       {path}")
    print(f"Добавлено функций: {functions_count}")
    for line in _format_chest_stats(stats):
        print(line)
    if args.datapack is None:
        print(f"Скопируйте папку {datapack_dir} в saves/<мир>/datapacks.")
    print(
        f"В игре: /reload, затем /function {NAMESPACE}:{FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{DEMAZE_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{BEDROOM_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{CORRIDOR_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{CORRIDOR2_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{CORRIDOR3_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{CORRIDOR4_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{LIBRARY_FUNCTION_NAME} "
        f"или /function {NAMESPACE}:{LIVING_ROOM_FUNCTION_NAME}"
    )


if __name__ == "__main__":
    main()
