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
    dist/minotaurus/data/minotaurus/function/corridor_type5.mcfunction
    dist/minotaurus/data/minotaurus/function/library.mcfunction
    dist/minotaurus/data/minotaurus/function/living_room.mcfunction
    dist/minotaurus/data/minotaurus/function/warehouse.mcfunction
    dist/minotaurus/data/minotaurus/function/kitchen.mcfunction
    dist/minotaurus/data/minotaurus/function/armory.mcfunction
    dist/minotaurus/data/minotaurus/function/forge.mcfunction
    dist/minotaurus/data/minotaurus/function/laboratory.mcfunction
    dist/minotaurus/data/minotaurus/function/barracks.mcfunction
    dist/minotaurus/data/minotaurus/function/demaze.mcfunction

Папку dist/minotaurus/ можно скопировать в saves/<мир>/datapacks.
В игре: /reload, затем /function minotaurus:maze, /function minotaurus:demaze,
/function minotaurus:bedroom, /function minotaurus:corridor_type1,
/function minotaurus:corridor_type2, /function minotaurus:corridor_type3,
/function minotaurus:corridor_type4, /function minotaurus:corridor_type5,
/function minotaurus:library, /function minotaurus:living_room,
/function minotaurus:warehouse, /function minotaurus:kitchen,
/function minotaurus:armory, /function minotaurus:laboratory, /function minotaurus:forge или /function minotaurus:barracks.

Функция minotaurus:maze строит связный лабиринт: входной коридор типа 1,
затем не менее --rooms комнат (по умолчанию 13 на трёх этажах,
хотя бы по одной каждого типа: спальня, библиотека, склад, кухня, гостиная,
оружейная, лаборатория, кузница, казарма) и соединяющие их
коридоры, затем выходной коридор типа 1.
--rooms считает только комнаты, не коридоры: коридоры (по одному каждого
типа и дополнительные при необходимости) и входной/выходной коридоры типа 1
добавляются сверх этого числа; комнаты соединяются по своим дверям/проёмам.
Лабиринт ориентируется по направлению взгляда игрока и строится сразу от
якоря — блока тропинки (dirt_path), который maze ставит под ногами игрока
(для повторного запуска).
Функция minotaurus:demaze удаляет построенный лабиринт (блоки и сущности)
в том же направлении взгляда, оставляя блок тропинки (dirt_path) на месте.
Варианты по направлениям взгляда встроены прямо в maze/demaze (отдельных
функций по сторонам света нет).
Отдельные комнаты и коридоры также строятся по направлению взгляда игрока.
Функция minotaurus:bedroom строит спальню со щитом и 1–3 факелами в сундуке.
Функция minotaurus:corridor_type1 строит коридор типа 1.
Функция minotaurus:corridor_type2 строит коридор типа 2 (от 3x3 до 7x7, высота 4, стены с проёмами).
Функция minotaurus:corridor_type3 строит коридор типа 3 (как тип 1, с
открытым боковым проходом без двери посередине одной из длинных стен).
Функция minotaurus:corridor_type4 строит коридор типа 4 (ширина 5, длина
6/8/10, двойная дверь на длинной стене, картины на стене
напротив двери).
Функция minotaurus:corridor_type5 строит Г-образный коридор типа 5 (ширина
3..5, длина каждой части 6..9 до угла, вход и выход — проёмы 1 блок).
Функция minotaurus:library строит библиотеку высотой 4 блока со сторонами
5, 7, 9 или 11 блоков. В центре стоит стол зачарования. Уровень 30 доступен
только в библиотеках 9x11, 11x9 и 11x11.
В сундуке библиотеки 5x5 лежит 1–3 бутылки опыта, в 11x11 — 10–12.
Выпитая бутылка добавляет один уровень.
Функция minotaurus:living_room строит гостиную от 10x10x5 с двойной дверью,
столом, фонарями на цепях, флагами у окон и большими картинами на стенах
без окон. В замке вместо окна возможен выход на балкон с двойной дверью.
Функция minotaurus:warehouse строит склад размером 7..10 x 7..10 x 4
без окон: одна дверь, у стен сундуки со случайными вещами (3–15), вазы
(5–10), 3–10 полок с инструментами и 1–5 ящиков со светильниками.
В каждом сундуке склада есть 1–10 факелов и 0–5 фонарей.
Функция minotaurus:kitchen строит кухню 5x5x5: одна дубовая дверь, 1–2 окна из решёток 1x1, верстаки под окнами (иначе ящики со светильниками), 2–4 печи по углам с каменным забором от печи до
потолка и сундуками рядом, 2 блока гладкого камня по середине (нажимная
плита и возможно рамка с едой), бочки с готовым мясом, котёл у верстака,
фонарь по центру потолка и с вероятностью 50% боковая кладовая 3x3.
Функция minotaurus:armory строит оружейную 5x5x3: железная дверь без
кнопки снаружи (кнопка внутри), у стен сундуки со стрелами,
снежками и щитами, перед дверью сундук с кнопкой, стойки со случайной
бронёй, полки на стенах с мечами, копьями, луками и арбалетами и ящик со светильником в случайном углу.
С вероятностью 5% на одной из полок оружейной лежит трезубец.
В режиме приключений вазы можно разбивать любым инструментом из лабиринта,
мечом, копьём, трезубцем или выстрелом стрелой из сундука, со скелета или с зимогора.

Использование:
    python3 minotaurus.py                  # открыть графический интерфейс
    python3 minotaurus.py --cli            # собрать датапак в папку dist/minotaurus/
    python3 minotaurus.py --world DIR      # собрать и установить датапак в мир
    python3 minotaurus.py --rooms 13       # 13 комнат лабиринта (не считая коридоров)
    python3 minotaurus.py --color red      # цвет флагов, подушек и кроватей (иначе случайный)
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import os
import random
import re
import sys
import textwrap
from collections import Counter, defaultdict, deque
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor, as_completed
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import asdict, dataclass, field, replace
from itertools import combinations, cycle, product
from pathlib import Path
from time import monotonic

import localization
from localization import Bindings, Text, tr, translated_table
from preview import button_icon

if __name__ == "__main__" and len(sys.argv) == 1:
    localization.configure_gui_language()

# --- Настройки ---------------------------------------------------------------
VERSION = "0.16"                # версия генератора (выводится в чат Minecraft)
MC_VERSION = "26.4.1"            # версия Minecraft Java, под которую собирается датапак
NAMESPACE = "minotaurus"         # пространство имён датапака
FUNCTION_NAME = "maze"           # команда в игре: /function minotaurus:maze
PACK_FORMAT = 129                # формат датапаков Minecraft Java 26.4.1
PROJECT_DIR = Path(__file__).resolve().parent
DEFAULT_DATAPACK_DIR = PROJECT_DIR / "dist" / "minotaurus"
BOOKS_DIR = PROJECT_DIR / "books"
BEDROOM_FUNCTION_NAME = "bedroom"   # команда в игре: /function minotaurus:bedroom
CORRIDOR_FUNCTION_NAME = "corridor_type1"  # /function minotaurus:corridor_type1
CORRIDOR2_FUNCTION_NAME = "corridor_type2"  # /function minotaurus:corridor_type2
CORRIDOR3_FUNCTION_NAME = "corridor_type3"  # /function minotaurus:corridor_type3
CORRIDOR4_FUNCTION_NAME = "corridor_type4"  # /function minotaurus:corridor_type4
COURTYARD_FUNCTION_NAME = "courtyard_type1"
COURTYARD2_FUNCTION_NAME = "courtyard_type2"
COURTYARD3_FUNCTION_NAME = "courtyard_type3"
COURTYARD4_FUNCTION_NAME = "courtyard_type4"
COURTYARD5_FUNCTION_NAME = "courtyard_type5"
MAZE_YARD_FUNCTION_NAME = "courtyard_maze_type1"
MAZE_YARD2_FUNCTION_NAME = "courtyard_maze_type2"
MAZE_YARD3_FUNCTION_NAME = "courtyard_maze_type3"
MAZE_YARD4_FUNCTION_NAME = "courtyard_maze_type4"
MAZE_YARD5_FUNCTION_NAME = "courtyard_maze_type5"
SHOOTING_RANGE = "courtyard_shooting_range"
TRAINING_HALL = "courtyard_training_hall"
MINOTAUR_YARD = "courtyard_minotaur"
MINOTAUR_SIZE = 40  # Семь площадок 4×4 и шесть перегородок толщиной два блока.
LOCK_TAG = "minotaurus_copper_lock"
TREASURY_LOCK = "minecraft:waxed_exposed_copper"

# Ширина прохода, толщина и высота изгороди.
HEDGE_MAZES = {
    MAZE_YARD_FUNCTION_NAME: (1, 1, 1),
    MAZE_YARD2_FUNCTION_NAME: (1, 1, 2),
    MAZE_YARD3_FUNCTION_NAME: (2, 2, 3),
    MAZE_YARD4_FUNCTION_NAME: (3, 2, 4),
    MAZE_YARD5_FUNCTION_NAME: (3, 2, 4),
}
DUNGEON_STRUCTURES = ("dungeon", "dark_fortress")
STRUCTURE_MATERIALS = {
    "palace": ("sandstone", "cut_sandstone"),
    "dark_fortress": ("nether_bricks", "nether_bricks"),
}
DUNGEON_MAZE_CEILING = 4
ROUTE_MAZES = (*HEDGE_MAZES, MINOTAUR_YARD)
LEAF_TYPES = ("oak", "birch", "spruce", "jungle", "acacia", "dark_oak")
DUNGEON_MUSHROOMS = ("red_mushroom", "brown_mushroom", "crimson_fungus", "warped_fungus")
DUNGEON_ROOTS = ("crimson_roots", "warped_roots")
DUNGEON_PLANTS = (*DUNGEON_MUSHROOMS, *DUNGEON_ROOTS, "nether_sprouts")
PASSABLE_GROUND_COVER = frozenset((None, "short_grass", "tall_grass", "firefly_bush", "nether_wart", *DUNGEON_PLANTS))
FOUR_WAY_COURTYARDS = (COURTYARD3_FUNCTION_NAME, COURTYARD5_FUNCTION_NAME)
COURTYARDS_WITH_SIDE_LIST = (*FOUR_WAY_COURTYARDS, COURTYARD_FUNCTION_NAME, COURTYARD2_FUNCTION_NAME, TRAINING_HALL)
COURTYARD_EXITS = ("far", "left", "right")
CORRIDOR5_FUNCTION_NAME = "corridor_type5"  # /function minotaurus:corridor_type5
LIBRARY_FUNCTION_NAME = "library"  # /function minotaurus:library
LIVING_ROOM_FUNCTION_NAME = "living_room"  # /function minotaurus:living_room
WAREHOUSE_FUNCTION_NAME = "warehouse"  # /function minotaurus:warehouse
KITCHEN_FUNCTION_NAME = "kitchen"  # /function minotaurus:kitchen
STAIRCASE_FUNCTION_NAME = "staircase_type1"
STAIRCASE2_FUNCTION_NAME = "staircase_type2"
# Потолок высокой комнаты на y=5 служит подполом следующего этажа.
FLOOR_HEIGHT = 7
COURTYARD_CLEAR_TOP = 5 + FLOOR_HEIGHT + 1  # Над арками ещё больше этажа воздуха.
STAIRCASE_TOP = FLOOR_HEIGHT + 4
BALCONY_TYPE1 = "balcony_type1"
BRIDGE_FUNCTION_NAME = "bridge_type1"
BRIDGE2_FUNCTION_NAME = "bridge_type2"
BRIDGE3_FUNCTION_NAME = "bridge_type3"
BRIDGE_WIDTHS = {BRIDGE_FUNCTION_NAME: 3, BRIDGE2_FUNCTION_NAME: 3, BRIDGE3_FUNCTION_NAME: 5}
MAZE_BRIDGE_TYPES = tuple(BRIDGE_WIDTHS)
BRIDGE_MIN_LENGTH = 5
BRIDGE_MAX_LENGTH = 15
STAIRCASE3_FUNCTION_NAME = "staircase_type3"
STAIRCASE3_MIN_LENGTH = 4  # две ступени и по площадке с каждой стороны
SPIRAL_STAIRCASE_TYPES = (STAIRCASE_FUNCTION_NAME, STAIRCASE2_FUNCTION_NAME)
STAIRCASE_TYPES = (*SPIRAL_STAIRCASE_TYPES, STAIRCASE3_FUNCTION_NAME)
MAX_FILL_DEPTH = 32
FILL_TO_GROUND = MAX_FILL_DEPTH + 1
ANCHOR_Y = -1  # Блок тропинки под ногами игрока
GROUND_BLOCKS = (
    "air", "cave_air", "short_grass", "tall_grass", "fern", "large_fern",
    "short_dry_grass", "tall_dry_grass", "snow", "powder_snow", "leaf_litter",
    "water", "bubble_column", "seagrass", "tall_seagrass", "kelp", "kelp_plant", "lily_pad",
)
FOUNDATION_SOIL = (
    "grass_block", "dirt", "coarse_dirt", "rooted_dirt", "podzol", "mycelium",
    "mud", "clay", "sand", "red_sand", "gravel", "stone", "andesite", "granite",
    "diorite", "deepslate", "tuff", "sandstone", "red_sandstone", "snow_block",
)
MAZE_DEFAULT_FLOORS = len(SPIRAL_STAIRCASE_TYPES) + 1
GUI_BASE_ROOM_LIMIT = 100
# Для старта на Y=64 оставляем место под расчистку над верхним двором.
GUI_MAX_FLOORS = 1 + (319 - 64 - COURTYARD_CLEAR_TOP) // FLOOR_HEIGHT
MOVE_TIMEOUT_SECONDS = 5
OPTIMIZE_FLOOR_SECONDS = 30
LIVING_ROOM_WINDOW_CLEARANCE = 7
BARRACKS_FUNCTION_NAME = "barracks"
BARRACKS_WIDTH = 8
BARRACKS_WINDOW_CLEARANCE = 7
BARRACKS_LENGTHS = tuple(2 * beds + 1 for beds in range(4, 11))
LABORATORY_FUNCTION_NAME = "laboratory"
ARMORY_FUNCTION_NAME = "armory"  # /function minotaurus:armory
DEMAZE_FUNCTION_NAME = "demaze"    # /function minotaurus:demaze
SHUTTER_TAG = "minotaurus_shutter"
PANTRY_SNOW_TAG = "minotaurus_pantry_snow"
MAZE_ENTITY_TAG = "minotaurus_maze"  # тег сущностей, созданных maze
CORRIDOR_MIN_LENGTH = 3
CORRIDOR_MAX_LENGTH = 15
LIBRARY_ENCHANTMENTS = (
    ("sharpness", 5), ("efficiency", 5), ("protection", 4),
    ("unbreaking", 3), ("fortune", 3), ("power", 5),
    ("silk_touch", 1), ("mending", 1),
)
LIBRARY_SIZES = (5, 7, 9, 11)
LIBRARY_AREAS = sorted({w * h for w in LIBRARY_SIZES for h in LIBRARY_SIZES})
# Склад: интерьер от 7x7 до 10x10 (можно прямоугольный), высота 4.
WAREHOUSE_MIN_SIZE = 7
WAREHOUSE_MAX_SIZE = 10
WAREHOUSE_HEIGHT = 4
WAREHOUSE_CHEST_MIN = 3
WAREHOUSE_CHEST_MAX = 15
WAREHOUSE_SHELF_MIN = 3
WAREHOUSE_SHELF_MAX = 10
WAREHOUSE_TOOLS = (
    "iron_axe", "iron_shovel", "iron_hoe",
    "shears", "fishing_rod", "flint_and_steel", "brush",
)
FORGE_TOOLS = ("iron_pickaxe", "iron_shovel", "iron_axe", "iron_hoe", "shears")
WAREHOUSE_VASE_MIN = 5
WAREHOUSE_VASE_MAX = 10
WAREHOUSE_CRATE_MIN = 1
WAREHOUSE_CRATE_MAX = 5
VASE_SHERDS = tuple(
    f"{pattern}_pottery_sherd"
    for pattern in (
        "angler", "archer", "arms_up", "blade", "brewer", "burn", "danger",
        "explorer", "flow", "friend", "guster", "heart", "heartbreak", "howl",
        "miner", "mourner", "plenty", "prize", "scrape", "sheaf", "shelter",
        "skull", "snort",
    )
)
VASE_LOOT = {
    "terracotta": 30,
    "water_bucket": 24,
    "milk_bucket": 18,
    "redstone": 12,
    "gunpowder": 8,
    "slime_ball": 5,
    "sherd": 3,
}
# Кухня: интерьер 5x5, высота 5; окна 1 блок высотой, бочки на высоте окна+1.
KITCHEN_WIDTH = 5
KITCHEN_LENGTH = 5
KITCHEN_HEIGHT = 5
KITCHEN_WALLS = ("far", "left", "right")
KITCHEN_WINDOW_MIN = 1
KITCHEN_WINDOW_MAX = len(KITCHEN_WALLS) - 1
KITCHEN_WINDOW_Y = 1
KITCHEN_FURNACE_MIN = 2
KITCHEN_FURNACE_MAX = 4
KITCHEN_BARREL_Y = KITCHEN_WINDOW_Y + 1
KITCHEN_BARREL_CANDLE_CHANCE = 0.5
KITCHEN_FOOD_FRAME_CHANCE = 0.5
KITCHEN_INGREDIENTS = (
    "wheat", "sugar", "egg", "pumpkin", "potato",
    "brown_mushroom", "red_mushroom", "cocoa_beans",
)
PANTRY_CHANCE = 0.5
PANTRY_MEATS = ("beef", "chicken", "porkchop", "mutton", "rabbit")
KITCHEN_COOKED_MEATS = tuple("cooked_" + meat for meat in PANTRY_MEATS)
KITCHEN_BARREL_FOOD_STACK_MIN = 1
KITCHEN_BARREL_FOOD_STACK_MAX = 2
# В сундуках кухни — одно из трёх: много угля, много поленьев или посуда.
KITCHEN_CHEST_LOOT_VARIANTS = ("coal", "logs", "dishes")
KITCHEN_CHEST_COAL_MIN = 32
KITCHEN_CHEST_COAL_MAX = 64
KITCHEN_CHEST_LOG_MIN = 16
KITCHEN_CHEST_LOG_MAX = 64
KITCHEN_LOG_TYPES = ("oak_log", "spruce_log", "birch_log")
# Посуда: (предмет, максимальное количество в стаке).
KITCHEN_DISH_ITEMS = (
    ("bowl", 16),
    ("flower_pot", 8),
    ("glass_bottle", 16),
    ("bucket", 8),
    ("cauldron", 2),
)
# Оружейная: интерьер 5x5x3, железная дверь без кнопки снаружи.
ARMORY_WIDTH = 5
ARMORY_LENGTH = 5
ARMORY_HEIGHT = 3
ARMORY_TRIDENT_CHANCE = 0.05
ARMORY_CHEST_MIN = 3
ARMORY_CHEST_MAX = 5
ARMORY_STAND_MIN = 2
ARMORY_STAND_MAX = 3
ARROWS_PER_FLOOR = 64
ARMORY_SNOWBALL_STACK_MIN = 1
ARMORY_SNOWBALL_STACK_MAX = 3
ARMORY_SNOWBALL_COUNT_MAX = 16
# Сумма весов для мечей и топоров — по 60, для копий — 70.
WEAPON_MATERIAL_WEIGHTS = {
    "wooden": 25, "golden": 15, "stone": 11, "copper": 10,
    "iron": 7, "diamond": 2,
}
ARMORY_SWORDS = tuple(f"{m}_sword" for m in WEAPON_MATERIAL_WEIGHTS if m != "copper")
ARMORY_SPEARS = tuple(f"{m}_spear" for m in WEAPON_MATERIAL_WEIGHTS)
CHEST_AXES = tuple(f"{m}_axe" for m in WEAPON_MATERIAL_WEIGHTS if m != "copper")
CHEST_WEAPONS = ARMORY_SWORDS + CHEST_AXES + ("bow", "crossbow")
RANGED_WEAPON_WEIGHTS = {"bow": 12, "crossbow": 8}
SHELF_BLOCK = "minecraft:oak_shelf"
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
LIVING_ROOM_BALCONY_CHANCE = 0.5
LIVING_ROOM_FLOWERS = (
    "dandelion", "poppy", "blue_orchid", "allium", "azure_bluet",
    "red_tulip", "orange_tulip", "white_tulip", "pink_tulip",
    "oxeye_daisy", "cornflower", "lily_of_the_valley", "torchflower",
)
LIVING_ROOM_MUSIC_DISCS = (
    "music_disc_13", "music_disc_cat", "music_disc_blocks", "music_disc_chirp",
    "music_disc_far", "music_disc_mall", "music_disc_mellohi", "music_disc_stal",
    "music_disc_strad", "music_disc_ward", "music_disc_11", "music_disc_wait",
    "music_disc_pigstep", "music_disc_otherside", "music_disc_5", "music_disc_relic",
    "music_disc_creator", "music_disc_creator_music_box", "music_disc_precipice",
)
LIVING_ROOM_TABLE_LENGTH = 5
LIVING_ROOM_TABLE_WIDTH = 3
# Цвета флагов, подушек и кроватей; один цвет на весь лабиринт.
BANNER_COLOR_NAMES = translated_table(lambda: {
    "white": tr("Белый", "White"),
    "orange": tr("Оранжевый", "Orange"),
    "magenta": tr("Пурпурный", "Magenta"),
    "light_blue": tr("Голубой", "Light blue"),
    "yellow": tr("Жёлтый", "Yellow"),
    "lime": tr("Лаймовый", "Lime"),
    "pink": tr("Розовый", "Pink"),
    "gray": tr("Серый", "Gray"),
    "light_gray": tr("Светло-серый", "Light gray"),
    "cyan": tr("Бирюзовый", "Cyan"),
    "purple": tr("Фиолетовый", "Purple"),
    "blue": tr("Синий", "Blue"),
    "brown": tr("Коричневый", "Brown"),
    "green": tr("Зелёный", "Green"),
    "red": tr("Красный", "Red"),
    "black": tr("Чёрный", "Black"),
})
BANNER_COLORS = tuple(BANNER_COLOR_NAMES)
LIVING_ROOM_BANNER_Y = 3
LIVING_ROOM_BANNER_WINDOW_GAP = 1
# Большие картины для гостиной (вариант, ширина, высота в блоках):
# высота 3–4 блока.
BIG_PAINTINGS = (
    ("backyard", 3, 4),
    ("bouquet", 3, 3),
    ("burning_skull", 4, 4),
    ("cavebird", 3, 3),
    ("cotan", 3, 3),
    ("dennis", 3, 3),
    ("donkey_kong", 4, 3),
    ("endboss", 3, 3),
    ("fern", 3, 3),
    ("orb", 4, 4),
    ("owlemons", 3, 3),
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
# Еда в рамках на кухне.
KITCHEN_FOODS = LIVING_ROOM_TABLE_FOODS
# Смещение лежащей на столе рамки (Facing: up) внутри блока над столом.
TABLE_FRAME_CENTER_OFFSET = (0.5, 0.03125, 0.5)
TABLE_FRAME_FACING_BYTE = 1  # Direction.UP
CHAIR_STAIRS = "dark_oak_stairs"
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

# Стороны света и векторы (вперёд, вправо) в координатах мира.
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
# Yaw стойки брони лицом к выходу для каждой стороны света.
ARMOR_STAND_YAWS = {"east": 90, "south": 180, "west": 270, "north": 0}
# Направление «вправо» (в сторону внутренней стороны левой стены).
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
# Границы включительные. Соседние значения float32 исключают двойную
# постройку на диагоналях после округления углов в игре.
YAW_RANGES = {
    "south": "-45..44.999996",
    "west": "45..134.99998",
    "north": "135..-135",  # диапазон проходит через ±180°
    "east": "-134.99998..-45.000004",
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
# Комнаты (не коридоры): --rooms считает только их.
MAZE_ROOM_TYPES = (
    "bedroom",
    "library",
    "warehouse",
    "kitchen",
    "living_room",
    "armory",
    "laboratory",
    "forge",
    "barracks",
)
EXTRA_ROOM_TYPES = tuple(kind for kind in MAZE_ROOM_TYPES if kind != "bedroom")
MAZE_ROOM_TYPES_TEXT = "спальня, библиотека, склад, кухня, гостиная, оружейная, лаборатория, кузница, казарма"
MAZE_DEAD_END_TYPES = (
    SHOOTING_RANGE,
    "bedroom",
    "library",
    "warehouse",
    "kitchen",
    "armory",
    "laboratory",
    "forge",
    "barracks",
)
MAZE_DOUBLE_DOOR_ROOM_TYPES = ("living_room", STAIRCASE_FUNCTION_NAME)
MAZE_COURTYARD_TYPES = {
    MINOTAUR_YARD: "Лабиринт Минотавра",
    COURTYARD_FUNCTION_NAME: "Двор тип 1",
    COURTYARD2_FUNCTION_NAME: "Двор тип 2",
    COURTYARD3_FUNCTION_NAME: "Двор тип 3",
    COURTYARD4_FUNCTION_NAME: "Двор тип 4",
    COURTYARD5_FUNCTION_NAME: "Двор тип 5",
    SHOOTING_RANGE: "Стрельбище",
    TRAINING_HALL: "Тренировочная",
    MAZE_YARD_FUNCTION_NAME: "Лабиринт 1",
    MAZE_YARD2_FUNCTION_NAME: "Лабиринт 2",
    MAZE_YARD3_FUNCTION_NAME: "Лабиринт 3",
    MAZE_YARD4_FUNCTION_NAME: "Лабиринт 4",
    MAZE_YARD5_FUNCTION_NAME: "Лабиринт 5 «Заросший»",
}
JOINABLE_YARDS = MAZE_COURTYARD_TYPES.keys() - set(ROUTE_MAZES)
MAZE_CORRIDOR_ROOM_TYPES = (
    "corridor_type1",
    "corridor_type2",
    "corridor_type3",
    "corridor_type4",
    "corridor_type5",
    *MAZE_COURTYARD_TYPES,
)
MAZE_MIN_ROOMS = len(MAZE_ROOM_TYPES)  # минимум комнат (не считая коридоров): по одной каждого типа
MAZE_EXIT_CLEAR_SIZE = 7  # квадрат перед выходным проёмом без блоков
CORRIDOR3_DOOR_SIDES = ("left", "right")  # длинная стена с дверью у коридора типа 3
CORRIDOR4_WIDTH = 5  # внутренняя ширина коридора типа 4
CORRIDOR4_LENGTHS = (6, 8, 10)  # внутренние длины коридора типа 4
CORRIDOR4_DOOR_SIDES = CORRIDOR3_DOOR_SIDES  # сторона длинной стены с дверью
CORRIDOR4_PAINTING_HEIGHTS = (1, 2)  # высота картины в блоках
CORRIDOR4_PAINTING_Y = 2  # высота нижнего блока картины
CORRIDOR4_PAINTING_CORNER_GAP = 1  # минимум блоков от угла до картины
CORRIDOR4_PAINTING_GAP = 2  # блоков между картинами
CORRIDOR5_WIDTHS = (3, 4, 5)  # внутренняя ширина Г-образного коридора типа 5
CORRIDOR5_LENGTHS = (6, 7, 8, 9)  # длина каждой части до угла
PLAN_BEND_LENGTHS = range(4, 13)  # в редакторе плечи выбираются независимо
CORRIDOR5_TURN_SIDES = ("left", "right")  # сторона поворота
# Вазы под стенами в коридорах шире 3 блоков без двойных дверей
# (Г-образный коридор типа 5): 0–10 штук.
CORRIDOR_VASE_MIN = 0
CORRIDOR_VASE_MAX = 10
CORRIDOR_VASE_MIN_WIDTH_EXCLUSIVE = 3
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
    ("golden_helmet", "golden_chestplate", "golden_leggings", "golden_boots"),
    ("chainmail_helmet", "chainmail_chestplate", "chainmail_leggings", "chainmail_boots"),
    ("iron_helmet", "iron_chestplate", "iron_leggings", "iron_boots"),
    ("diamond_helmet", "diamond_chestplate", "diamond_leggings", "diamond_boots"),
)
# От кожаной до алмазной: 50%, 25%, 15%, 7,5% и 2,5%.
ARMOR_SET_WEIGHTS = (20, 10, 6, 3, 1)
# У 1–4 предметов соответственно 4, 6, 4 и 1 комбинация слотов.
# Веса отдельных масок дают суммарные шансы 40/80, 24/80, 12/80 и 4/80.
ARMOR_MASKS = tuple(range(1, 16))
ARMOR_MASK_WEIGHTS = tuple((10, 4, 3, 4)[mask.bit_count() - 1] for mask in ARMOR_MASKS)


def roll_armor_set(rng: random.Random) -> tuple[str, ...]:
    """Случайный комплект брони с учётом редкости (лучше — реже)."""
    return rng.choices(ARMOR_SETS, weights=ARMOR_SET_WEIGHTS, k=1)[0]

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
# Вещи для сундуков склада: (предмет, максимальное количество в стаке).
WAREHOUSE_CHEST_ITEMS = (
    ("iron_ingot", 16),
    ("gold_ingot", 8),
    ("copper_ingot", 16),
    ("coal", 32),
    ("iron_nugget", 32),
    ("gold_nugget", 16),
    ("redstone", 16),
    ("emerald", 6),
    ("diamond", 3),
    ("wheat", 24),
    ("bread", 12),
    ("apple", 12),
    ("potato", 16),
    ("carrot", 16),
    ("oak_planks", 32),
    ("birch_planks", 32),
    ("oak_log", 24),
    ("stick", 32),
    ("string", 16),
    ("leather", 12),
    ("feather", 12),
    ("bone", 16),
    ("paper", 24),
    ("book", 8),
    ("gunpowder", 12),
    ("flint", 12),
    ("clay_ball", 16),
    ("glass", 16),
)


def roll_warehouse_chest_loot(rng: random.Random) -> list[tuple[str, int]]:
    """В каждом сундуке склада лежат 1–4 стека разных вещей, факелы и иногда фонари."""
    stack_count = rng.randint(1, 4)
    chosen = rng.sample(WAREHOUSE_CHEST_ITEMS, stack_count)
    items = [(item, rng.randint(1, max_count)) for item, max_count in chosen]
    items.append(("torch", rng.randint(1, 10)))
    lanterns = rng.randint(0, 5)
    if lanterns:
        items.append(("lantern", lanterns))
    return items


BUTTON_WALL = '"minecraft:can_place_on":{blocks:"minecraft:stone_bricks"}'


def _can_place_on(*materials):
    allowed = dict.fromkeys(materials)
    blocks = ",".join(f'"minecraft:{block}"' for block in allowed)
    return f'"minecraft:can_place_on":{{blocks:[{blocks}]}}'


def light_placement(wall="stone_bricks", floor="oak_planks", planks="birch_planks", *extra) -> str:
    return _can_place_on(wall, floor, planks, "barrel", *extra)


LIGHT_PLACEMENT = light_placement()
VASE_BREAKERS = frozenset(
    WAREHOUSE_TOOLS + FORGE_TOOLS + CHEST_AXES + ARMORY_SWORDS + ARMORY_SPEARS + ("trident", "arrow")
)
BREAK_VASE = '"minecraft:can_break":{blocks:"minecraft:decorated_pot"}'


def chest_item_snbt(item: str, count: int, slot: int) -> str:
    if item == "experience_bottle":
        # Питьевое зелье исключает случайные сферы опыта от броска.
        return (
            f'{{id:"minecraft:potion",count:{count},Slot:{slot}b,components:{{'
            '"minecraft:item_model":"minecraft:experience_bottle",'
            '"minecraft:custom_name":"Бутылка опыта (+1 уровень)",'
            '"minecraft:enchantment_glint_override":true,"minecraft:max_stack_size":64,'
            '"minecraft:custom_data":{minotaurus_level:1b}}}'
        )
    components = f",components:{{{BUTTON_WALL}}}" if item == "oak_button" else ""
    if item in ("torch", "lantern"):
        components = f",components:{{{LIGHT_PLACEMENT}}}"
    if item in VASE_BREAKERS:
        components = f",components:{{{BREAK_VASE}}}"
    if item == "redstone_torch":
        components = f',components:{{"minecraft:can_place_on":{{blocks:"{TREASURY_LOCK}"}}}}'
    if item == "lever":
        components = ',components:{"minecraft:can_place_on":{blocks:"minecraft:diamond_block"}}'
    if item == "oak_trapdoor":
        components = ',components:{"minecraft:can_place_on":{blocks:"#minecraft:leaves"}}'
    return f'{{id:"minecraft:{item}",count:{count},Slot:{slot}b{components}}}'


def warehouse_chest_items_snbt(items: list[tuple[str, int]]) -> str:
    """SNBT предметов контейнера: по одному стеку в слоты 0..n."""
    entries = ",".join(
        chest_item_snbt(item, count, slot)
        for slot, (item, count) in enumerate(items)
    )
    return f"{{Items:[{entries}]}}"


def roll_kitchen_food_loot(
    rng: random.Random, min_stacks: int, max_stacks: int
) -> list[tuple[str, int]]:
    """В кухонных бочках только готовое мясо."""
    chosen = rng.sample(KITCHEN_COOKED_MEATS, rng.randint(min_stacks, max_stacks))
    return [(item, rng.randint(1, 16)) for item in chosen]


def roll_pantry_layout(rng: random.Random) -> dict:
    corner = rng.choice((-1, 1))
    # Между угловыми сундуками оставляем место для полки на дальней стене.
    chest_cells = [(3, -corner), (5, -1), (5, 1)]
    chest_cells.extend(rng.sample([(4, -1), (4, 1)], rng.randint(0, 2)))
    chests = []
    for f, r in chest_cells:
        items = [(meat, rng.randint(32, 64)) for meat in PANTRY_MEATS]
        items += [(item, rng.randint(8, 32))
                  for item in ("brown_mushroom", "red_mushroom", "apple")]
        chests.append({"f": f, "r": r, "items": items})
    # Сначала занимаем промежутки. Остальные полки врезаем в ледяную
    # облицовку, чтобы не перекрыть крышки сундуков и проход.
    count = rng.randint(2, 5)
    shelf_cells = [(5, 0), (4, -corner), (4, corner)]
    shelf_cells = [cell for cell in shelf_cells if cell not in chest_cells][:count]
    # У дальней стены угловые ниши были бы закрыты соседними полками.
    niches = [(2, -corner), (3, -2 * corner)]
    niches.extend((4, 2 * r) for f, r in chest_cells if f == 4)
    shelf_cells.extend(rng.sample(niches, count - len(shelf_cells)))
    shelves = []
    for f, r in shelf_cells:
        items = [(meat, rng.randint(8, 32)) for meat in rng.sample(PANTRY_MEATS, 3)]
        shelves.append({"f": f, "r": r, "items": items})
    return {"corner": corner, "chests": chests, "shelves": shelves,
            "barrel_loot": roll_crate_loot(rng)}


def roll_kitchen_chest_loot(rng: random.Random) -> list[tuple[str, int]]:
    """Случайное содержимое сундука кухни: много угля, много поленьев
    или посуда."""
    variant = rng.choice(KITCHEN_CHEST_LOOT_VARIANTS)
    if variant == "coal":
        return [
            ("coal", rng.randint(KITCHEN_CHEST_COAL_MIN, KITCHEN_CHEST_COAL_MAX))
        ]
    if variant == "logs":
        stack_count = rng.randint(1, min(2, len(KITCHEN_LOG_TYPES)))
        chosen = rng.sample(KITCHEN_LOG_TYPES, stack_count)
        return [
            (log, rng.randint(KITCHEN_CHEST_LOG_MIN, KITCHEN_CHEST_LOG_MAX))
            for log in chosen
        ]
    stack_count = rng.randint(2, min(4, len(KITCHEN_DISH_ITEMS)))
    chosen = rng.sample(KITCHEN_DISH_ITEMS, stack_count)
    return [(item, rng.randint(1, max_count)) for item, max_count in chosen]


def distribute_floor_supplies(rooms: list[dict]) -> None:
    """В ручном плане этаж может не содержать подходящих сундуков."""
    for kind in ("armory", "warehouse", "library"):
        chests = []
        for room in rooms:
            if room["type"] != kind:
                continue
            if kind == "library":
                chests.append(room[kind]["chest"])
            else:
                chests.extend(room[kind]["chests"])
        if chests:
            count, remainder = divmod(ARROWS_PER_FLOOR, len(chests))
            for index, chest in enumerate(chests[:ARROWS_PER_FLOOR]):
                chest["items"].append(("arrow", count + (index < remainder)))
            return


def distribute_door_buttons(rooms: list[dict], rng: random.Random) -> None:
    """Кнопки нужны только оружейным, медные замки открывают красные факелы."""
    locked = [room["armory"] for room in rooms if room["type"] == "armory"]
    if not locked:
        return
    chests = []
    for room in rooms:
        kind = room["type"]
        if kind == "library":
            chests.append(room[kind]["chest"])
        elif kind in ("warehouse", "kitchen"):
            chests.extend(room[kind]["chests"])
    rng.shuffle(chests)
    for chest in chests[:len(locked)]:
        chest["items"].append(("oak_button", 1))
    # В ручном плане может не быть ни одного доступного сундука.
    for layout in locked[len(chests):]:
        layout["entrance_chest"] = [("oak_button", 1)]


def roll_armory_chest_loot(rng: random.Random) -> list[tuple[str, int]]:
    """Стрелы распределяются отдельно между сундуками этажа."""
    snow_stacks = rng.randint(
        ARMORY_SNOWBALL_STACK_MIN, ARMORY_SNOWBALL_STACK_MAX
    )
    return [("shield", 1)] + [
        ("snowball", rng.randint(1, ARMORY_SNOWBALL_COUNT_MAX))
        for _ in range(snow_stacks)
    ]


def roll_weapon(rng: random.Random, weapons: tuple[str, ...]) -> str:
    """Выбирает оружие по материалу или по весу лука и арбалета."""
    weights = [
        RANGED_WEAPON_WEIGHTS[item] if item in RANGED_WEAPON_WEIGHTS
        else WEAPON_MATERIAL_WEIGHTS[item.split("_", 1)[0]]
        for item in weapons
    ]
    return rng.choices(weapons, weights=weights, k=1)[0]


def roll_armory_shelf_items(
    rng: random.Random, extra_weapon: str | None = None,
) -> list[tuple[str, int]]:
    """На полке всегда есть меч и копьё, третий слот необязателен."""
    items = [
        (roll_weapon(rng, ARMORY_SWORDS), 1),
        (roll_weapon(rng, ARMORY_SPEARS), 1),
    ]
    if extra_weapon:
        items.append((extra_weapon, 1))
    elif rng.choice((True, False)):
        items.append((roll_weapon(rng, ARMORY_SWORDS + ARMORY_SPEARS), 1))
    rng.shuffle(items)
    return items


def roll_armory_armor_loot(rng: random.Random) -> tuple[tuple[str, ...], int]:
    return roll_armor_loot(rng)


def roll_chest_loot(rng: random.Random) -> tuple[str, str, int]:
    """Случайный набор для сундука спальни: (оружие, еда, количество еды)."""
    weapon = roll_weapon(rng, CHEST_WEAPONS)
    food, max_count = rng.choice(CHEST_FOODS)
    return weapon, food, rng.randint(1, max_count)


def bedroom_chest_items(loot: tuple[str, str, int] | None, torches: int) -> list[tuple[str, int]]:
    items = []
    if loot is not None:
        weapon, food, food_count = loot
        items.extend([(weapon, 1), (food, food_count)])
    return [*items, ("shield", 1), ("torch", torches)]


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
            "warehouses": 0,
            "warehouse_chests": 0,
            "warehouse_items": {},
            "barracks": 0,
            "barracks_chests": 0,
            "barracks_items": {},
            "armories": 0,
            "armory_chests": 0,
            "armory_chest_items": {},
            "armory_armor_stands": 0,
            "armory_armor_items": {},
            "armory_shelves": 0,
            "armory_shelf_items": {},
        },
    )


def _record_chest_stats(
    stats: dict | None, source: str, loot: tuple[str, str, int], torches: int
) -> None:
    """Учитывает содержимое сундука спальни в статистике генерации."""
    if stats is None:
        return
    entry = _stats_entry(stats, source)
    entry["chests"] += 1
    for item, count in bedroom_chest_items(loot, torches):
        entry["chest_items"][item] = entry["chest_items"].get(item, 0) + count


def roll_armor_loot(rng: random.Random, *, barracks=False) -> tuple[tuple[str, ...], int]:
    """Материал и набор слотов выбираются независимо для каждой стойки или сундука."""
    armor = (rng.choices((MONSTER_ARMOR["leather"], MONSTER_ARMOR["chainmail"]), k=1)[0]
             if barracks else roll_armor_set(rng))
    bits = rng.choices(ARMOR_MASKS, weights=ARMOR_MASK_WEIGHTS, k=1)[0]
    return armor, bits


def armor_loot_items(
    loot: tuple[tuple[str, ...], int],
) -> list[tuple[str, int]]:
    """Предметы брони по набору (комплект, битовая маска)."""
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


def _record_warehouse_stats(
    stats: dict | None, source: str, layout: dict
) -> None:
    """Учитывает сундуки и вещи склада в статистике генерации."""
    if stats is None:
        return
    entry = _stats_entry(stats, source)
    entry["warehouses"] += 1
    for chest in layout["chests"]:
        entry["warehouse_chests"] += 1
        for item, count in chest["items"]:
            entry["warehouse_items"][item] = (
                entry["warehouse_items"].get(item, 0) + count
            )


def _record_library_stats(
    stats: dict | None, source: str, layout: dict
) -> None:
    """Учитывает книги зачарования на резных полках библиотеки."""
    if stats is None:
        return
    entry = _stats_entry(stats, source)
    entry["libraries"] += 1
    for item, count in layout["chest"]["items"]:
        items = entry["library_items"]
        items[item] = items.get(item, 0) + count
    for shelf in layout["chiseled"]:
        entry["chiseled_shelves"] += 1
        books = len(shelf["books"])
        entry["library_items"]["enchanted_book"] = (
            entry["library_items"].get("enchanted_book", 0) + books
        )


def _record_armory_stats(
    stats: dict | None, source: str, layout: dict
) -> None:
    """Учитывает сундуки, стойки и полки оружейной в статистике."""
    if stats is None:
        return
    entry = _stats_entry(stats, source)
    entry["armories"] += 1
    if "entrance_chest" in layout:
        entry["armory_chests"] += 1
        items = entry["armory_chest_items"]
        for item, count in layout["entrance_chest"]:
            items[item] = items.get(item, 0) + count
    for chest in layout["chests"]:
        entry["armory_chests"] += 1
        for item, count in chest["items"]:
            entry["armory_chest_items"][item] = (
                entry["armory_chest_items"].get(item, 0) + count
            )
    for stand in layout["armor_stands"]:
        entry["armory_armor_stands"] += 1
        for item, count in armor_loot_items(stand["loot"]):
            entry["armory_armor_items"][item] = (
                entry["armory_armor_items"].get(item, 0) + count
            )
    for shelf in layout["shelves"]:
        entry["armory_shelves"] += 1
        for item, count in shelf["items"]:
            entry["armory_shelf_items"][item] = (
                entry["armory_shelf_items"].get(item, 0) + count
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


BEDROOM_WINDOWS = {"far": (5, 0), "right": (3, 2), "left": (3, -2)}


def bedroom_structure_commands(
    face: str = "east",
    origin: tuple[int, int] = (0, 0),
    chest_loot: tuple[str, str, int] | None = None,
    *, interior: bool = True, torches: int = 1, window: str | None = "far",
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
    items = bedroom_chest_items(chest_loot, torches)
    chest += warehouse_chest_items_snbt(items)
    chest_comment = "# Справа от кровати — сундук лицом к выходу"
    if chest_loot is not None:
        weapon, food, food_count = chest_loot
        chest_comment += f" ({weapon}, {food} x{food_count}, shield, torch x{torches})"
    commands = [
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
        f"setblock {p(0, 1, 1)} minecraft:wall_torch[facing={exit_facing}] keep",
    ]
    if window:
        f, r = BEDROOM_WINDOWS[window]
        commands.append("# Окно из решёток высотой 2 блока")
        commands.extend(f"setblock {p(f, y, r)} minecraft:iron_bars[waterlogged=false]" for y in (1, 2))
    if interior:
        commands.extend((chest_comment, chest))
    return commands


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
    entity_tag: str | None = None, *, right_wall=False,
) -> list[str]:
    """Ставит на боковой стене часы в рамке с вероятностью 0.5.

    Рамка — сущность item_frame. Чтобы не использовать макро-функцию,
    summon выполняется в точном центре нужного блока после align xyz,
    а в NBT передаётся фиктивный block_pos [0,0,0], совпадающий с
    начальной позицией сущности при загрузке (иначе Minecraft ругается на
    недопустимую позицию). После загрузки summon сам переносит рамку в
    точку вызова, и Minecraft пересчитывает её block_pos и привязку к стене.
    """
    storage = f"{NAMESPACE}:{BEDROOM_FUNCTION_NAME}"
    facing = LEFT_DIRECTIONS[face] if right_wall else RIGHT_DIRECTIONS[face]
    facing_byte = FACING_BYTE_IDS[facing]
    center = rel_block_center(
        face, 3, 2, 1 if right_wall else -1, FRAME_CENTER_OFFSETS[facing], origin
    )
    tags = f',Tags:["{entity_tag}"]' if entity_tag else ""
    summon = (
        f"execute align xyz positioned {center} run "
        "summon minecraft:item_frame ~ ~ ~ "
        "{block_pos:[I;0,0,0],"
        f"Facing:{facing_byte}b,"
        f'Item:{{id:"minecraft:clock",count:1}}{tags}}}'
    )
    commands = [f"# Часы в рамке на боковой стене (Facing: {facing})"]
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
    color: str,
    face: str = "east",
    origin: tuple[int, int] = (0, 0),
) -> list[str]:
    """Ставит кровать у дальней стены, изголовьем к окну."""
    bed_facing = rotate_facing(face, "east")
    foot = rel(face, 3, 0, 0, origin)
    head = rel(face, 4, 0, 0, origin)
    return [
        f"# Кровать у дальней стены, изголовьем к окну (цвет: {color})",
        f"setblock {foot} minecraft:{color}_bed[part=foot,facing={bed_facing},occupied=false]",
        f"setblock {head} minecraft:{color}_bed[part=head,facing={bed_facing},occupied=false]",
    ]


def _potion_entry(slot: int, effect: str, *, splash=False) -> str:
    item = "splash_potion" if splash else "potion"
    return (
        f'{{id:"minecraft:{item}",count:1,Slot:{slot}b,'
        f'components:{{"minecraft:potion_contents":{{potion:"minecraft:{effect}"}}}}}}'
    )


CRATE_BARREL = "barrel[facing=up]"
CRATE_BASES = ("birch_planks", CRATE_BARREL)
CRATE_LIGHTS = ("torch", "lantern", "candle")


# Половина бочек без зелья, остальные поровну с лечением I или II.
CRATE_POTIONS = (None, None, "healing", "strong_healing")


def crate_loot_snbt(bottles: int, potion: str | None) -> str:
    items = [chest_item_snbt("glass_bottle", bottles, 0)]
    if potion:
        items.append(_potion_entry(1, potion))
    return "{Items:[" + ",".join(items) + "]}"


def roll_crate_loot(rng: random.Random) -> str:
    # Выбор добычи не должен сдвигать последовательность генерации комнат.
    loot_rng = random.Random(copy.copy(rng).getrandbits(64))
    return crate_loot_snbt(loot_rng.randint(1, 2), loot_rng.choice(CRATE_POTIONS))


def roll_lit_crate(rng: random.Random, f: int, r: int, *, in_pile: bool = False) -> dict:
    base = rng.choice(CRATE_BASES)
    light = rng.choice(CRATE_LIGHTS)
    if light == "candle":
        light = f"{rng.choice(CANDLE_TYPES)}[candles={rng.randint(1, 4)},lit=true]"
    loot = roll_crate_loot(rng) if base == CRATE_BARREL and not in_pile else ""
    return dict(f=f, r=r, blocks=[base], light=light, loot=loot)


def crate_commands(p, crate: dict) -> list[str]:
    f, r = crate["f"], crate["r"]
    commands = [
        f"setblock {p(f, y, r)} minecraft:{block}"
        for y, block in enumerate(crate["blocks"])
    ]
    if crate.get("loot"):
        commands[0] += crate["loot"]
    if crate["light"]:
        commands.append(f"setblock {p(f, 1, r)} minecraft:{crate['light']}")
    return commands


def bedroom_crate_commands(
    rng: random.Random | None = None,
    face: str = "east",
    origin: tuple[int, int] = (0, 0),
) -> list[str]:
    p = lambda f, u, r: rel(face, f, u, r, origin)
    if rng is not None:
        return crate_commands(p, roll_lit_crate(rng, 4, -1))

    storage = f"{NAMESPACE}:{BEDROOM_FUNCTION_NAME}"
    commands = ["# Ящик со светильником слева от кровати"]
    for field, size in (("base", len(CRATE_BASES)), ("light", len(CRATE_LIGHTS)),
                        ("bottles", 2), ("potion", len(CRATE_POTIONS)),
                        ("candle_color", len(CANDLE_TYPES)), ("candle_count", 4)):
        commands.append(
            f"execute store result storage {storage} {field} int 1 "
            f"run random value 1..{size} {NAMESPACE}:bedroom_{field}"
        )
    for index, base in enumerate(CRATE_BASES, 1):
        if base == CRATE_BARREL:
            for bottles in (1, 2):
                for roll, potion in enumerate(CRATE_POTIONS, 1):
                    commands.append(
                        f"execute if data storage {storage} "
                        f"{{base:{index},bottles:{bottles},potion:{roll}}} "
                        f"run setblock {p(4, 0, -1)} minecraft:{base}"
                        f"{crate_loot_snbt(bottles, potion)}"
                    )
            continue
        commands.append(
            f"execute if data storage {storage} {{base:{index}}} "
            f"run setblock {p(4, 0, -1)} minecraft:{base}"
        )
    pos = p(4, 1, -1)
    for index, light in enumerate(CRATE_LIGHTS, 1):
        if light != "candle":
            commands.append(
                f"execute if data storage {storage} {{light:{index}}} "
                f"run setblock {pos} minecraft:{light}"
            )
            continue
        for color, candle in enumerate(CANDLE_TYPES, 1):
            for count in range(1, 5):
                commands.append(
                    f"execute if data storage {storage} "
                    f"{{light:{index},candle_color:{color},candle_count:{count}}} "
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
    commands = ["# Стойка со случайной бронёй в углу справа от входа"]
    # Сначала преобразуем два броска в индексы, чтобы не повторять summon
    # для каждого сочетания весов материала и маски.
    for field, weights in (("armor_set", ARMOR_SET_WEIGHTS), ("armor_mask", ARMOR_MASK_WEIGHTS)):
        commands.append(
            f"execute store result storage {storage} armor_roll int 1 "
            f"run random value 1..{sum(weights)} {NAMESPACE}:bedroom_{field}"
        )
        roll = 0
        for index, weight in enumerate(weights, start=1):
            for _ in range(weight):
                roll += 1
                commands.append(
                    f"execute if data storage {storage} {{armor_roll:{roll}}} "
                    f"run data modify storage {storage} {field} set value {index}"
                )
    for index, armor in enumerate(ARMOR_SETS, start=1):
        for bits in ARMOR_MASKS:
            nbt = armor_stand_nbt(armor, bits, yaw, entity_tag)
            commands.append(
                f"execute if data storage {storage} {{armor_set:{index},armor_mask:{bits}}} "
                f"align xyz positioned {pos} run summon minecraft:armor_stand ~ ~ ~ {nbt}"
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


def generate_staircase_type1_commands(
    face: str, origin: tuple[int, int] = (0, 0)
) -> list[str]:
    return _staircase_commands(face, origin, turned=False)


def generate_staircase_type2_commands(
    face: str, origin: tuple[int, int] = (0, 0)
) -> list[str]:
    return _staircase_commands(face, origin, turned=True)


def _staircase_commands(face: str, origin: tuple[int, int], turned: bool) -> list[str]:
    """Полный оборот вокруг опоры 1×2 с подъёмом на 7 блоков."""
    p = lambda f, y, r: rel(face, f, y, r, origin)  # noqa: E731
    commands = [
        f"fill {p(1, -2, -1)} {p(8, STAIRCASE_TOP, 5)} minecraft:stone_bricks",
        f"fill {p(2, 0, 0)} {p(7, STAIRCASE_TOP - 1, 4)} minecraft:air",
        f"fill {p(4, 0, 2)} {p(5, STAIRCASE_TOP - 1, 2)} minecraft:stone_bricks",
        f"fill {p(2, -1, 0)} {p(2, -1, 1)} minecraft:oak_planks",
    ]

    # Каждый ряд ступеней и каждая площадка опираются на каменное основание.
    # Координаты прямоугольников заданы парами (вперёд, вправо).
    for f1, r1, f2, r2, y, direction in (
        (3, 0, 3, 1, 0, "east"),
        (4, 0, 4, 1, 1, "east"),
        (5, 0, 5, 1, 2, "east"),
        (6, 0, 7, 1, 2, None),
        (6, 2, 7, 2, 3, "south"),
        (6, 3, 7, 4, 3, None),
        (5, 3, 5, 4, 4, "west"),
        (4, 3, 4, 4, 5, "west"),
        (2, 3, 3, 4, 5, None),
        (2, 2, 3, 2, 6, "north"),
        (2, 0, 3, 1, 6, None),
    ):
        # Верхняя площадка нависает над входом.
        if y > 0 and not (y == FLOOR_HEIGHT - 1 and direction is None):
            commands.append(f"fill {p(f1, 0, r1)} {p(f2, y - 1, r2)} minecraft:stone_bricks")
        block = "oak_planks"
        if direction:
            block = f"oak_stairs[facing={rotate_facing(face, direction)},half=bottom]"
        commands.append(f"fill {p(f1, y, r1)} {p(f2, y, r2)} minecraft:{block}")

    for y in (0, FLOOR_HEIGHT):
        if turned and y:
            commands.append(f"fill {p(2, y, -1)} {p(3, y + 2, -1)} minecraft:air")
            continue
        commands.append(f"fill {p(1, y, 0)} {p(1, y + 2, 1)} minecraft:air")
    commands.append(
        f"setblock {p(7, 6, 2)} minecraft:wall_torch[facing={rotate_facing(face, 'west')}]"
    )
    return commands


def generate_staircase_type3_commands(
    face: str, origin: tuple[int, int] = (0, 0), length: int = STAIRCASE3_MIN_LENGTH, rise: int = 2,
    *, roof_exit: bool = False,
) -> list[str]:
    """Две ступени между площадками. При спуске меняем местами концы марша."""
    if rise not in (-2, 2) or length < STAIRCASE3_MIN_LENGTH:
        raise ValueError("Лестнице типа 3 нужны перепад ±2 и длина от четырёх блоков")
    end = length + 2
    uphill = face if rise > 0 else OPPOSITE_DIRECTIONS[face]

    def p(f, y, r):
        return rel(face, f if rise > 0 else end + 1 - f, y + min(0, rise), r, origin)

    commands = []
    for f in range(1, end + 1):
        height = min(2, max(0, f - 2))
        # На нижней площадке подпол уже образован крышей.
        base = max(height - 2, -1) if roof_exit else height - 2
        commands.append(
            f"fill {p(f, base, -1)} {p(f, height+4, 1)} minecraft:stone_bricks"
        )
        if f in (1, end):
            commands.append(f"fill {p(f, height, 0)} {p(f, height+1, 0)} minecraft:air")
            continue
        commands.append(f"fill {p(f, height, 0)} {p(f, height+3, 0)} minecraft:air")
        block = f"oak_stairs[facing={uphill},half=bottom]" if f in (3, 4) else "oak_planks"
        commands.append(f"setblock {p(f, height-1, 0)} minecraft:{block}")
    return commands


def corridor_door_forward(length: int) -> int:
    """Координата forward двери в середине длинной стены коридора."""
    return 2 + (length - 1) // 2


def corridor_torch_commands(
    rng: random.Random | None, entrance: str, exit_: str,
) -> list[str]:
    """Один бросок на коридор. Без света 70%, один источник 26%, оба 4%."""
    def torches(roll: int) -> list[str]:
        if roll <= 4:
            return [entrance, exit_]
        if roll <= 30:
            return [entrance if roll % 2 else exit_]
        return []

    if rng is not None:
        return torches(rng.randint(1, 100))

    storage = f"{NAMESPACE}:corridor_light"
    return [
        f"execute store result storage {storage} roll int 1 "
        f"run random value 1..100 {storage}",
        *(
            f"execute if data storage {storage} {{roll:{roll}}} run {cmd}"
            for roll in range(1, 101)
            for cmd in torches(roll)
        ),
    ]


def generate_bridge_type1_commands(
    face: str, origin: tuple[int, int], length: int
) -> list[str]:
    """Открытый пролёт между общими порогами соседних помещений."""
    def p(f, y, r):
        return rel(face, f, y, r, origin)

    end = length + 1
    return [
        f"fill {p(2, -1, -1)} {p(end, -1, 1)} minecraft:oak_planks",
        f"fill {p(2, 0, -1)} {p(end, 4, 1)} minecraft:air",
        *(f"fill {p(2, 0, r)} {p(end, 0, r)} minecraft:oak_fence" for r in (-1, 1)),
    ]


def generate_bridge_type2_commands(
    face: str, origin: tuple[int, int], length: int
) -> list[str]:
    return _wall_bridge_commands(face, origin, length, BRIDGE_WIDTHS[BRIDGE2_FUNCTION_NAME])


def generate_bridge_type3_commands(
    face: str, origin: tuple[int, int], length: int
) -> list[str]:
    return _wall_bridge_commands(face, origin, length, BRIDGE_WIDTHS[BRIDGE3_FUNCTION_NAME])


def _wall_bridge_commands(face, origin, length, width):
    """Мост из материала стен с одной подпоркой под каждым торцом."""
    def p(f, y, r):
        return rel(face, f, y, r, origin)

    end = length + 1
    edge = width // 2
    commands = [
        f"fill {p(2, 0, -edge)} {p(end, 4, edge)} minecraft:air",
        f"fill {p(2, -1, 1-edge)} {p(end, -1, edge-1)} minecraft:stone_bricks",
    ]
    for r in (-edge, edge):
        commands.append(f"fill {p(2, -1, r)} {p(end, -1, r)} minecraft:stone_brick_slab[type=top]")
        commands.append(f"fill {p(2, 0, r)} {p(end, 0, r)} minecraft:stone_brick_wall")
    for f, direction in ((2, OPPOSITE_DIRECTIONS[face]), (end, face)):
        commands.append(f"setblock {p(f, -2, 0)} minecraft:stone_brick_stairs[half=top,facing={direction}]")
    return commands


def wall_openings(face, origin, f, r, length, *, across=False, y=3):
    """Отверстия в верхнем ряду стены вдоль forward или right."""
    # Ступень идёт вдоль стены, чтобы нижняя выемка была сквозной.
    facing = RIGHT_DIRECTIONS[face] if across else face
    commands = []
    for offset in range(length):
        pos = rel(face, f if across else f + offset, y, r + offset if across else r, origin)
        commands.append(f"setblock {pos} minecraft:stone_brick_stairs[half=top,facing={facing}]")
    return commands


def corridor_shell_commands(
    face: str,
    length: int,
    origin: tuple[int, int] = (0, 0),
    half_width: int = 1,
    rng: random.Random | None = None, lava=False,
) -> list[str]:
    """Строит оболочку коридора: подпол, пол, стены, потолок, проёмы и факелы.

    Внутренняя ширина — 2*half_width + 1 (1, 3 или 5 блоков), длина внутри length блоков, высота 4.
    Внутри коридора forward=2..length+1, right=-half_width..half_width,
    высота y=0..3. Вход и выход — проёмы по центру узких стен (1 блок
    шириной, 2 высотой).
    """
    end = length + 1
    outer_far = length + 2
    r_in = half_width
    r_out = half_width + 1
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
    ] + (straight_corridor_lighting_and_trap(rng, face, origin, end, (-half_width, half_width), lava) if half_width else [])


def corridor_trap_positions(length):
    mid = corridor_door_forward(length)
    # Центр и четыре боковые клетки помещаются даже на перекрёстке 3×3.
    near, far = 2 + length // 4, length + 1 - length // 4
    if length == 4:
        near, far = 2, 5  # Оставляем промежуток между соседними плитами.
    return [(mid, 0), (near, -1), (far, 1), (near, 1), (far, -1)]


TRAP_COVER = "minotaurus_trap_cover"
TRAP_BLOCKS = (" minecraft:oak_pressure_plate", " minecraft:magma_block")


def trap_targets(length, plates, plate):
    """Сигнал от блока под плитой не должен запускать соседнюю ловушку."""
    f, r = plate
    targets = [plate]
    for df, dr in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        x, z = f + df, r + dr
        if 2 <= x <= length + 1 and -1 <= z <= 1 and all(
            abs(x - a) + abs(z - b) > 1 for a, b in plates if (a, b) != plate
        ):
            targets.append((x, z))
    return targets


def trap_cover(position):
    return (
        f"execute align xyz positioned {position} run summon minecraft:block_display ~ ~ ~ "
        f'{{Tags:["{MAZE_ENTITY_TAG}","{TRAP_COVER}"],block_state:{{id:"minecraft:oak_planks"}},'
        'transformation:{translation:[0f,0f,0f],scale:[1f,0.002f,1f],'
        'left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}'
    )


def corridor_lighting_and_trap(rng, face, origin, length, exit_pos, exit_facing, *, corners=None):
    entrance = rel(face, 2, 2, 0, origin)
    if corners:
        entrance, exit_pos = (rel(face, f, -1, r, origin) for f, r in corners)
        first = last = "minecraft:lava_cauldron"
    else:
        first = f"minecraft:wall_torch[facing={face}]"
        last = f"minecraft:wall_torch[facing={exit_facing}]"
    commands = corridor_torch_commands(rng, f"setblock {entrance} {first}", f"setblock {exit_pos} {last}")
    if rng is not None and commands:
        return commands

    positions = corridor_trap_positions(length)
    condition = ""
    if rng is not None:
        positions = positions[:rng.randint(1, len(positions))]
    else:
        storage = f"{NAMESPACE}:corridor_traps"
        if corners:
            condition = (f"execute unless block {entrance} minecraft:lava_cauldron "
                         f"unless block {exit_pos} minecraft:lava_cauldron")
        else:
            condition = f"execute if block {entrance} minecraft:air if block {exit_pos} minecraft:air"
        commands.append(
            f"{condition} run execute store result storage {storage} count int 1 "
            f"run random value 1..{len(positions)} {storage}"
        )

    if corners:
        for index, (f, r) in enumerate(positions):
            if rng is None and index:
                condition += f" unless data storage {storage} {{count:{index}}}"
            prefix = f"{condition} run " if condition else ""
            commands.append(f"{prefix}setblock {rel(face, f, -1, r, origin)} minecraft:magma_block")
        return commands

    # Раздатчик равновероятно выбирает один из непустых слотов.
    trap_items = (
        ('arrow', '"minecraft:custom_data":{minotaurus_trap:1b}'),
        ('tipped_arrow', '"minecraft:custom_data":{minotaurus_trap:1b},'
                         '"minecraft:potion_contents":{potion:"minecraft:poison"}'),
        ('arrow', '"minecraft:custom_data":{minotaurus_trap:1b,flaming:1b}'),
    )
    arrows = ",".join(
        f'{{id:"minecraft:{item}",count:64,Slot:{slot}b,components:{{{components}}}}}'
        for slot, (item, components) in enumerate(trap_items * 3)
    )
    # Условие замка не выполняется ни для одного допустимого размера стека.
    dispenser = f"minecraft:dispenser[facing=up]{{lock:{{count:999}},Items:[{arrows}]}}"
    for index, (f, r) in enumerate(positions):
        if rng is None and index:
            condition += f" unless data storage {storage} {{count:{index}}}"
        prefix = f"{condition} run " if condition else ""
        plate = f, r
        if rng is not None:
            choices = [("", rng.choice(trap_targets(length, positions, plate)))]
        else:
            # При добавлении плит список только сокращается. Нумеруем сначала
            # места, доступные даже при максимальном числе ловушек.
            targets = []
            for count in range(len(positions), index, -1):
                available = trap_targets(length, positions[:count], plate)
                targets.extend(cell for cell in available if cell not in targets)
                select = (f"run data modify storage {storage} target set value 1"
                          if len(targets) == 1 else
                          f"store result storage {storage} target int 1 "
                          f"run random value 1..{len(targets)} {storage}")
                commands.append(f"{condition} if data storage {storage} {{count:{count}}} {select}")
            choices = [
                (f"{condition} if data storage {storage} {{target:{n}}} run ", cell)
                for n, cell in enumerate(targets, 1)
            ]
        for guard, (x, z) in choices:
            commands.append(f"{guard}setblock {rel(face, x, -1, z, origin)} {dispenser}")
            commands.append(guard + trap_cover(rel(face, x, 0, z, origin)))
        commands.append(f"{prefix}setblock {rel(face, f, 0, r, origin)} minecraft:oak_pressure_plate")
    return commands


def straight_corridor_lighting_and_trap(rng, face, origin, end, sides=(-1, 1), lava=False):
    return corridor_lighting_and_trap(
        rng, face, origin, end - 1, rel(face, end, 2, 0, origin), OPPOSITE_DIRECTIONS[face],
        corners=((2, sides[0]), (end, sides[1])) if lava else None,
    )


def corridor_structure_commands(
    face: str,
    length: int,
    origin: tuple[int, int] = (0, 0),
    door_side: str | None = None,
    rng: random.Random | None = None, lava=False, *, side_doors=(),
) -> list[str]:
    """Строит коридор типа 1 (или типа 3 при заданной door_side).

    Ширина внутри 3, длина внутри length блоков. Координаты относительны
    игрока и повёрнуты по стороне света face: вперёд — направление от
    игрока, вправо — по часовой стрелке от него. Внутри коридора
    forward=2..length+1, right=-1..1, высота y=0..3. Пол, стены, потолок,
    основание и подпол — как у спальни. Вход и выход — проёмы по центру
    узких стен (1 блок шириной, 2 высотой). Если door_side задана
    ("left" или "right"), в середине соответствующей длинной стены
    делается открытый боковой проход без двери и без факела (1 блок
    шириной, 2 высотой) — коридор типа 3. Если заданы side_doors,
    боковые проёмы берутся из плана вместо единственного центрального.
    """
    p = lambda f, u, r: rel(face, f, u, r, origin)  # noqa: E731
    commands = corridor_shell_commands(face, length, origin, half_width=1, rng=rng, lava=lava)
    if side_doors:
        # The editor can join several branches to one straight section. Use
        # the transformed door cells so the openings rotate with the building.
        for direction, wall_r in ((LEFT_DIRECTIONS[face], -2), (RIGHT_DIRECTIONS[face], 2)):
            if not any(d["dir"] == direction for d in side_doors):
                commands += wall_openings(face, origin, 2, wall_r, length)
        for door in side_doors:
            x, z = door["cell"]
            commands.extend(f"setblock ~{x} ~{y} ~{z} minecraft:air" for y in (0, 1))
        return commands
    for side, wall_r in (("left", -2), ("right", 2)):
        if side != door_side:
            commands += wall_openings(face, origin, 2, wall_r, length)
    if door_side is not None:
        door_r = 2 if door_side == "right" else -2
        door_f = corridor_door_forward(length)
        commands += [
            f"# Боковой проход без двери посередине "
            f"{'правой' if door_side == 'right' else 'левой'} длинной стены",
            f"setblock {p(door_f, 0, door_r)} minecraft:air",
            f"setblock {p(door_f, 1, door_r)} minecraft:air",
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
    rng: random.Random | None = None, lava=False,
) -> list[str]:
    """Строит коридор типа 4: ширина 5, высота 4, двойная дверь.

    Двери — по центру одной из длинных стен (2 блока шириной, 2 высотой).
    """
    half_width = CORRIDOR4_WIDTH // 2
    door_r = half_width + 1 if door_side == "right" else -(half_width + 1)
    door_f1, door_f2 = corridor_type4_door_forwards(length)
    door_facing = corridor_type4_door_facing(face, door_side)
    hinge1, hinge2 = corridor_type4_door_hinges(face, door_side)
    p = lambda f, u, r: rel(face, f, u, r, origin)  # noqa: E731
    commands = corridor_shell_commands(
        face, length, origin, half_width=half_width, rng=rng, lava=lava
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
    commands = ["# Картины на стене напротив двери (нижний край на высоте 2)"]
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


def fill_vases(
    rng: random.Random, cells: list[tuple[int, int]]
) -> list[tuple[int, int, str]]:
    items = rng.choices(tuple(VASE_LOOT), weights=tuple(VASE_LOOT.values()), k=len(cells))
    return [
        (f, r, rng.choice(VASE_SHERDS) if item == "sherd" else item)
        for (f, r), item in zip(sorted(cells), items)
    ]


def vase_block(item: str) -> str:
    return f'minecraft:decorated_pot{{item:{{id:"minecraft:{item}",count:1}}}}'


def roll_corridor_vases(
    rng: random.Random, candidates: list[tuple[int, int]]
) -> list[tuple[int, int, str]]:
    """Случайные 0–10 ваз среди клеток пола под стенами."""
    if not candidates:
        return []
    count = rng.randint(
        CORRIDOR_VASE_MIN, min(CORRIDOR_VASE_MAX, len(candidates))
    )
    return fill_vases(rng, rng.sample(candidates, count))


def corridor_vase_commands(
    face: str,
    vases: list[tuple[int, int, str]],
    origin: tuple[int, int] = (0, 0),
) -> list[str]:
    """Вазы на полу под стенами (клетки (forward, right))."""
    commands = [
        f"# Вазы под стенами ({len(vases)} шт., "
        f"{CORRIDOR_VASE_MIN}–{CORRIDOR_VASE_MAX})"
    ]
    for fwd, right, item in vases:
        commands.append(
            f"setblock {rel(face, fwd, 0, right, origin)} "
            f"{vase_block(item)}"
        )
    return commands


def corridor5_vase_candidates(
    width: int, length: int, turn_side: str, lava=False, *, second_length=None
) -> list[tuple[int, int]]:
    """Клетки пола под стенами Г-образного коридора типа 5.

    Вазы ставятся только в коридорах шире 3 блоков и без двойных дверей
    (Г-образный коридор типа 5); клетки у входного и выходного проёмов и
    в дальнем углу исключаются.
    """
    if width <= CORRIDOR_VASE_MIN_WIDTH_EXCLUSIVE:
        return []
    g = corridor5_geometry(width, length, turn_side, second_length)

    def rect_cells(rect: tuple[int, int, int, int]) -> set[tuple[int, int]]:
        f0, f1, r0, r1 = rect
        return {
            (f, r)
            for f in range(f0, f1 + 1)
            for r in range(r0, r1 + 1)
        }

    interior = rect_cells(g["a_interior"]) | rect_cells(g["b_interior"])
    exit_f, _ = g["exit_door"]
    excluded = {
        (2, 0),
        (exit_f, g["b_far_r"]),
        g["long_walls_corner"],
    }
    if lava:
        excluded.add((2, g["rmin"]))
    # Резервируем все пять возможных ловушек, в том числе при выборе в игре.
    plates = corridor_trap_positions(length)
    for i, plate in enumerate(plates, 1):
        excluded.update(trap_targets(length, plates[:i], plate))
    candidates = []
    for f, r in interior:
        if (f, r) in excluded:
            continue
        if any(
            (f + df, r + dr) not in interior
            for df, dr in ((1, 0), (-1, 0), (0, 1), (0, -1))
        ):
            candidates.append((f, r))
    return sorted(candidates)


def generate_corridor_commands(
    seed: int | None = None, face: str = "east", lava=False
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
        commands += corridor_structure_commands(face, length, rng=rng, lava=lava)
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
        for cmd in corridor_structure_commands(face, length, lava=lava):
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


CORRIDOR2_SIZES = range(3, 8)
# Narrow gaps with staggered doors need room along the wall, not across it.
PLAN_JUNCTION_SIZES = [(n, n) for n in CORRIDOR2_SIZES] + [
    (width, length) for length in (4, 5, 6) for width in range(length+1, 11)]
MAX_JUNCTION_SPAN = max(w for w, _ in PLAN_JUNCTION_SIZES) + 1


def _junction_positions(size, width=None):
    """Distances from the left or near corner along the four local walls."""
    lo, _ = library_r_extents(width or size)
    mid = corridor_door_forward(size) - 1
    return (1-lo, 1-lo, mid, mid)


def corridor_type2_structure_commands(
    face: str = "east", origin: tuple[int, int] = (0, 0), size: int = 3,
    rng: random.Random | None = None, lava=False, *, positions=None, width=None,
) -> list[str]:
    """Перекрёсток с четырьмя проёмами 1×2."""
    p = lambda f, u, r: rel(face, f, u, r, origin)  # noqa: E731
    lo, hi = library_r_extents(width or size)
    far = size + 2
    near, back, left, right = positions or _junction_positions(size, width)
    commands = [
        f"# Коридор типа 2 в направлении {face}: {width or size}x{size}x4",
        f"fill {p(1, -2, lo-1)} {p(far, 4, hi+1)} minecraft:stone_bricks",
        f"fill {p(2, -1, lo)} {p(far-1, -1, hi)} minecraft:oak_planks",
        f"fill {p(2, 0, lo)} {p(far-1, 3, hi)} minecraft:air",
    ]
    for f, r in ((1, lo-1+near), (far, lo-1+back), (left+1, lo-1), (right+1, hi+1)):
        for y in (0, 1):
            commands.append(f"setblock {p(f, y, r)} minecraft:air")
    return commands + straight_corridor_lighting_and_trap(rng, face, origin, far - 1, (lo, hi), lava)


def corridor_type2_cobweb_commands(
    rng: random.Random | None = None,
    face: str = "east",
    origin: tuple[int, int] = (0, 0),
    size: int = 3, *, width=None,
) -> list[str]:
    """Паутина на потолке вне центра."""
    storage = f"{NAMESPACE}:{CORRIDOR2_FUNCTION_NAME}"
    lo, hi = library_r_extents(width or size)
    cells = [
        (fwd, right)
        for fwd in range(2, size + 2)
        for right in range(lo, hi + 1)
        if (fwd, right) != (corridor_door_forward(size), 0)
    ]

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
    # Второй выбор из N−1 клеток. При совпадении берём последнюю,
    # чтобы не перечислять все пары клеток в каждом перекрёстке.
    for pick in (1, 2):
        condition = ("unless data storage " + storage + " {cobweb_count:0}"
                     if pick == 1 else "if data storage " + storage + " {cobweb_count:2}")
        options = cells if pick == 1 else cells[:-1]
        commands.append(
            f"execute {condition} store result storage {storage} pick{pick} int 1 "
            f"run random value 1..{len(options)} {NAMESPACE}:corridor_type2_cobweb_pick"
        )
        for i, cell in enumerate(options, 1):
            check = f"execute {condition} if data storage {storage} {{pick{pick}:{i}}}"
            if pick == 2:
                commands.append(
                    f"{check} if data storage {storage} {{pick1:{i}}} run {place((cells[-1],))[0]}"
                )
                check += f" unless data storage {storage} {{pick1:{i}}}"
            commands.append(f"{check} run {place((cell,))[0]}")
    return commands


def generate_corridor_type3_commands(
    seed: int | None = None, face: str = "east", lava=False
) -> list[str]:
    """Возвращает строки функции minotaurus:corridor_type3.

    Коридор как типа 1, но с открытым боковым проходом без двери
    посередине одной из длинных стен (левой или правой). Длина внутри и
    сторона прохода выбираются случайно: с seed — детерминированно при
    сборке датапака, без seed — в игре командами random value.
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
            f"# Длина внутри: {length}, боковой проход: {door_side}"
        )
        commands += corridor_structure_commands(
            face, length, door_side=door_side, rng=rng, lava=lava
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
        "и сторона бокового прохода",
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
            commands.append(f"# Длина {length}, боковой проход: {door_side}")
            for cmd in corridor_structure_commands(
                face, length, door_side=door_side, lava=lava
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
    seed: int | None = None, face: str = "east", *, build_seed: int | None = None, lava=False
) -> list[str]:
    """Возвращает строки функции minotaurus:corridor_type4.

    Ширина внутри 5 блоков, длина 6, 8 или 10 блоков. На одной из длинных
    стен — двойная дверь, на стене напротив двери —
    картины на высоте 2 (высотой 1 или 2 блока, не ближе 1 блока к углу и
    с 2 блоками между картинами). Вазы не ставятся: в коридоре двойная
    дверь. С seed длина, сторона двери и картины выбираются
    детерминированно при сборке датапака; без seed длина и сторона двери —
    случайно в игре, картины — при сборке датапака.
    """
    rng = random.Random(seed) if seed is not None else random.Random(build_seed)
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
            face, length, door_side=door_side, rng=rng, lava=lava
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
                face, length, door_side=door_side, lava=lava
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


def corridor5_r_extents(width: int) -> tuple[int, int]:
    """Границы интерьера коридора типа 5 по оси right (вход — right=0)."""
    rmin = -(width // 2)
    return rmin, rmin + width - 1


def corridor5_geometry(
    width: int, length: int, turn_side: str, second_length: int | None = None
) -> dict:
    """Геометрия Г-образного коридора типа 5 в локальных клетках (f, r).

    Основная часть идёт вперёд (f), повёрнутая — в сторону turn_side
    ("left"/"right"). Обе части имеют внутреннюю ширину width и
    перекрываются угловым квадратом width x width:
    основная часть — f=2..length+1, r=rmin..rmax; повёрнутая начинается
    в последних width клетках основной части (f=f_corner..f_far) и идёт
    в сторону поворота на second_length клеток по r (по умолчанию length).
    Возвращает прямоугольники оболочки/интерьера, координаты выходного
    проёма, стены и клетку угла длинных стен (внешнего угла поворота).
    """
    if second_length is None:
        second_length = length
    rmin, rmax = corridor5_r_extents(width)
    rw_min, rw_max = rmin - 1, rmax + 1
    outer_far = length + 2
    f_far = length + 1
    f_corner = f_far - width + 1
    f_center = f_corner + width // 2
    a_outer = (1, outer_far, rw_min, rw_max)
    a_interior = (2, f_far, rmin, rmax)
    if turn_side == "right":
        b_far_r = rmin + second_length - 1
        wall_r = b_far_r + 1
        b_outer = (f_corner - 1, outer_far, rmax + 1, wall_r)
        b_interior = (f_corner, f_far, rmin, b_far_r)
        # Внешний угол поворота: угол двух длинных стен — дальней
        # (f=outer_far) и верхней (r=rw_min); клетка внутри у него —
        # (f_far, rmin), соседняя по двум стенам с угловым блоком.
        long_walls_corner = (f_far, rmin)
    else:
        b_far_r = rmax - second_length + 1
        wall_r = b_far_r - 1
        b_outer = (f_corner - 1, outer_far, wall_r, rmin - 1)
        b_interior = (f_corner, f_far, b_far_r, rmax)
        # Внешний угол поворота: дальней (f=outer_far) и нижней
        # (r=rw_max) длинных стен; клетка внутри у него — (f_far, rmax).
        long_walls_corner = (f_far, rmax)
    return {
        "width": width,
        "length": length,
        "turn_side": turn_side,
        "rmin": rmin,
        "rmax": rmax,
        "rw_min": rw_min,
        "rw_max": rw_max,
        "outer_far": outer_far,
        "f_far": f_far,
        "f_corner": f_corner,
        "f_center": f_center,
        "b_far_r": b_far_r,
        "second_length": second_length,
        "wall_r": wall_r,
        "a_outer": a_outer,
        "a_interior": a_interior,
        "b_outer": b_outer,
        "b_interior": b_interior,
        "long_walls_corner": long_walls_corner,
        "exit_door": (f_center, wall_r),
    }


def corridor5_structure_commands(
    face: str,
    length: int,
    origin: tuple[int, int] = (0, 0),
    width: int = 3,
    turn_side: str = "right",
    rng: random.Random | None = None, lava=False, *, second_length=None,
) -> list[str]:
    """Строит оболочку Г-образного коридора типа 5.

    Пол и потолок — из каменного кирпича/дубовых досок, как у остальных
    коридоров: подпол и основание из каменного кирпича, пол из дубовых
    досок, стены и потолок из каменного кирпича, высота интерьера 4.
    Вход и выход — проёмы 1 блок шириной и 2 высотой.
    """
    g = corridor5_geometry(width, length, turn_side, second_length)
    second_length = g["second_length"]
    p = lambda f, u, r: rel(face, f, u, r, origin)  # noqa: E731

    def rect(rect_tuple: tuple[int, int, int, int], u0: int, u1: int, block: str) -> str:
        f0, f1, r0, r1 = rect_tuple
        return f"fill {p(f0, u0, r0)} {p(f1, u1, r1)} {block}"

    a_outer = g["a_outer"]
    a_interior = g["a_interior"]
    b_outer = g["b_outer"]
    b_interior = g["b_interior"]
    exit_f, exit_r = g["exit_door"]
    exit_dir = (
        RIGHT_DIRECTIONS[face]
        if turn_side == "right"
        else LEFT_DIRECTIONS[face]
    )
    exit_torch_facing = OPPOSITE_DIRECTIONS[exit_dir]
    commands = [
        f"# Коридор типа 5 в направлении {face}: Г-образный, "
        f"ширина {width}, длина до угла {length}, поворот: {turn_side}",
        "# Подпол, основание, стены и потолок (каменный кирпич), пол (дубовые доски)",
        rect(a_outer, -2, -2, "minecraft:stone_bricks"),
        rect(a_outer, -1, -1, "minecraft:stone_bricks"),
        rect(a_interior, -1, -1, "minecraft:oak_planks"),
        rect(a_outer, 0, 3, "minecraft:stone_bricks"),
        rect(a_interior, 0, 3, "minecraft:air"),
        rect(a_outer, 4, 4, "minecraft:stone_bricks"),
        rect(b_outer, -2, -2, "minecraft:stone_bricks"),
        rect(b_outer, -1, -1, "minecraft:stone_bricks"),
        rect(b_interior, -1, -1, "minecraft:oak_planks"),
        rect(b_outer, 0, 3, "minecraft:stone_bricks"),
        rect(b_interior, 0, 3, "minecraft:air"),
        rect(b_outer, 4, 4, "minecraft:stone_bricks"),
        "# Вход и выход — проёмы 1 блок шириной, 2 высотой",
        f"setblock {p(1, 0, 0)} minecraft:air",
        f"setblock {p(1, 1, 0)} minecraft:air",
        f"setblock {p(exit_f, 0, exit_r)} minecraft:air",
        f"setblock {p(exit_f, 1, exit_r)} minecraft:air",
    ]
    outer_r = g["rw_min"] if turn_side == "right" else g["rw_max"]
    first_r = min(g["long_walls_corner"][1], g["b_far_r"])
    commands += wall_openings(face, origin, 2, outer_r, length)
    commands += wall_openings(face, origin, g["outer_far"], first_r, second_length, across=True)
    # Две внутренние стены поворота имеют один общий угловой блок.
    inner_r = g["rw_max"] if turn_side == "right" else g["rw_min"]
    inner_length = length - width
    commands += wall_openings(face, origin, 2, inner_r, inner_length)
    commands += wall_openings(
        face, origin, g["f_corner"] - 1, inner_r + 1 if turn_side == "right" else g["b_far_r"],
        second_length - width - 1, across=True,
    )
    return commands + corridor_lighting_and_trap(
        rng, face, origin, length, p(exit_f, 2, g["b_far_r"]), exit_torch_facing,
        corners=((2, g["rmin"]), g["long_walls_corner"]) if lava else None,
    )


def generate_corridor_type5_commands(
    seed: int | None = None, face: str = "east", *, build_seed: int | None = None, lava=False
) -> list[str]:
    """Возвращает строки функции minotaurus:corridor_type5.

    Г-образный коридор: ширина 3..5, длина каждой части до угла 6..9,
    поворот налево или направо. Вход и выход — проёмы 1 блок. При ширине
    больше 3 блоков под стенами на полу — 0–10 ваз (decorated_pot).
    С seed размеры, поворот, факелы и вазы выбираются
    детерминированно при сборке датапака; без seed размеры, поворот и
    факелы — случайно в игре, а вазы — при сборке датапака.
    """
    rng = random.Random(seed) if seed is not None else None
    layout_rng = rng if rng is not None else random.Random(build_seed)
    commands = [
        f"# Коридор типа 5 {NAMESPACE}:{CORRIDOR5_FUNCTION_NAME}, "
        f"версия генератора {VERSION}",
        f"# Face: {face}",
    ]
    if seed is not None:
        commands.append(f"# Seed: {seed}")
        width = rng.choice(CORRIDOR5_WIDTHS)
        length = rng.choice(CORRIDOR5_LENGTHS)
        turn_side = rng.choice(CORRIDOR5_TURN_SIDES)
        commands.append(
            f"# Ширина: {width}, длина до угла: {length}, "
            f"поворот: {turn_side}"
        )
        commands += corridor5_structure_commands(
            face, length, width=width, turn_side=turn_side, rng=rng, lava=lava
        )
        commands += corridor_vase_commands(
            face,
            roll_corridor_vases(
                layout_rng,
                corridor5_vase_candidates(width, length, turn_side, lava=lava),
            ),
        )
        return commands
    storage = f"{NAMESPACE}:{CORRIDOR5_FUNCTION_NAME}"
    commands += [
        f"# Случайные ширина {CORRIDOR5_WIDTHS[0]}..{CORRIDOR5_WIDTHS[-1]}, "
        f"длина {CORRIDOR5_LENGTHS[0]}..{CORRIDOR5_LENGTHS[-1]} до угла "
        "и сторона поворота",
        f"execute store result storage {storage} width int 1 "
        f"run random value {CORRIDOR5_WIDTHS[0]}..{CORRIDOR5_WIDTHS[-1]} "
        f"{NAMESPACE}:corridor_type5_width",
        f"execute store result storage {storage} length int 1 "
        f"run random value {CORRIDOR5_LENGTHS[0]}..{CORRIDOR5_LENGTHS[-1]} "
        f"{NAMESPACE}:corridor_type5_length",
        f"execute store result storage {storage} turn_side int 1 "
        f"run random value 1..{len(CORRIDOR5_TURN_SIDES)} "
        f"{NAMESPACE}:corridor_type5_turn_side",
    ]
    for width in CORRIDOR5_WIDTHS:
        for length in CORRIDOR5_LENGTHS:
            for side_index, turn_side in enumerate(
                CORRIDOR5_TURN_SIDES, start=1
            ):
                condition = (
                    f"{{width:{width},length:{length},"
                    f"turn_side:{side_index}}}"
                )
                commands.append(
                    f"# Ширина {width}, длина {length}, поворот: {turn_side}"
                )
                body = corridor5_structure_commands(
                    face, length, width=width, turn_side=turn_side, lava=lava
                ) + corridor_vase_commands(
                    face,
                    roll_corridor_vases(
                        layout_rng,
                        corridor5_vase_candidates(width, length, turn_side, lava=lava),
                    ),
                )
                for cmd in body:
                    if not cmd.startswith("#"):
                        commands.append(
                            f"execute if data storage {storage} {condition} "
                            f"run {cmd}"
                        )
    return commands


def generate_corridor_type2_commands(
    seed: int | None = None, face: str = "east", lava=False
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
    if rng is not None:
        return commands + _corridor2_commands(rng, face, (0, 0), rng.choice(CORRIDOR2_SIZES), lava=lava)
    storage = f"{NAMESPACE}:{CORRIDOR2_FUNCTION_NAME}"
    commands.append(
        f"execute store result storage {storage} size int 1 run random value "
        f"{min(CORRIDOR2_SIZES)}..{max(CORRIDOR2_SIZES)} {NAMESPACE}:corridor_type2_size"
    )
    for size in CORRIDOR2_SIZES:
        for cmd in _corridor2_commands(None, face, (0, 0), size, lava=lava):
            if not cmd.startswith("#"):
                commands.append(f"execute if data storage {storage} {{size:{size}}} run {cmd}")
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


def written_book_nbt(slot: int, book: dict) -> str:
    pages = json.dumps(book["pages"], ensure_ascii=False)
    return (
        f'{{id:"minecraft:written_book",count:1,Slot:{slot}b,'
        'components:{"minecraft:enchantment_glint_override":false,'
        '"minecraft:written_book_content":{'
        f'title:{snbt_string(book["title"])},author:{snbt_string(book["author"])},'
        f'pages:{pages}}}}}}}'
    )


def enchanted_book_nbt(slot: int, name: str, level: int) -> str:
    return (
        f'{{id:"minecraft:enchanted_book",count:1,Slot:{slot}b,'
        f'components:{{"minecraft:stored_enchantments":{{"minecraft:{name}":{level}}}}}}}'
    )


def library_chest_nbt(chest: dict) -> str:
    """Обычные книги, пустая книга с пером и книги со случайными чарами."""
    items = [
        f'{{id:"minecraft:book",count:{chest["books"]},Slot:0b}}',
        '{id:"minecraft:writable_book",count:1,Slot:1b}',
    ]
    for slot, (name, level) in enumerate(chest["enchantments"], start=2):
        items.append(enchanted_book_nbt(slot, name, level))
    for item, count in chest["items"]:
        items.append(chest_item_snbt(item, count, len(items)))
    return "{Items:[" + ",".join(items) + "]}"


def chiseled_bookshelf_nbt(books: dict[int, tuple[str, int]]) -> str:
    """Каждый занятый слот содержит книгу с одним зачарованием."""
    items = ",".join(
        enchanted_book_nbt(slot, name, level)
        for slot, (name, level) in books.items()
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
    rng: random.Random, width: int, length: int, *, window_walls=None
) -> dict:
    """Планирует внутреннее оформление библиотеки (относительные клетки)."""
    if width not in LIBRARY_SIZES or length not in LIBRARY_SIZES:
        raise ValueError("Стороны библиотеки должны быть 5, 7, 9 или 11 блоков")
    rmin, rmax = library_r_extents(width)
    outer_far = length + 2
    center_f, center_r = library_center(length, width)
    center = (center_f, center_r)

    # Окна из решёток: 0–3, по одному в центре стены (кроме стены с дверью).
    window_count = rng.randint(0, 3)
    windows = rng.sample(["far", "left", "right"], window_count)
    if window_walls is not None:
        windows = list(window_walls)

    # Книжные шкафы вдоль всех стен до потолка; не загораживают дверь и окна.
    window_spots = {
        "far": (outer_far - 1, 0),
        "left": (center_f, rmin),
        "right": (center_f, rmax),
    }
    window_cells = [window_spots[wall] for wall in windows]
    skip_front = {(2, 0), *window_cells}
    shelf_cells: list[tuple[int, int]] = []
    for f in range(2, outer_far):
        for r in range(rmin, rmax + 1):
            if f in (2, outer_far - 1) or r in (rmin, rmax):
                if (f, r) not in skip_front:
                    shelf_cells.append((f, r))
    # При стороне 5 блоков на стол уже действуют шкафы вдоль стен.
    # Четыре разрыва по осям оставляют проходы к столу и окнам.
    aisles = {(f, 0) for f in range(3, center_f)}
    if min(width, length) >= 7:
        shelf_cells.extend((center_f + df, r) for df in (-2, -1, 1, 2) for r in (-2, 2))
        aisles.update((center_f + df, dr) for df in (-1, 0, 1) for dr in (-1, 0, 1))
    shelf_set = set(shelf_cells)

    # Под потолком вдоль внутреннего края шкафов, вне проёмов и фонаря.
    cobweb_candidates = [
        (f, r)
        for f in range(3, outer_far - 1)
        for r in range(rmin + 1, rmax)
        if (f, r) != center
        and (f in (3, outer_far - 2) or r in (rmin + 1, rmax - 1))
    ]
    cobwebs = []
    for f, r in rng.sample(cobweb_candidates, rng.randint(0, 5)):
        cobwebs.append((f, 3, r))
        if rng.random() < 0.5:
            cobwebs.append((f, 2, r))

    # В библиотеке с окнами может стоять один стол картографа.
    cartography_table = None
    if window_cells and rng.random() < 0.5:
        cartography_table = rng.choice(window_cells)

    # Сундук сбоку от входа открывается со свободной клетки (3, 0).
    chest_cell = (3, rng.choice((-1, 1)))
    # Каждая следующая допустимая площадь повышает обе границы на один.
    tier = LIBRARY_AREAS.index(width * length)
    chest = {
        "cell": chest_cell,
        "items": [("experience_bottle", rng.randint(1 + tier, 3 + tier))],
        "books": rng.randint(1, 5),
        "enchantments": [
            (name, rng.randint(1, maximum))
            for name, maximum in rng.sample(LIBRARY_ENCHANTMENTS, rng.randint(1, 3))
        ],
    }

    # Свободные клетки пола для кафедр и свечей.
    floor_cells = [
        (f, r)
        for f in range(2, outer_far)
        for r in range(rmin, rmax + 1)
        if (f, r) not in shelf_set
        and (f, r) not in aisles
        and (f, r) != (2, 0)
        and (f, r) != center
        and (f, r) != cartography_table
        and (f, r) not in (chest_cell, (3, 0))
    ]

    def distance_to_shelf(cell: tuple[int, int]) -> int:
        f, r = cell
        return min(abs(f - sf) + abs(r - sr) for sf, sr in shelf_set)

    def near_first(cells: list[tuple[int, int]]) -> list[tuple[int, int]]:
        shuffled = list(cells)
        rng.shuffle(shuffled)
        return sorted(shuffled, key=distance_to_shelf)

    # Шкаф за лестницей оставляем без резных полок.
    ladder_options = [
        ((f, r), (f + df, r + dr), direction)
        for f, r in floor_cells
        if rmin < r < rmax and f < outer_far - 1
        if width == length == 5 or max(abs(f - center_f), abs(r)) > 1
        for df, dr, direction in ((1, 0, "east"), (-1, 0, "west"),
                                  (0, 1, "south"), (0, -1, "north"))
        if (f + df, r + dr) in shelf_set
    ]
    ladder_cell, ladder_shelf, ladder_direction = rng.choice(ladder_options)
    floor_cells.remove(ladder_cell)
    cobwebs = [(f, y, r) for f, y, r in cobwebs if (f, r) != ladder_cell]

    # На высоте 0 и 1 игра учитывает шкафы по периметру квадрата 5×5.
    # Сначала заполняем верхний ярус. В комнатах шириной или длиной 5
    # его хватает даже при открытых окнах. В 5×5 обходим лестницу.
    ring = [(f, r) for f, r in shelf_cells if max(abs(f - center_f), abs(r)) == 2]
    power = min(15, 15 * width * length // LIBRARY_AREAS[-2])
    shelf_bases = {cell: 2 for cell in ring}
    for y in (1, 0):
        for f, r in ring:
            gap = (center_f + int((f - center_f) / 2), int(r / 2))
            if gap == ladder_cell or (y == 0 and gap not in aisles):
                continue
            if power:
                shelf_bases[f, r] = y
                power -= 1
    assert power == 0

    # Резные полки среди книжных шкафов: минимум 1 на комнату.
    # Резные полки только у стен. В углах и за внутренними шкафами
    # нельзя достать книги с лицевой стороны.
    def accessible_wall(f, r):
        if f in (2, outer_far - 1):
            return (f + (1 if f == 2 else -1), r) not in shelf_set
        if r in (rmin, rmax):
            return (f, r + (1 if r == rmin else -1)) not in shelf_set
        return False

    all_shelf_blocks = [
        (f, r, y)
        for f, r in shelf_cells
        if (f, r) != ladder_shelf and accessible_wall(f, r)
        for y in range(2 if (f, r) in shelf_bases else 0, 4)
    ]
    max_chiseled = max(1, min(6, len(all_shelf_blocks) // 12))
    chiseled_count = rng.randint(1, max_chiseled)
    chiseled_cells = sorted(rng.sample(all_shelf_blocks, chiseled_count))
    chiseled = []
    for f, r, y in chiseled_cells:
        book_count = rng.randint(1, 5)
        slots = sorted(rng.sample(range(6), book_count))
        enchantments = rng.sample(LIBRARY_ENCHANTMENTS, book_count)
        books = {
            slot: (name, rng.randint(1, maximum))
            for slot, (name, maximum) in zip(slots, enchantments)
        }
        chiseled.append({"f": f, "r": r, "y": y, "books": books})

    # Число кафедр зависит от площади библиотеки.
    lectern_candidates = near_first(floor_cells)
    lectern_count = 1 if width * length < 40 else 2 if width * length < 70 else 3
    if lectern_count == 1:
        lecterns = lectern_candidates[:1]
    else:
        # При равных расстояниях выбор определяет перемешивание в near_first.
        nearby = [cell for cell in lectern_candidates if distance_to_shelf(cell) == 1]
        if len(nearby) < lectern_count:
            nearby = lectern_candidates

        def spacing(cells):
            return min((x - u) ** 2 + (z - v) ** 2
                       for (x, z), (u, v) in combinations(cells, 2))

        lecterns = list(max(combinations(nearby, lectern_count), key=spacing))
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
        "shelf_bases": shelf_bases,
        "chiseled": chiseled,
        "chest": chest,
        "cartography_table": cartography_table,
        "ladder": (ladder_cell, ladder_direction),
        "lecterns": lecterns,
        "candles": candles,
        "cobwebs": cobwebs,
    }


def library_structure_commands(
    face: str,
    origin: tuple[int, int],
    layout: dict,
    *, interior: bool = True,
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

    if not interior:
        return commands

    commands.append("# Книжные шкафы до потолка")
    for f, r in layout["shelf_cells"]:
        base = layout["shelf_bases"].get((f, r), 0)
        if base:
            commands.append(f"fill {p(f, 0, r)} {p(f, base - 1, r)} minecraft:oak_planks")
        commands.append(f"fill {p(f, base, r)} {p(f, 3, r)} minecraft:bookshelf")
    # Резные полки с книгами зачарования.
    if layout["chiseled"]:
        commands.append("# Резные полки с книгами зачарования")
        for shelf in layout["chiseled"]:
            f, r, y = shelf["f"], shelf["r"], shelf["y"]
            facing = _library_shelf_facing(face, f, r, length, width)
            nbt = chiseled_bookshelf_nbt(shelf["books"])
            states = chiseled_bookshelf_states(list(shelf["books"]))
            commands.append(
                f"setblock {p(f, y, r)} "
                f"minecraft:chiseled_bookshelf[facing={facing},{states}]{nbt}"
            )
    commands.append("# Стол зачарования в центре комнаты")
    commands.append(f"setblock {p(center_f, 0, center_r)} minecraft:enchanting_table")
    if layout["cartography_table"] is not None:
        f, r = layout["cartography_table"]
        commands.append(f"setblock {p(f, 0, r)} minecraft:cartography_table")
    chest = layout["chest"]
    f, r = chest["cell"]
    facing = RIGHT_DIRECTIONS[face] if r < 0 else LEFT_DIRECTIONS[face]
    commands.append(
        f"setblock {p(f, 0, r)} "
        f"minecraft:chest[facing={facing},type=single,waterlogged=false]"
        f"{library_chest_nbt(chest)}"
    )
    (f, r), direction = layout["ladder"]
    outward = OPPOSITE_DIRECTIONS[rotate_facing(face, direction)]
    commands.append(
        f"fill {p(f, 0, r)} {p(f, 3, r)} minecraft:ladder[facing={outward}]"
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
    # Паутина под потолком между шкафами.
    if layout["cobwebs"]:
        commands.append("# Паутина под потолком между шкафами")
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
    width = rng.choice(LIBRARY_SIZES)
    length = rng.choice(LIBRARY_SIZES)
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


def warehouse_r_extents(width: int) -> tuple[int, int]:
    """Границы интерьера склада по оси right (дверь — в клетке right=0)."""
    rmin = -(width // 2)
    return rmin, rmin + width - 1


def warehouse_center(length: int, width: int) -> tuple[int, int]:
    """Центральная клетка интерьера склада (forward, right)."""
    rmin, _ = warehouse_r_extents(width)
    return 2 + (length - 1) // 2, rmin + (width - 1) // 2


def _warehouse_crate(rng: random.Random) -> str:
    if rng.random() < 0.5:
        return "birch_planks"
    facing = rng.choice((*DIR_ORDER, "up", "down"))
    return f"barrel[facing={facing}]"


def _warehouse_pile(rng: random.Random, width: int, length: int) -> list[dict]:
    """Планирует стопки ящиков в центре склада."""
    if min(width, length) < 9:
        return []
    cf, cr = warehouse_center(length, width)
    # Крест с несколькими угловыми ящиками образует связную кучу.
    cells = [(cf, cr), (cf - 1, cr), (cf + 1, cr), (cf, cr - 1), (cf, cr + 1)]
    corners = [(cf + df, cr + dr) for df in (-1, 1) for dr in (-1, 1)]
    cells.extend(rng.sample(corners, rng.randint(0, 3)))
    upper = rng.sample(cells, rng.randint(0, len(cells) // 2))
    pile = []
    for f, r in cells:
        if (f, r) not in upper and rng.random() < 0.25:
            pile.append(roll_lit_crate(rng, f, r, in_pile=True))
        else:
            height = 2 if (f, r) in upper else 1
            blocks = [_warehouse_crate(rng) for _ in range(height)]
            pile.append(dict(f=f, r=r, blocks=blocks, light=None))
    return pile


def _warehouse_cobwebs(rng: random.Random, width: int, length: int) -> list[tuple[int, int]]:
    """Паутина растёт из углов вдоль стен под потолком."""
    rmin, rmax = warehouse_r_extents(width)
    corners = [(f, r) for f in (2, length + 1) for r in (rmin, rmax)]
    candidates = corners.copy()
    webs = []
    for _ in range(rng.randint(1, 9)):
        f, r = candidates.pop(rng.randrange(len(candidates)))
        webs.append((f, r))
        if (f, r) in corners:
            candidates.extend([(f + (1 if f == 2 else -1), r),
                               (f, r + (1 if r == rmin else -1))])
    return webs


def roll_warehouse_layout(
    rng: random.Random, width: int, length: int
) -> dict:
    """Планирует обстановку у стен и кучу ящиков в центре склада."""
    rmin, rmax = warehouse_r_extents(width)
    outer_far = length + 2
    # Клетки пола вплотную к стенам, кроме клетки прямо перед дверью.
    candidates = [
        (f, r)
        for f in range(2, outer_far)
        for r in range(rmin, rmax + 1)
        if (f in (2, outer_far - 1) or r in (rmin, rmax))
        and (f, r) != (2, 0)
    ]
    rng.shuffle(candidates)
    crate_count = rng.randint(
        WAREHOUSE_CRATE_MIN, WAREHOUSE_CRATE_MAX
    )
    vase_count = rng.randint(WAREHOUSE_VASE_MIN, WAREHOUSE_VASE_MAX)
    chest_max = min(
        WAREHOUSE_CHEST_MAX,
        len(candidates) - crate_count - vase_count,
    )
    chest_count = rng.randint(WAREHOUSE_CHEST_MIN, chest_max)
    chest_cells = candidates[:chest_count]
    vase_cells = candidates[chest_count:chest_count + vase_count]
    crate_cells = candidates[
        chest_count + vase_count:chest_count + vase_count + crate_count
    ]
    chests = [
        {
            "f": f,
            "r": r,
            "items": roll_warehouse_chest_loot(rng),
        }
        for f, r in sorted(chest_cells)
    ]
    rng.choice(chests)["items"].append(("oak_trapdoor", 1))
    rng.choice(chests)["items"].append(("lapis_lazuli", rng.randint(3, 15)))
    crates = [roll_lit_crate(rng, f, r) for f, r in sorted(crate_cells)]
    # На высоте 2 полки не мешают открывать сундуки и не задевают свечи.
    # Вне углов перед каждой полкой есть свободный блок.
    shelf_cells = [
        (f, r) for f, r in candidates
        if not (f in (2, outer_far - 1) and r in (rmin, rmax))
    ]
    shelf_count = rng.randint(WAREHOUSE_SHELF_MIN, WAREHOUSE_SHELF_MAX)
    shelves = [
        {
            "f": f,
            "r": r,
            "items": [(tool, 1) for tool in rng.sample(WAREHOUSE_TOOLS, rng.randint(1, 3))],
        }
        for f, r in sorted(rng.sample(shelf_cells, shelf_count))
    ]
    return {
        "width": width,
        "length": length,
        "chests": chests,
        "vases": fill_vases(rng, vase_cells),
        "shelves": shelves,
        "crates": crates,
        "pile": _warehouse_pile(rng, width, length),
        "cobwebs": _warehouse_cobwebs(copy.copy(rng), width, length),
    }


def _warehouse_wall_facing(
    face: str, f: int, r: int, length: int, width: int
) -> str:
    """Направление сундука или полки у стены — внутрь склада."""
    rmin, rmax = warehouse_r_extents(width)
    outer_far = length + 2
    if f == 2:
        return face
    if f == outer_far - 1:
        return OPPOSITE_DIRECTIONS[face]
    if r == rmin:
        return RIGHT_DIRECTIONS[face]
    return LEFT_DIRECTIONS[face]


def warehouse_structure_commands(
    face: str,
    origin: tuple[int, int],
    layout: dict,
    *, interior: bool = True,
) -> list[str]:
    """Строит склад по готовому плану layout в направлении face.

    Интерьер width x length x 4: пол из дубовых досок, стены, потолок,
    основание и подпол из каменного кирпича. Одна дверь посередине
    ближней стены, окон нет. У стен стоят сундуки со случайными вещами,
    вазы и ящики со светильниками. Выше — полки с инструментами.
    """
    width = layout["width"]
    length = layout["length"]
    rmin, rmax = warehouse_r_extents(width)
    rw_min, rw_max = rmin - 1, rmax + 1
    outer_far = length + 2
    door_facing = rotate_facing(face, "east")
    p = lambda f, u, r: rel(face, f, u, r, origin)  # noqa: E731

    commands = [
        f"# Склад в направлении {face}: интерьер {width}x{length}, "
        f"высота {WAREHOUSE_HEIGHT}",
        "# Подпол, основание, стены (каменный кирпич), деревянный пол, потолок",
        f"fill {p(1, -2, rw_min)} {p(outer_far, -2, rw_max)} minecraft:stone_bricks",
        f"fill {p(1, -1, rw_min)} {p(outer_far, -1, rw_max)} minecraft:stone_bricks",
        f"fill {p(2, -1, rmin)} {p(outer_far - 1, -1, rmax)} minecraft:oak_planks",
        f"fill {p(1, 0, rw_min)} {p(outer_far, WAREHOUSE_HEIGHT - 1, rw_max)} "
        "minecraft:stone_bricks",
        f"fill {p(2, 0, rmin)} {p(outer_far - 1, WAREHOUSE_HEIGHT - 1, rmax)} "
        "minecraft:air",
        f"fill {p(1, WAREHOUSE_HEIGHT, rw_min)} "
        f"{p(outer_far, WAREHOUSE_HEIGHT, rw_max)} minecraft:stone_bricks",
        "# Дверь посередине ближней стены (единственный вход, окон нет)",
        f"setblock {p(1, 0, 0)} minecraft:oak_door[half=lower,facing={door_facing},hinge=left,open=false,powered=false]",
        f"setblock {p(1, 1, 0)} minecraft:oak_door[half=upper,facing={door_facing},hinge=left,open=false,powered=false]",
    ]

    if not interior:
        return commands

    chests = layout["chests"]
    commands.append(
        f"# Сундуки со случайными вещами у стен ({len(chests)} шт., "
        f"{WAREHOUSE_CHEST_MIN}–{WAREHOUSE_CHEST_MAX})"
    )
    for chest in chests:
        f, r = chest["f"], chest["r"]
        facing = _warehouse_wall_facing(face, f, r, length, width)
        items_text = ", ".join(
            f"{item} x{count}" for item, count in chest["items"]
        )
        commands.append(f"# Сундук: {items_text}")
        commands.append(
            f"setblock {p(f, 0, r)} "
            f"minecraft:chest[facing={facing},type=single,waterlogged=false]"
            f"{warehouse_chest_items_snbt(chest['items'])}"
        )

    vases = layout["vases"]
    commands.append(
        f"# Вазы у стен ({len(vases)} шт., "
        f"{WAREHOUSE_VASE_MIN}–{WAREHOUSE_VASE_MAX})"
    )
    for f, r, item in vases:
        commands.append(
            f"setblock {p(f, 0, r)} {vase_block(item)}"
        )

    for crate in layout["crates"] + layout["pile"]:
        commands.extend(crate_commands(p, crate))
    commands.append("# Полки с инструментами")
    for shelf in layout["shelves"]:
        f, r = shelf["f"], shelf["r"]
        facing = _warehouse_wall_facing(face, f, r, length, width)
        commands.append(
            f"setblock {p(f, 2, r)} {SHELF_BLOCK}[facing={facing}]"
            f"{warehouse_chest_items_snbt(shelf['items'])}"
        )
    for f, r in layout["cobwebs"]:
        commands.append(f"setblock {p(f, WAREHOUSE_HEIGHT - 1, r)} minecraft:cobweb")
    return commands


def generate_warehouse_commands(
    seed: int | None = None,
    face: str = "east",
    stats: dict | None = None,
) -> list[str]:
    """Возвращает строки функции minotaurus:warehouse."""
    rng = random.Random(seed) if seed is not None else random.Random()
    width = rng.randint(WAREHOUSE_MIN_SIZE, WAREHOUSE_MAX_SIZE)
    length = rng.randint(WAREHOUSE_MIN_SIZE, WAREHOUSE_MAX_SIZE)
    layout = roll_warehouse_layout(rng, width, length)
    _record_warehouse_stats(stats, WAREHOUSE_FUNCTION_NAME, layout)
    commands = [
        f"# Склад {NAMESPACE}:{WAREHOUSE_FUNCTION_NAME}, "
        f"версия генератора {VERSION}",
        f"# Face: {face}",
        f"# Размер интерьера: {width}x{length}x{WAREHOUSE_HEIGHT}",
    ]
    if seed is not None:
        commands.append(f"# Seed: {seed}")
    commands += warehouse_structure_commands(face, (0, 0), layout)
    return commands


def kitchen_r_extents(width: int = KITCHEN_WIDTH) -> tuple[int, int]:
    """Границы интерьера кухни по оси right (дверь — в клетке right=0)."""
    rmin = -(width // 2)
    return rmin, rmin + width - 1


def kitchen_center(
    length: int = KITCHEN_LENGTH, width: int = KITCHEN_WIDTH
) -> tuple[int, int]:
    """Центральная клетка интерьера кухни (forward, right)."""
    rmin, _ = kitchen_r_extents(width)
    return 2 + (length - 1) // 2, rmin + (width - 1) // 2


def _kitchen_direction_to_center(
    face: str,
    f: int,
    r: int,
    length: int = KITCHEN_LENGTH,
    width: int = KITCHEN_WIDTH,
) -> str:
    """Направление от клетки (f, r) к центру кухни."""
    center_f, center_r = kitchen_center(length, width)
    df = center_f - f
    dr = center_r - r
    # В углах квадратной кухни |df| == |dr|: поворачиваем печь поперёк
    # комнаты — от боковой стены к центру (левые углы лицом вправо,
    # правые — влево).
    if abs(dr) >= abs(df) and dr != 0:
        return RIGHT_DIRECTIONS[face] if dr > 0 else LEFT_DIRECTIONS[face]
    return face if df > 0 else OPPOSITE_DIRECTIONS[face]


def _kitchen_wall_facing(
    face: str,
    f: int,
    r: int,
    length: int = KITCHEN_LENGTH,
    width: int = KITCHEN_WIDTH,
) -> str:
    """Направление сундука/бочки у стены — внутрь кухни."""
    rmin, rmax = kitchen_r_extents(width)
    outer_far = length + 2
    if f == 2:
        return face
    if f == outer_far - 1:
        return OPPOSITE_DIRECTIONS[face]
    if r == rmin:
        return RIGHT_DIRECTIONS[face]
    return LEFT_DIRECTIONS[face]


def _furnace_fuel(rng, furnaces):
    # Отдельный поток сохраняет расстановку остальных комнат при том же сиде.
    fuel = copy.copy(rng)
    return [fuel.randint(1, 8) if fuel.random() < 0.5 else 0 for _ in furnaces]


def _fuel_nbt(coal):
    return f'{{Items:[{chest_item_snbt("coal", coal, 1)}]}}' if coal else ""


def roll_kitchen_layout(rng: random.Random, pantry_side: str | None = None, *, window_walls=None) -> dict:
    """Планирует окна, печи, сундуки, верстаки, бочки и плиту на кухне."""
    length, width = KITCHEN_LENGTH, KITCHEN_WIDTH
    rmin, rmax = kitchen_r_extents(width)
    outer_far = length + 2
    center_f, center_r = kitchen_center(length, width)

    # Окна из решёток: 1–2, по одному в центре выбранной стены (кроме
    # стены с дверью).
    window_count = rng.randint(KITCHEN_WINDOW_MIN, KITCHEN_WINDOW_MAX)
    windows = rng.sample([wall for wall in KITCHEN_WALLS if wall != pantry_side], window_count)
    # Even an enclosed kitchen needs a workbench and space for its cauldron.
    if window_walls:
        windows = list(window_walls)

    # На обоих концах каждой глухой стены ставим печи.
    # У смежных стен одна печь общая.
    corners = {
        "far": ((outer_far - 1, rmin), (outer_far - 1, rmax)),
        "left": ((2, rmin), (outer_far - 1, rmin)),
        "right": ((2, rmax), (outer_far - 1, rmax)),
    }
    furnaces = sorted({
        cell for wall, cells in corners.items() if wall not in windows
        for cell in cells
    })

    # По сундуку на печь. При наличии кладовой уточним места после расстановки мебели.
    chests = [
        {
            "f": 3 if f == 2 else outer_far - 2,
            "r": r,
            "items": roll_kitchen_chest_loot(rng),
        }
        for f, r in furnaces
    ]

    chests[0]["items"].extend((item, rng.randint(1, 8)) for item in KITCHEN_INGREDIENTS)

    # Под окнами — верстаки, а если окна на стене нет — ящик со светильником на том же месте.
    wall_floor_spots = {
        "far": (outer_far - 1, 0),
        "left": (center_f, rmin),
        "right": (center_f, rmax),
    }
    crafting_tables: list[tuple[int, int]] = []
    crates: list[dict] = []
    for wall, (f, r) in wall_floor_spots.items():
        if wall == pantry_side:
            continue
        if wall in windows:
            crafting_tables.append((f, r))
        else:
            crates.append(roll_lit_crate(rng, f, r))

    # У бокового окна ближний угол свободен от печи и сундука.
    f, r = crafting_tables[0]
    cauldron = (f - 1, r)

    if pantry_side:
        # Сначала заполняем стену напротив кладовой, затем дальнюю и входную.
        opposite = rmax if pantry_side == "left" else rmin
        occupied = {*furnaces, *wall_floor_spots.values(), cauldron}
        candidates = [(f, opposite) for f in (3, outer_far - 2, 2, outer_far - 1)]
        # Оставляем открытыми печи, вдоль которых уже стоят сундуки.
        side = -1 if pantry_side == "left" else 1
        candidates.extend((f, side) for f in (outer_far - 1, 2))
        free = iter(cell for cell in candidates if cell not in occupied)
        for chest in chests:
            chest["f"], chest["r"] = next(free)

    # По середине — 2 блока гладкого камня: на одном нажимная плита,
    # на другом с вероятностью рамка с едой.
    end = (center_f + 1, center_r)
    if cauldron == end:
        # При сундуке сбоку от входа оставляем проход к двери кладовой.
        end = (center_f, -side) if pantry_side else (center_f - 1, center_r)
    counter_cells = [(center_f, center_r), end]
    plate_index = rng.randint(0, len(counter_cells) - 1)
    pressure_plate = counter_cells[plate_index]
    frame_cell = counter_cells[1 - plate_index]
    food_frame = None
    if rng.random() < KITCHEN_FOOD_FRAME_CHANCE:
        food_frame = {
            "f": frame_cell[0],
            "r": frame_cell[1],
            "item": rng.choice(KITCHEN_FOODS),
        }

    # Бочки на высоте окна+1 между печками, лежащие на боку (повёрнуты на 90°).
    # Бочки ставятся на стене без двери, у которой печи есть в обоих углах;
    # с вероятностью на бочке сверху свечи.
    furnace_set = set(furnaces)
    barrel_cells: list[tuple[int, int]] = []
    # Бочки не ставятся на стену с дверью (ближнюю).
    if (
        (outer_far - 1, rmin) in furnace_set
        and (outer_far - 1, rmax) in furnace_set
    ):
        barrel_cells += [
            (outer_far - 1, r) for r in range(rmin + 1, rmax)
        ]
    if (2, rmin) in furnace_set and (outer_far - 1, rmin) in furnace_set:
        barrel_cells += [(f, rmin) for f in range(3, outer_far - 1)]
    if (2, rmax) in furnace_set and (outer_far - 1, rmax) in furnace_set:
        barrel_cells += [(f, rmax) for f in range(3, outer_far - 1)]
    barrels = []
    for f, r in barrel_cells:
        if f == center_f and pantry_side == ("left" if r < 0 else "right"):
            continue
        candle = None
        if rng.random() < KITCHEN_BARREL_CANDLE_CHANCE:
            candle = {
                "type": rng.choice(CANDLE_TYPES),
                "count": rng.randint(1, 4),
            }
        barrels.append(
            {
                "f": f,
                "r": r,
                "candle": candle,
                "items": roll_kitchen_food_loot(
                    rng,
                    KITCHEN_BARREL_FOOD_STACK_MIN,
                    KITCHEN_BARREL_FOOD_STACK_MAX,
                ),
            }
        )

    return {
        "width": width,
        "length": length,
        "windows": windows if window_walls is None else list(window_walls),
        "furnaces": furnaces,
        "fuel": _furnace_fuel(rng, furnaces),
        "chests": chests,
        "crafting_tables": crafting_tables,
        "cauldron": cauldron,
        "crates": crates,
        "counter_cells": counter_cells,
        "pressure_plate": pressure_plate,
        "food_frame": food_frame,
        "barrels": barrels,
    }


def kitchen_structure_commands(
    face: str,
    origin: tuple[int, int],
    layout: dict,
    entity_tag: str | None = None,
    *, interior: bool = True,
) -> list[str]:
    """Строит кухню по готовому плану layout в направлении face.

    Интерьер 5x5x5: пол из дубовых досок, стены, потолок, основание и
    подпол из каменного кирпича. Одна дубовая дверь
    посередине ближней стены. 1–2 окна из решёток 1x1, под окнами
    верстаки (без окна — ящики со светильниками). В углах 2–4 печи
    (по краям глухих стен) с каменным забором от
    печи до потолка, у стен сундуки (много угля, много поленьев или
    посуда).
    По середине 2 блока гладкого камня с нажимной плитой и возможной
    рамкой с едой, на высоте окна+1 между печками — лежащие бочки
    с готовым мясом (иногда со свечами), по центру
    потолка — фонарь.
    """
    length, width = KITCHEN_LENGTH, KITCHEN_WIDTH
    rmin, rmax = kitchen_r_extents(width)
    rw_min, rw_max = rmin - 1, rmax + 1
    outer_far = length + 2
    center_f, center_r = kitchen_center(length, width)
    door_facing = rotate_facing(face, "east")
    p = lambda f, u, r: rel(face, f, u, r, origin)  # noqa: E731

    commands = [
        f"# Кухня в направлении {face}: интерьер {width}x{length}, "
        f"высота {KITCHEN_HEIGHT}",
        "# Подпол, основание, стены (каменный кирпич), деревянный пол, потолок",
        f"fill {p(1, -2, rw_min)} {p(outer_far, -2, rw_max)} minecraft:stone_bricks",
        f"fill {p(1, -1, rw_min)} {p(outer_far, -1, rw_max)} minecraft:stone_bricks",
        f"fill {p(2, -1, rmin)} {p(outer_far - 1, -1, rmax)} minecraft:oak_planks",
        f"fill {p(1, 0, rw_min)} {p(outer_far, KITCHEN_HEIGHT - 1, rw_max)} "
        "minecraft:stone_bricks",
        f"fill {p(2, 0, rmin)} {p(outer_far - 1, KITCHEN_HEIGHT - 1, rmax)} "
        "minecraft:air",
        f"fill {p(1, KITCHEN_HEIGHT, rw_min)} "
        f"{p(outer_far, KITCHEN_HEIGHT, rw_max)} minecraft:stone_bricks",
        "# Дубовая дверь посередине ближней стены",
        f"setblock {p(1, 0, 0)} minecraft:oak_door[half=lower,facing={door_facing},hinge=left,open=false,powered=false]",
        f"setblock {p(1, 1, 0)} minecraft:oak_door[half=upper,facing={door_facing},hinge=left,open=false,powered=false]",
    ]

    # Окна из решёток 1x1 в центре выбранных стен.
    windows = set(layout["windows"])
    window_cells: list[tuple[int, int]] = []
    if "far" in windows:
        window_cells.append((outer_far, 0))
    if "left" in windows:
        window_cells.append((center_f, rw_min))
    if "right" in windows:
        window_cells.append((center_f, rw_max))
    commands.append("# Окна из решёток 1x1 в центре стен")
    for f, r in window_cells:
        commands.append(
            f"setblock {p(f, KITCHEN_WINDOW_Y, r)} "
            "minecraft:iron_bars[waterlogged=false]"
        )

    if not interior:
        return commands

    # Печи по углам с каменным забором от печи до потолка.
    commands.append(
        f"# Печи по углам ({len(layout['furnaces'])} шт., "
        f"{KITCHEN_FURNACE_MIN}–{KITCHEN_FURNACE_MAX}) "
        "и каменный забор от печи до потолка"
    )
    occupied = {(c["f"], c["r"]) for c in layout["chests"]}
    occupied.add(layout["cauldron"])
    for index, ((f, r), coal) in enumerate(zip(layout["furnaces"], layout["fuel"])):
        block = "smoker" if index == 0 else "furnace"
        facing = _kitchen_direction_to_center(face, f, r, length, width)
        if (f, r + (1 if r < 0 else -1)) in occupied:
            facing = face if f == 2 else OPPOSITE_DIRECTIONS[face]
        commands.append(
            f"setblock {p(f, 0, r)} "
            f"minecraft:{block}[facing={facing},lit=false]{_fuel_nbt(coal)}"
        )
        for y in range(1, KITCHEN_HEIGHT):
            commands.append(
                f"setblock {p(f, y, r)} "
                "minecraft:cobblestone_wall[waterlogged=false]"
            )

    # Кухонные сундуки: много угля, много поленьев или посуда.
    commands.append("# Кухонные сундуки: много угля, много поленьев или посуда")
    for chest in layout["chests"]:
        f, r = chest["f"], chest["r"]
        facing = _kitchen_wall_facing(face, f, r, length, width)
        items_text = ", ".join(
            f"{item} x{count}" for item, count in chest["items"]
        )
        commands.append(f"# Сундук: {items_text}")
        commands.append(
            f"setblock {p(f, 0, r)} "
            f"minecraft:chest[facing={facing},type=single,waterlogged=false]"
            f"{warehouse_chest_items_snbt(chest['items'])}"
        )

    # Под окнами — верстаки.
    if layout["crafting_tables"]:
        commands.append("# Под окнами — верстаки")
        for f, r in layout["crafting_tables"]:
            commands.append(f"setblock {p(f, 0, r)} minecraft:crafting_table")

    f, r = layout["cauldron"]
    commands.append(f"setblock {p(f, 0, r)} minecraft:cauldron")

    for crate in layout["crates"]:
        commands.extend(crate_commands(p, crate))

    # По середине — 2 блока гладкого камня.
    commands.append("# По середине — 2 блока гладкого камня")
    for f, r in layout["counter_cells"]:
        commands.append(f"setblock {p(f, 0, r)} minecraft:smooth_stone")

    # На одном из них — дубовая нажимная плита.
    plate_f, plate_r = layout["pressure_plate"]
    commands.append("# Дубовая нажимная плита на одном из блоков гладкого камня")
    commands.append(
        f"setblock {p(plate_f, 1, plate_r)} "
        "minecraft:oak_pressure_plate[powered=false]"
    )

    # На другом с вероятностью — рамка с едой.
    food_frame = layout.get("food_frame")
    if food_frame is not None:
        tags = f',Tags:["{entity_tag}"]' if entity_tag else ""
        center = rel_block_center(
            face,
            food_frame["f"],
            1,
            food_frame["r"],
            TABLE_FRAME_CENTER_OFFSET,
            origin,
        )
        commands.append("# Рамка со случайной едой на блоке гладкого камня")
        commands.append(f"# Еда в рамке: {food_frame['item']}")
        commands.append(
            f"execute align xyz positioned {center} run "
            "summon minecraft:item_frame ~ ~ ~ "
            "{block_pos:[I;0,0,0],"
            f"Facing:{TABLE_FRAME_FACING_BYTE}b,"
            f'Item:{{id:"minecraft:{food_frame["item"]}",count:1}}{tags}}}'
        )

    # Бочки на высоте 3 между печками, повёрнутые на 90° (на боку),
    # иногда со свечами сверху.
    if layout["barrels"]:
        commands.append(
            f"# Бочки на высоте {KITCHEN_BARREL_Y} между печками "
            "(повёрнуты на 90°)"
        )
        for barrel in layout["barrels"]:
            f, r = barrel["f"], barrel["r"]
            facing = _kitchen_wall_facing(face, f, r, length, width)
            items_text = ", ".join(
                f"{item} x{count}" for item, count in barrel["items"]
            )
            commands.append(f"# Бочка: {items_text}")
            commands.append(
                f"setblock {p(f, KITCHEN_BARREL_Y, r)} "
                f"minecraft:barrel[facing={facing},open=false]"
                f"{warehouse_chest_items_snbt(barrel['items'])}"
            )
            candle = barrel.get("candle")
            if candle is not None:
                commands.append(
                    f"setblock {p(f, KITCHEN_BARREL_Y + 1, r)} "
                    f"minecraft:{candle['type']}"
                    f"[candles={candle['count']},lit=true]"
                )

    # Фонарь по середине потолка.
    commands.append("# Фонарь по середине потолка")
    commands.append(
        f"setblock {p(center_f, KITCHEN_HEIGHT - 1, center_r)} "
        "minecraft:lantern[hanging=true,waterlogged=false]"
    )
    return commands


def pantry_structure_commands(
    face: str, origin: tuple[int, int], layout: dict, entity_tag: str | None = None,
    *, interior: bool = True, palace=False,
) -> list[str]:
    p = lambda f, u, r: rel(face, f, u, r, origin)
    corner = layout["corner"]
    center = rel_block_center(face, 4, 1, 0, (0.5, 0.5, 0.5), origin)
    tags = [PANTRY_SNOW_TAG] + ([entity_tag] if entity_tag else [])
    commands = [
        "# Кладовая 3×3 за двойными стенами",
        f"fill {p(1, -2, -3)} {p(7, 4, 3)} minecraft:stone_bricks",
        f"fill {p(2, 0, -2)} {p(6, 2, 2)} minecraft:packed_ice",
        f"fill {p(3, -1, -1)} {p(5, 3, 1)} minecraft:snow_block",
        f"fill {p(3, 0, -1)} {p(5, 2, 1)} minecraft:air",
        f"fill {p(2, 0, 0)} {p(2, 1, 0)} minecraft:air",
        f"setblock {p(1, 0, 0)} minecraft:iron_door[half=lower,facing={face}]",
        f"setblock {p(1, 1, 0)} minecraft:iron_door[half=upper,facing={face}]",
        f"setblock {p(0, 1, -corner)} minecraft:oak_button[face=wall,facing={OPPOSITE_DIRECTIONS[face]}]",
        f"setblock {p(2, 0, 0)} minecraft:oak_pressure_plate[powered=false]",
    ]
    if palace:
        commands.append(f"fill {p(3, -1, -1)} {p(5, -1, 1)} minecraft:jungle_planks")
    if not interior:
        return commands
    commands += [
        f"setblock {p(3, 0, corner)} minecraft:barrel[facing=up]{layout['barrel_loot']}",
        f"setblock {p(3, 1, corner)} minecraft:soul_lantern",
    ]
    # Повторный запуск в той же точке не должен усиливать снегопад.
    commands.extend([
        f"execute align xyz positioned {center} run kill "
        f"@e[type=minecraft:marker,tag={PANTRY_SNOW_TAG},distance=..0.1]",
        f"execute align xyz run summon minecraft:marker {center} {{Tags:{json.dumps(tags)}}}",
    ])
    for containers, y, block in (
        (layout["chests"], 0, "minecraft:chest"),
        (layout["shelves"], 1, SHELF_BLOCK),
    ):
        for container in containers:
            f, r = container["f"], container["r"]
            if f == 2:
                facing = face
            elif f == 5:
                facing = OPPOSITE_DIRECTIONS[face]
            else:
                facing = RIGHT_DIRECTIONS[face] if r < 0 else LEFT_DIRECTIONS[face]
            commands.append(
                f"setblock {p(f, y, r)} {block}[facing={facing}]"
                f"{warehouse_chest_items_snbt(container['items'])}"
            )
    return commands


def generate_kitchen_commands(
    seed: int | None = None,
    face: str = "east",
    *, palace=False,
) -> list[str]:
    """Возвращает строки функции minotaurus:kitchen."""
    rng = random.Random(seed) if seed is not None else random.Random()
    rooms = [_room_geometry("kitchen", face, (0, 0))]
    _plan_kitchens(rooms, set(), rng)
    commands = [
        f"# Кухня {NAMESPACE}:{KITCHEN_FUNCTION_NAME}, "
        f"версия генератора {VERSION}",
        f"# Face: {face}",
        f"# Размер интерьера: {KITCHEN_WIDTH}x{KITCHEN_LENGTH}x{KITCHEN_HEIGHT}",
    ]
    if seed is not None:
        commands.append(f"# Seed: {seed}")
    commands += kitchen_structure_commands(face, (0, 0), rooms[0]["kitchen"])
    if len(rooms) > 1:
        pantry = rooms[1]
        commands += pantry_structure_commands(pantry["face"], pantry["origin"], pantry["pantry"], palace=palace)
    return commands


def roll_barracks_layout(
    rng: random.Random, length: int, window_side: int | None = None,
    color: str | None = None,
) -> dict:
    if window_side is None:
        window_side = rng.choice((-1, 1))
    beds = []
    # По одному свободному блоку у обеих коротких стен.
    for f in range(3, length + 1, 2):
        for side in (-1, 1):
            weapon, food, count = roll_chest_loot(rng)
            items = [
                (weapon, 1),
                *armor_loot_items(roll_armor_loot(rng, barracks=True)),
                (food, count),
                ("stone", rng.randint(1, 16)),
                ("paper", rng.randint(1, 8)),
                ("feather", rng.randint(1, 8)),
            ]
            beds.append({"f": f, "side": side, "items": items})
    return {
        "length": length, "bed": f"{color or rng.choice(BANNER_COLORS)}_bed",
        "beds": beds, "window_side": window_side,
    }


def barracks_structure_commands(
    face: str, origin: tuple[int, int], layout: dict,
    entity_tag: str | None = None,
    *, interior: bool = True,
) -> list[str]:
    length = layout["length"]
    far = length + 2
    # Вдоль оси right: кровать, сундук, проход (-1, 0), сундук, кровать.
    left, right = -BARRACKS_WIDTH // 2, BARRACKS_WIDTH // 2 - 1
    p = lambda f, u, r: rel(face, f, u, r, origin)  # noqa: E731
    commands = [
        f"# Казарма {BARRACKS_WIDTH}x{length}x5, направление {face}",
        f"fill {p(1, -2, left-1)} {p(far, 5, right+1)} minecraft:stone_bricks",
        f"fill {p(2, -1, left)} {p(far-1, -1, right)} minecraft:oak_planks",
        f"fill {p(2, 0, left)} {p(far-1, 4, right)} minecraft:air",
        f"setblock {p(1, 0, 0)} minecraft:oak_door[half=lower,facing={face}]",
        f"setblock {p(1, 1, 0)} minecraft:oak_door[half=upper,facing={face}]",
    ]
    # Перевёрнутые ступени обращены высокой стороной к стене.
    for f1, r1, f2, r2, direction in (
        (2, left, far-1, left, LEFT_DIRECTIONS[face]),
        (2, right, far-1, right, RIGHT_DIRECTIONS[face]),
        (2, left+1, 2, right-1, OPPOSITE_DIRECTIONS[face]),
        (far-1, left+1, far-1, right-1, face),
    ):
        commands.append(
            f"fill {p(f1, 4, r1)} {p(f2, 4, r2)} "
            f"minecraft:stone_brick_stairs[half=top,facing={direction}]"
        )

    for bed in layout["beds"]:
        f, side = bed["f"], bed["side"]
        if side == -1:
            head, facing = left, LEFT_DIRECTIONS[face]
        else:
            head, facing = right, RIGHT_DIRECTIONS[face]
        if side == layout.get("window_sides", {}).get(f, layout["window_side"]):
            wall = head + side
            commands.append(
                f"fill {p(f, 1, wall)} {p(f, 2, wall)} minecraft:iron_bars"
            )
        if not interior:
            continue
        foot = head - side
        chest = foot - side
        block = layout["bed"]
        commands += [
            f"setblock {p(f, 0, foot)} minecraft:{block}[part=foot,facing={facing}]",
            f"setblock {p(f, 0, head)} minecraft:{block}[part=head,facing={facing}]",
            f"setblock {p(f, 0, chest)} minecraft:chest"
            f"[facing={OPPOSITE_DIRECTIONS[facing]}]"
            f"{warehouse_chest_items_snbt(bed['items'])}",
        ]
        # Сундуки в каждом ряду стоят на f = 3, 5, 7, ... от входа.
        chest_number = (f - 1) // 2
        if chest_number % 3 == 0:
            commands += [
                f"setblock {p(f, 4, chest)} minecraft:iron_chain[axis=y,waterlogged=false]",
                f"setblock {p(f, 3, chest)} minecraft:lantern[hanging=true,waterlogged=false]",
            ]

    if not interior:
        return commands

    # Картина 2×2 занимает ширину прохода (r = -1, 0) и высоты 1, 2.
    facing = OPPOSITE_DIRECTIONS[face]
    center = rel_block_center(
        face, far - 1, 1, -1, FRAME_CENTER_OFFSETS[facing], origin
    )
    tags = f',Tags:["{entity_tag}"]' if entity_tag else ""
    commands.append(
        f"execute align xyz positioned {center} run "
        "summon minecraft:painting ~ ~ ~ "
        "{block_pos:[I;0,0,0],"
        f"facing:{PAINTING_FACING_BYTE_IDS[facing]}b,"
        f'variant:"minecraft:match"{tags}}}'
    )
    return commands


def _record_barracks_stats(stats: dict | None, source: str, layout: dict) -> None:
    if stats is None:
        return
    entry = _stats_entry(stats, source)
    entry["barracks"] += 1
    entry["barracks_chests"] += len(layout["beds"])
    items = entry["barracks_items"]
    for bed in layout["beds"]:
        for item, count in bed["items"]:
            items[item] = items.get(item, 0) + count


def generate_barracks_commands(
    seed: int | None = None, face: str = "east", stats: dict | None = None,
    *, color: str | None = None,
) -> list[str]:
    rng = random.Random(seed)
    layout = roll_barracks_layout(rng, rng.choice(BARRACKS_LENGTHS), color=color)
    _record_barracks_stats(stats, BARRACKS_FUNCTION_NAME, layout)
    return barracks_structure_commands(face, (0, 0), layout)


FORGE_ORES = ("iron_ore", "gold_ore", "copper_ore", "coal_ore")
FORGE_METALS = ("iron_ingot", "gold_ingot", "copper_ingot")


def chair_commands(face, origin, f, r, facing, color, entity_tag):
    """Стул с подушкой, на которую можно сесть."""
    center = rel_block_center(face, f, 0, r, CHAIR_CUSHION_CENTER_OFFSET, origin)
    tags = f',Tags:["{entity_tag}"]' if entity_tag else ""
    return [
        f"setblock {rel(face, f, 0, r, origin)} "
        f"minecraft:{CHAIR_STAIRS}[half=bottom,facing={facing}]",
        f"execute align xyz positioned {center} run "
        "summon minecraft:cushion ~ ~ ~ "
        "{block_pos:[I;0,0,0],"
        f'color:"{color}"{tags}}}',
    ]


def roll_forge_layout(rng: random.Random, flag_color: str | None = None) -> dict:
    # Между парами оставляем проход. У каждой наковальни свой сосед.
    pairs = [
        ((f, 2 * side), (f, 3 * side))
        for f, side in ((3, -1), (3, 1), (9, -1))  # Справа у верстака стоит стул.
    ] + [((6, r), (7, r)) for r in (-3, 3)]
    count = rng.randint(2, 5)
    equipment = ["water_cauldron", "grindstone"]
    equipment.extend(rng.choices(equipment, k=count - 2))
    stations = list(zip(rng.sample(pairs, count), equipment))

    # Оставляем по блоку у каждого угла под зазор между сундуками и печами.
    # Половинки перечислены слева направо для игрока, смотрящего на сундук.
    doubles = [
        ((10, -2), (10, -1)),  # Вторую половину стены занимает стол.
    ] + [
        ((f, 4), (f - 1, 4)) for f in (5, 8)
    ] + [
        ((f, -4), (f + 1, -4)) for f in (4, 7)
    ]
    singles = [(2, -2), (2, 2), (6, -4), (6, 4), (10, 0)]
    chests = []
    for pair in rng.sample(doubles, rng.randint(1, 3)):
        for (f, r), half in zip(pair, ("right", "left")):
            items = [(ore, rng.randint(2, 8)) for ore in rng.sample(FORGE_ORES, 2)]
            chests.append(dict(f=f, r=r, half=half, items=items))
    metal_cells = rng.sample(singles, rng.randint(1, 3))
    for f, r in metal_cells:
        items = [(metal, rng.randint(1, 6)) for metal in rng.sample(FORGE_METALS, 2)]
        chests.append(dict(f=f, r=r, half="single", items=items))

    shelves = []
    for f, r in ((4, -4), (8, -4), (4, 4), (8, 4), (10, -2), (10, 2)):
        weapon = roll_weapon(rng, ARMORY_SWORDS + ARMORY_SPEARS)
        items = [(item, 1) for item in (weapon, *rng.sample(FORGE_TOOLS, 2))]
        shelves.append(dict(f=f, r=r, items=items))
    corners = [(f, r) for f in (2, 10) for r in (-4, 4)]
    free = [cell for cell in singles if cell not in metal_cells]
    layout = dict(stations=stations, chests=chests, shelves=shelves,
                crates=[roll_lit_crate(rng, *cell) for cell in rng.sample(free, rng.randint(1, 2))],
                flag_color=flag_color or rng.choice(BANNER_COLORS),
                furnaces=rng.sample(corners, rng.randint(1, 4)))
    layout["fuel"] = _furnace_fuel(rng, layout["furnaces"])
    return layout


def forge_structure_commands(
    face: str, origin: tuple[int, int], layout: dict, entity_tag: str | None = None,
    *, interior: bool = True, palace=False,
) -> list[str]:
    p = lambda f, u, r: rel(face, f, u, r, origin)
    commands = [
        "# Кузница 9×9×5",
        f"fill {p(1, -2, -5)} {p(11, 5, 5)} minecraft:stone_bricks",
        f"fill {p(2, 0, -4)} {p(10, 4, 4)} minecraft:air",
        f"setblock {p(1, 0, 0)} minecraft:oak_door[half=lower,facing={face}]",
        f"setblock {p(1, 1, 0)} minecraft:oak_door[half=upper,facing={face}]",
    ]
    if palace:
        commands.append(f"fill {p(2, -1, -4)} {p(10, -1, 4)} minecraft:jungle_planks")
    for r in (-5, 5):
        commands += wall_openings(face, origin, 2, r, 9, y=4)
    commands += wall_openings(face, origin, 11, -4, 9, across=True, y=4)
    if not interior:
        return commands
    commands += [
        f"setblock {p(10, 0, 3)} minecraft:crafting_table",
        f"setblock {p(10, 2, 3)} minecraft:wall_torch[facing={OPPOSITE_DIRECTIONS[face]}]",
        f"setblock {p(10, 0, 2)} minecraft:smithing_table",
        "# Горн и вытяжка",
        f"fill {p(5, 0, -1)} {p(7, 0, 1)} minecraft:smooth_stone",
        f"setblock {p(6, 0, 0)} minecraft:lava[level=0]",
    ]
    commands.extend(chair_commands(
        face, origin, 9, 2, OPPOSITE_DIRECTIONS[face], layout["flag_color"], entity_tag
    ))
    for crate in layout["crates"]:
        commands.extend(crate_commands(p, crate))
    # Верх вытяжки совпадает с потолком (y=5). Оба яруса под ним полые.
    for df, dr in ((-1, 0), (0, 1), (1, 0), (0, -1)):
        inward = _kitchen_direction_to_center(face, 6 + df, dr, 9, 9)
        for y, half, facing, corner in (
            (4, "bottom", inward, "outer_right"),
            (3, "top", OPPOSITE_DIRECTIONS[inward], "inner_right"),
        ):
            for offset, shape in ((0, "straight"), (1, corner)):
                f, r = 6 + df - offset * dr, dr + offset * df
                commands.append(
                    f"setblock {p(f, y, r)} "
                    f"minecraft:stone_brick_stairs[facing={facing},half={half},shape={shape}]"
                )
    for ((f, r), (af, ar)), block in layout["stations"]:
        facing = _kitchen_direction_to_center(face, f, r, 9, 9)
        commands.append(f"setblock {p(f, 0, r)} minecraft:anvil[facing={facing}]")
        state = "level=3" if block == "water_cauldron" else f"face=floor,facing={facing}"
        commands.append(f"setblock {p(af, 0, ar)} minecraft:{block}[{state}]")
    for (f, r), coal in zip(layout["furnaces"], layout["fuel"]):
        facing = face if f == 2 else OPPOSITE_DIRECTIONS[face]
        commands.append(f"setblock {p(f, 0, r)} minecraft:blast_furnace[facing={facing}]{_fuel_nbt(coal)}")
        commands.append(f"fill {p(f, 1, r)} {p(f, 4, r)} minecraft:cobblestone_wall")
    for container in (*layout["chests"], *layout["shelves"]):
        f, r = container["f"], container["r"]
        facing = _kitchen_wall_facing(face, f, r, 9, 9)
        if "half" in container:
            y, block = 0, f"minecraft:chest[facing={facing},type={container['half']}]"
        else:
            y, block = 2, f"{SHELF_BLOCK}[facing={facing}]"
        commands.append(f"setblock {p(f, y, r)} {block}{warehouse_chest_items_snbt(container['items'])}")
    return commands


LABORATORY_POTIONS = ("healing", "swiftness", "strength", "night_vision", "fire_resistance")
LABORATORY_SHELVES = ((-1, "healing", "swiftness"), (1, "strength", "fire_resistance"))
LABORATORY_CHESTS = (
    (3, -2, [("glass_bottle", 16)]),
    (5, -2, [("potion", 1) for _ in LABORATORY_POTIONS]),
    (3, 2, [
        ("nether_wart", 12), ("blaze_powder", 8), ("sugar", 4),
        ("glistering_melon_slice", 4), ("golden_carrot", 4), ("magma_cream", 4),
        ("redstone", 4), ("glowstone_dust", 4),
    ]),
    (5, 2, [(color + "_dye", 4) for color in ("red", "yellow", "blue", "white", "black")]),
)


def _record_laboratory_stats(stats: dict | None, source: str) -> None:
    if stats is not None:
        totals = _stats_entry(stats, source).setdefault("laboratory_items", Counter())
        for _, _, items in LABORATORY_CHESTS:
            for item, count in items:
                totals[item] += count
        totals["potion"] += 2 * len(LABORATORY_SHELVES)
        totals["glass_bottle"] += len(LABORATORY_SHELVES)


def roll_laboratory_crates(rng: random.Random) -> dict[int, dict]:
    return {
        r: roll_lit_crate(rng, 4, r)
        for r in (-2, 2) if rng.random() < 0.5
    }


def laboratory_structure_commands(
    face: str, origin: tuple[int, int], crates: dict[int, dict] | None = None,
    *, interior: bool = True,
) -> list[str]:
    """Лаборатория с интерьером 5×5×4 и одной дверью."""
    p = lambda f, u, r: rel(face, f, u, r, origin)
    commands = [
        f"fill {p(1, -2, -3)} {p(7, 4, 3)} minecraft:stone_bricks",
        f"fill {p(2, -1, -2)} {p(6, -1, 2)} minecraft:oak_planks",
        f"fill {p(2, 0, -2)} {p(6, 3, 2)} minecraft:air",
        f"setblock {p(1, 0, 0)} minecraft:oak_door[half=lower,facing={face}]",
        f"setblock {p(1, 1, 0)} minecraft:oak_door[half=upper,facing={face}]",
    ]
    if not interior:
        return commands
    commands += [
        f"setblock {p(4, 3, 0)} minecraft:lantern[hanging=true]",
        f"fill {p(6, 0, -1)} {p(6, 0, 1)} minecraft:dark_oak_planks",
        f"setblock {p(6, 1, 0)} minecraft:brewing_stand",
        f"setblock {p(6, 0, -2)} minecraft:water_cauldron[level=3]",
    ]
    for r in (-2, 2):
        if crates and r in crates:
            commands.extend(crate_commands(p, crates[r]))
        else:
            commands.append(f"setblock {p(4, 0, r)} minecraft:birch_planks")
    for r, left, right in LABORATORY_SHELVES:
        entries = ",".join((
            _potion_entry(0, left),
            '{id:"minecraft:glass_bottle",count:1,Slot:1b}',
            _potion_entry(2, right),
        ))
        commands.append(
            f"setblock {p(6, 2, r)} {SHELF_BLOCK}[facing={OPPOSITE_DIRECTIONS[face]}]"
            f"{{Items:[{entries}]}}"
        )
    for f, r, items in LABORATORY_CHESTS:
        facing = RIGHT_DIRECTIONS[face] if r < 0 else LEFT_DIRECTIONS[face]
        if items[0][0] == "potion":
            entries = ",".join(
                _potion_entry(slot, effect)
                for slot, effect in enumerate(LABORATORY_POTIONS)
            )
            nbt = f"{{Items:[{entries}]}}"
        else:
            nbt = warehouse_chest_items_snbt(items)
        commands.append(f"setblock {p(f, 0, r)} minecraft:chest[facing={facing},type=single]{nbt}")
    return commands


TREASURY_GEMS = ("diamond", "emerald", "amethyst_shard", "lapis_lazuli", "quartz")
TREASURY_ENCHANTMENTS = (
    ("sharpness", 5), ("efficiency", 5), ("power", 5), ("protection", 4),
    ("fortune", 3), ("looting", 3), ("unbreaking", 3), ("feather_falling", 4),
)


def roll_treasury_layout(rng: random.Random, *, include_lever: bool = False) -> dict:
    chests = []
    for _ in range(16):
        items = [("gold_ingot", rng.randint(16, 48)), ("gold_nugget", rng.randint(32, 64))]
        for gem in ("diamond", *rng.sample(TREASURY_GEMS[1:], 2)):
            items.extend((gem, rng.randint(1, 9)) for _ in range(rng.randint(3, 5)))
        chests.append({"items": items, "book": rng.choice(TREASURY_ENCHANTMENTS)})
    rng.choice(chests)["items"].append(("nether_star", 1))
    if include_lever:
        rng.choice(chests)["items"].append(("lever", 1))
    for chest in chests:
        # В каждой половине двойного сундука 27 слотов, один займёт книга.
        chest["slots"] = rng.sample(range(27), len(chest["items"]) + 1)
    frames = rng.choices(TREASURY_GEMS, k=24)
    chest_blocks = [
        "waxed_copper_chest", "waxed_exposed_copper_chest",
        "waxed_weathered_copper_chest", "waxed_oxidized_copper_chest",
    ] * 2
    rng.shuffle(chest_blocks)
    # Выбираем свободный слот после раскладки остальной добычи.
    chest = rng.choice(chests)
    chest["guide_slot"] = rng.choice([i for i in range(27) if i not in chest["slots"]])
    guide = json.loads((BOOKS_DIR / "beacon.json").read_text(encoding="utf-8"))
    location = guide["locations"]["treasury" if include_lever else "warehouse"]
    guide["pages"] = [page.replace("{location}", location) for page in guide["pages"]]
    chest["guide"] = guide
    return {"chests": chests, "frames": frames, "chest_blocks": chest_blocks}


def treasury_shutter_commands(face, origin):
    """Два ряда поршней между потолком зала и крышей. Начальное положение закрыто."""
    p = lambda f, y: rel(face, f, y, 0, origin)
    toward_door = OPPOSITE_DIRECTIONS[face]
    center = rel_block_center(face, 9, 6, 0, (0.5, 0.5, 0.5), origin)
    # Центральный блок железного потолка на y=5 служит самой заслонкой.
    commands = [
        f"setblock {p(9, 1)} minecraft:beacon",
        f"setblock {p(9, 8)} minecraft:glass",
        f"setblock {p(7, 5)} minecraft:diamond_block",
        f"setblock {p(8, 7)} minecraft:redstone_block",
        f"setblock {p(9, 7)} minecraft:sticky_piston[facing=down,extended=true]",
        f"setblock {p(9, 6)} minecraft:piston_head[facing=down,type=sticky]",
        f"fill {p(12, 6)} {p(12, 7)} minecraft:redstone_block",
    ]
    # Нижний поршень забирает железный блок, верхний — сам подъёмник.
    for y in (6, 7):
        commands += [
            f"setblock {p(11, y)} minecraft:sticky_piston[facing={toward_door},extended=true]",
            f"setblock {p(10, y)} minecraft:piston_head[facing={toward_door},type=sticky]",
        ]
    commands += [
        f"execute align xyz positioned {center} run kill @e[type=minecraft:marker,tag={SHUTTER_TAG},distance=..0.1]",
        f"execute align xyz run summon minecraft:marker {center} "
        f'{{Tags:["{MAZE_ENTITY_TAG}","{SHUTTER_TAG}"],Rotation:[{ARMOR_STAND_YAWS[face]}f,0f]}}',
    ]
    return commands


def _shutter_tick_commands():
    """Маркер смотрит к двери. Начинаем следующий ход только после остановки обоих блоков."""
    at = f"execute at @e[type=minecraft:marker,tag={SHUTTER_TAG}]"
    opening = f"{at} if block ^ ^-2 ^2 minecraft:lever[powered=true]"
    closing = f"{at} if block ^ ^-2 ^2 minecraft:lever[powered=false]"
    raised = ("if block ^ ^ ^ minecraft:iron_block "
              "if block ^ ^1 ^ minecraft:sticky_piston[facing=down,extended=false]")
    return [
        f"{opening} if block ^ ^-1 ^ minecraft:iron_block "
        "if block ^ ^1 ^1 minecraft:redstone_block run setblock ^ ^1 ^1 minecraft:air",
        f"{opening} {raised} if block ^ ^ ^-3 minecraft:redstone_block "
        "run fill ^ ^ ^-3 ^ ^1 ^-3 minecraft:air",
        f"{closing} if block ^ ^ ^-1 minecraft:iron_block "
        "if block ^ ^1 ^-1 minecraft:sticky_piston[facing=down,extended=false] "
        "if block ^ ^ ^-3 minecraft:air run fill ^ ^ ^-3 ^ ^1 ^-3 minecraft:redstone_block",
        f"{closing} {raised} if block ^ ^1 ^1 minecraft:air "
        "run setblock ^ ^1 ^1 minecraft:redstone_block",
    ]


def _lock_marker(pos, face):
    # Центр блока задаёт точку отсчёта для локальных координат контроллера.
    at = f"execute positioned {pos} align xyz positioned ~0.5 ~0.5 ~0.5 run"
    return [
        f"{at} kill @e[type=minecraft:marker,tag={LOCK_TAG},distance=..0.1]",
        f"{at} summon minecraft:marker ~ ~ ~ "
        f'{{Tags:["{MAZE_ENTITY_TAG}","{LOCK_TAG}"],Rotation:[{ARMOR_STAND_YAWS[face]}f,0f]}}',
    ]


# Кнопка может питать дверь через косяк или непосредственно из клетки
# перед дверью. Во втором случае её опора бывает в двух блоках от двери.
DOOR_FRAME = "minecraft:iron_block replace minecraft:stone_bricks"
YARD_APPROACH = "minecraft:smooth_stone replace minecraft:stone_bricks"
DEEPSLATE_FRAME = "minecraft:iron_block replace minecraft:deepslate_bricks"


def _iron_door(p, f, r, face, step, *, yard=False):
    df, dr = step
    return [
        f"setblock {p(f, 0, r)} minecraft:iron_door[half=lower,facing={face}]",
        f"setblock {p(f, 1, r)} minecraft:iron_door[half=upper,facing={face}]",
        f"fill {p(f-1, 0 if yard else -1, r-1)} {p(f+1, 2, r+1)} {DOOR_FRAME}",
        f"fill {p(f-2*df, 0, r-2*dr)} {p(f+2*df, 1, r+2*dr)} {DOOR_FRAME}",
    ]


def _copper_door(p, cell, facing, step, *, yard=False):
    f, r = cell
    df, dr = step
    return [
        # Освобождаем место под факел со стороны подхода.
        f"setblock {p(f-df, 2, r-dr)} minecraft:air",
        f"setblock {p(f, 2, r)} {TREASURY_LOCK}",
        *_iron_door(p, f, r, facing, step, yard=yard),
        *_lock_marker(p(f, 0, r), facing),
    ]


def _yard_door_frame(p, cell, step, facing, brick):
    """Фигурная кладка без полных стеновых блоков вплотную к двери."""
    f, r = cell
    df, dr = step
    commands = [
        f"fill {p(f-dr, -1, r-df)} {p(f+dr, -1, r+df)} minecraft:stone",
        # На полу перед дверью нельзя оставлять опору для кнопки из оружейной.
        *(f"fill {pos} {pos} {YARD_APPROACH}"
          for pos in (p(f-df, -1, r-dr), p(f+df, -1, r+dr))),
        f"setblock {p(f, 3, r)} minecraft:{brick}s",
    ]
    for sign, inward in ((-1, RIGHT_DIRECTIONS[facing]), (1, LEFT_DIRECTIONS[facing])):
        x, z = f-sign*dr, r+sign*df
        for y, half in enumerate(("top", "top", "bottom", "top")):
            direction = OPPOSITE_DIRECTIONS[inward] if y == 2 else inward
            commands.append(f"setblock {p(x, y, z)} minecraft:{brick}_stairs[facing={direction},half={half}]")
    return commands


def _yard_doors(p, face, entry, exit_cell, brick):
    def outward(cell):
        f, r = cell
        if f == 1:
            return OPPOSITE_DIRECTIONS[face], (-1, 0)
        if r == 0:
            return face, (1, 0)
        if r < 0:
            return LEFT_DIRECTIONS[face], (0, -1)
        return RIGHT_DIRECTIONS[face], (0, 1)

    facing, step = outward(exit_cell)
    back, (df, dr) = outward(entry)
    inward, approach = OPPOSITE_DIRECTIONS[back], (-df, -dr)
    f, r = entry
    df, dr = approach
    return [
        *_yard_door_frame(p, entry, approach, inward, brick),
        *_yard_door_frame(p, exit_cell, step, facing, brick),
        f"setblock {p(f, 2, r)} minecraft:iron_block",
        *_iron_door(p, f, r, inward, approach, yard=True),
        f"setblock {p(f-df, 2, r-dr)} minecraft:stone_button[face=wall,facing={OPPOSITE_DIRECTIONS[inward]}]",
        *_copper_door(p, exit_cell, facing, step, yard=True),
    ]


def _copper_lock_tick_commands():
    # Меняем обе половины без обновлений соседей, чтобы они не копировали старое состояние.
    lock = f"execute as @e[type=minecraft:marker,tag={LOCK_TAG}] at @s"
    return [
        f"{lock} if block ~ ~{y} ~ minecraft:iron_door[half={half},facing={face},open=false] "
        f"if block ~ ~2 ~ {TREASURY_LOCK} if block ^ ^2 ^1 minecraft:redstone_wall_torch[lit=true] "
        f"run setblock ~ ~{y} ~ minecraft:iron_door[half={half},facing={face},open=true] strict"
        for face in DIR_ORDER
        for y, half in enumerate(("lower", "upper"))
    ]


def treasury_structure_commands(face, origin, layout, *, interior=True, palace=False):
    """Зал 13×13×6 с железной облицовкой внутри обычной оболочки."""
    p = lambda f, y, r: rel(face, f, y, r, origin)
    commands = [
        f"fill {p(1, -3, -8)} {p(17, 8, 8)} minecraft:stone_bricks",
        f"fill {p(2, -2, -7)} {p(16, 5, 7)} minecraft:iron_block",
        f"fill {p(3, -1, -6)} {p(15, 4, 6)} minecraft:air",
        f"fill {p(1, 0, 0)} {p(2, 1, 0)} minecraft:air",
        # Дверь и плита остаются на уровне коридора.
        f"setblock {p(3, -1, 0)} minecraft:waxed_cut_copper_stairs[facing={OPPOSITE_DIRECTIONS[face]}]",
        f"setblock {p(3, -1, -1)} minecraft:waxed_cut_copper_stairs[facing={RIGHT_DIRECTIONS[face]},shape=outer_right]",
        f"setblock {p(3, -1, 1)} minecraft:waxed_cut_copper_stairs[facing={LEFT_DIRECTIONS[face]},shape=outer_left]",
    ]
    if palace:
        commands.append(f"fill {p(3, -2, -6)} {p(15, -2, 6)} minecraft:jungle_planks")
    if not interior:
        return commands
    commands += _copper_door(p, (1, 0), face, (1, 0))
    commands += [
        f"setblock {p(2, -1, 0)} minecraft:waxed_copper_block",
        f"fill {p(3, -2, 0)} {p(15, -2, 0)} minecraft:waxed_copper_block",
        f"fill {p(9, -2, -6)} {p(9, -2, 6)} minecraft:waxed_copper_block",
        f"setblock {p(2, 0, 0)} minecraft:stone_pressure_plate[powered=false]",
        # В Java 26.4.1 нет медной плиты. Накладка повторяет размеры каменной.
        f"execute align xyz positioned {p(2, 0, 0)} run summon minecraft:block_display ~ ~ ~ "
        f'{{Tags:["{MAZE_ENTITY_TAG}"],block_state:{{id:"minecraft:waxed_copper_block"}},'
        'transformation:{translation:[0.062f,0f,0.062f],scale:[0.876f,0.064f,0.876f],'
        'left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}',
    ]
    for radius in range(3, 0, -1):
        y = 1 - radius
        commands.append(
            f"fill {p(9-radius, y, -radius)} {p(9+radius, y, radius)} minecraft:gold_block"
        )
    commands += treasury_shutter_commands(face, origin)
    for f in range(3, 16, 2):
        for r in range(-6, 7, 2):
            if r == 0 and f in (7, 9):
                continue
            commands.append(
                f"setblock {p(f, 5, r)} minecraft:waxed_copper_bulb[lit=true,powered=false]"
            )

    frames = iter(layout["frames"])
    chests = iter(layout["chests"])
    chest_blocks = iter(layout["chest_blocks"])
    # Обходим стены так, чтобы сосед справа от сундука был по часовой
    # стрелке от направления его фасада (type=left соединяется с ним).
    walls = (
        (face, 3, 0, 0, 1),
        (RIGHT_DIRECTIONS[face], 9, -6, -1, 0),
        (OPPOSITE_DIRECTIONS[face], 15, 0, 0, -1),
        (LEFT_DIRECTIONS[face], 9, 6, 1, 0),
    )
    for facing, f, r, df, dr in walls:
        for offset in (-5, -3, -1, 1, 3, 5):
            center = rel_block_center(face, f + df*offset, 2, r + dr*offset,
                                      FRAME_CENTER_OFFSETS[facing], origin)
            commands.append(
                f"execute align xyz positioned {center} run summon minecraft:item_frame ~ ~ ~ "
                f'{{block_pos:[I;0,0,0],Facing:{FACING_BYTE_IDS[facing]}b,Tags:["{MAZE_ENTITY_TAG}"],'
                f'Item:{{id:"minecraft:{next(frames)}",count:1}}}}'
            )
        for start in (-4, 3):
            block = next(chest_blocks)
            for half, side in enumerate(("left", "right")):
                offset = start + half
                pos = p(f + df*offset, -1, r + dr*offset)
                chest = next(chests)
                slots = chest["slots"]
                entries = [chest_item_snbt(item, count, slot)
                           for slot, (item, count) in zip(slots, chest["items"])]
                entries.append(enchanted_book_nbt(slots[-1], *chest["book"]))
                if "guide" in chest:
                    entries.append(written_book_nbt(chest["guide_slot"], chest["guide"]))
                commands.append(
                    f"setblock {pos} minecraft:{block}[facing={facing},type={side}]"
                    + "{Items:[" + ",".join(entries) + "]}"
                )
    return commands


def armory_r_extents(width: int = ARMORY_WIDTH) -> tuple[int, int]:
    """Границы интерьера оружейной по оси right (дверь — в клетке right=0)."""
    rmin = -(width // 2)
    return rmin, rmin + width - 1


def _armory_wall_facing(
    face: str,
    f: int,
    r: int,
    length: int = ARMORY_LENGTH,
    width: int = ARMORY_WIDTH,
) -> str:
    """Направление сундука/полки у стены — внутрь оружейной."""
    rmin, rmax = armory_r_extents(width)
    outer_far = length + 2
    if f == 2:
        return face
    if f == outer_far - 1:
        return OPPOSITE_DIRECTIONS[face]
    if r == rmin:
        return RIGHT_DIRECTIONS[face]
    return LEFT_DIRECTIONS[face]


def roll_armory_layout(rng: random.Random) -> dict:
    """Планирует сундуки, стойки брони, полки и угол с ящиком."""
    length, width = ARMORY_LENGTH, ARMORY_WIDTH
    rmin, rmax = armory_r_extents(width)
    outer_far = length + 2

    # Случайный угол для ящика со светильником.
    corners = [
        (2, rmin),
        (2, rmax),
        (outer_far - 1, rmin),
        (outer_far - 1, rmax),
    ]
    corner = rng.choice(corners)

    # Клетки пола вдоль стен, кроме прохода от двери, угла с ящиком и
    # места под кнопкой внутри справа от двери.
    wall_cells = [
        (f, r)
        for f in (2, outer_far - 1)
        for r in range(rmin, rmax + 1)
    ] + [
        (f, r)
        for f in range(3, outer_far - 1)
        for r in (rmin, rmax)
    ]
    reserved = {corner, (2, 0), (2, 1)}
    candidates = sorted(
        cell for cell in set(wall_cells) if cell not in reserved
    )
    rng.shuffle(candidates)
    chest_count = rng.randint(ARMORY_CHEST_MIN, ARMORY_CHEST_MAX)
    stand_count = rng.randint(ARMORY_STAND_MIN, ARMORY_STAND_MAX)
    chest_cells = candidates[:chest_count]
    stand_cells = candidates[chest_count:chest_count + stand_count]
    shelf_cells = candidates[chest_count + stand_count:]

    chests = [
        {
            "f": f,
            "r": r,
            "items": roll_armory_chest_loot(rng),
        }
        for f, r in sorted(chest_cells)
    ]
    armor_stands = [
        {
            "f": f,
            "r": r,
            "loot": roll_armory_armor_loot(rng),
        }
        for f, r in sorted(stand_cells)
    ]
    extras = ["bow", "crossbow"]
    if rng.random() < ARMORY_TRIDENT_CHANCE:
        extras.append("trident")
    shelf_extras = dict(zip(rng.sample(shelf_cells, len(extras)), extras))
    shelves = [
        {
            "f": f,
            "r": r,
            "items": roll_armory_shelf_items(rng, shelf_extras.get((f, r))),
        }
        for f, r in sorted(shelf_cells)
    ]
    return {
        "width": width,
        "length": length,
        "crate": roll_lit_crate(rng, *corner),
        "chests": chests,
        "armor_stands": armor_stands,
        "shelves": shelves,
    }


def armory_structure_commands(
    face: str,
    origin: tuple[int, int],
    layout: dict,
    entity_tag: str | None = None,
    *, interior: bool = True,
) -> list[str]:
    """Строит оружейную по готовому плану layout в направлении face.

    Интерьер 5x5x3: пол из дубовых досок, стены, потолок, основание и
    подпол из каменного кирпича. Железная дверь посередине ближней
    стены, кнопка только внутри (снаружи кнопки нет). У стен сундуки
    со стрелами, снежками и щитами; стойки со случайной бронёй; на стенах
    полки с мечами, копьями, луками и арбалетами; в случайном углу ящик со светильником.
    """
    length, width = ARMORY_LENGTH, ARMORY_WIDTH
    rmin, rmax = armory_r_extents(width)
    rw_min, rw_max = rmin - 1, rmax + 1
    outer_far = length + 2
    door_facing = rotate_facing(face, "east")
    p = lambda f, u, r: rel(face, f, u, r, origin)  # noqa: E731

    commands = [
        f"# Оружейная в направлении {face}: интерьер {width}x{length}, "
        f"высота {ARMORY_HEIGHT}",
        "# Подпол, основание, стены (каменный кирпич), деревянный пол, потолок",
        f"fill {p(1, -2, rw_min)} {p(outer_far, -2, rw_max)} minecraft:stone_bricks",
        f"fill {p(1, -1, rw_min)} {p(outer_far, -1, rw_max)} minecraft:stone_bricks",
        f"fill {p(2, -1, rmin)} {p(outer_far - 1, -1, rmax)} minecraft:oak_planks",
        f"fill {p(1, 0, rw_min)} {p(outer_far, ARMORY_HEIGHT - 1, rw_max)} "
        "minecraft:stone_bricks",
        f"fill {p(2, 0, rmin)} {p(outer_far - 1, ARMORY_HEIGHT - 1, rmax)} "
        "minecraft:air",
        f"fill {p(1, ARMORY_HEIGHT, rw_min)} "
        f"{p(outer_far, ARMORY_HEIGHT, rw_max)} minecraft:stone_bricks",
        "# Железная дверь посередине ближней стены",
        f"setblock {p(1, 0, 0)} minecraft:iron_door[half=lower,facing={door_facing},hinge=left,open=false,powered=false]",
        f"setblock {p(1, 1, 0)} minecraft:iron_door[half=upper,facing={door_facing},hinge=left,open=false,powered=false]",
        "# Деревянная кнопка внутри справа от двери",
        f"setblock {p(2, 1, 1)} "
        f"minecraft:oak_button[face=wall,facing={face},powered=false]",
    ]

    if not interior:
        return commands

    commands.extend(crate_commands(p, layout["crate"]))

    if "entrance_chest" in layout:
        # В коридоре сундук утоплен в пол и не перекрывает проход.
        commands.append(
            f"setblock {p(0, -1, 0)} minecraft:chest[facing={OPPOSITE_DIRECTIONS[face]},type=single]"
            f"{warehouse_chest_items_snbt(layout['entrance_chest'])}"
        )

    # Сундуки у стен: стрелы, снежки и по одному щиту.
    commands.append(
        f"# Сундуки у стен ({len(layout['chests'])} шт., "
        f"{ARMORY_CHEST_MIN}–{ARMORY_CHEST_MAX})"
    )
    for chest in layout["chests"]:
        f, r = chest["f"], chest["r"]
        facing = _armory_wall_facing(face, f, r, length, width)
        items = chest["items"]
        summary = (
            f"стрел {sum(c for i, c in items if i == 'arrow')} "
            f"({sum(1 for i, _ in items if i == 'arrow')} стек.), "
            f"снежков {sum(c for i, c in items if i == 'snowball')}"
        )
        commands.append(f"# Сундук: {summary}, один щит")
        commands.append(
            f"setblock {p(f, 0, r)} "
            f"minecraft:chest[facing={facing},type=single,waterlogged=false]"
            f"{warehouse_chest_items_snbt(items)}"
        )

    # Стойки со случайной бронёй.
    commands.append(
        f"# Стойки со случайной бронёй "
        f"({len(layout['armor_stands'])} шт., "
        f"{ARMORY_STAND_MIN}–{ARMORY_STAND_MAX})"
    )
    yaw = ARMOR_STAND_YAWS[face]
    for stand in layout["armor_stands"]:
        f, r = stand["f"], stand["r"]
        armor, bits = stand["loot"]
        pos = rel_centered(face, f, 0, r, origin)
        nbt = armor_stand_nbt(armor, bits, yaw, entity_tag)
        commands.append(f"# Комплект: {armor[0].rsplit('_', 1)[0]}")
        commands.append(
            f"execute align xyz positioned {pos} run "
            f"summon minecraft:armor_stand ~ ~ ~ {nbt}"
        )

    # Полки на стенах с мечами, копьями, луками и арбалетами.
    commands.append(
        f"# Полки на стенах с мечами, копьями, луками и арбалетами "
        f"({len(layout['shelves'])} шт.)"
    )
    for shelf in layout["shelves"]:
        f, r = shelf["f"], shelf["r"]
        facing = _armory_wall_facing(face, f, r, length, width)
        items = shelf["items"]
        items_text = ", ".join(
            f"{item} x{count}" for item, count in items
        )
        commands.append(f"# Полка: {items_text}")
        commands.append(
            f"setblock {p(f, 1, r)} "
            f"{SHELF_BLOCK}[facing={facing}]"
            f"{warehouse_chest_items_snbt(items)}"
        )
    return commands


def generate_armory_commands(
    seed: int | None = None,
    face: str = "east",
    stats: dict | None = None,
) -> list[str]:
    """Возвращает строки функции minotaurus:armory."""
    rng = random.Random(seed) if seed is not None else random.Random()
    layout = roll_armory_layout(rng)
    rooms = [{"type": "armory", "armory": layout}]
    distribute_floor_supplies(rooms)
    distribute_door_buttons(rooms, rng)
    _record_armory_stats(stats, ARMORY_FUNCTION_NAME, layout)
    commands = [
        f"# Оружейная {NAMESPACE}:{ARMORY_FUNCTION_NAME} "
        f"версия генератора {VERSION}",
        f"# Face: {face}",
        f"# Размер интерьера: {ARMORY_WIDTH}x{ARMORY_LENGTH}x{ARMORY_HEIGHT}",
    ]
    if seed is not None:
        commands.append(f"# Seed: {seed}")
    commands += armory_structure_commands(face, (0, 0), layout)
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
    *, allow_balcony: bool = True, require_extra_door: bool = False, window_walls=None,
) -> dict:
    """Планирует окна, дверь, шкафы, свечи, горшки, рамки, флаги и картины."""
    if flag_color is None:
        flag_color = rng.choice(BANNER_COLORS)
    available = list(LIVING_ROOM_WALLS)
    extra_door = None
    if rng.random() < LIVING_ROOM_EXTRA_DOOR_CHANCE or require_extra_door:
        extra_door = rng.choice(available)
        available.remove(extra_door)
    walls = rng.sample(available, rng.randint(1, len(available)))
    if window_walls is not None:
        walls = list(window_walls)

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

    # На стене без окон и дверей — большая картина по центру стены.
    plain_walls = [
        wall
        for wall in LIVING_ROOM_WALLS
        if wall not in walls and wall != extra_door
    ]
    paintings: list[dict] = []
    for wall in plain_walls:
        variant, pw, ph = rng.choice(BIG_PAINTINGS)
        # Картина высотой 3–4 блока: нижний ряд на высоте 1 от пола,
        # блок-якорь painting на высоте 2 (низ 1, верх 3 или 4).
        bottom = (LIVING_ROOM_HEIGHT - ph + 1) // 2
        anchor_y = bottom + 1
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

    # Флаги остаются и по бокам балконной двери.
    balcony = None
    # Сохраняем последовательность случайных чисел для планов версии 0.5,
    # даже когда на первом этаже вместо балкона остаётся окно.
    if "far" in walls:
        balcony = "far"
    elif walls and (len(walls) > 1 or rng.random() < LIVING_ROOM_BALCONY_CHANCE):
        balcony = rng.choice(walls)
    if not allow_balcony:
        balcony = None
    if balcony:
        walls.remove(balcony)

    # Музыка и шкафы не должны менять дальнейшую планировку лабиринта.
    decor = copy.copy(rng)
    music_disc = decor.choice(LIVING_ROOM_MUSIC_DISCS)
    # Ближний левый угол оставляем свободным для общего проигрывателя.
    corners = [(2, rmax - 1), (length + 1, rmin), (length + 1, rmax - 1)]
    bookcases = []
    for f, r in decor.sample(corners, decor.randint(1, len(corners))):
        flower = decor.choice(LIVING_ROOM_FLOWERS) if decor.random() < 0.5 else None
        bookcases.append({"f": f, "r": r, "flower": flower})

    return {
        "width": width,
        "length": length,
        "windows": walls,
        "balcony": balcony,
        "extra_door": extra_door,
        "flag_color": flag_color,
        "candles": candles,
        "table_pots": table_pots,
        "table_food_frames": table_food_frames,
        "banners": banners,
        "paintings": paintings,
        "music_disc": music_disc,
        "bookcases": bookcases,
    }


def _balcony_geometry(face, origin, length, width, wall):
    """Начало координат балкона — левая створка при взгляде наружу."""
    fx, fz, rx, rz = FACE_VECTORS[face]
    f, r = living_room_wall_centers(length, width)[wall][int(wall == "right")]
    x, z = origin[0] + f * fx + r * rx, origin[1] + f * fz + r * rz
    outward = OPPOSITE_DIRECTIONS[living_room_wall_facing(face, wall)]
    fx, fz, rx, rz = FACE_VECTORS[outward]

    def cell(d, offset):
        return x + d * fx + offset * rx, z + d * fz + offset * rz

    deck = {cell(d, i) for d in range(1, 4) for i in range(-2, 4)}
    door = dict(cell=(x, z), extra_cells=[cell(0, 1)], wall={(x, z), cell(0, 1)},
                dir=OPPOSITE_DIRECTIONS[outward], used=True, role=None)
    return dict(type=BALCONY_TYPE1, face=outward, origin=(x, z), length=3, width=6,
                outer_far=3, footprint=deck, interior=deck, protected=set(deck), doors=[door])


def balcony_structure_commands(face, origin, *, remove=False, y=0):
    def p(d, h, r):
        return rel(face, d, y + h, r, origin)

    if remove:
        commands = [f"fill {p(1, -1, -2)} {p(3, 0, 3)} minecraft:air"]
    else:
        commands = [
            "# Балкон типа 1 с каменными перилами",
            f"fill {p(1, -1, -2)} {p(3, -1, 3)} minecraft:stone_brick_slab[type=top]",
            f"fill {p(1, 0, -2)} {p(3, 4, 3)} minecraft:air",
            f"fill {p(3, 0, -2)} {p(3, 0, 3)} minecraft:stone_brick_wall",
        ]
    for edge in (-2, 3):
        if not remove:
            commands.append(f"setblock {p(1, -1, edge)} minecraft:stone_bricks")
            commands.append(f"fill {p(1, 0, edge)} {p(2, 0, edge)} minecraft:stone_brick_wall")
        support = "air" if remove else f"stone_brick_stairs[half=top,facing={OPPOSITE_DIRECTIONS[face]}]"
        commands.append(f"setblock {p(1, -2, edge)} minecraft:{support}")
    return commands


def living_room_structure_commands(
    face: str,
    origin: tuple[int, int],
    layout: dict,
    entity_tag: str | None = None,
    *, include_balcony: bool = True, interior: bool = True,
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
    ступеней с подушкой в цвет флагов.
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

    if balcony := layout.get("balcony"):
        add_double_door(balcony, wall_labels[balcony])
        if include_balcony:
            deck = _balcony_geometry(face, origin, length, width, balcony)
            commands += balcony_structure_commands(deck["face"], deck["origin"])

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

    if not interior:
        return commands

    if layout["music_disc"]:
        commands += [
            "# Сундук прямо над проигрывателем включает повтор пластинки",
            f"setblock {p(2, 0, rmin)} minecraft:jukebox",
            f"setblock {p(2, 1, rmin)} minecraft:chest[facing={face},type=single]"
            f"{warehouse_chest_items_snbt([(layout['music_disc'], 1)])}",
        ]

    commands.append("# Книжные шкафы в углах гостиной")
    for bookcase in layout["bookcases"]:
        f, r = bookcase["f"], bookcase["r"]
        commands.append(f"fill {p(f, 0, r)} {p(f, 2, r + 1)} minecraft:bookshelf")
        if flower := bookcase["flower"]:
            commands.append(f"setblock {p(f, 3, r)} minecraft:potted_{flower}")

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

    flag_color = layout["flag_color"]
    commands.append(
        "# Восемь стульев из тёмных дубовых ступеней с подушкой в цвет флагов"
    )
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
        commands.extend(chair_commands(face, origin, f, r, facing, flag_color, entity_tag))

    # Флаги (шторы) на стенах с окнами: по 2 на расстоянии 1 блока от окна.
    banners = layout.get("banners", [])
    if banners:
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
    *, allow_balcony: bool = True,
) -> list[str]:
    """Возвращает строки функции minotaurus:living_room."""
    rng = random.Random(seed) if seed is not None else random.Random()
    width = rng.choice(LIVING_ROOM_SIZES)
    length = rng.choice(LIVING_ROOM_SIZES)
    if flag_color is None:
        flag_color = rng.choice(BANNER_COLORS)
    layout = roll_living_room_layout(rng, width, length, flag_color, allow_balcony=allow_balcony)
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


# Для стрельбища целое число задаёт расстояние от левого края газона до входа.
CourtyardSides = str | tuple[str, ...] | int


def courtyard_sides(side: CourtyardSides) -> tuple[str, ...]:
    if isinstance(side, int):
        return ()
    return (side,) if isinstance(side, str) else side


def courtyard_options(kind=COURTYARD_FUNCTION_NAME):
    if kind == TRAINING_HALL:
        return [(15, 9, side) for side in COURTYARD_EXITS]
    if kind == SHOOTING_RANGE:
        # Три блока на дорожку, общие ограды и по полосе травы вдоль стен.
        return [(width + 6, width, offset) for width in range(11, 24, 4)
                for offset in range(1, width - 1)]
    if kind == MINOTAUR_YARD:
        return [(MINOTAUR_SIZE, MINOTAUR_SIZE, side) for side in COURTYARD_EXITS]
    if kind in HEDGE_MAZES:
        passage, hedge, _ = HEDGE_MAZES[kind]
        sizes = [passage + gaps * (passage + hedge) for gaps in range(2, 6)]
        if kind == MAZE_YARD3_FUNCTION_NAME:
            sizes.extend((26, 30, 34))
        elif kind == MAZE_YARD4_FUNCTION_NAME:
            sizes.extend((33, 38, 42))
        return [(length, width, side) for length in sizes for width in sizes
                for side in COURTYARD_EXITS]
    if kind == COURTYARD4_FUNCTION_NAME:
        return [(2 * w, w, side) for w in range(3, 11) for side in ("left", "right")]
    if kind in FOUR_WAY_COURTYARDS:
        minimum = 7 if kind == COURTYARD5_FUNCTION_NAME else 10
        return [(size, size, COURTYARD_EXITS) for size in range(minimum, 16)]
    if kind == COURTYARD2_FUNCTION_NAME:
        return [
            (length, width, sides)
            for size in range(7, 16, 2)
            for length, width in ([(7, 7)] if size == 7 else [(size, 7), (7, size)])
            for sides in (("far",), ("left",), ("right",), ("far", "left"),
                          ("far", "right"), ("left", "right"), ("far", "left", "right"))
        ]

    # Размеры вдоль взгляда и поперёк него. Войти можно и с длинной стороны.
    return [
        (length, width, side)
        for size in range(7, 16, 2)
        for length, width in ((size, 5), (5, size))
        for side in ("far", "left", "right")
    ]


def courtyard_exit(length: int, width: int, side: str) -> tuple[int, int]:
    if side == "far":
        return length + 2, 0
    rmin, rmax = library_r_extents(width)
    return corridor_door_forward(length), (rmax + 1 if side == "right" else rmin - 1)


def courtyard_layout(length: int, width: int, side: CourtyardSides, kind: str):
    """Прямоугольники основания и газона, затем выходы в локальных координатах."""
    if kind == COURTYARD4_FUNCTION_NAME:
        g = corridor5_geometry(width, length, side)
        return [g["a_outer"], g["b_outer"]], [g["a_interior"], g["b_interior"]], [g["exit_door"]]
    if kind == SHOOTING_RANGE:
        rmin, rmax = -side, width - 1 - side
    else:
        rmin, rmax = library_r_extents(width)
    return (
        [(1, length + 2, rmin - 1, rmax + 1)],
        [(2, length + 1, rmin, rmax)],
        [courtyard_exit(length, width, wall) for wall in courtyard_sides(side)],
    )


YARD_MASONRY_START = "# Кладка лабиринта Минотавра"
YARD_MASONRY_END = "# Конец кладки лабиринта Минотавра"


def _courtyard_clearance(floors):
    """Keep the underside of higher floors intact when building a manual castle top down."""
    above = {}
    for level in reversed(range(len(floors))):
        y = level * FLOOR_HEIGHT
        for room in floors[level]:
            if room["type"] not in MAZE_COURTYARD_TYPES:
                continue
            # Local coordinates survive translation and rotation of the whole build.
            ox, oz = room["origin"]
            fx, fz, rx, rz = FACE_VECTORS[room["face"]]
            limits = {}
            for x, z in room["interior"] & above.keys():
                top = above[x, z] - y - 1
                if top < COURTYARD_CLEAR_TOP:
                    limits[(x-ox)*fx + (z-oz)*fz, (x-ox)*rx + (z-oz)*rz] = top
            if limits:
                room["clearance"] = limits
        for room in floors[level]:
            bottom = y + _vertical_bounds(room)[0]
            for cell in room["footprint"]:
                above[cell] = bottom


def _yard_air_rectangles(f0, f1, r0, r1, limits):
    """Merge matching runs on adjacent rows so a partial roof needs few fill commands."""
    if not limits:
        yield f0, f1, r0, r1, COURTYARD_CLEAR_TOP
        return
    active = {}
    for r in range(r0, r1+2):
        runs = {}
        if r <= r1:
            start = f0
            height = limits.get((start, r), COURTYARD_CLEAR_TOP)
            for f in range(f0+1, f1+2):
                next_height = limits.get((f, r), COURTYARD_CLEAR_TOP)
                if f > f1 or height != next_height:
                    key = start, f-1, height
                    runs[key] = active.pop(key, r)
                    start, height = f, next_height
        for (left, right, top), first in active.items():
            yield left, right, first, r-1, top
        active = runs


def courtyard_structure_commands(
    face: str, origin: tuple[int, int], length: int, width: int,
    side: CourtyardSides, kind: str = COURTYARD_FUNCTION_NAME, *, dungeon=False, clearance=None, openings=None,
) -> list[str]:
    def p(f, y, r):
        return rel(face, f, y, r, origin)

    mid = corridor_door_forward(length)
    outer, inner, exits = courtyard_layout(length, width, side, kind)
    masonry = "deepslate_bricks" if dungeon and kind == MINOTAUR_YARD else "stone_bricks"
    commands = [
        f"fill {p(f0, -2, r0)} {p(f1, 4, r1)} minecraft:{masonry}"
        for f0, f1, r0, r1 in outer
    ]
    for f0, f1, r0, r1 in inner:
        if dungeon:
            ceiling_y = DUNGEON_MAZE_CEILING if kind in HEDGE_MAZES else 5
            ceiling = "dripstone_block" if kind in HEDGE_MAZES else masonry
            commands.append(f"fill {p(f0, ceiling_y, r0)} {p(f1, ceiling_y, r1)} minecraft:{ceiling}")
            commands.append(f"fill {p(f0, 0, r0)} {p(f1, ceiling_y-1, r1)} minecraft:air")
        else:
            for a, b, c, d, top in _yard_air_rectangles(f0, f1, r0, r1, clearance):
                commands.append(f"fill {p(a, 0, c)} {p(b, top, d)} minecraft:air")
    if openings is None:
        openings = [(1, 0), *exits]
    for f, r in openings:
        commands.append(f"fill {p(f, 0, r)} {p(f, 1, r)} minecraft:air")
    if kind == MINOTAUR_YARD and not dungeon:
        return [YARD_MASONRY_START, *commands, YARD_MASONRY_END]
    if kind in (SHOOTING_RANGE, TRAINING_HALL, *FOUR_WAY_COURTYARDS, COURTYARD4_FUNCTION_NAME, *ROUTE_MAZES):
        return commands
    # Поперечные арки с вершиной на y=5. Под краями остаётся 3 блока.
    rmin, _ = library_r_extents(width)
    radius = min(length, width) // 2
    for along in range(0, max(length, width), 2):
        for across in range(-radius, radius + 1):
            f, r = (2 + along, across) if width <= length else (mid + across, rmin + along)
            y = 3 + radius - abs(across)
            limit = clearance.get((f, r), COURTYARD_CLEAR_TOP) if clearance else COURTYARD_CLEAR_TOP
            if y >= 5:
                if limit >= 5:
                    commands.append(f"setblock {p(f, 5, r)} minecraft:stone_bricks")
                continue
            if width <= length:
                inward = RIGHT_DIRECTIONS[face] if across < 0 else LEFT_DIRECTIONS[face]
            else:
                inward = face if across < 0 else OPPOSITE_DIRECTIONS[face]
            outward = OPPOSITE_DIRECTIONS[inward]
            commands.append(
                f"setblock {p(f, y, r)} minecraft:stone_brick_stairs[facing={outward},half=top]"
            )
            if y+1 <= limit and (not dungeon or y + 1 < 5):
                commands.append(
                    f"setblock {p(f, y+1, r)} minecraft:stone_brick_stairs[facing={inward},half=bottom]"
                )

    return commands


def fountain_commands(p, size, path, *, dungeon=False, clearance=None, lava=False):
    fluid = "lava" if lava else "water"
    # От стены до чаши остаются полоса газона и кольцевая дорожка.
    lo, hi = library_r_extents(size)
    a, b = 4, size - 1
    l, r = lo + 2, hi - 2
    commands = [
        f"fill {p(a-1, -1, l-1)} {p(b+1, -1, r+1)} {path}",
        f"fill {p(a, -1, l)} {p(b, 0, r)} minecraft:stone_bricks",
    ]
    if size <= 8:
        # В узкой чаше струя над бортиком залила бы дорожку.
        base = "netherrack" if lava else "soul_sand"
        commands.extend([
            f"fill {p(a+1, -1, l+1)} {p(b-1, -1, r-1)} minecraft:{base}",
            f"fill {p(a+1, 0, l+1)} {p(b-1, 0, r-1)} minecraft:{fluid}",
        ])
    else:
        height = 2 + (size - 9) // 2
        if dungeon:
            height = min(height, 4)
        f0, f1 = (a+b)//2, (a+b+1)//2
        r0, r1 = (l+r)//2, (l+r+1)//2
        if clearance:
            height = min(height, *(clearance.get((f, r), height)
                                   for f in (f0, f1) for r in (r0, r1)))
        commands.extend([
            f"fill {p(a+1, -1, l+1)} {p(b-1, -1, r-1)} minecraft:sea_lantern",
            f"fill {p(a+1, 0, l+1)} {p(b-1, 0, r-1)} minecraft:air",
            f"fill {p(f0, 0, r0)} {p(f1, height-1, r1)} minecraft:chiseled_stone_bricks",
            f"fill {p(f0, height, r0)} {p(f1, height, r1)} minecraft:{fluid}",
        ])
    return commands


def _hedge_tree(rows, cols, entrance, exit_nodes, rng):
    """Рёбра дерева проходов. Дверь между узлами требует ребра вдоль стены."""
    nodes = range(rows * cols)
    neighbors = []
    for node in nodes:
        i, j = divmod(node, cols)
        neighbors.append([x * cols + y for x, y in
                          ((i-1, j), (i+1, j), (i, j-1), (i, j+1))
                          if 0 <= x < rows and 0 <= y < cols])

    # Короткие отрезки у дверей не считаем полноценными тупиками.
    doors = set(entrance) | set(exit_nodes)
    available = set(nodes) - doors
    reserve = max(2, round(len(nodes) / 5))
    min_forks = max(1, len(nodes) // 12)
    variants = [(a, b) for a in entrance for b in exit_nodes]
    rng.shuffle(variants)

    def distance(a, b):
        return abs(a // cols - b // cols) + abs(a % cols - b % cols)

    forks = []

    def choose_forks():
        # Выбираем разные развилки внутри маршрута. Каждый новый проход
        # присоединяется только к одной точке, поэтому обходов не возникает.
        forks.clear()
        free = remaining - {end}
        for v in path[1:-1]:
            options = [w for w in neighbors[v] if w in free]
            if options:
                w = rng.choice(options)
                forks.append((v, w))
                free.remove(w)
        return len(forks) >= min_forks

    def search(node):
        nonlocal budget
        budget -= 1
        if node == end:
            return choose_forks()
        if len(path) + distance(node, end) > target:
            return False
        remaining.remove(node)
        seen = {end}
        pending = [end]
        while pending:
            for w in neighbors[pending.pop()]:
                if w in remaining and w not in seen:
                    seen.add(w)
                    pending.append(w)
        if len(path) + len(seen) < target:
            remaining.add(node)
            return False
        options = [v for v in neighbors[node] if v in remaining]
        rng.shuffle(options)
        options.sort(key=lambda v: sum(w in remaining for w in neighbors[v]))
        for v in options:
            if v == end and len(path) + 1 != target:
                continue
            path.append(v)
            if budget > 0 and search(v):
                return True
            path.pop()
        remaining.add(node)
        return False

    # Сначала пробуем самый длинный путь с запасом места для тупиков.
    for target in range(len(available) + 2 - reserve, 0, -1):
        for start, end in variants:
            if (target - 1 - distance(start, end)) % 2:
                continue
            remaining = available | {start, end}
            # При неудачном порядке соседей выгоднее попробовать другой.
            # Растущий лимит позволяет закончить и полный перебор.
            limit_steps = 500
            while True:
                budget = limit_steps
                path = [start]
                found = search(start)
                if found or budget > 0:
                    break
                limit_steps *= 2
            if found:
                break
        else:
            continue
        break
    else:
        raise ValueError("Не удалось проложить маршрут с развилками")

    route = list(zip(path, path[1:]))
    thresholds = []
    for door in (entrance, exit_nodes):
        if len(door) == 2:
            thresholds.append(door)
    branches = rng.sample(forks, min_forks)
    main = set(path) | doors
    visited = main | {w for _, w in branches}
    while len(visited) < len(nodes):
        # Сначала удлиняем ложные ходы, чтобы игрок не сразу видел тупик.
        options = [(v, w) for v in nodes if v in visited
                   for w in neighbors[v] if w not in visited]
        extensions = [(v, w) for v, w in options if v not in main]
        a, b = rng.choice(extensions or options)
        branches.append((a, b))
        visited.add(b)
    return route, thresholds, branches


def _overgrown_bushes(route, branches, corner, width, height, rng, interior, *, allow_tunnels=True):
    """Заросли между узлами с проходимой в обе стороны серединой."""
    branch = rng.choice(branches) if allow_tunnels else None
    hatch = direction = None
    jump_count = 3 * max(1, len(route) // 3)
    obstacles = rng.sample(route, min(len(route), jump_count + int(interior)))
    tunnels = [branch] if branch else []
    if interior and allow_tunnels:
        tunnels.append(obstacles.pop())
    # Если весь основной путь занят, оставшиеся кусты ставим в ответвлениях.
    if len(obstacles) < jump_count:
        free = [edge for edge in branches if edge != branch]
        obstacles.extend(rng.sample(free, min(len(free), jump_count - len(obstacles))))

    bushes = {}
    extended = set()
    for a, b in tunnels + obstacles:
        f, r = corner(a)
        end_f, end_r = corner(b)
        df = (end_f > f) - (end_f < f)
        dr = (end_r > r) - (end_r < r)
        mid = width // 2
        f, r = f + mid, r + mid
        tunnel = (a, b) in tunnels
        # Между площадками два ряда. Для третьего занимаем край начальной
        # площадки только один раз, чтобы кусты на развилке не пересекались.
        depth = rng.randint(1, 2 if a in extended else 3)
        first = 1 if depth == 3 else 2
        if depth == 3:
            extended.add(a)
        for row in range(depth):
            distance = first + row
            for offset in range(-mid, mid + 1):
                cell = (f + distance*df - offset*dr, r + distance*dr + offset*df)
                if tunnel:
                    # Бока лаза могут сужаться, середина остаётся сквозной.
                    solid = offset != 0 and rng.random() < 0.35
                    bushes[cell] = range(0 if solid else 1, height)
                else:
                    # В центре подъём и спуск не превышают одного блока.
                    # С вершины в два блока до верха изгороди ещё два.
                    high = (depth == 3 and row == 1) if offset == 0 else rng.random() < 0.5
                    bushes[cell] = range(2 if high else 1)
        if (a, b) == branch:
            # Ответвление направлено от главного пути. Люк стоит сразу за лазом.
            hatch = (f + (first + depth)*df, r + (first + depth)*dr)
            direction = next(name for name, vector in DIR_VECTORS.items() if vector == (df, dr))
    return bushes, hatch, direction


def _yard_lichen(p, face, lawn, free, rng):
    """Небольшие пятна на наружных стенах над растениями и проёмами."""
    edges = [(f, r, direction) for f, r in sorted(free)
             for direction, (df, dr) in DIR_VECTORS.items() if (f+df, r+dr) not in lawn]
    rng.shuffle(edges)
    commands = []
    covered = set()
    for f, r, direction in edges:
        if any(abs(f-x) + abs(r-z) < 6 for x, z in covered):
            continue
        df, dr = DIR_VECTORS[direction]
        side = rotate_facing(face, direction)
        for offset in range(-1, 2):
            x, z = f + offset*dr, r - offset*df
            if (x, z) in free and (x+df, z+dr) not in lawn:
                commands.append(f"setblock {p(x, 2, z)} minecraft:glow_lichen[{side}=true]")
                covered.add((x, z))
    return commands


def hedge_maze_commands(p, bounds, doors, rng, kind, *, face, interior=True, dungeon=False):
    f0, f1, r0, r1 = bounds
    width, thickness, height = HEDGE_MAZES[kind]
    step = width + thickness
    if kind == MAZE_YARD4_FUNCTION_NAME:
        path = "minecraft:dirt_path"
    elif kind in (MAZE_YARD3_FUNCTION_NAME, MAZE_YARD5_FUNCTION_NAME):
        path = "minecraft:grass_block"
    else:
        path = rng.choice(("minecraft:dirt_path", "minecraft:gravel"))
    leaves = rng.choice(LEAF_TYPES)
    if dungeon:
        path = "minecraft:gravel"

    # На стороне 42 блока сетку длиной 38 обрамляем двумя полосами изгороди.
    pad_f = thickness if f1 - f0 + 1 == 42 else 0
    pad_r = thickness if r1 - r0 + 1 == 42 else 0
    f0, f1 = f0 + pad_f, f1 - pad_f
    r0, r1 = r0 + pad_r, r1 - pad_r

    rows = (f1 - f0) // step + 1
    cols = (r1 - r0) // step + 1
    route = set()

    def corner(node):
        i, j = divmod(node, cols)
        return f0 + i * step, r0 + j * step

    def connect(f, r, a, b):
        route.update((x, z) for x in range(min(f, a), max(f, a) + 1)
                     for z in range(min(r, b), max(r, b) + 1))

    def door_nodes(f, r):
        # Проём напротив изгороди попадает между соседними узлами.
        if f < f0 or f > f1:
            edge = f0 if f < f0 else f1 - width + 1
            if pad_f:
                connect(edge, r - 1, edge + (-pad_f if f < f0 else pad_f), r - 1)
            offset, gap = divmod(r - r0, step)
            node = (0 if f < f0 else rows - 1) * cols + offset
            stride = 1
        else:
            edge = r0 if r < r0 else r1 - width + 1
            if pad_r:
                connect(f - 1, edge, f - 1, edge + (-pad_r if r < r0 else pad_r))
            offset, gap = divmod(f - f0, step)
            node = offset * cols + (0 if r < r0 else cols - 1)
            stride = cols
        return (node, node + stride) if gap >= width else (node,)

    main, thresholds, branches = _hedge_tree(
        rows, cols, door_nodes(*doors[0]), door_nodes(*doors[1]), rng)
    extra_thresholds = set()
    for door in doors[2:]:
        nodes = door_nodes(*door)
        if len(nodes) == 2:
            extra_thresholds.add(nodes)
            extra_thresholds.add(nodes[::-1])
            thresholds.append(nodes)
    for a, b in main + thresholds + branches:
        connect(*corner(a), *corner(b))

    f0, f1, r0, r1 = bounds
    passages = {(f + df, r + dr) for f, r in route
                for df in range(width) for dr in range(width)}
    paving = set(doors)
    if width == 1 or (dungeon and width == 2):
        paving.update(passages)
    elif dungeon or kind == MAZE_YARD4_FUNCTION_NAME:
        paving.update((f + 1, r + 1) for f, r in route)
        for f, r in doors:
            paving.add((min(max(f, f0), f1), min(max(r, r0), r1)))
    commands = [f"setblock {p(f, -1, r)} {path}" for f, r in sorted(paving)]
    overgrown = kind == MAZE_YARD5_FUNCTION_NAME
    if overgrown:
        # An extra door can land on an existing path between two nodes.
        # Keep that stretch free of jump obstacles and crawl tunnels.
        if extra_thresholds:
            main = [edge for edge in main if edge not in extra_thresholds]
            branches = [edge for edge in branches if edge not in extra_thresholds]
        # Only two-door mazes have designated trapdoor supplies on both sides.
        bushes, hatch, direction = _overgrown_bushes(
            main, branches, corner, width, height, rng, interior, allow_tunnels=len(doors) == 2)
    leaf = f"minecraft:{leaves}_leaves[persistent=true]"

    def barrier(f, r, levels):
        cap = "red_mushroom_block" if (f + r) % 3 else "brown_mushroom_block"
        for y in levels:
            block = leaf
            if dungeon:
                block = "minecraft:" + (cap if y == levels[-1] else "mushroom_stem")
            commands.append(f"setblock {p(f, y, r)} {block}")

    # Декор проходов не должен менять маршрут в следующем дворе.
    plant_rng = copy.copy(rng) if dungeon and interior else None
    first_bush = None
    if plant_rng and width == 3:
        available = passages - paving
        if overgrown:
            available.difference_update(bushes)
            available.discard(hatch)
        if available:
            first_bush = plant_rng.choice(sorted(available))
    caps = []
    ceiling_cells = []
    hanging_y = DUNGEON_MAZE_CEILING - 1
    tip_y = min(height, hanging_y)
    wall_cells = 0
    for f in range(f0, f1 + 1):
        for r in range(r0, r1 + 1):
            if (f, r) not in passages:
                wall_cells += 1
                if dungeon and wall_cells % 4 == 2:
                    # Сплошное основание сохраняет высоту препятствия.
                    commands.append(f"fill {p(f, 0, r)} {p(f, tip_y-1, r)} minecraft:dripstone_block")
                    commands.append(f"setblock {p(f, tip_y, r)} minecraft:pointed_dripstone[vertical_direction=up]")
                else:
                    barrier(f, r, range(height))
                    if dungeon:
                        caps.append((f, r))
            elif dungeon:
                if overgrown and (f, r) in bushes:
                    continue
                if (f + 3*r) % 5 == 0:
                    commands.append(f"setblock {p(f, hanging_y, r)} minecraft:pointed_dripstone[vertical_direction=down]")
                elif interior:
                    ceiling_cells.append((f, r))
                if plant_rng and (f, r) not in paving and not (overgrown and (f, r) == hatch):
                    roll = plant_rng.random()
                    if (f, r) == first_bush or roll < 0.04:
                        commands.append(f"setblock {p(f, 0, r)} minecraft:firefly_bush")
                    elif roll < 0.19:
                        plant = plant_rng.choice(DUNGEON_MUSHROOMS) if roll < 0.09 else "nether_sprouts"
                        commands.append(f"setblock {p(f, 0, r)} minecraft:{plant}")
            elif overgrown:
                if interior and (f, r) not in bushes:
                    if (f, r) != hatch and rng.random() < 0.15:
                        commands.append(f"setblock {p(f, 0, r)} minecraft:tall_grass[half=lower]")
                        commands.append(f"setblock {p(f, 1, r)} minecraft:tall_grass[half=upper]")
                    else:
                        commands.append(f"setblock {p(f, 0, r)} minecraft:short_grass")
            elif (f, r) not in paving:
                roll = rng.random()
                if roll < 0.15:
                    plant = rng.choice(("poppy", "dandelion", "cornflower", "oxeye_daisy")) if roll < 0.03 else "short_grass"
                    if interior:
                        commands.append(f"setblock {p(f, 0, r)} minecraft:{plant}")
    if plant_rng:
        area = (f1 - f0 + 1) * (r1 - r0 + 1)
        # Ягоды светят ярко, поэтому оставляем редкие одиночные лозы.
        plant_rng.shuffle(ceiling_cells)
        vines = []
        for f, r in ceiling_cells:
            if len(vines) >= round(area / 512):
                break
            if all(abs(f - x) + abs(r - z) >= 14 for x, z in vines):
                commands.append(f"setblock {p(f, hanging_y, r)} minecraft:cave_vines[age=25,berries=true]")
                vines.append((f, r))
        # В узких проходах гравий занимает всю ширину дорожки.
        if width < 3:
            plant_rng.shuffle(caps)
            for f, r in caps[:max(1, area // 72)]:
                commands.append(f"setblock {p(f, height-1, r)} minecraft:mycelium")
                commands.append(f"setblock {p(f, height, r)} minecraft:firefly_bush")
        lawn = {(f, r) for f in range(f0, f1+1) for r in range(r0, r1+1)}
        free = passages - bushes.keys() if overgrown else passages
        commands.extend(_yard_lichen(p, face, lawn, free, plant_rng))
    if not overgrown:
        return commands
    for (f, r), levels in bushes.items():
        barrier(f, r, levels)
    if hatch is None:
        return commands
    f, r = hatch
    commands.append(f"setblock {p(f, 1, r)} minecraft:oak_trapdoor"
                    f"[facing={rotate_facing(face, direction)},half=bottom,open=false]")
    return commands


def _minotaur_walls(rng):
    """Соединяем все площадки 4×4, затем открываем второй выход из каждого тупика."""
    axis = range(0, MINOTAUR_SIZE, 6)
    nodes = [(f, r) for f in axis for r in axis]
    # С каждой стороны перекрываем путь между серединой стены и обоими
    # углами. Два соседних перекрытия оставили бы площадку с одним выходом.
    barriers = set()
    cuts = ((1, 3), (1, 4), (2, 4))
    for side in (axis[0], axis[-1]):
        for i in rng.choice(cuts):
            barriers.add(((side, axis[i]), (side, axis[i+1])))
        for i in rng.choice(cuts):
            barriers.add(((axis[i], side), (axis[i+1], side)))
    neighbors = {a: [] for a in nodes}
    for f, r in nodes:
        a = (f, r)
        for b in ((f+6, r), (f, r+6)):
            if b in neighbors and (a, b) not in barriers:
                neighbors[a].append(b)
                neighbors[b].append(a)
    paths = {a: set() for a in nodes}

    def connect(a, b):
        paths[a].add(b)
        paths[b].add(a)

    stack = [rng.choice(nodes)]
    while stack:
        a = stack[-1]
        free = [b for b in neighbors[a] if not paths[b]]
        if free:
            b = rng.choice(free)
            connect(a, b)
            stack.append(b)
        else:
            stack.pop()
    for a in nodes:
        if len(paths[a]) == 1:
            connect(a, rng.choice([b for b in neighbors[a] if b not in paths[a]]))

    # Не меньше 12 независимых петель на 49 площадках.
    closed = [(a, b) for a in nodes for b in neighbors[a] if a < b and b not in paths[a]]
    for a, b in rng.sample(closed, max(0, len(closed) + len(barriers) - 24)):
        connect(a, b)

    for f, r in nodes:
        if f < axis[-1] and r < axis[-1]:
            yield f+4, f+5, r+4, r+5
        if f < axis[-1] and (f+6, r) not in paths[f, r]:
            yield f+4, f+5, r, r+3
        if r < axis[-1] and (f, r+6) not in paths[f, r]:
            yield f, f+3, r+4, r+5


def _minotaur_candle_sites(damage_sites, breaches):
    """Каждую следующую группу ставим как можно дальше от ближайшей уже выбранной."""
    candidates = damage_sites.copy()
    chosen = set()

    def spread(count, position):
        def distance(site):
            f, r = position(site)
            return min(((f-x)**2 + (r-z)**2 for x, z in chosen), default=0)

        sites = set()
        for _ in range(count):
            site = max(candidates, key=distance)
            candidates.remove(site)
            pos = position(site)
            sites.add(pos)
            chosen.add(pos)
        return sites

    # Одна выбоина и её обломок не должны давать две близкие группы.
    debris = spread(4, lambda site: site[2])
    candidates = [site for site in candidates if site[:2] not in breaches]
    holes = spread(16, lambda site: site[:2])
    return debris, holes


def _minotaur_breaches(bounds, walls, sites, rng, approaches):
    """Расширяем часть выбоин вверх и вдоль стены, оставляя второй слой целым."""
    f0, f1, r0, r1 = bounds
    taken = {(f, r) for f, r, _ in sites}
    occupied = approaches | {pos for _, _, pos in sites}
    breaches = {}
    for f, r, _ in sites:
        if len(breaches) == 8:
            break
        if any((f+i, r+j) in taken for i, j in DIR_VECTORS.values()):
            continue
        # Занимаем только средние клетки вдоль глухой стороны площадки 4×4.
        # Углы отведены под одиночные обломки, проходы между площадками свободны.
        options = []
        for df, dr in DIR_VECTORS.values():
            x, z = f+df, r+dr
            if not (f0 <= x <= f1 and r0 <= z <= r1) or (x, z) in walls:
                continue
            i, j = (x-f0) % 6, (z-r0) % 6
            if i >= 4 or j >= 4:
                continue
            edge = ((x, z-j+1), (x, z-j+2)) if df else ((x-i+1, z), (x-i+2, z))
            if occupied.intersection(edge):
                continue
            near, far = edge if (j if df else i) < 2 else edge[::-1]
            extra = [(f, r, near)]
            if len(breaches) < 3:
                # Верхний ряд расширяем в сторону середины площадки.
                u, v = f+far[0]-near[0], r+far[1]-near[1]
                if (u, v) not in walls or any((u+a, v+b) in taken and (u+a, v+b) != (f, r)
                                             for a, b in DIR_VECTORS.values()):
                    continue
                extra.append((u, v, far))
            options.append((edge, extra))
        if options:
            edge, extra = rng.choice(options)
            occupied.update(edge)
            breaches[f, r] = extra
            taken.update((u, v) for u, v, _ in extra)
    return breaches


def _minotaur_patches(bounds, masonry, broken, rng, *, count_per_side, heights, surface=None):
    """Пятно растёт по одной открытой стороне кладки."""
    f0, f1, r0, r1 = bounds
    patches = set()
    if surface is None:
        surface = masonry
    for df, dr in DIR_VECTORS.values():
        exposed = {(f, r) for f, r in surface
                   if f0 <= f+df <= f1 and r0 <= r+dr <= r1 and (f+df, r+dr) not in masonry}
        seeds = sorted(exposed)
        rng.shuffle(seeds)
        count = 0
        for f, r in seeds:
            if count == count_per_side:
                break
            first = (f, rng.choice(heights), r)
            if first in broken or first in patches:
                continue
            patch = set()
            front = [first]
            for _ in range(rng.randint(4, 9)):
                if not front:
                    break
                x, y, z = front.pop(rng.randrange(len(front)))
                patch.add((x, y, z))
                for pos in ((x, y-1, z), (x, y+1, z), (x-dr, y, z+df), (x+dr, y, z-df)):
                    u, h, v = pos
                    if (0 <= h <= 3 and (u, v) in exposed and pos not in broken
                            and pos not in patches and pos not in patch and pos not in front):
                        front.append(pos)
            if len(patch) >= 4:
                patches.update(patch)
                count += 1
    return patches


def _minotaur_worn_grass(bounds, masonry, gravel, rng):
    """Небольшие пятна тропинки посередине проходов, вдали от стен."""
    f0, f1, r0, r1 = bounds
    clear = {(f, r) for f in range(f0+1, f1) for r in range(r0+1, r1)
             if (f, r) not in masonry and (f, r) not in gravel
             and all((f+i, r+j) not in masonry for i, j in DIR_VECTORS.values())}
    worn = set()
    remaining = rng.randint(4, 7)
    while remaining and clear:
        patch = set()
        front = {rng.choice(sorted(clear))}
        for _ in range(rng.randint(3, 7)):
            if not front:
                break
            f, r = rng.choice(sorted(front))
            front.remove((f, r))
            clear.remove((f, r))
            patch.add((f, r))
            front.update((f+i, r+j) for i, j in DIR_VECTORS.values() if (f+i, r+j) in clear)
        if len(patch) >= 3:
            worn.update(patch)
            clear.difference_update(front)
            remaining -= 1
    return worn


def _minotaur_damage(p, bounds, walls, rng, face, *, dungeon, interior, openings):
    f0, f1, r0, r1 = bounds
    brick = "deepslate_brick" if dungeon else "stone_brick"
    commands = []
    # Обломки лежат по краям площадок 4×4. Непрерывная полоса шириной
    # два блока остаётся свободной в обоих направлениях для разорителя.
    available = {(f, r) for f in range(f0, f1+1) for r in range(r0, r1+1)
                 if (f-f0) % 6 in (0, 3) and (r-r0) % 6 in (0, 3)}
    available.difference_update((f, r) for f in (f0, f1) for r in (r0, r1))
    approaches = {(f+df, r+dr) for f, r in openings for df, dr in DIR_VECTORS.values()}
    available.difference_update(approaches)
    corners, edges = [], []
    for f, r in sorted(walls):
        exposed = sum((f+df, r+dr) not in walls for df, dr in DIR_VECTORS.values())
        if exposed:
            (corners if exposed >= 2 else edges).append((f, r))
    rng.shuffle(corners)
    rng.shuffle(edges)
    # Сначала резервируем места через блок. Подходят края площадок,
    # но не их середина и не проходы между площадками.
    damage_sites = []
    gravel = set()
    distant = set()
    for f, r in corners + edges:
        if len(damage_sites) == 29:  # 48 выбоин и до 11 дополнительных обломков
            break
        options = []
        for df, dr in DIR_VECTORS.values():
            x, z = f+2*df, r+2*dr
            i, j = (x-f0) % 6, (z-r0) % 6
            if (f0 <= x <= f1 and r0 <= z <= r1 and i < 4 and j < 4
                    and (i in (0, 3) or j in (0, 3)) and (x, z) not in gravel
                    and (x, z) not in approaches and (f+df, r+dr) not in approaches
                    and (f+df, r+dr) not in walls and (f+df, r+dr) not in gravel):
                options.append((x, z))
        if options:
            x, z = rng.choice(options)
            distant.add((f, r))
            damage_sites.append((f, r, (x, z)))
            gravel.update(((x, z), ((f+x)//2, (r+z)//2)))

    # У примыкания к наружной стене вторая грань перегородки не открыта.
    outer_corners = {(f, r) for f, r in corners if f0 < f < f1 and r0 < r < r1}
    for f, r in [pos for pos in corners if pos in outer_corners] + edges:
        if len(damage_sites) == 48:
            break
        if (f, r) in distant:
            continue
        adjacent = {(f+df, r+dr) for df, dr in DIR_VECTORS.values()
                    if f0 <= f+df <= f1 and r0 <= r+dr <= r1 and (f+df, r+dr) not in walls}
        nearby = [(x, z) for x in range(f-1, f+2) for z in range(r-1, r+2)
                  if (x, z) in available and (x, z) not in gravel
                  and ((x, r) in adjacent or (f, z) in adjacent)]
        if nearby:
            debris = rng.choice(nearby)
            damage_sites.append((f, r, debris))
            gravel.update(adjacent)
            gravel.add(debris)

    rng.shuffle(damage_sites)
    orientations = [(rotate_facing(face, d), half) for d in DIR_ORDER for half in ("bottom", "top")]
    rng.shuffle(orientations)
    stairs = cycle(orientations)
    candles = []
    breaches = _minotaur_breaches(bounds, walls, damage_sites, rng, approaches)
    for extra in breaches.values():
        for _, _, pos in extra:
            gravel.add(pos)
    # Дополнительные обломки лежат рядом. Уточняем пропорцию по фактическому
    # числу вынутых блоков, пока ещё не расставлены свечи.
    total = len(damage_sites) + sum(map(len, breaches.values()))
    for index, (f, r, (x, z)) in enumerate(damage_sites):
        if len(distant) <= total // 2:
            break
        if (f, r) in distant:
            damage_sites[index] = (f, r, ((f+x)//2, (r+z)//2))
            distant.remove((f, r))
            gravel.remove((x, z))
    occupied = {(x, 0, z) for _, _, (x, z) in damage_sites}
    debris_lights, hole_lights = _minotaur_candle_sites(damage_sites, breaches) if interior else (set(), set())
    for x, z in sorted(gravel):
        commands.append(f"setblock {p(x, -1, z)} minecraft:gravel")

    def stair():
        facing, half = next(stairs)
        return f"{brick}_stairs[facing={facing},half={half}]"

    damaged = set()
    candidates = [(f, r) for f, r, pos in damage_sites
                  if (f, r) in outer_corners and (f, r) not in breaches
                  and (f, r) not in hole_lights and pos not in debris_lights]
    whole = set(rng.sample(candidates, min(len(candidates), rng.randint(1, 3))))
    open_sites = hole_lights | breaches.keys() | whole
    fillers = ["oak_fence", "iron_bars"] * 9
    fillers += ["air"] * max(0, 20 - len(open_sites))
    fillers += [f"{brick}_slab[type=top]"] * (len(damage_sites) - len(open_sites) - len(fillers))
    rng.shuffle(fillers)
    for f, r, (x, z) in damage_sites:
        extra = breaches.get((f, r), ())
        y = 1 if extra else rng.randint(1, 2)
        damaged.add((f, y, r))
        block = "air" if (f, r) in open_sites else fillers.pop()
        if extra:
            block = rng.choice(("oak_fence", "iron_bars"))
        if (f, r) in hole_lights:
            candles.append((f, y, r))
        commands.append(f"setblock {p(f, y, r)} minecraft:{block}")
        if (f, r) in whole:
            rubble = f"cracked_{brick}s"
        elif (x, z) in debris_lights:
            candles.append((x, 1, z))
            rubble = f"{brick}_stairs[facing={rotate_facing(face, rng.choice(DIR_ORDER))},half=top]"
        elif ((f, r) not in outer_corners or extra or block == "air"
              or (block in ("oak_fence", "iron_bars") and rng.choice((True, False)))):
            rubble = stair()
        else:
            rubble = f"{brick}_slab[type=bottom]"
        commands.append(f"setblock {p(x, 0, z)} minecraft:{rubble}")
        for i, (u, v, (a, b)) in enumerate(extra):
            damaged.add((u, 2, v))
            occupied.add((a, 0, b))
            piece = stair() if i or (u, v) not in outer_corners else f"{brick}_slab[type=bottom]"
            commands.append(f"setblock {p(u, 2, v)} minecraft:{block}")
            commands.append(f"setblock {p(a, 0, b)} minecraft:{piece}")

    # Трещины идут по открытым граням кладки и не меняют раскладку декора.
    crack_rng = copy.copy(rng)
    cracked = set()
    for f, y, r in sorted(damaged):
        rim = [(f, y-1, r), (f, y+1, r)]
        for df, dr in DIR_VECTORS.values():
            x, z = f+df, r+dr
            if (x, z) in walls and any((x+i, z+j) not in walls for i, j in DIR_VECTORS.values()):
                rim.append((x, y, z))
        intact = [pos for pos in rim if pos not in damaged]
        cracked.update(crack_rng.sample(intact, min(len(intact), crack_rng.randint(1, 2))))
    # Мох и лишайник растут и на внутренней стороне стен двора, кроме дверных проёмов.
    perimeter = {(f, r) for f in (f0-1, f1+1) for r in range(r0, r1+1)}
    perimeter.update((f, r) for r in (r0-1, r1+1) for f in range(f0, f1+1))
    # Лишайник не крепится к узорным косякам из ступеней.
    for f, r in openings:
        perimeter.discard((f, r))
        perimeter.difference_update((f+df, r+dr) for df, dr in DIR_VECTORS.values())
    perimeter.discard((1, 2))  # Бочка с запасным факелом в отдельном дворе.
    masonry = walls | perimeter
    # Следы ударов на целых участках стен не образуют новых выбоин.
    excluded = damaged | cracked
    for f, y, r in damaged:
        excluded.update(((f, y-1, r), (f, y+1, r)))
        excluded.update((f+df, y, r+dr) for df, dr in DIR_VECTORS.values())
    for surface, count in ((perimeter, 2), (walls, 4)):
        cracked.update(_minotaur_patches(bounds, masonry, excluded, crack_rng, surface=surface,
                                         count_per_side=count, heights=(1, 2, 2, 3)))
    for f, y, r in sorted(cracked):
        commands.append(f"setblock {p(f, y, r)} minecraft:cracked_{brick}s")
    worn = set()
    if not dungeon:
        moss_rng = copy.copy(rng)
        moss = _minotaur_patches(bounds, masonry, damaged | cracked, moss_rng, surface=walls,
                                 count_per_side=8, heights=(0, 0, 1, 2))
        # Наружную стену двора видно и с фасада замка.
        ends = {(f, r) for f, r in perimeter
                if min(abs(f-f0), abs(f-f1)) <= 1 and min(abs(r-r0), abs(r-r1)) <= 1}
        moss.update(_minotaur_patches(bounds, masonry, damaged | cracked, moss_rng, surface=ends,
                                      count_per_side=1, heights=(0, 0, 1)))
        commands.extend(f"setblock {p(f, y, r)} minecraft:mossy_stone_bricks" for f, y, r in sorted(moss))
        worn = _minotaur_worn_grass(bounds, masonry, gravel, crack_rng)
        commands.extend(f"setblock {p(f, -1, r)} minecraft:dirt_path" for f, r in sorted(worn))

    if not interior:
        return commands
    lit = "true" if dungeon else "false"
    for f, y, r in candles:
        commands.append(f"setblock {p(f, y, r)} minecraft:candle[candles={rng.randint(1, 4)},lit={lit}]")

    # Внутренний угол образуют две перпендикулярные стены на уровне земли.
    occupied.update((f, 0, r) for f in (f0, f1) for r in (r0, r1))
    occupied.update(candles)
    for f, r in sorted(available - gravel):
        along = (f-1, r) in masonry or (f+1, r) in masonry
        across = (f, r-1) in masonry or (f, r+1) in masonry
        if along and across:
            occupied.add((f, 0, r))
            commands.append(f"setblock {p(f, 0, r)} minecraft:firefly_bush")

    commands += _minotaur_lichen(p, bounds, masonry, damaged, occupied, candles, rng, face, dungeon)
    stalagmites = set()
    if dungeon:
        spikes, stalagmites = _minotaur_dripstone(p, bounds, walls, available, occupied, copy.copy(rng))
        commands += spikes
    commands += _minotaur_plants(p, bounds, masonry, occupied, gravel | worn, openings, rng,
                                 dungeon, stalagmites)
    return commands


def _minotaur_dripstone(p, bounds, walls, corners, occupied, rng):
    """Только в углах площадок пары могут заходить ниже трёх блоков над полом."""
    f0, f1, r0, r1 = bounds
    commands = []

    def spike(f, r, direction, levels):
        for y, thickness in zip(levels, ("base", "frustum", "tip")[-len(levels):]):
            occupied.add((f, y, r))
            commands.append(f"setblock {p(f, y, r)} minecraft:pointed_dripstone"
                            f"[vertical_direction={direction},thickness={thickness}]")

    sites = sorted((f, r) for f, r in corners
                   if all((f, y, r) not in occupied for y in range(5)))
    rng.shuffle(sites)
    sites = sites[:18]
    for index, (f, r) in enumerate(sites):
        large = index < 3
        spike(f, r, "down", (4, 3, 2) if large else (4, 3))
        spike(f, r, "up", (0, 1) if large else (0,))

    ceiling = [(f, r) for f in range(f0, f1+1) for r in range(r0, r1+1)
               if (f, r) not in walls and (f, 4, r) not in occupied]
    for f, r in rng.sample(ceiling, min(50, len(ceiling))):
        spike(f, r, "down", (4,))
    return commands, set(sites)


def _minotaur_plants(p, bounds, walls, occupied, bare_ground, openings, rng, dungeon, stalagmites):
    """Засаживаем края площадок, оставляя проходы и место боя свободными."""
    f0, f1, r0, r1 = bounds
    accents = DUNGEON_MUSHROOMS if dungeon else ("poppy", "dandelion", "cornflower", "oxeye_daisy")
    mushrooms = set()
    commands = []
    for f in range(f0, f1+1):
        for r in range(r0, r1+1):
            i, j = (f-f0) % 6, (r-r0) % 6
            if i >= 4 or j >= 4 or (i in (1, 2) and j in (1, 2)):
                continue
            if (f, r) in bare_ground or (f, 0, r) in occupied:
                continue
            neighbours = {(f+df, r+dr) for df, dr in DIR_VECTORS.values()}
            if any(cell in neighbours for cell in openings):
                continue
            roll = rng.random()
            chance = 0.08
            if dungeon:
                # У сталагмита могут вырасти два гриба по диагонали друг от друга.
                chance = 0.45 if neighbours & stalagmites else 0.04
            if roll < chance and not neighbours & mushrooms:
                plant = rng.choice(accents)
                if dungeon:
                    mushrooms.add((f, r))
            elif roll < 0.35 and neighbours & walls and (f, 1, r) not in occupied:
                if dungeon:
                    plant = rng.choice(DUNGEON_ROOTS)
                else:
                    commands.append(f"setblock {p(f, 0, r)} minecraft:tall_grass[half=lower]")
                    commands.append(f"setblock {p(f, 1, r)} minecraft:tall_grass[half=upper]")
                    continue
            elif roll < 0.55:
                plant = "nether_sprouts" if dungeon else "short_grass"
            else:
                continue
            commands.append(f"setblock {p(f, 0, r)} minecraft:{plant}")
    return commands


def _minotaur_lichen(p, bounds, walls, damaged, occupied, candles, rng, face, dungeon):
    """Распределяем свет вдоль обеих сторон перегородок с учётом поворотов."""
    f0, f1, r0, r1 = bounds
    faces = defaultdict(list)
    for f, r in sorted(walls):
        for direction, (df, dr) in DIR_VECTORS.items():
            x, z = f-df, r-dr
            if (x, z) in walls or not (f0 <= x <= f1 and r0 <= z <= r1):
                continue
            # Основные пятна стелются по двум нижним рядам кладки.
            for y in (0, 1):
                if (f, y, r) not in damaged and (x, y, z) not in occupied:
                    faces[x, z].append((y, direction))

    # Ближайшие три шага уже освещены. Свет не проходит сквозь перегородки.
    open_cells = {(f, r) for f in range(f0, f1+1) for r in range(r0, r1+1)} - walls
    lit = set()

    def nearby(x, z):
        reached = front = {(x, z)}
        for _ in range(3):
            neighbours = {(f+df, r+dr) for f, r in front for df, dr in DIR_VECTORS.values()}
            front = (neighbours & open_cells) - reached
            reached.update(front)
        return reached

    if dungeon:
        for x, _, z in candles:
            lit.update(nearby(x, z))
    # Сначала распределяем центры, чтобы размер пятна не менял охват проходов.
    lichen = {}
    for x, z in rng.sample(list(faces), len(faces)):
        if (x, z) in lit:
            continue
        y, direction = rng.choice(faces[x, z])
        lichen[x, y, z] = direction
        lit.update(nearby(x, z))

    # У выбоины оба нижних ряда могут быть заняты. Подсветим её с соседней грани.
    for x, z in sorted(open_cells - lit - faces.keys()):
        if (x, z) in lit or not any((x+dx, z+dz) in walls for dx, dz in DIR_VECTORS.values()):
            continue
        options = nearby(x, z) & faces.keys()
        if options:
            u, v = min(options, key=lambda pos: (abs(pos[0]-x) + abs(pos[1]-z), pos))
            y, direction = rng.choice(faces[u, v])
            lichen[u, y, v] = direction
            lit.update(nearby(u, v))

    # От каждого центра растём вверх, вниз и вдоль той же грани стены.
    for center, direction in list(lichen.items()):
        dx, dz = DIR_VECTORS[direction]
        front = [center]
        for _ in range(rng.randint(3, 6)):
            if not front:
                break
            x, y, z = front.pop(rng.randrange(len(front)))
            lichen[x, y, z] = direction
            for u, h, v in ((x, y-1, z), (x, y+1, z), (x-dz, y, z+dx), (x+dz, y, z-dx)):
                pos = (u, h, v)
                if (pos not in lichen and pos not in front
                        and (h, direction) in faces.get((u, v), ())):
                    front.append(pos)

    # Отдельные узкие отростки тянутся вверх, не ветвясь над основанием.
    shoots = [(x, z) for x, y, z in lichen if y == 1]
    rng.shuffle(shoots)
    for x, z in shoots:
        if rng.randrange(12) or any((x+dx, 2, z+dz) in lichen for dx, dz in DIR_VECTORS.values()):
            continue
        direction = lichen[x, 1, z]
        dx, dz = DIR_VECTORS[direction]
        for y in range(2, rng.randint(2, 4 if dungeon else 3) + 1):
            if (x+dx, y, z+dz) in damaged:
                break
            lichen[x, y, z] = direction

    commands = []
    occupied.update(lichen)
    for (x, y, z), direction in lichen.items():
        side = rotate_facing(face, direction)
        commands.append(f"setblock {p(x, y, z)} minecraft:glow_lichen[{side}=true]")
    return commands


def minotaur_yard_commands(p, bounds, openings, rng, face, interior, dungeon):
    f0, f1, r0, r1 = bounds
    ground = "mycelium" if dungeon else "grass_block"
    commands = [f"fill {p(f0, -1, r0)} {p(f1, -1, r1)} minecraft:{ground}"]
    for f, r in openings:
        commands.append(f"setblock {p(f, -1, r)} minecraft:{ground}")

    walls = set()
    top = 4 if dungeon else 3
    masonry = "deepslate_bricks" if dungeon else "stone_bricks"
    for a, b, c, d in _minotaur_walls(rng):
        commands.append(f"fill {p(f0+a, 0, r0+c)} {p(f0+b, top, r0+d)} minecraft:{masonry}")
        walls.update((f0+i, r0+j) for i in range(a, b+1) for j in range(c, d+1))

    commands += _minotaur_damage(p, bounds, walls, rng, face, dungeon=dungeon, interior=interior,
                                 openings=openings)
    if interior:
        # A single opening must allow both entry and return without a key.
        doors = _yard_doors(p, face, *openings, masonry.removesuffix("s")) if len(openings) == 2 else []
        commands += doors
        if dungeon:
            # Общий проём может содержать и сланец двора, и материал коридора.
            commands.extend(line.replace(DOOR_FRAME, DEEPSLATE_FRAME)
                            for line in doors if line.endswith(DOOR_FRAME))
        for f, facing in ((f0, face), (f1, OPPOSITE_DIRECTIONS[face])):
            for r in (r0, r1):
                effect = rng.choice(("healing", "regeneration", "slowness"))
                item = _potion_entry(13, effect, splash=effect == "slowness")
                commands.append(f"setblock {p(f, 0, r)} minecraft:chest[facing={facing},type=single]"
                                f"{{Items:[{item}]}}")
    if not dungeon:
        return [YARD_MASONRY_START, *commands, YARD_MASONRY_END]
    return commands


def shooting_range_commands(p, face, bounds, path, interior, *, dungeon):
    _, end, left, right = bounds
    # Поперечный проход соединяет вход со всеми стрелковыми позициями.
    commands = [
        f"fill {p(1, -1, 0)} {p(3, -1, 0)} {path}",
        f"fill {p(3, -1, left+1)} {p(3, -1, right-1)} {path}",
    ]
    for r in range(left + 1, right, 4):
        commands.append(f"fill {p(5, 0, r)} {p(end, 0, r)} minecraft:oak_fence")
        if dungeon:
            commands.append(f"setblock {p(end, 1, r)} minecraft:lantern")
    for r in range(left + 3, right, 4):
        commands.extend([
            f"fill {p(4, -1, r)} {p(end-1, -1, r)} {path}",
            f"fill {p(end, 0, r-1)} {p(end, 2, r+1)} minecraft:hay_block",
            f"setblock {p(end, 1, r)} minecraft:target",
        ])
    if interior:
        bows = warehouse_chest_items_snbt([("bow", 1)] * 3)
        arrows = warehouse_chest_items_snbt([("arrow", 64)])
        commands.extend([
            f"setblock {p(1, 0, 0)} minecraft:oak_door[half=lower,facing={face}]",
            f"setblock {p(1, 1, 0)} minecraft:oak_door[half=upper,facing={face}]",
            f"setblock {p(2, 1, -1)} {SHELF_BLOCK}[facing={face}]{bows}",
            f"setblock {p(2, 0, 1)} minecraft:chest[facing={face}]{arrows}",
        ])
    return commands


def training_hall_commands(p, face, mid, rng, occupied, path, *, dungeon):
    commands = []
    # Два ряда смотрят друг на друга. Поперечный проход остаётся свободным.
    spots = [(mid + offset, r) for offset in (-6, -2, 2, 6) for r in (-3, 3)]
    commands.append(f"fill {p(mid, -1, 0)} {p(mid+7, -1, 0)} {path}")
    occupied.update((x, 0) for x in range(mid+1, mid+8))
    for f, r in rng.sample(spots, rng.randint(3, 5)):
        inward = RIGHT_DIRECTIONS[face] if r < 0 else LEFT_DIRECTIONS[face]
        front = r + (1 if r < 0 else -1)
        commands.extend([
            f"setblock {p(f, 0, r)} minecraft:oak_fence",
            f"setblock {p(f, 1, r)} minecraft:hay_block",
            f"setblock {p(f, 2, r)} minecraft:carved_pumpkin[facing={inward}]",
            f"fill {p(f-1, -1, front)} {p(f+1, -1, front)} {path}",
            f"setblock {p(f, -1, front//2)} {path}",
        ])
        occupied.add((f, front//2))
        for arm in (f-1, f+1):
            commands.append(f"setblock {p(arm, 1, r)} minecraft:oak_fence")
        occupied.update((x, z) for x in range(f-1, f+2) for z in (r, front))
    if dungeon:
        walls = [(2, -2, face), (mid+7, 2, OPPOSITE_DIRECTIONS[face])]
        for f, r, facing in rng.sample(walls, rng.randint(1, 2)):
            commands.append(f"setblock {p(f, 2, r)} minecraft:wall_torch[facing={facing}]")
            occupied.add((f, r))
    return commands


def _fortress_ground(commands, inner, face, origin, rng):
    from preview.maze_preview import block_map

    # Отдельный поток сохраняет планировку и декор следующих комнат.
    decor = copy.copy(rng)
    plants = {f"minecraft:{name}" for name in (*DUNGEON_PLANTS, "firefly_bush")}
    result = []
    for line in commands:
        if line.startswith("setblock ") and line.rsplit(" ", 1)[-1] in plants:
            _, x, y, z, _ = line.split()
            result.append(f"setblock {x} ~{int(y[1:])-1} {z} minecraft:soul_sand")
            result.append(f"setblock {x} {y} {z} minecraft:nether_wart[age={decor.randrange(4)}]")
        else:
            result.append(line.replace("minecraft:mycelium", "minecraft:netherrack"))

    # Редкие пятна песка только на открытом грунте. Обходим в координатах двора,
    # чтобы при повороте постройки они остались на тех же местах.
    blocks = block_map(result)
    fx, fz, rx, rz = FACE_VECTORS[face]
    for f0, f1, r0, r1 in inner:
        for f in range(f0, f1+1):
            for r in range(r0, r1+1):
                x = origin[0] + f*fx + r*rx
                z = origin[1] + f*fz + r*rz
                if (blocks.get((x, -1, z)) == "netherrack" and (x, 0, z) not in blocks
                        and decor.random() < 0.03):
                    result.append(f"setblock ~{x} ~-1 ~{z} minecraft:soul_sand")
    return result


def courtyard_ground_commands(
    face: str, origin: tuple[int, int], length: int, width: int,
    side: CourtyardSides, rng: random.Random, kind: str = COURTYARD_FUNCTION_NAME,
    *, interior: bool = True, dungeon=False, openings=None, clearance=None, dark_fortress=False,
) -> list[str]:
    def p(f, y, r):
        return rel(face, f, y, r, origin)

    end = length + 2
    rmin, rmax = library_r_extents(width)
    _, inner, exits = courtyard_layout(length, width, side, kind)
    def finish(commands):
        return _fortress_ground(commands, inner, face, origin, rng) if dark_fortress else commands

    if openings is None:
        openings = [(1, 0), *exits]
    if kind == MINOTAUR_YARD:
        return finish(minotaur_yard_commands(p, inner[0], openings, rng, face, interior, dungeon))
    mid = exits[0][0] if kind == COURTYARD4_FUNCTION_NAME else corridor_door_forward(length)
    ground = "mycelium" if dungeon else "grass_block"
    commands = [
        f"fill {p(f0, -1, r0)} {p(f1, -1, r1)} minecraft:{ground}"
        for f0, f1, r0, r1 in inner
    ]
    if kind in HEDGE_MAZES:
        if len(openings) == 1:
            # Generate a route to a blind end inside the opposite wall.
            f, r = openings[0]
            if r == 0:
                blind = (end if f == 1 else 1, 0)
            else:
                blind = (f, rmax+1 if r < 0 else rmin-1)
            openings = [openings[0], blind]
        return finish(commands + hedge_maze_commands(p, inner[0], openings, rng, kind, face=face, interior=interior, dungeon=dungeon))
    # Сохраняем последовательность случайных чисел для декора и следующих дворов.
    path = rng.choice(("minecraft:dirt_path", "minecraft:gravel"))
    if dungeon:
        path = "minecraft:gravel"
    elif kind in (TRAINING_HALL, SHOOTING_RANGE):
        path = "minecraft:dirt_path"
    if kind == SHOOTING_RANGE:
        commands.extend(shooting_range_commands(p, face, inner[0], path, interior, dungeon=dungeon))
    elif (1, 0) in openings:
        commands.append(f"fill {p(1, -1, 0)} {p(mid, -1, 0)} {path}")
    sides = courtyard_sides(side)
    if kind == COURTYARD4_FUNCTION_NAME and openings:
        exits = [point for point in openings if point != (1, 0)]
        sides = tuple("far" if r == 0 else "left" if r < 0 else "right" for _, r in exits)
    for exit_f, exit_r in exits:
        commands.append(f"fill {p(mid, -1, 0)} {p(exit_f, -1, exit_r)} {path}")
    occupied = set()
    if kind == TRAINING_HALL and interior:
        commands.extend(training_hall_commands(p, face, mid, rng, occupied, path, dungeon=dungeon))
    if kind == COURTYARD5_FUNCTION_NAME:
        commands.extend(fountain_commands(p, length, path, dungeon=dungeon, clearance=clearance, lava=dark_fortress))
    if kind == COURTYARD3_FUNCTION_NAME:
        for f in ((mid + 1) // 2, (mid + end) // 2):
            for r in ((rmin - 1) // 2, (rmax + 1) // 2):
                if rng.random() < 0.5:
                    occupied.add((f, r))
                    leaves = rng.choice(LEAF_TYPES)
                    commands.append(f"setblock {p(f, 0, r)} minecraft:oak_fence")
                    commands.append(f"setblock {p(f, 1, r)} minecraft:{leaves}_leaves[persistent=true]")
    lawn = {(f, r) for f0, f1, r0, r1 in inner
            for f in range(f0, f1 + 1) for r in range(r0, r1 + 1)}
    lichen_cells = lawn - occupied if kind == TRAINING_HALL else lawn
    if kind == SHOOTING_RANGE:
        _, _, left, right = inner[0]
        for f, r in openings:
            if f == 1:
                continue
            commands.append(f"fill {p(3, -1, 0)} {p(3, -1, r)} {path}")
            occupied.update((3, z) for z in range(min(0, r), max(0, r)+1))
            if f == end:
                commands.append(f"fill {p(3, -1, r)} {p(f, -1, r)} {path}")
                occupied.update((x, r) for x in range(3, f))
        # Оставляем линии огня и подходы к дорожкам свободными.
        occupied.update((f, r) for f, r in lawn
                     if (f == 2 and abs(r) <= 1) or (f >= 3 and left < r < right))
        lichen_cells = lawn - occupied
    fireflies = set()
    if dungeon and interior:
        decor = copy.copy(rng)
        commands.extend(_yard_lichen(p, face, lawn, lichen_cells, decor))
        corners = [(f, r) for f, r in sorted(lawn - occupied)
                   if sum((f+df, r+dr) not in lawn for df, dr in DIR_VECTORS.values()) == 2]
        fireflies.update(decor.sample(corners, min(len(corners), 2)))

    for f, r in sorted(lawn - occupied):
        if kind == COURTYARD5_FUNCTION_NAME and 2 < f < end - 1 and rmin < r < rmax:
            continue
        if r == 0 and ((f <= mid and (1, 0) in openings) or (f >= mid and "far" in sides)):
            continue
        if f == mid and ("left" if r < 0 else "right") in sides:
            continue
        near_wall = any(neighbor not in lawn for neighbor in
                        ((f-1, r), (f+1, r), (f, r-1), (f, r+1)))
        roll = rng.random()
        if dungeon:
            if roll < 0.15:
                plant = rng.choice(DUNGEON_MUSHROOMS)
            elif near_wall and roll < 0.35:
                plant = rng.choice(DUNGEON_ROOTS)
            elif roll < 0.65:
                plant = "nether_sprouts"
            else:
                plant = None
            if (f, r) in fireflies:
                plant = "firefly_bush"
            if not plant:
                continue
        elif roll < 0.03:
            plant = rng.choice(("poppy", "dandelion", "cornflower", "oxeye_daisy"))
        elif not interior:
            continue
        elif near_wall and roll < 0.23:
            commands.append(f"setblock {p(f, 0, r)} minecraft:tall_grass[half=lower]")
            commands.append(f"setblock {p(f, 1, r)} minecraft:tall_grass[half=upper]")
            continue
        elif roll < 0.65:
            plant = "short_grass"
        else:
            continue
        if interior:
            commands.append(f"setblock {p(f, 0, r)} minecraft:{plant}")
    return finish(commands)


def generate_courtyard_commands(seed: int | None, face: str, kind: str, *, dungeon=False, monsters=False, difficulty="normal", dark_fortress=False) -> list[str]:
    rng = random.Random(seed)
    options = rng.choice(courtyard_options(kind))
    commands = courtyard_structure_commands(face, (0, 0), *options, kind, dungeon=dungeon)
    commands += courtyard_ground_commands(face, (0, 0), *options, rng, kind, dungeon=dungeon, dark_fortress=dark_fortress)
    if kind == MINOTAUR_YARD and not monsters:
        torch = chest_item_snbt("redstone_torch", 1, 0)
        commands.append(f"setblock {rel(face, 1, 1, 2)} minecraft:barrel[facing={face}]{{Items:[{torch}]}}")
    if monsters:
        room = _room_geometry(kind, face, (0, 0), *options)
        commands += _monster_commands([room], commands, seed, face, interior=True, difficulty=difficulty,
                                      dark_fortress=dark_fortress)
    return commands


def generate_courtyard_type1_commands(seed: int | None, face: str) -> list[str]:
    return generate_courtyard_commands(seed, face, COURTYARD_FUNCTION_NAME)


def generate_courtyard_type2_commands(seed: int | None, face: str) -> list[str]:
    return generate_courtyard_commands(seed, face, COURTYARD2_FUNCTION_NAME)


def generate_courtyard_type3_commands(seed: int | None, face: str) -> list[str]:
    return generate_courtyard_commands(seed, face, COURTYARD3_FUNCTION_NAME)


def generate_courtyard_type4_commands(seed: int | None, face: str) -> list[str]:
    return generate_courtyard_commands(seed, face, COURTYARD4_FUNCTION_NAME)


def generate_courtyard_type5_commands(seed: int | None, face: str) -> list[str]:
    return generate_courtyard_commands(seed, face, COURTYARD5_FUNCTION_NAME)


def _room_geometry(
    room_type: str,
    face: str,
    origin: tuple[int, int],
    length: int | None = None,
    width: int | None = None,
    door_side: CourtyardSides | None = None,
    living_layout: dict | None = None,
    turn_side: str | None = None,
    window_side: int = -1,
    *, second_length=None, positions=None,
) -> dict:
    """Геометрия комнаты в мировых координатах (сетка x,z, y не учитывается).

    face — направление от ближней стены (входа) к дальней.
    door_side — для corridor_type3/4: длинная стена ("left"/"right") с проходом/дверью.
    Для двора door_side задаёт одну или несколько стен с выходами.
    turn_side — для corridor_type5: сторона поворота ("left"/"right").
    living_layout — план гостиной (размер, окна и возможная вторая дверь).
    Возвращает словарь с дверями (клетка стены и наружное направление),
    множествами клеток стен/пола (footprint) и интерьера (interior).
    """
    if room_type in ("corridor_type3", "corridor_type4") and door_side is None:
        door_side = "right"
    if room_type == "corridor_type5" and turn_side is None:
        turn_side = "right"
    if room_type == COURTYARD4_FUNCTION_NAME:
        turn_side = door_side = door_side or "right"
    corridor5 = None
    if room_type in MAZE_BRIDGE_TYPES:
        width = BRIDGE_WIDTHS[room_type]
        outer_far = length + 2
        # Весь настил, включая края, должен оставаться свободным от стен.
        rmin = rw_min = -(width // 2)
        rmax = rw_max = width // 2
    elif room_type == STAIRCASE3_FUNCTION_NAME:
        length, width = length or STAIRCASE3_MIN_LENGTH, 1
        outer_far = length + 2
        rmin = rmax = 0
        rw_min, rw_max = -1, 1
    elif room_type in ("corridor_type1", "corridor_type3"):
        outer_far = length + 2
        half_width = 0 if room_type == "corridor_type1" and width == 1 else 1
        rmin, rmax = -half_width, half_width
        rw_min, rw_max = rmin - 1, rmax + 1
    elif room_type == "corridor_type4":
        outer_far = length + 2
        rmin, rmax = -2, 2
        rw_min, rw_max = -3, 3
    elif room_type in ("corridor_type5", COURTYARD4_FUNCTION_NAME):
        corridor5 = corridor5_geometry(width, length, turn_side, second_length)
        outer_far = corridor5["outer_far"]
        rmin, rmax = corridor5["rmin"], corridor5["rmax"]
        rw_min, rw_max = corridor5["rw_min"], corridor5["rw_max"]
    elif room_type in ("library", "corridor_type2"):
        if room_type == "corridor_type2":
            length = length or 3
            width = width or length
        outer_far = length + 2
        rmin, rmax = library_r_extents(width)
        rw_min, rw_max = rmin - 1, rmax + 1
    elif room_type == SHOOTING_RANGE:
        outer_far = length + 2
        if door_side is None:
            door_side = width // 2
        _, inner, _ = courtyard_layout(length, width, door_side, room_type)
        _, _, rmin, rmax = inner[0]
        rw_min, rw_max = rmin - 1, rmax + 1
    elif room_type in MAZE_COURTYARD_TYPES:
        if room_type in FOUR_WAY_COURTYARDS:
            width, door_side = length, COURTYARD_EXITS
        door_side = door_side or "far"
        width = width or (7 if room_type == COURTYARD2_FUNCTION_NAME else 5)
        outer_far = length + 2
        rmin, rmax = library_r_extents(width)
        rw_min, rw_max = rmin - 1, rmax + 1
    elif room_type in ("warehouse", "barracks"):
        outer_far = length + 2
        rmin, rmax = warehouse_r_extents(width)
        rw_min, rw_max = rmin - 1, rmax + 1
    elif room_type == "kitchen":
        length, width = KITCHEN_LENGTH, KITCHEN_WIDTH
        outer_far = length + 2
        rmin, rmax = kitchen_r_extents(width)
        rw_min, rw_max = rmin - 1, rmax + 1
    elif room_type == "treasury":
        length = width = 13
        outer_far = 17
        rmin, rmax = -7, 7
        rw_min, rw_max = -8, 8
    elif room_type == "pantry":
        length = width = 3
        outer_far = 7
        rmin, rmax = -2, 2  # Ледяная облицовка тоже занимает место.
        rw_min, rw_max = -3, 3
    elif room_type == "forge":
        length = width = 9
        outer_far = 11
        rmin, rmax = -4, 4
        rw_min, rw_max = -5, 5
    elif room_type == "laboratory":
        length = width = 5
        outer_far = 7
        rmin, rmax = -2, 2
        rw_min, rw_max = -3, 3
    elif room_type == "armory":
        length, width = ARMORY_LENGTH, ARMORY_WIDTH
        outer_far = length + 2
        rmin, rmax = armory_r_extents(width)
        rw_min, rw_max = rmin - 1, rmax + 1
    elif room_type == STAIRCASE_FUNCTION_NAME:
        length, width = 6, 5
        outer_far = length + 2
        rmin, rmax = 0, width - 1
        rw_min, rw_max = -1, width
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
    elif room_type == STAIRCASE_FUNCTION_NAME:
        near_door["extra_cells"] = [cell(1, 1)]
    doors = [near_door]
    if room_type in ("corridor_type1", "corridor_type3", "corridor_type4", *MAZE_BRIDGE_TYPES, STAIRCASE3_FUNCTION_NAME):
        doors.append(
            {
                "cell": cell(outer_far, 0),
                "dir": face,
                "wall": {cell(outer_far, r) for r in near_wall_range},
                "used": False,
                "role": None,
            }
        )
    elif room_type in MAZE_COURTYARD_TYPES and corridor5 is None:
        for wall in courtyard_sides(door_side):
            exit_f, exit_r = courtyard_exit(length, width, wall)
            doors.append({
                "cell": cell(exit_f, exit_r),
                "dir": {"far": face, "left": LEFT_DIRECTIONS[face],
                        "right": RIGHT_DIRECTIONS[face]}[wall],
                "wall": ({cell(outer_far, r) for r in near_wall_range} if exit_r == 0
                         else {cell(f, exit_r) for f in range(1, outer_far + 1)}),
                "used": False,
                "role": None,
            })
    elif corridor5 is not None:
        exit_f, exit_r = corridor5["exit_door"]
        exit_dir = (
            RIGHT_DIRECTIONS[face]
            if turn_side == "right"
            else LEFT_DIRECTIONS[face]
        )
        doors.append(
            {
                "cell": cell(exit_f, exit_r),
                "dir": exit_dir,
                "wall": {
                    cell(f, exit_r)
                    for f in range(
                        corridor5["f_corner"] - 1, outer_far + 1
                    )
                },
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
        near, back, left, right = positions or _junction_positions(length, width)
        doors[0]["cell"] = cell(1, rw_min + near)
        doors.append(
            {
                "cell": cell(outer_far, rw_min + back),
                "dir": face,
                "wall": {cell(outer_far, r) for r in near_wall_range},
                "used": False,
                "role": None,
            }
        )
        doors.append(
            {
                "cell": cell(1 + left, rw_min),
                "dir": LEFT_DIRECTIONS[face],
                "wall": {cell(f, rw_min) for f in range(1, outer_far + 1)},
                "used": False,
                "role": None,
            }
        )
        doors.append(
            {
                "cell": cell(1 + right, rw_max),
                "dir": RIGHT_DIRECTIONS[face],
                "wall": {cell(f, rw_max) for f in range(1, outer_far + 1)},
                "used": False,
                "role": None,
            }
        )
    if corridor5 is not None:
        def rect_cells(
            rect_tuple: tuple[int, int, int, int]
        ) -> set[tuple[int, int]]:
            f0, f1, r0, r1 = rect_tuple
            return {
                cell(f, r)
                for f in range(f0, f1 + 1)
                for r in range(r0, r1 + 1)
            }

        footprint = rect_cells(corridor5["a_outer"]) | rect_cells(
            corridor5["b_outer"]
        )
        interior = rect_cells(corridor5["a_interior"]) | rect_cells(
            corridor5["b_interior"]
        )
    else:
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
    balcony_cells = set()
    # Защищаем окна и свободное пространство за ними от других построек.
    protected: set[tuple[int, int]] = set()
    if room_type == "bedroom":
        protected.update((cell(5, 0), cell(6, 0)))
    elif room_type == "barracks":
        wall = rw_min if window_side == -1 else rw_max
        protected.update(
            cell(f, wall + window_side * distance)
            for f in range(3, length + 1, 2)
            for distance in range(BARRACKS_WINDOW_CLEARANCE + 1)
        )
    elif room_type in ("library", "kitchen"):
        center_f = corridor_door_forward(length)
        for distance in (0, 1):
            protected.update((
                cell(outer_far + distance, 0),
                cell(center_f, rw_min - distance),
                cell(center_f, rw_max + distance),
            ))
    elif room_type == "living_room" and living_layout is not None:
        centers = living_room_wall_centers(length, width)
        outward = {"far": (1, 0), "left": (0, -1), "right": (0, 1)}
        openings = list(living_layout["windows"])
        if balcony := living_layout.get("balcony"):
            openings.append(balcony)
            balcony_cells = _balcony_geometry(face, origin, length, width, balcony)["footprint"]
            footprint.update(balcony_cells)
            protected.update(balcony_cells)
        for wall in openings:
            df, dr = outward[wall]
            protected.update(
                cell(f + df * d, r + dr * d)
                for f, r in centers[wall]
                for d in range(LIVING_ROOM_WINDOW_CLEARANCE + 1)
            )
    return {
        "type": room_type,
        "face": face,
        "origin": origin,
        "length": length,
        "width": width,
        **({"second_length": second_length} if second_length is not None and second_length != length else {}),
        **({"door_positions": tuple(positions)}
           if positions and tuple(positions) != _junction_positions(length, width) else {}),
        "door_side": (
            door_side
            if room_type in ("corridor_type3", "corridor_type4", *MAZE_COURTYARD_TYPES)
            else None
        ),
        "turn_side": (
            turn_side if room_type == "corridor_type5" else None
        ),
        "outer_far": outer_far,
        "doors": doors,
        "footprint": footprint,
        "interior": interior,
        "protected": protected,
        "balcony_cells": balcony_cells,
    }


def _door_cells(door: dict) -> list[tuple[int, int]]:
    """Все клетки дверного проёма (две для двойной двери)."""
    return [door["cell"], *door.get("extra_cells", [])]


def _can_place_room(
    new_room: dict,
    placements: list[dict],
    parent: dict | None = None,
    shared_door: dict | None = None,
) -> bool:
    """Проверяет, что комната не конфликтует с уже поставленными."""
    for room in placements:
        if not new_room["interior"].isdisjoint(room["footprint"]):
            return False
        if not new_room["footprint"].isdisjoint(room["interior"]):
            return False
        # Защищённые клетки могут лежать и за пределами стен комнаты.
        if room["protected"] & new_room["footprint"]:
            return False
    shared_cells = set(_door_cells(shared_door)) if shared_door else set()
    existing_door_cells: set[tuple[int, int]] = set()
    existing_footprint: set[tuple[int, int]] = set()
    for room in placements:
        existing_footprint |= room["footprint"]
        for door in room["doors"]:
            if not door.get("disabled"):
                existing_door_cells.update(_door_cells(door))
    # Новые стены не должны закрывать чужие дверные проёмы (кроме общего).
    for door_cell in existing_door_cells:
        if door_cell not in shared_cells and door_cell in new_room["footprint"]:
            return False
    # Новые проёмы (кроме общего) не должны упираться в чужие блоки.
    for door in new_room["doors"]:
        if door.get("disabled"):
            continue
        for door_cell in _door_cells(door):
            if (
                door_cell not in shared_cells
                and door_cell in existing_footprint
            ):
                return False
    # Проверяем также окна новой комнаты и пространство за ними.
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
    door_side: CourtyardSides | None = None,
    living_layout: dict | None = None,
    turn_side: str | None = None,
    window_side: int = -1,
) -> dict | None:
    """Пытается построить комнату снаружи от двери parent[door_index]."""
    door = parent["doors"][door_index]
    outward = door["dir"]
    parent_cells = _door_cells(door)
    # Локальные клетки входа новой комнаты относительно её origin.
    if room_type == "pantry" and (
        parent["type"] != "kitchen" or door["used"]
        or outward not in (LEFT_DIRECTIONS[parent["face"]], RIGHT_DIRECTIONS[parent["face"]])
    ):
        return None
    if room_type == STAIRCASE_FUNCTION_NAME:
        if parent["type"] != CORRIDOR4_FUNCTION_NAME or len(parent_cells) != 2 or door["used"]:
            return None
        local_cells = [(1, 0), (1, 1)]
    elif room_type == "living_room":
        local_cells = [(1, -1), (1, 0)]
    else:
        local_cells = [(1, 0)]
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
        turn_side=turn_side,
        window_side=window_side,
    )
    if set(_door_cells(new_room["doors"][0])) != set(parent_cells):
        return None
    if not _can_place_room(new_room, placements, parent, door):
        return None
    return new_room


def _plan_kitchens(placements, reserved, rng, remaining: int | None = None) -> bool:
    """Без плана выбираем кладовую для каждой кухни независимо. В плане нужны все указанные."""
    kitchens = [i for i, room in enumerate(placements) if room["type"] == "kitchen"]
    for index in kitchens:
        if remaining == 0 or (remaining is None and rng.random() >= PANTRY_CHANCE):
            placements[index]["kitchen"] = roll_kitchen_layout(rng)
        elif _attach_pantry(placements, index, reserved, rng) and remaining is not None:
            remaining -= 1
    return remaining is None or remaining == 0


def _room_roll(rng, local, roll, *args, **kwargs):
    """Advance the original stream for automatic placement and the following rooms."""
    default = roll(rng, *args, **kwargs)
    return default if local is None else roll(local, *args, **kwargs)


def _attach_pantry(placements, index, reserved, rng, *, kitchen_rng=None, pantry_rng=None,
                   window_walls=None) -> bool:
    """Проверяем обе боковые стены кухни, освобождая место её окна под дверь."""
    kitchen = placements[index]
    face = kitchen["face"]
    x, z = kitchen["origin"]
    fx, fz = DIR_VECTORS[face]
    for side in rng.sample(("left", "right"), 2):
        outward = (LEFT_DIRECTIONS if side == "left" else RIGHT_DIRECTIONS)[face]
        dx, dz = DIR_VECTORS[outward]
        origin = (x + 4 * fx + 2 * dx, z + 4 * fz + 2 * dz)
        door = {
            "cell": (origin[0] + dx, origin[1] + dz), "dir": outward,
            "wall": {(x + f * fx + 3 * dx, z + f * fz + 3 * dz) for f in range(1, 8)},
            "used": False, "role": None,
        }
        protected = kitchen["protected"] - {
            (origin[0] + d * dx, origin[1] + d * dz) for d in (1, 2)
        }
        parent = dict(kitchen, protected=protected, doors=[*kitchen["doors"], door])
        others = placements[:index] + [parent] + placements[index + 1:]
        pantry = _attach_candidate(parent, -1, "pantry", 3, others)
        if pantry is None or pantry["footprint"] & reserved:
            continue
        kitchen["protected"] = protected
        kitchen["doors"] = parent["doors"]
        kitchen["kitchen"] = _room_roll(rng, kitchen_rng, roll_kitchen_layout, side, window_walls=window_walls)
        pantry["pantry"] = _room_roll(rng, pantry_rng, roll_pantry_layout)
        _commit_room(placements, index, -1, pantry)
        return True
    kitchen["kitchen"] = _room_roll(rng, kitchen_rng, roll_kitchen_layout)
    return False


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


def _arrange_corridor_chain(
    corridors: list[str], rng: random.Random, *, stairs_before=False, stairs_after=False, final_yards=False
) -> list[str] | None:
    """Порядок коридоров цепочки без соседей одного типа.

    Входной и выходной коридоры типа 1 стоят по краям цепочки, поэтому
    первым и последним средним коридором тип 1 быть не может. Короткий
    коридор типа 2 не ставится рядом с широкими коридорами типов 4 и 5,
    чтобы комнаты у его боковых дверей помещались. Возвращает None, если
    подходящего порядка нет.
    """
    types = (*MAZE_CORRIDOR_ROOM_TYPES, BRIDGE_FUNCTION_NAME)
    counts = [corridors.count(t) for t in types]
    wide = types.index(CORRIDOR4_FUNCTION_NAME)
    wide_total = counts[wide]
    hedges = [types.index(kind) for kind in ROUTE_MAZES]
    narrow = types.index("corridor_type2")
    separators = [types.index(kind) for kind in ("corridor_type1", "corridor_type3", BRIDGE_FUNCTION_NAME)]
    total = len(corridors)
    result: list[str] = []
    failed: set[tuple[tuple[int, ...], int]] = set()

    def solve(pos: int, prev: int) -> bool:
        if pos == total:
            return True
        # Между двумя перекрёстками типа 2 нужен разделитель. После
        # широкого участка он нужен и перед первым оставшимся перекрёстком.
        if final_yards and counts[narrow]:
            needed = counts[narrow] - int(prev == -1 or prev in separators)
            if sum(counts[i] for i in separators) < needed:
                return False
        key = (tuple(counts), prev)
        if key in failed:
            return False
        candidates = []
        for i, c in enumerate(counts):
            if c == 0 or i == prev:
                continue
            # Оставляем двойные двери для лестниц по краям участка с изгородями.
            if stairs_before and counts[wide] == wide_total and i in hedges:
                continue
            if stairs_after and i == wide and c == 1 and any(counts[j] for j in hedges):
                continue
            # Боковые двери короткого коридора типа 2 не должны упираться
            # в широкие стены соседнего коридора типа 4/5: иначе комнаты
            # у этих дверей не помещаются.
            if prev != -1:
                pair = {types[prev], types[i]}
                if "corridor_type2" in pair and pair.intersection(
                    {"corridor_type4", "corridor_type5", *MAZE_COURTYARD_TYPES}
                ):
                    continue
            candidates.append(i)
        rng.shuffle(candidates)
        # Сначала типы, которых осталось больше всех: они быстрее всего
        # упёрлись бы в невозможность расставить их без соседей.
        candidates.sort(key=lambda i: counts[i], reverse=True)
        # Входную шахту сдвигаем к началу, выходную — к концу пути.
        # Возврат разрешает отступить от края, если коридоры не стыкуются.
        if wide in candidates:
            if stairs_before and counts[wide] == wide_total:
                candidates.remove(wide)
                candidates.insert(0, wide)
            elif stairs_after and counts[wide] == 1:
                candidates.remove(wide)
                candidates.append(wide)
        for i in candidates:
            corridor_type = types[i]
            if corridor_type == "corridor_type1" and pos in (0, total - 1):
                continue
            counts[i] -= 1
            result.append(corridor_type)
            if solve(pos + 1, i):
                return True
            result.pop()
            counts[i] += 1
        failed.add(key)
        return False

    return result if solve(0, -1) else None


def _exit_clear_cells(door: dict) -> set[tuple[int, int]]:
    """Клетки квадрата MAZE_EXIT_CLEAR_SIZE² сразу за проёмом.

    Квадрат начинается непосредственно за дверью-проёмом (входа или
    выхода) и тянется наружу по направлению door["dir"], в ширину — по
    половине размера в обе стороны от оси проёма.
    """
    door_dir = door["dir"]
    fx, fz = DIR_VECTORS[door_dir]
    rx, rz = DIR_VECTORS[RIGHT_DIRECTIONS[door_dir]]
    cx, cz = door["cell"]
    half = MAZE_EXIT_CLEAR_SIZE // 2
    return {
        (cx + step * fx + side * rx, cz + step * fz + side * rz)
        for step in range(1, MAZE_EXIT_CLEAR_SIZE + 1)
        for side in range(-half, half + 1)
    }


@dataclass(frozen=True)
class FloorRooms:
    branches: tuple[str, ...]
    entrance: str | None = None
    exit: str | None = None
    courtyards: tuple[str, ...] = ()
    bridges: int = 0
    sizes: dict[str, list[tuple[int, int] | None]] | None = None
    level: int = 0
    pantries: int | None = None  # None — автоматический режим, 0 — только кухни.
    treasury: bool = False
    dungeon: bool = False
    warehouse_sections: tuple[int, ...] = ()


def _snake_direction(
    placements: list[dict], door: dict, forward: str, across: str, span: int, spacing: int
) -> str:
    """Продолжаем ряд до края, затем отступаем и идём к другому краю."""
    direction = door["dir"]
    x, z = door["cell"]
    fx, fz = DIR_VECTORS[forward]
    along = x * fx + z * fz
    back = OPPOSITE_DIRECTIONS[forward]
    if direction == forward:
        return across if along >= span else forward
    if direction == back:
        return across if along <= 0 else back
    # Расстояние от предыдущего поворота считаем по клеткам, а не по
    # числу коридоров: их длины могут различаться в пять раз.
    dx, dz = DIR_VECTORS[direction]
    for room in reversed(placements):
        if room["face"] != direction:
            break
        ox, oz = room["origin"]
        if (x - ox) * dx + (z - oz) * dz >= spacing:
            return back if along > span / 2 else forward
    return direction


def _place_overgrown_yards(floors: list[FloorRooms]) -> list[FloorRooms]:
    """В случайном плане распределяем заросшие дворы по доступным складам."""
    yard = MAZE_YARD5_FUNCTION_NAME
    yards = [list(f.courtyards) for f in floors]
    spare = []
    missing = []
    last_yard = 0
    for i, floor in enumerate(floors):
        stores = (*floor.branches, floor.entrance, floor.exit).count("warehouse")
        count = yards[i].count(yard)
        # Первый двор этажа может использовать склад с предыдущего участка пути.
        if count and not stores and spare and spare[-1] >= last_yard:
            spare.pop()
            count -= 1
        if yard in yards[i]:
            last_yard = i
        spare.extend([i] * max(0, stores - count))
        missing.extend([i] * max(0, count - stores))
    for source in missing:
        if spare:
            yards[source].remove(yard)
            yards[spare.pop()].append(yard)
        else:
            # Лишний повтор заменяем лабиринтом тех же размеров без лазов.
            yards[source][yards[source].index(yard)] = MAZE_YARD4_FUNCTION_NAME
    return [replace(f, courtyards=tuple(kinds)) for f, kinds in zip(floors, yards)]


def _warehouse_positions(floor):
    """Сначала резервируем по складу перед каждым заросшим двором."""
    count = floor.courtyards.count(MAZE_YARD5_FUNCTION_NAME)
    if not count:
        return floor
    rooms = list(floor.branches)
    entrance, end = floor.entrance, floor.exit
    if floor.level and entrance != "warehouse":
        if end == "warehouse":
            entrance, end = end, entrance
        elif "warehouse" in rooms:
            rooms.remove("warehouse")
            if entrance:
                rooms.append(entrance)
            entrance = "warehouse"
    if end == "warehouse" and rooms.count("warehouse") + (entrance == "warehouse") < count:
        rooms.append(end)
        end = None
    first = int(entrance == "warehouse")
    stop = min(count + int(end != "warehouse"), first + rooms.count("warehouse"))
    return replace(floor, branches=tuple(rooms), entrance=entrance, exit=end,
                   warehouse_sections=tuple(range(first, stop)))


def _try_plan_maze(
    rooms_count: int,
    face: str,
    rng: random.Random,
    flag_color: str | None = None,
    floor_types: FloorRooms | None = None,
) -> list[dict] | None:
    """Планирует один этаж. В многоэтажном режиме состав этажа задан заранее."""
    if floor_types is None:
        room_types = list(MAZE_ROOM_TYPES)
        for _ in range(rooms_count - len(MAZE_ROOM_TYPES)):
            room_types.append(rng.choice(EXTRA_ROOM_TYPES))
    else:
        room_types = list(floor_types.branches)
    yards = MAZE_COURTYARD_TYPES if floor_types is None else floor_types.courtyards
    room_types.extend(kind for kind in yards if kind == SHOOTING_RANGE)
    # По одному коридору типа 4 на каждую гостиную и лестницу,
    # боковые двери типов 2 и 3 — на каждую комнату-тупик с запасом одна
    # дверь. Тип 3 длиннее и уже, поэтому дополнительными разделителями
    # между типом 2 и широким типом 4 служат именно коридоры типа 3.
    dead_end_count = sum(room_types.count(t) for t in MAZE_DEAD_END_TYPES)
    double_door_count = sum(
        room_types.count(t) for t in MAZE_DOUBLE_DOOR_ROOM_TYPES
    )
    # Для нескольких больших гостиных оставляем запасной двойной проём.
    type4_count = max(1, double_door_count)
    if room_types.count("living_room") >= 2:
        type4_count += 1
    side_needed = dead_end_count + 1
    best_counts: tuple[int, int, int] | None = None
    best_total: int | None = None
    for type2_count in range(1, side_needed + 2):
        type3_count = max(
            1,
            side_needed - 2 * type2_count,
            # Типы 2 и 4 не могут стоять рядом (см. _arrange_corridor_chain):
            # между ними нужны коридоры типа 1/3/5.
            type2_count + type4_count - 3,
            # Тип 5 не может соседствовать с типом 2. При единственном
            # коридоре типа 4 он не разделяет пару 4–4, поэтому для
            # разделения всех коридоров 2 и 4 остаются только 1 и 3.
            type2_count - 1,
        )
        total = 2 + type2_count + type3_count + type4_count
        if best_total is None or total < best_total:
            best_total = total
            best_counts = (type2_count, type3_count, type4_count)
    assert best_counts is not None
    type2_count, type3_count, type4_count = best_counts
    corridors = (
        ["corridor_type1"]
        + ["corridor_type2"] * type2_count
        + ["corridor_type3"] * type3_count
        + ["corridor_type4"] * type4_count
        + ["corridor_type5"]
    )

    if floor_types:
        corridors.extend([BRIDGE_FUNCTION_NAME] * floor_types.bridges)
    corridors.extend(kind for kind in yards if kind != SHOOTING_RANGE)

    final_yards = corridors.count(MINOTAUR_YARD) if floor_types and floor_types.treasury else 0
    if final_yards:
        corridors = [kind for kind in corridors if kind != MINOTAUR_YARD]

    # Коридоры одного типа не соединяются друг с другом: в цепочке
    # [входной коридор типа 1, ...средние коридоры..., выходной коридор
    # типа 1] соседние коридоры должны быть разных типов. Тупики и
    # гостиные в цепочку не входят — они пристраиваются к боковым дверям
    # коридоров и не продолжают цепочку.
    stair_count = room_types.count(STAIRCASE_FUNCTION_NAME)
    stairs_before = bool(floor_types and floor_types.level and stair_count)
    stairs_after = stair_count > int(stairs_before)
    # Между одинаковыми дворами нужен коридор-разделитель.
    if floor_types and floor_types.courtyards:
        repeats = max(corridors.count(k) for k in MAZE_COURTYARD_TYPES)
        corridors.extend(["corridor_type3"] * max(0, 2 * repeats - len(corridors) + 1))
        # Лестничные коридоры по краям и перекрёстки не разделяют изгороди.
        repeated_hedges = max(corridors.count(k) for k in ROUTE_MAZES)
        separators = len(corridors) - 2 * type2_count - stair_count - repeated_hedges
        corridors.extend(["corridor_type3"] * max(0, repeated_hedges - 1 - separators))
    corridor_order = _arrange_corridor_chain(
        corridors, rng, stairs_before=stairs_before, stairs_after=stairs_after, final_yards=bool(final_yards)
    )
    if corridor_order is None:
        return None

    # В подземелье отделяем сланцевый двор от предыдущей комнаты узким проходом.
    narrow_entries = set()
    for _ in range(final_yards):
        if floor_types.dungeon:
            narrow_entries.add(len(corridor_order))
            corridor_order.append("corridor_type1")
        elif corridor_order[-1] in ("corridor_type2", *MAZE_COURTYARD_TYPES):
            corridor_order.append("corridor_type1")
        corridor_order.append(MINOTAUR_YARD)

    # Сначала разделяем мосты другими секциями, затем выбираем их тип.
    corridor_order = [rng.choice(MAZE_BRIDGE_TYPES) if kind == BRIDGE_FUNCTION_NAME else kind
                      for kind in corridor_order]

    # Около 9 блоков на секцию пути и 30 между рядами. Часть попыток
    # оставляем полностью случайными для нерегулярных планировок.
    snake = len(corridor_order) >= 12 and rng.random() < 0.8
    if snake:
        across = rng.choice((LEFT_DIRECTIONS[face], RIGHT_DIRECTIONS[face]))
        spacing = rng.randint(24, 32)
        span = round(math.sqrt(9 * len(corridor_order) * spacing)) - 20

    start_length = rng.randint(CORRIDOR_MIN_LENGTH, CORRIDOR_MAX_LENGTH)
    start = _room_geometry("corridor_type1", face, (0, 0), start_length)
    start["doors"][0]["role"] = "entrance"
    placements: list[dict] = [start]
    main_door = (0, 1)  # дальний проём стартового коридора типа 1
    side_open: list[tuple[int, int]] = []
    double_open: list[tuple[int, int]] = []
    # Перед входным проёмом тоже должен быть свободный квадрат 7x7, а
    # стены входного коридора нельзя перекрывать другими комнатами.
    entrance_door = start["doors"][0]
    entrance_clear = _exit_clear_cells(entrance_door)
    entrance_wall = set(entrance_door["wall"])
    start_far_wall = set(start["doors"][1]["wall"])

    # Сначала строим всю цепочку коридоров, затем пристраиваем комнаты
    # к их боковым и двойным дверям: так комнаты не мешают друг другу
    # при прокладке цепочки. Если коридор не помещается (цепочка
    # упёрлась в уже построенное), пробуем другой вариант или откатываем
    # последний коридор — поэтому длинные лабиринты тоже собираются.
    def ordered_exits(candidate, preferred):
        # При возврате доступны и остальные выходы.
        exits = list(range(1, len(candidate["doors"])))
        rng.shuffle(exits)
        if preferred:
            exits.sort(key=lambda i: candidate["doors"][i]["dir"] != preferred)
        for index in exits:
            yield candidate, index

    # Привязываем размеры к позициям, чтобы возврат в поиске их не менял.
    yard_sizes = {}
    if floor_types and floor_types.sizes:
        for kind in MAZE_COURTYARD_TYPES:
            positions = (i for i, t in enumerate(corridor_order) if t == kind)
            yard_sizes.update(zip(positions, floor_types.sizes.get(kind, ())))

    def corridor_variants(
        room_type: str, parent_index: int, door_index: int, fixed_size=None, *, narrow=False
    ):
        parent = placements[parent_index]
        door = parent["doors"][door_index]
        preferred = None
        if snake:
            preferred = _snake_direction(placements, door, face, across, span, spacing)
            if preferred == door["dir"]:
                wall = "far"
            else:
                wall = "right" if preferred == RIGHT_DIRECTIONS[door["dir"]] else "left"
        if room_type in ("corridor_type1", *MAZE_BRIDGE_TYPES):
            if narrow or (parent["type"] == MINOTAUR_YARD and final_yards):
                lengths = [CORRIDOR_MIN_LENGTH]
            elif room_type in MAZE_BRIDGE_TYPES:
                lengths = list(range(BRIDGE_MIN_LENGTH, BRIDGE_MAX_LENGTH + 1))
            else:
                lengths = list(range(CORRIDOR_MIN_LENGTH, CORRIDOR_MAX_LENGTH + 1))
            rng.shuffle(lengths)
            # Длинные коридоры дают больше места для комнат у боковых дверей.
            if floor_types is None:
                lengths.sort(reverse=True)
            for length in lengths:
                cand = _attach_candidate(
                    parent, door_index, room_type, length, placements, width=1 if narrow else None
                )
                if cand is not None:
                    yield cand, 1
        elif room_type == "corridor_type3":
            lengths = list(
                range(CORRIDOR_MIN_LENGTH, CORRIDOR_MAX_LENGTH + 1)
            )
            rng.shuffle(lengths)
            if floor_types is None:
                lengths.sort(reverse=True)
            sides = list(CORRIDOR3_DOOR_SIDES)
            rng.shuffle(sides)
            for length in lengths:
                for door_side in sides:
                    cand = _attach_candidate(
                        parent, door_index, "corridor_type3", length,
                        placements, door_side=door_side,
                    )
                    if cand is not None:
                        yield cand, 1
        elif room_type == "corridor_type4":
            lengths = list(CORRIDOR4_LENGTHS)
            rng.shuffle(lengths)
            if floor_types is None:
                lengths.sort(reverse=True)
            sides = list(CORRIDOR4_DOOR_SIDES)
            rng.shuffle(sides)
            for length in lengths:
                for door_side in sides:
                    cand = _attach_candidate(
                        parent, door_index, "corridor_type4", length,
                        placements, door_side=door_side,
                    )
                    if cand is not None:
                        yield cand, 1
        elif room_type == "corridor_type5":
            options = [
                (width, length, turn_side)
                for width in CORRIDOR5_WIDTHS
                for length in CORRIDOR5_LENGTHS
                for turn_side in CORRIDOR5_TURN_SIDES
            ]
            rng.shuffle(options)
            if floor_types is None:
                options.sort(key=lambda opt: opt[1], reverse=True)
            if snake:
                turn = wall if wall != "far" else (
                    "right" if RIGHT_DIRECTIONS[door["dir"]] == across else "left"
                )
                options.sort(key=lambda option: option[2] != turn)
            for width, length, turn_side in options:
                cand = _attach_candidate(
                    parent, door_index, "corridor_type5", length,
                    placements, width=width, turn_side=turn_side,
                )
                if cand is not None:
                    yield cand, 1
        elif room_type in MAZE_COURTYARD_TYPES:
            options = courtyard_options(room_type)
            if fixed_size:
                options = [opt for opt in options if tuple(sorted(opt[:2])) == fixed_size]
            rng.shuffle(options)
            if snake:
                options.sort(key=lambda option: wall not in courtyard_sides(option[2]))
            for length, width, side in options:
                # На пути к большому двору учитываем и неудачные проверки
                # прямоугольников, иначе перебор размеров может занять минуты.
                if final_yards or stair_count:
                    chain_budget[0] -= 1
                    if chain_budget[0] <= 0:
                        return
                cand = _attach_candidate(
                    parent, door_index, room_type, length, placements,
                    width=width, door_side=side,
                )
                if cand is not None:
                    if not snake:
                        yield cand, rng.randrange(1, len(cand["doors"])) if len(cand["doors"]) > 2 else 1
                        continue
                    yield from ordered_exits(cand, preferred)
        else:  # corridor_type2: варианты — какой из трёх проёмов ведёт дальше
            for size in rng.sample(CORRIDOR2_SIZES, len(CORRIDOR2_SIZES)):
                cand = _attach_candidate(parent, door_index, room_type, size, placements)
                if cand is None:
                    continue
                yield from ordered_exits(cand, preferred)

    chain_budget = [400]

    def build_chain(pos: int, parent_index: int, door_index: int) -> bool:
        if chain_budget[0] <= 0:
            return False
        if pos == len(corridor_order):
            # Последний коридор лабиринта — выходной коридор типа 1.
            occupied = set()
            for room in placements:
                occupied |= room["footprint"]
            for cand, _ in corridor_variants(
                "corridor_type1", parent_index, door_index
            ):
                if chain_budget[0] <= 0:
                    return False
                # За выходным проёмом должен быть свободный квадрат 7x7,
                # а перед входным — свободный квадрат и стены входа.
                exit_door = cand["doors"][1]
                exit_clear = _exit_clear_cells(exit_door)
                if exit_clear & (occupied | cand["footprint"]):
                    continue
                if cand["footprint"] & entrance_clear:
                    continue
                if cand["footprint"] & entrance_wall:
                    continue
                if cand["footprint"] & (start["footprint"] - start_far_wall):
                    continue
                if set(exit_door["wall"]) & occupied:
                    continue
                chain_budget[0] -= 1
                idx = _commit_room(placements, parent_index, door_index, cand)
                placements[idx]["doors"][1]["role"] = "exit"
                return True
            return False
        room_type = corridor_order[pos]
        for cand, next_door in corridor_variants(
            room_type, parent_index, door_index, yard_sizes.get(pos), narrow=pos in narrow_entries
        ):
            if chain_budget[0] <= 0:
                return False
            if cand["footprint"] & entrance_clear:
                continue
            if cand["footprint"] & (start["footprint"] - start_far_wall):
                continue
            chain_budget[0] -= 1
            idx = _commit_room(placements, parent_index, door_index, cand)
            if build_chain(pos + 1, idx, next_door):
                return True
            placements.pop()
            placements[parent_index]["doors"][door_index]["used"] = False
            if chain_budget[0] <= 0:
                return False
        return False

    if not build_chain(0, *main_door):
        return None

    exit_clear: set[tuple[int, int]] = set()
    exit_corridor: dict | None = None
    for room in placements:
        for door in room["doors"]:
            if door["role"] == "exit":
                exit_clear |= _exit_clear_cells(door)
                exit_corridor = room
    # Ни одна комната не должна загораживать вход и выход: квадраты 7x7
    # за обоими проёмами и сами входной/выходной коридоры остаются
    # свободными.
    reserved_cells = entrance_clear | exit_clear | entrance_wall
    if exit_corridor is not None:
        reserved_cells |= exit_corridor["footprint"]
    reserved_cells |= start["footprint"] - start_far_wall

    # Свободные боковые и двойные двери построенной цепочки (без входа и
    # выхода). Для коридора типа 2/3 это боковые двери, для типа 4 —
    # двойная дверь; у типа 1/5 свободных дверей нет.
    for i in range(1, len(placements) - 1):
        room = placements[i]
        for d, door in enumerate(room["doors"]):
            if door["used"] or d == 0:
                continue
            if room["type"] == "corridor_type4":
                double_open.append((i, d))
            elif room["type"] in ("corridor_type2", "corridor_type3", *MAZE_COURTYARD_TYPES):
                side_open.append((i, d))
    # Крупные комнаты размещаем до спален, чтобы сохранить компактность этажа.
    hedge_indices = [i for i, room in enumerate(placements) if room["type"] in ROUTE_MAZES]
    rng.shuffle(room_types)
    room_priority = {
        STAIRCASE_FUNCTION_NAME: -2,
        SHOOTING_RANGE: -1,
        "living_room": -1,
        "barracks": 0,
        "forge": 0,
        "warehouse": 1,
        "library": 2,
        "bedroom": 3,
        "kitchen": 4,
        "armory": 5,
        "laboratory": 5,
    }
    room_types.sort(key=lambda t: room_priority[t])

    # Каждая попытка размещения расходует свою копию плана только при успехе.
    requested = {kind: list(values) for kind, values in
                 (floor_types.sizes if floor_types and floor_types.sizes else {}).items()}

    def room_variants(
        room_type: str,
        parent_index: int,
        door_index: int,
        compact: bool = False,
    ):
        parent = placements[parent_index]
        fixed = requested[room_type][0] if room_type in requested else None
        if room_type == SHOOTING_RANGE:
            options = courtyard_options(room_type)
            rng.shuffle(options)
            for length, width, offset in options:
                if fixed and fixed != (width, length):
                    continue
                cand = _attach_candidate(parent, door_index, room_type, length, placements,
                                         width, door_side=offset)
                if cand is not None:
                    yield cand, None
        elif room_type == STAIRCASE_FUNCTION_NAME:
            cand = _attach_candidate(parent, door_index, room_type, None, placements)
            if cand is not None:
                yield cand, None
        elif room_type == "living_room":
            sizes = [
                (width, length)
                for width in LIVING_ROOM_SIZES
                for length in LIVING_ROOM_SIZES
            ]
            rng.shuffle(sizes)
            for width, length in ([fixed] if fixed else sizes):
                layout = roll_living_room_layout(
                    rng, width, length, flag_color,
                    allow_balcony=floor_types is not None and floor_types.level > 0 and not floor_types.dungeon,
                )
                cand = _attach_candidate(
                    parent, door_index, "living_room", length, placements,
                    width, living_layout=layout,
                )
                if cand is not None:
                    yield cand, layout
        elif room_type == "barracks":
            lengths = list(BARRACKS_LENGTHS)
            rng.shuffle(lengths)
            first_side = rng.choice((-1, 1))
            for length in ([fixed[1]] if fixed else lengths):
                for side in (first_side, -first_side):
                    cand = _attach_candidate(
                        parent, door_index, room_type, length, placements,
                        BARRACKS_WIDTH, window_side=side,
                    )
                    if cand is not None:
                        yield cand, (length, side)
        elif room_type == "warehouse":
            if compact:
                # Для ветви через corridor_type3 достаточно компактных
                # складов: это ускоряет перебор неудачных вариантов.
                max_side = min(WAREHOUSE_MAX_SIZE, WAREHOUSE_MIN_SIZE + 2)
                sizes = [
                    (width, length)
                    for width in range(WAREHOUSE_MIN_SIZE, max_side + 1)
                    for length in range(WAREHOUSE_MIN_SIZE, max_side + 1)
                ]
                sizes.sort(key=lambda size: size[0] * size[1])
            else:
                sizes = [
                    (width, length)
                    for width in range(
                        WAREHOUSE_MIN_SIZE, WAREHOUSE_MAX_SIZE + 1
                    )
                    for length in range(
                        WAREHOUSE_MIN_SIZE, WAREHOUSE_MAX_SIZE + 1
                    )
                ]
                rng.shuffle(sizes)
            for width, length in ([fixed] if fixed else sizes):
                cand = _attach_candidate(
                    parent, door_index, "warehouse", length, placements, width
                )
                if cand is not None:
                    yield cand, (width, length)
        elif room_type == "library":
            if compact:
                # Для ветви через corridor_type3 достаточно компактных
                # библиотек: это ускоряет перебор неудачных вариантов.
                sizes = sorted(
                    (size for size in ROOM_SIZES["library"] if max(size) <= 7),
                    key=lambda size: size[0] * size[1],
                )
            else:
                sizes = ROOM_SIZES["library"].copy()
                rng.shuffle(sizes)
            for width, length in ([fixed] if fixed else sizes):
                cand = _attach_candidate(
                    parent, door_index, "library", length, placements, width
                )
                if cand is not None:
                    yield cand, (width, length)
        elif room_type == "kitchen":
            cand = _attach_candidate(
                parent, door_index, "kitchen", KITCHEN_LENGTH, placements,
                width=KITCHEN_WIDTH,
            )
            if cand is not None:
                yield cand, None
        elif room_type == "armory":
            cand = _attach_candidate(
                parent, door_index, "armory", ARMORY_LENGTH, placements,
                width=ARMORY_WIDTH,
            )
            if cand is not None:
                yield cand, None
        else:  # bedroom, laboratory, forge
            cand = _attach_candidate(
                parent, door_index, room_type, None, placements
            )
            if cand is not None:
                yield cand, None

    def commit_room_with_meta(
        room_type: str,
        parent_index: int,
        door_index: int,
        cand: dict,
        meta,
    ) -> int:
        idx = _commit_room(placements, parent_index, door_index, cand)
        if room_type in requested:
            requested[room_type].pop(0)
        if room_type == "library":
            width, length = meta
            placements[idx]["library"] = roll_library_layout(
                rng, width, length
            )
        elif room_type == "warehouse":
            width, length = meta
            placements[idx]["warehouse"] = roll_warehouse_layout(
                rng, width, length
            )
        elif room_type == "armory":
            placements[idx]["armory"] = roll_armory_layout(rng)
        elif room_type == "barracks":
            length, side = meta
            placements[idx]["barracks"] = roll_barracks_layout(rng, length, side, flag_color)
        elif room_type == "living_room":
            placements[idx]["living_room"] = meta
        return idx

    def attach_branch(
        parent_index: int,
        door_index: int,
        branch_type: str,
        length: int | None = None,
    ) -> int | None:
        """Пристраивает ответвление к свободному боковому проходу."""
        lengths = (rng.sample(CORRIDOR2_SIZES, len(CORRIDOR2_SIZES))
                   if branch_type == "corridor_type2" else [length])
        for option in lengths:
            branch = _attach_candidate(
                placements[parent_index], door_index, branch_type, option, placements
            )
            if branch is not None and not branch["footprint"] & reserved_cells:
                return _commit_room(placements, parent_index, door_index, branch)
        return None

    def register_branch_open_doors(
        branch_index: int, skip: int | None = None
    ) -> None:
        """Свободные проёмы коридора типа 2 — в пул боковых дверей."""
        branch = placements[branch_index]
        if branch["type"] != "corridor_type2":
            return
        for branch_door in (1, 2, 3):
            if branch_door == skip:
                continue
            if not branch["doors"][branch_door]["used"]:
                side_open.append((branch_index, branch_door))

    def try_place_branch_room(
        room_type: str, parent_index: int, door_index: int
    ) -> bool:
        """Пробует пристроить комнату через перекрёсток или прямой коридор."""
        # Два перекрёстка подряд запрещены. От типа 2 ведём только
        # прямые ответвления, каждое из которых заканчивается комнатой.
        idx = None
        if placements[parent_index]["type"] == "corridor_type3":
            idx = attach_branch(parent_index, door_index, "corridor_type2")
        if idx is not None:
            side_open.remove((parent_index, door_index))
            room_doors = [1, 2, 3]
            rng.shuffle(room_doors)
            placed_door: int | None = None
            for room_door in room_doors:
                for cand, meta in room_variants(
                    room_type, idx, room_door, compact=True
                ):
                    if cand["footprint"] & reserved_cells:
                        continue
                    commit_room_with_meta(
                        room_type, idx, room_door, cand, meta
                    )
                    placed_door = room_door
                    break
                if placed_door is not None:
                    break
            branch_roots[idx] = parent_index
            register_branch_open_doors(idx, skip=placed_door)
            return placed_door is not None
        # Сначала пробуем ветки, в которые поместится лестница с площадками.
        lengths = range(CORRIDOR_MIN_LENGTH, min(CORRIDOR_MAX_LENGTH, 5) + 1)
        for length in sorted(lengths, key=lambda n: n < STAIRCASE3_MIN_LENGTH):
            idx = attach_branch(parent_index, door_index, "corridor_type1", length)
            if idx is None:
                continue
            placed = False
            for cand, meta in room_variants(
                room_type, idx, 1, compact=True
            ):
                if cand["footprint"] & reserved_cells:
                    continue
                commit_room_with_meta(room_type, idx, 1, cand, meta)
                placed = True
                break
            if placed:
                placements[idx]["short_branch"] = length >= STAIRCASE3_MIN_LENGTH
                side_open.remove((parent_index, door_index))
                return True
            placements.pop()
            placements[parent_index]["doors"][door_index]["used"] = False
        return False

    if floor_types is not None:
        # До добавления ответвлений крайние коридоры стоят на концах списка.
        ends = (
            (floor_types.exit, len(placements) - 1, 1, entrance_clear),
            (floor_types.entrance, 0, 0, exit_clear),
        )
        if floor_types.treasury:
            parent = len(placements) - 1
            hall = _attach_candidate(placements[parent], 1, "treasury", None, placements)
            if hall is None or hall["footprint"] & (entrance_clear | entrance_wall):
                return None
            _commit_room(placements, parent, 1, hall)
        for room_type, parent_index, door_index, opposite_clear in ends:
            if room_type is None:
                continue
            for cand, meta in room_variants(room_type, parent_index, door_index):
                if cand["footprint"] & opposite_clear:
                    continue
                commit_room_with_meta(room_type, parent_index, door_index, cand, meta)
                break
            else:
                return None

    # Первая шахта промежуточного этажа ведёт назад, вторая — дальше.
    entry_index = 0
    branch_roots = {}

    def distance_from_entry(slot):
        # Для ответвления считаем секции до его начала на основном пути.
        return abs(branch_roots.get(slot[0], slot[0]) - entry_index)

    # Номер участка основного пути для каждого склада в ответвлении.
    yards5 = [i for i, room in enumerate(placements) if room["type"] == MAZE_YARD5_FUNCTION_NAME]
    sections = iter(floor_types.warehouse_sections if floor_types else ())
    placing_entry = stairs_before
    for room_type in room_types:
        pool = (
            double_open
            if room_type in MAZE_DOUBLE_DOOR_ROOM_TYPES
            else side_open
        )
        slots = pool
        if room_type == "warehouse" and (section := next(sections, None)) is not None:
            left = yards5[section - 1] if section else -1
            right = yards5[section] if section < len(yards5) else len(placements)
            slots = [slot for slot in pool if left < branch_roots.get(slot[0], slot[0]) < right]
        placed = False
        # У типа 2 оба свободных выхода основной цепочки могут
        # вести в коридоры, образуя развилку или перекрёсток.
        if room_type in MAZE_DEAD_END_TYPES:
            branch_slots = list(slots)
            rng.shuffle(branch_slots)
            priority = dict.fromkeys(FOUR_WAY_COURTYARDS, 0)
            priority[COURTYARD2_FUNCTION_NAME] = 1
            branch_slots.sort(key=lambda slot: priority.get(placements[slot[0]]["type"], 2))
            if room_type == "bedroom":
                branch_slots.sort(key=distance_from_entry)
            for parent_index, door_index in branch_slots:
                if try_place_branch_room(
                    room_type, parent_index, door_index
                ):
                    placed = True
                    break
        if placed:
            continue
        choices = list(slots)
        if hedge_indices and room_type == STAIRCASE_FUNCTION_NAME:
            if placing_entry:
                choices = [slot for slot in choices if slot[0] < hedge_indices[0]]
            else:
                choices = [slot for slot in choices if slot[0] > hedge_indices[-1]]
        if room_type == STAIRCASE_FUNCTION_NAME:
            choices.sort(reverse=not placing_entry)
        else:
            rng.shuffle(choices)
        if room_type == "bedroom":
            choices.sort(key=distance_from_entry)
        for parent_index, door_index in choices:
            for cand, meta in room_variants(
                room_type, parent_index, door_index
            ):
                # Комнаты не должны загораживать вход и выход: квадраты
                # 7x7 за проёмами и сами входной/выходной коридоры.
                if cand["footprint"] & reserved_cells:
                    continue
                commit_room_with_meta(
                    room_type, parent_index, door_index, cand, meta
                )
                if room_type == STAIRCASE_FUNCTION_NAME and placing_entry:
                    entry_index = parent_index
                    placing_entry = False
                pool.remove((parent_index, door_index))
                placed = True
                break
            if placed:
                break
        if not placed:
            return None
    # Оставшиеся свободные боковые проходы corridor_type3: если комнату за
    # коридором типа 2 пристроить не удалось, присоединяем сам коридор
    # типа 2 к проходу (его неиспользованные проёмы закладываются при
    # постройке).
    for parent_index, door_index in list(side_open):
        if placements[parent_index]["type"] in FOUR_WAY_COURTYARDS:
            # Все четыре прохода обязательны даже при нехватке комнат.
            if attach_branch(parent_index, door_index, "corridor_type1", CORRIDOR_MIN_LENGTH) is None:
                return None
            continue
        if placements[parent_index]["type"] != "corridor_type3":
            continue
        idx = attach_branch(parent_index, door_index, "corridor_type2")
        if idx is not None:
            side_open.remove((parent_index, door_index))
    # Оставляем тропинки только к проходам, за которыми есть продолжение.
    for room in placements:
        if room["type"] == COURTYARD2_FUNCTION_NAME:
            room["door_side"] = tuple(
                side for side, door in zip(room["door_side"], room["doors"][1:])
                if door["used"]
            )
            room["doors"] = [door for door in room["doors"] if door["used"]]
    pantries = floor_types.pantries if floor_types else None
    return placements if _plan_kitchens(placements, reserved_cells, rng, pantries) else None


def _maze_bounds(placements) -> tuple[int, int, int, int]:
    xmin = xmax = zmin = zmax = None
    for placement in placements:
        for x, z in placement["footprint"]:
            if xmin is None or x < xmin:
                xmin = x
            if xmax is None or x > xmax:
                xmax = x
            if zmin is None or z < zmin:
                zmin = z
            if zmax is None or z > zmax:
                zmax = z
    assert xmin is not None and zmin is not None
    return xmin, zmin, xmax, zmax


def _maze_bbox(placements: list[dict]) -> tuple[int, int]:
    xmin, zmin, xmax, zmax = _maze_bounds(placements)
    return (xmax - xmin + 1, zmax - zmin + 1)


def _maze_square_score(placements: list[dict]) -> tuple[int, int]:
    """Оценка плана: (площадь описывающего квадрата, площадь габарита).

    Описывающий квадрат — наименьший квадрат, в который вписывается
    габарит лабиринта: его сторона равна большей из сторон габарита.
    При равной площади квадрата предпочтителен более компактный габарит.
    """
    width, height = _maze_bbox(placements)
    side = max(width, height)
    return (side * side, width * height)


def _try_plan_maze_worker(
    task: tuple[int, int, str, str | None, FloorRooms | None],
) -> list[dict] | None:
    """Обёртка для параллельного запуска _try_plan_maze в процессе-воркере."""
    attempt_seed, rooms_count, face, flag_color, floor_types = task
    return _try_plan_maze(
        rooms_count, face, random.Random(attempt_seed), flag_color, floor_types
    )


def _maze_worker_count() -> int:
    """Число процессов генерации: все доступные ядра процессора минус одно."""
    try:
        cores = len(os.sched_getaffinity(0))
    except (AttributeError, OSError):
        cores = os.cpu_count() or 1
    return max(1, cores - 1)


def _corridor_layout(plan: list[dict]) -> tuple:
    """Сравниваем планы до поворота и смещения к лестнице."""
    return tuple(
        (r["type"], r["origin"], r["face"], r["length"], r["width"], r["turn_side"])
        for r in plan if r["type"] in (*MAZE_CORRIDOR_ROOM_TYPES, *MAZE_BRIDGE_TYPES)
    )


def _floor_candidates(
    rooms_count: int,
    face: str,
    rng: random.Random,
    attempts: int = 1000,
    flag_color: str | None = None,
    progress: Callable[[int, int], None] | None = None,
    floor_types: FloorRooms | None = None,
) -> list[list[dict]]:
    if floor_types is None and rooms_count < MAZE_MIN_ROOMS:
        raise ValueError(
            f"Для лабиринта нужно минимум {MAZE_MIN_ROOMS} комнат "
            f"(не считая коридоров; по одной каждого типа: {MAZE_ROOM_TYPES_TEXT}); "
            "коридоры добавляются сверх этого числа"
        )
    # Сеем каждую попытку отдельно от базового rng, чтобы результат был
    # детерминирован при заданном --seed независимо от числа ядер.
    attempt_seeds = [rng.getrandbits(64) for _ in range(attempts)]
    # Делаем несколько попыток планирования и выбираем план с минимальной
    # площадью описывающего квадрата (при равенстве — с меньшей площадью
    # габарита); при равенстве выбирается более ранняя попытка.
    done = 0
    results: dict[int, list[dict] | None] = {}

    workers = _maze_worker_count()
    if workers > 1 and attempts > 1:
        tasks = [
            (attempt_seed, rooms_count, face, flag_color, floor_types)
            for attempt_seed in attempt_seeds
        ]
        with ProcessPoolExecutor(max_workers=min(workers, attempts)) as pool:
            futures = {
                pool.submit(_try_plan_maze_worker, task): attempt
                for attempt, task in enumerate(tasks, start=1)
            }
            for future in as_completed(futures):
                attempt = futures[future]
                results[attempt] = future.result()
                done += 1
                if progress is not None:
                    progress(done, attempts)
    else:
        for attempt, attempt_seed in enumerate(attempt_seeds, start=1):
            results[attempt] = _try_plan_maze(
                rooms_count, face, random.Random(attempt_seed), flag_color, floor_types
            )
            done += 1
            if progress is not None:
                progress(done, attempts)

    candidates = [results[i] for i in sorted(results) if results[i] is not None]
    return sorted(candidates, key=_maze_square_score)


def _without_windows(commands, kind):
    if kind == MINOTAUR_YARD:
        # Решётки в перегородках двора не выходят за пределы подземелья.
        return commands
    # Решётки комнат и перевёрнутые ступени бойниц ставятся поверх сплошных стен.
    openings = kind == "forge" or kind.startswith("corridor")
    return [line for line in commands if " minecraft:iron_bars" not in line
            and not (openings and line.startswith("setblock ")
                     and " minecraft:stone_brick_stairs[half=top,facing=" in line)]


def _room_build_commands(placement, rng, *, interior=True, palace=False, lava=False) -> list[str]:
    commands = _room_structure_commands(placement, rng, interior=interior, palace=palace, lava=lava)
    if placement.get("dungeon"):
        commands = _without_windows(commands, placement["type"])
    if interior:
        return commands
    result = []
    for command in commands:
        if (" minecraft:dispenser[" in command or command.endswith(TRAP_BLOCKS)
                or TRAP_COVER in command or f"{NAMESPACE}:corridor_traps" in command):
            continue
        if command.startswith("setblock "):
            position, _, block = command.partition(" minecraft:")
            if block.startswith(("oak_button[", "oak_pressure_plate[")):
                continue
            if block.startswith(("oak_door[", "iron_door[")):
                # Вначале стена сплошная. Освобождаем обе половины проёма.
                command = position + " minecraft:air"
        result.append(command)
    return result


def _room_structure_commands(
    placement: dict, rng: random.Random | None, *, interior: bool = True, palace=False, lava=False
) -> list[str]:
    """Команды постройки одной комнаты лабиринта в её координатах."""
    room_type = placement["type"]
    face = placement["face"]
    origin = placement["origin"]
    if room_type == "treasury":
        return treasury_structure_commands(face, origin, placement["treasury"], interior=interior, palace=palace)
    if room_type in MAZE_COURTYARD_TYPES:
        return courtyard_structure_commands(
            face, origin, placement["length"], placement["width"],
            placement["door_side"], room_type, dungeon=placement.get("dungeon", False),
            clearance=placement.get("clearance"), openings=_yard_openings(placement),
        )
    if room_type == BRIDGE2_FUNCTION_NAME:
        return generate_bridge_type2_commands(face, origin, placement["length"])
    if room_type == BRIDGE3_FUNCTION_NAME:
        return generate_bridge_type3_commands(face, origin, placement["length"])
    if room_type == BRIDGE_FUNCTION_NAME:
        return generate_bridge_type1_commands(face, origin, placement["length"])
    if room_type == STAIRCASE_FUNCTION_NAME:
        return generate_staircase_type1_commands(face, origin)
    if room_type == STAIRCASE2_FUNCTION_NAME:
        return generate_staircase_type2_commands(face, origin)
    if room_type == STAIRCASE3_FUNCTION_NAME:
        return generate_staircase_type3_commands(
            face, origin, placement["length"], placement["rise"],
            roof_exit=placement.get("roof_exit", False),
        )
    # Сохраняем последовательность случайных чисел для факелов и дворов.
    def decor(lines):
        return lines if interior else []

    if room_type == "bedroom":
        return (
            bedroom_structure_commands(
                face, origin, placement.get("chest_loot"), interior=interior,
                torches=placement.get("torches", 1), window=placement.get("bedroom_window", "far"),
            )
            + decor(
                bedroom_cobweb_commands(rng, face, origin)
                + bedroom_clock_commands(rng, face, origin, MAZE_ENTITY_TAG,
                                         right_wall=placement.get("bedroom_window") == "left")
                + bedroom_bed_commands(placement["bed_color"], face, origin)
                + bedroom_crate_commands(rng, face, origin)
                + bedroom_armor_commands(
                    rng, face, origin, MAZE_ENTITY_TAG, placement.get("armor_loot")
                )
            )
        )
    if room_type == "library":
        return library_structure_commands(
            face, origin, placement["library"], interior=interior
        )
    if room_type == "warehouse":
        return warehouse_structure_commands(
            face, origin, placement["warehouse"], interior=interior
        )
    if room_type == "pantry":
        return pantry_structure_commands(face, origin, placement["pantry"], MAZE_ENTITY_TAG, interior=interior, palace=palace)
    if room_type == "kitchen":
        return kitchen_structure_commands(
            face, origin, placement["kitchen"], MAZE_ENTITY_TAG, interior=interior
        )
    if room_type == "barracks":
        return barracks_structure_commands(
            face, origin, placement["barracks"], MAZE_ENTITY_TAG, interior=interior
        )
    if room_type == "forge":
        return forge_structure_commands(face, origin, placement["forge"], MAZE_ENTITY_TAG, interior=interior, palace=palace)
    if room_type == "laboratory":
        return laboratory_structure_commands(
            face, origin, placement.get("laboratory_crates"), interior=interior,
        )
    if room_type == "armory":
        return armory_structure_commands(
            face, origin, placement["armory"], MAZE_ENTITY_TAG, interior=interior
        )
    if room_type == "living_room":
        return living_room_structure_commands(
            face, origin, placement["living_room"], MAZE_ENTITY_TAG, include_balcony=False, interior=interior
        )
    if room_type == BALCONY_TYPE1:
        return balcony_structure_commands(face, origin)
    if room_type == "corridor_type1":
        length = placement["length"]
        if placement.get("width") == 1:
            commands = corridor_shell_commands(face, length, origin, half_width=0, lava=lava)
            if interior:
                # Обрамление у кнопки продолжается вверх по обеим стенам и потолку.
                end = length + 1
                for side in (-1, 1):
                    commands.append(f"setblock {rel(face, end, 3, side, origin)} minecraft:iron_block")
                commands.append(f"fill {rel(face, end, 4, -1, origin)} {rel(face, end, 4, 1, origin)} minecraft:iron_block")
            return commands
        return corridor_structure_commands(
            face, length, origin, rng=rng, lava=lava
        ) + decor(corridor_cobweb_commands(face, length, rng, origin))
    if room_type == "corridor_type3":
        length = placement["length"]
        return corridor_structure_commands(
            face, length, origin, placement.get("door_side"), rng=rng, lava=lava,
            side_doors=placement.get("doors", ())[2:],
        ) + decor(corridor_cobweb_commands(
            face,
            length,
            rng,
            origin,
            storage_name=CORRIDOR3_FUNCTION_NAME,
            random_prefix="corridor_type3",
        ))
    if room_type == "corridor_type4":
        length = placement["length"]
        door_side = placement.get("door_side") or "right"
        layout_rng = rng if rng is not None else random.Random()
        return corridor_type4_structure_commands(
            face, length, origin, door_side, rng=rng, lava=lava
        ) + decor(corridor_type4_painting_commands(
            face,
            door_side,
            roll_corridor4_paintings(layout_rng, length),
            origin,
            MAZE_ENTITY_TAG,
        ))
    if room_type == "corridor_type5":
        length = placement["length"]
        width = placement["width"]
        turn_side = placement.get("turn_side") or "right"
        layout_rng = rng if rng is not None else random.Random()
        second = placement.get("second_length")
        candidates = corridor5_vase_candidates(width, length, turn_side, lava=lava, second_length=second)
        if placement.get("roof_approach") in candidates:
            candidates.remove(placement["roof_approach"])
        return corridor5_structure_commands(
            face, length, origin, width=width, turn_side=turn_side, rng=rng, lava=lava, second_length=second
        ) + decor(corridor_vase_commands(
            face,
            roll_corridor_vases(
                layout_rng, candidates,
            ),
            origin,
        ))
    return _corridor2_commands(rng, face, origin, placement["length"], interior=interior, lava=lava,
                               positions=placement.get("door_positions"), width=placement.get("width"))


def _corridor2_commands(rng, face, origin, size, *, interior=True, lava=False, positions=None, width=None):
    commands = corridor_type2_structure_commands(face, origin, size, rng=rng, lava=lava,
                                                positions=positions, width=width)
    webs = corridor_type2_cobweb_commands(rng, face, origin, size, width=width)
    return commands + webs if interior else commands


def _cell_coord(cell: tuple[int, int]) -> str:
    return f"~{cell[0]} ~0 ~{cell[1]}"


MAX_LIBRARIES_PER_FLOOR = 3


def gui_room_limit(floors: int) -> int:
    """На малом числе этажей длинные цепочки коридоров трудно разместить."""
    requested = min(GUI_BASE_ROOM_LIMIT, max(30, 15 * floors))
    return _total_rooms(requested, floors)


def _total_rooms(rooms_count: int, floors: int) -> int:
    """На каждом этаже нужны спальня и библиотека, остальные торцы занимают склады."""
    ends = 2 * (floors - 1)
    other_rooms = MAZE_MIN_ROOMS - 3  # кроме спален, библиотек и складов
    return max(rooms_count, other_rooms + floors + max(ends, floors + 1))


ROOM_LABELS = translated_table(lambda: {
    kind: Text(name, kind.replace("_", " "))
    for kind, name in zip(MAZE_ROOM_TYPES, MAZE_ROOM_TYPES_TEXT.split(", "))
} | {
    MINOTAUR_YARD: Text("Лабиринт Минотавра", "Minotaur’s maze"),
    "pantry": Text("кладовая", "pantry"),
    COURTYARD_FUNCTION_NAME: Text("Двор с арками", "Arched courtyard"),
    COURTYARD2_FUNCTION_NAME: Text("Двор с проходами", "Courtyard with passages"),
    COURTYARD3_FUNCTION_NAME: Text("Двор с садом", "Garden courtyard"),
    COURTYARD4_FUNCTION_NAME: Text("Г-образный двор", "L-shaped courtyard"),
    COURTYARD5_FUNCTION_NAME: Text("Фонтан", "Fountain"),
    SHOOTING_RANGE: Text("Стрельбище", "Shooting range"),
    TRAINING_HALL: Text("Тренировочная", "Training room"),
    MAZE_YARD_FUNCTION_NAME: Text("Двор-лабиринт тип 1", "Courtyard maze 1"),
    MAZE_YARD2_FUNCTION_NAME: Text("Двор-лабиринт тип 2", "Courtyard maze 2"),
    MAZE_YARD3_FUNCTION_NAME: Text("Двор-лабиринт тип 3", "Courtyard maze 3"),
    MAZE_YARD4_FUNCTION_NAME: Text("Двор-лабиринт тип 4", "Courtyard maze 4"),
    MAZE_YARD5_FUNCTION_NAME: Text("Двор-лабиринт тип 5 «Заросший»", "Courtyard maze 5 “Overgrown”"),
})
ROOM_SIZES = {
    "bedroom": [(3, 3)],
    "kitchen": [(KITCHEN_WIDTH, KITCHEN_LENGTH)],
    "pantry": [(3, 3)],
    "armory": [(ARMORY_WIDTH, ARMORY_LENGTH)],
    "forge": [(9, 9)],
    "laboratory": [(5, 5)],
    "barracks": [(BARRACKS_WIDTH, length) for length in BARRACKS_LENGTHS],
}
for _kind, _sides in (
    ("library", LIBRARY_SIZES),
    ("warehouse", range(WAREHOUSE_MIN_SIZE, WAREHOUSE_MAX_SIZE + 1)),
    ("living_room", LIVING_ROOM_SIZES),
):
    ROOM_SIZES[_kind] = [(w, length) for w in _sides for length in _sides]

# В прямоугольный двор можно войти с любой стороны.
for _kind in MAZE_COURTYARD_TYPES:
    ROOM_SIZES[_kind] = sorted({tuple(sorted((w, length)))
                                for length, w, _ in courtyard_options(_kind)})

# Участники волн рейда доступны только в ручном плане.
RAIDER_LABELS = translated_table(lambda: {
    "pillager": tr("Разбойник", "Pillager"), "vindicator": tr("Поборник", "Vindicator"), "evoker": tr("Вызыватель", "Evoker"),
    "witch": tr("Ведьма", "Witch"), "ravager": tr("Разоритель", "Ravager"),
})
WIDE_MONSTERS = {"spider", "ravager", "hoglin", "zoglin"}
UNARMED_MONSTERS = WIDE_MONSTERS | {"magma_cube", "cave_spider", "blaze"}
RAIDER_WEAPONS = {"pillager": "crossbow", "vindicator": "iron_axe",
                  "evoker": "none", "witch": "none"}

# В старых планах «none» означало штатное поведение без оружия.
CASTER_ATTACKS = translated_table(lambda: {
    "witch": {"none": tr("Автоматически", "Automatic"), "harming": tr("Моментальный урон", "Instant Damage"),
              "poison": tr("Отравление", "Poison"), "slowness": tr("Замедление", "Slowness"), "weakness": tr("Слабость", "Weakness")},
    "evoker": {"none": tr("Автоматически", "Automatic"), "evoker_fangs": tr("Клыки", "Fangs"), "vex": tr("Призыв вредин", "Summon vexes")},
})
ATTACK_TAG = "minotaurus_attack_"

MONSTER_LABELS = translated_table(lambda: {
    "zombie": tr("Зомби", "Zombie"), "zombie_villager": tr("Зомби-житель", "Zombie villager"), "husk": tr("Кадавр", "Husk"), "drowned": tr("Утопленник", "Drowned"),
    "spider": tr("Паук", "Spider"), "cave_spider": tr("Пещерный паук", "Cave spider"), "skeleton": tr("Скелет", "Skeleton"), "stray": tr("Зимогор", "Stray"),
    "piglin_brute": tr("Брутальный пиглин", "Piglin Brute"), "magma_cube": tr("Магмовый куб", "Magma Cube"),
    "blaze": tr("Ифрит", "Blaze"), "hoglin": tr("Хоглин", "Hoglin"), "zoglin": tr("Зоглин", "Zoglin"),
    **RAIDER_LABELS,
})
SKELETON_TYPES = {"skeleton", "stray"}
SUN_SENSITIVE_MONSTERS = SKELETON_TYPES | {"drowned"}
MONSTER_WEAPONS = translated_table(lambda: {
    f"{material}_{weapon}": f"{label} {name}"
    for material, label in (("wooden", tr("Деревянный", "Wooden")), ("golden", tr("Золотой", "Golden")),
                            ("stone", tr("Каменный", "Stone")), ("copper", tr("Медный", "Copper")),
                            ("iron", tr("Железный", "Iron")), ("diamond", tr("Алмазный", "Diamond")))
    for weapon, name in (("sword", tr("меч", "sword")), ("axe", tr("топор", "axe")))
})
MONSTER_ARMOR = {items[0].removesuffix("_helmet"): items for items in ARMOR_SETS}
ARMOR_LABELS = translated_table(lambda: {"leather": tr("Кожаная", "Leather"), "golden": tr("Золотая", "Golden"), "chainmail": tr("Кольчужная", "Chainmail"),
                "iron": tr("Железная", "Iron"), "diamond": tr("Алмазная", "Diamond")})


ARMOR_SLOTS = translated_table(lambda: {
    "head": tr("Шлем", "Helmet"), "chest": tr("Нагрудник", "Chestplate"),
    "legs": tr("Поножи", "Leggings"), "feet": tr("Ботинки", "Boots"),
})


def _armor_material_label(key, slot):
    label = ARMOR_LABELS[key]
    if localization.ENGLISH:
        return label
    suffix = "ые" if slot in ("feet", "legs") else "ой" if key == "golden" else "ый"
    return label[:-2] + suffix


def _valid_armor(value, options):
    if isinstance(value, str):
        return value in options
    return (isinstance(value, list) and len(value) == len(ARMOR_SLOTS)
            and all(isinstance(part, str) and (part in options or (i > 0 and part == "none"))
                    for i, part in enumerate(value)))


def _gear_options(mob, courtyard):
    if mob in UNARMED_MONSTERS:
        return {}, {}
    weapons = {"random": tr("Случайное", "Random"), "none": tr("Без оружия", "Unarmed"), **MONSTER_WEAPONS}
    if mob in SKELETON_TYPES:
        weapons["bow"] = tr("Лук", "Bow")
    elif mob == "pillager":
        weapons = {"crossbow": tr("Арбалет", "Crossbow"), "none": tr("Без оружия", "Unarmed")}
    elif mob == "vindicator":
        weapons = {"iron_axe": MONSTER_WEAPONS["iron_axe"], "none": tr("Без оружия", "Unarmed"), **MONSTER_WEAPONS}
    elif mob in CASTER_ATTACKS:
        weapons = CASTER_ATTACKS[mob]
    armor = {"random": tr("Случайная", "Random"), **ARMOR_LABELS}
    if not (courtyard and mob in SUN_SENSITIVE_MONSTERS):
        armor["none"] = tr("Без брони", "No armor")
    return weapons, armor


def _attack_choices(mob, value):
    """Единый порядок для метки монстра и функции обработки его атак."""
    if value in ("random", "none"):
        return ()
    values = value if isinstance(value, list) else [value]
    options = CASTER_ATTACKS[mob]
    if (not values or any(not isinstance(key, str) or key == "none" or key not in options
                          for key in values) or len(set(values)) != len(values)):
        raise ValueError(tr("Недопустимый набор атак для монстра «{0}»", "Invalid attack selection for mob “{0}”").format(MONSTER_LABELS[mob]))
    return tuple(key for key in options if key in values)


TRAITS = translated_table(lambda: {
    "auto": tr("Автоматически", "Automatic"), "normal": tr("Обычный", "Normal"), "guard": tr("Страж", "Guard"),
    "aggressive": tr("Агрессивный", "Aggressive"), "lazy": tr("Ленивый", "Lazy"), "keen": tr("Зоркий", "Keen-eyed"),
    "short_sighted": tr("Подслеповатый", "Short-sighted"), "swift": tr("Стремительный", "Swift"),
    "slow": tr("Неповоротливый", "Slow"), "steady": tr("Стойкий", "Steadfast"), "stationary": tr("Неподвижный", "Stationary"),
})
TRAIT_TAG = "minotaurus_trait_"
TRAIT_RANGE = {"aggressive": 48, "lazy": 8, "keen": 48, "short_sighted": 8}
TRAIT_SPEED = {"aggressive": 0.3, "lazy": -0.4, "swift": 0.4, "slow": -0.4}


def _default_trait(kind, mob):
    if kind in ("forge", "warehouse", "armory"):
        return "guard"
    if kind.startswith("corridor_type"):
        return "lazy"
    return "keen" if mob == "skeleton" else "normal"


MonsterList = list[tuple[str, int] | tuple[str, int, str | list[str], str]
                   | tuple[str, int, str | list[str], str, str]]
RoomSize = tuple[int, int] | None
# Без четвёртого поля или при пустом списке монстров подбираем по типу помещения.
RoomPlan = list[list[tuple[str, RoomSize, int] | tuple[str, RoomSize, int, MonsterList]]]


def _plan_row(row):
    kind, size, count, *extra = row
    if extra:
        if len(extra) != 1 or not isinstance(extra[0], list):
            raise ValueError(tr("Неверный список монстров", "Invalid mob list"))
        monsters = []
        for mob, amount, *gear in extra[0]:
            if mob not in MONSTER_LABELS or type(amount) is not int or amount < 1:
                raise ValueError(tr("Укажите тип монстра и положительное количество", "Select a mob type and a positive count"))
            monsters.append((mob, amount, *gear))
            if len(gear) == 3:
                trait = gear.pop()
                if not isinstance(trait, str) or trait not in TRAITS:
                    raise ValueError(tr("Неизвестный характер монстра", "Unknown mob trait"))
                if mob in UNARMED_MONSTERS and gear == ["random", "random"]:
                    continue
            if gear:
                weapons, armor = _gear_options(mob, kind in MAZE_COURTYARD_TYPES)
                if mob in CASTER_ATTACKS and isinstance(gear[0], list):
                    _attack_choices(mob, gear[0])
                    valid = True
                else:
                    valid = isinstance(gear[0], str) and gear[0] in weapons
                if len(gear) != 2 or not valid or not _valid_armor(gear[1], armor):
                    raise ValueError(tr("Недопустимое оружие или броня для монстра «{0}»", "Invalid weapon or armor for “{0}”").format(MONSTER_LABELS[mob]))
        extra = [monsters]
    if kind == MINOTAUR_YARD and size and tuple(size) == (33, 33):
        size = (MINOTAUR_SIZE, MINOTAUR_SIZE)
    return (kind, tuple(size) if size is not None else None, count, *extra)


def _assign_monsters(rooms, rows):
    # Поиск расходует размеры в порядке размещения комнат каждого типа.
    by_kind = defaultdict(list)
    for kind, _, count, *extra in rows:
        monsters = extra[0] if extra else None
        by_kind[kind].extend([monsters or None] * count)
    indices = Counter()
    for room in rooms:
        kind = room["type"]
        if kind in by_kind:
            room["monsters"] = by_kind[kind][indices[kind]]
            indices[kind] += 1


def plan_count(plan: RoomPlan) -> int:
    if not isinstance(plan, list) or not 1 <= len(plan) <= GUI_MAX_FLOORS:
        raise ValueError(tr("Допустимо от 1 до {0} этажей", "Choose 1 to {0} floors").format(GUI_MAX_FLOORS))
    total = 0
    for level, rows in enumerate(plan, 1):
        counts = dict.fromkeys(ROOM_LABELS, 0)
        for kind, size, count, *_ in map(_plan_row, rows):
            if kind not in counts or (size is not None and tuple(size) not in ROOM_SIZES[kind]):
                raise ValueError(tr("Этаж {0} — неверный тип или размер комнаты", "Floor {0}: invalid room type or size").format(level))
            if type(count) is not int or count < 1:
                raise ValueError(tr("Этаж {0} — укажите положительное число комнат", "Floor {0}: choose a positive room count").format(level))
            counts[kind] += count
        if counts["library"] > MAX_LIBRARIES_PER_FLOOR:
            raise ValueError(tr("Этаж {0} — максимум библиотек — {1}", "Floor {0}: at most {1} libraries").format(level, MAX_LIBRARIES_PER_FLOOR))
        if sum(counts[k] for k in MAZE_COURTYARD_TYPES) > gui_room_limit(1):
            raise ValueError(tr("Этаж {0} — максимум {1} дворов", "Floor {0}: at most {1} courtyards").format(level, gui_room_limit(1)))
        if counts["pantry"] > counts["kitchen"]:
            raise ValueError(tr("Этаж {0} — для каждой кладовой нужна отдельная кухня на этом этаже", "Floor {0}: each pantry needs a separate kitchen on the same floor").format(level))
        room_count = sum(counts[k] for k in MAZE_ROOM_TYPES) + counts["pantry"]
        if room_count > gui_room_limit(1):
            raise ValueError(tr("Этаж {0} — максимум {1} комнат", "Floor {0}: at most {1} rooms").format(level, gui_room_limit(1)))
        total += room_count
    limit = gui_room_limit(len(plan))
    if total > limit:
        raise ValueError(tr("Для такого числа этажей максимум комнат — {0}", "This floor count allows up to {0} rooms").format(limit))
    return total


def _final_yards(plan):
    # Сохраняем состав стражи при переносе двора из старого ручного плана.
    rows = [[_plan_row(row) for row in floor] for floor in plan]
    result = [[row for row in floor if row[0] != MINOTAUR_YARD] for floor in rows]
    result[-1].extend(row for floor in rows for row in floor if row[0] == MINOTAUR_YARD)
    return result


def planned_floors(plan: RoomPlan, rng: random.Random) -> list[FloorRooms]:
    total = plan_count(plan)
    plan = _final_yards(plan)
    yards, bridges = _floor_connections(total, len(plan), rng)
    if any(kind in MAZE_COURTYARD_TYPES for rows in plan for kind, *_ in rows):
        yards = [[] for _ in plan]
    result = []
    for i, rows in enumerate(plan):
        sizes = {}
        rooms = []
        pantries = 0
        for kind, size, count, *_ in rows:
            if kind == "pantry":
                pantries += count
                continue
            target = yards[i] if kind in MAZE_COURTYARD_TYPES else rooms
            target.extend([kind] * count)
            sizes.setdefault(kind, []).extend([tuple(size) if size else None] * count)
        # Лестницы нужны независимо от того, заняты ли торцы коридоров.
        ends = [kind for kind in ("library", "warehouse") if kind in sizes]
        entrance = ends.pop(0) if i and ends else None
        exit_room = ends.pop(0) if i < len(plan) - 1 and ends else None
        if entrance and exit_room:
            entrance, exit_room = rng.sample((entrance, exit_room), 2)
        for end in (entrance, exit_room):
            if end:
                rooms.remove(end)
        stair_count = int(i > 0) + int(i < len(plan) - 1)
        rooms.extend([STAIRCASE_FUNCTION_NAME] * stair_count)
        result.append(FloorRooms(tuple(rooms), entrance, exit_room, tuple(yards[i]),
                                 bridges[i], sizes, level=i, treasury=i == len(plan) - 1, pantries=pantries))
    return result


def _floor_connections(rooms_count, floors, rng):
    yards = [[] for _ in range(floors)]
    for kind in MAZE_COURTYARD_TYPES:
        level = floors - 1 if kind == MINOTAUR_YARD or floors == 1 else rng.randrange(floors)
        yards[level].append(kind)
    # Учитываем только запрошенные комнаты, без обязательных торцов сверх --rooms.
    extra = max(0, rooms_count - MAZE_MIN_ROOMS) // 4
    repeatable = tuple(k for k in MAZE_COURTYARD_TYPES if k != MINOTAUR_YARD)
    for _ in range(extra):
        yards[rng.randrange(floors)].append(rng.choice(repeatable))
    bridges = [0] + [1] * (floors - 1)
    if floors > 1:
        for i in range(extra):
            bridges[1 + i % (floors - 1)] += 1
    return yards, bridges


def _floor_rooms(rooms_count: int, floors: int, rng: random.Random) -> list[FloorRooms]:
    """Распределяет комнаты многоэтажного лабиринта с учётом всех торцов."""
    total = _total_rooms(rooms_count, floors)
    ends = 2 * (floors - 1)
    branches = list(EXTRA_ROOM_TYPES)
    if floors > 1:
        branches.remove("library")
    if floors > 2:
        branches.remove("warehouse")
    while len(branches) + ends + floors < total:
        branches.append(rng.choice(EXTRA_ROOM_TYPES))
    rng.shuffle(branches)
    yards, bridges = _floor_connections(rooms_count, floors, rng)
    per_floor, remainder = divmod(total, floors)
    result = []
    for level in range(floors):
        exit_room = "library" if level < floors - 1 else None
        entrance_room = "library" if level > 0 else None
        if entrance_room and exit_room:
            entrance_room, exit_room = rng.sample(("library", "warehouse"), 2)
        stair_count = int(level > 0) + int(level < floors - 1)
        count = per_floor + int(level < remainder) - stair_count - 1
        rooms = ["bedroom"]
        libraries = int(floors > 1)
        for _ in range(count):
            kind = branches.pop()
            if kind == "library":
                if libraries >= MAX_LIBRARIES_PER_FLOOR:
                    kind = "warehouse"
                else:
                    libraries += 1
            rooms.append(kind)
        rooms.extend([STAIRCASE_FUNCTION_NAME] * stair_count)
        result.append(FloorRooms(
            tuple(rooms), entrance_room, exit_room, tuple(yards[level]), bridges[level], level=level,
            treasury=level == floors - 1
        ))
    return result


def _vertical_bounds(room: dict) -> tuple[int, int]:
    """Включая подпол, потолок и оба конца лестницы."""
    y = room.get("y", 0)
    kind = room["type"]
    if kind == STAIRCASE3_FUNCTION_NAME:
        other = y + room["rise"]
        return min(y, other) - (1 if room.get("roof_exit") else 2), max(y, other) + 4
    if kind == "treasury":
        return y - 3, y + 8
    if kind in SPIRAL_STAIRCASE_TYPES:
        top = STAIRCASE_TOP
    elif kind in ("living_room", "kitchen", "forge", "barracks", *MAZE_COURTYARD_TYPES):
        top = 5
    elif kind == "armory":
        top = ARMORY_HEIGHT
    else:
        top = 4
    return y - 2, y + top


def _can_shift_branch(candidate: dict, others: list[dict], *, dungeon=False) -> bool:
    bottom, top = _vertical_bounds(candidate)
    for room in others:
        low, high = _vertical_bounds(room)
        if not dungeon and room["type"] in MAZE_COURTYARD_TYPES:
            high = room.get("y", 0) + COURTYARD_CLEAR_TOP + 1
        # Каменные потолок и подпол могут совпадать.
        if top <= low or high <= bottom:
            continue
        # На своём этаже стыки стен и дверей уже проверены планировщиком.
        # При сдвиге к другому этажу нельзя врезаться даже в его пороги.
        if (room.get("floor_y", room.get("y", 0)) != candidate["floor_y"]
                and candidate["footprint"] & room["footprint"]):
            return False
        if (candidate["interior"] & room["footprint"]
                or candidate["footprint"] & room["interior"]
                or candidate["protected"] & room["footprint"]
                or candidate["footprint"] & room["protected"]):
            return False
    return True


def _add_short_stairs(placements: list[dict], rng: random.Random, *, dungeon=False) -> None:
    """Проверяем перепады после совмещения этажей, когда известны соседние объёмы."""
    for i, branch in enumerate(placements):
        if not branch.get("short_branch"):
            continue
        # Ветка и её единственная комната фиксируются подряд.
        room = placements[i + 1]
        if room["type"] == SHOOTING_RANGE:
            continue  # Двор остаётся на уровне этажа.
        if room["type"] == "kitchen" and len(room["doors"]) > 1:
            continue  # Кухня и кладовая должны оставаться на одном уровне.
        assert room["doors"][0]["cell"] == branch["doors"][1]["cell"]
        y = branch.get("y", 0)
        stairs = _room_geometry(
            STAIRCASE3_FUNCTION_NAME, branch["face"], branch["origin"], branch["length"]
        )
        stairs["y"] = stairs["floor_y"] = y
        for door in stairs["doors"]:
            door["used"] = True
        others = placements[:i] + placements[i+2:]
        for rise in rng.sample((2, -2), 2):
            stairs["rise"] = rise
            shifted = dict(room, y=y + rise, floor_y=y)
            if (_can_shift_branch(stairs, others, dungeon=dungeon)
                    and _can_shift_branch(shifted, others, dungeon=dungeon)):
                placements[i:i+2] = [stairs, shifted]
                break


class FloorPlanningError(RuntimeError):
    """Поиск исчерпал проходы без подходящего набора этажей."""


# None — нет выхода на крышу, строка — проблема с люками,
# [] — этажи не стыкуются, непустой список — номера пустых этажей.
RetryPlanning = Callable[[list[int] | str | None, int], bool]
StageReporter = Callable[[int | None, str], None]


def _ignore_stage(percent, description):
    pass


@dataclass(frozen=True)
class BuildStage:
    percent: int | None
    description: str



def _passes_per_floor(floors: int) -> int:
    return max(128, 1000 // floors)


def _search_floor_plans(distribution, transitions, rooms_count, face, rng, color, progress, retry,
                        stage=_ignore_stage, *, require_short=True, dungeon=False):
    floors = len(distribution)
    attempts = _passes_per_floor(floors)
    candidates = [[] for _ in distribution]
    pending = list(range(floors))
    completed = 0
    while True:
        target = completed + len(pending) * attempts

        def report(done, _total):
            if progress is not None:
                progress(completed + done, target)

        for level in pending:
            options = _floor_candidates(
                rooms_count, face, rng, attempts=attempts, flag_color=color,
                progress=report, floor_types=distribution[level],
            )
            if candidates[level]:
                candidates[level].extend(options)
                candidates[level].sort(key=_maze_square_score)
            else:
                candidates[level] = options
            completed += attempts
        try:
            if dungeon:
                return _stack_floors(candidates[::-1], transitions[::-1], stage,
                                     require_short=require_short, dungeon=True)[::-1]
            if not require_short:
                return _stack_floors(candidates, transitions, stage, require_short=False)
            return _stack_floors(candidates, transitions, stage)
        except FloorPlanningError:
            # При несовместимости этажей сохраняем все варианты и добавляем
            # новые. Если планов нет, достаточно пересчитать пустые этажи.
            missing = [i for i, options in enumerate(candidates) if not options]
            pending = missing or list(range(floors))
            if retry is None or not retry([i + 1 for i in missing], len(pending) * attempts):
                raise


def distribute_trapdoors(rooms, *, dungeon=False):
    """Обеспечиваем люком каждую сторону двора. Возвращаем стороны без доступного люка."""
    if not any(r.get("type") == MAZE_YARD5_FUNCTION_NAME for r in rooms):
        return []
    graph = defaultdict(list)
    supplies = defaultdict(list)
    treasuries = {}
    gates = []
    for room in rooms:
        level = room["floor_y"] // FLOOR_HEIGHT
        kind = room["type"]
        doors = [(level, frozenset(_door_cells(d))) for d in room["doors"] if d["used"]]
        if not doors:
            continue
        if kind == MAZE_YARD5_FUNCTION_NAME:
            if len(doors) != 2:
                continue
            if _maze_reversed(room):
                doors.reverse()
            gates.extend((level + 1, side, door)
                         for side, door in zip(("до", "после"), doors))
            continue
        if kind in SPIRAL_STAIRCASE_TYPES:
            # После стыковки шахта хранится только на нижнем этаже.
            opening = doors[0][1]
            if kind == STAIRCASE2_FUNCTION_NAME:
                x, z = room["origin"]
                fx, fz, rx, rz = FACE_VECTORS[room["face"]]
                opening = frozenset((x + f*fx - rx, z + f*fz - rz) for f in (2, 3))
            doors.append((level + 1, opening))
        for door in doors[1:]:
            graph[doors[0]].append(door)
            graph[door].append(doors[0])
        if kind == "warehouse":
            supplies[doors[0]].append(room["warehouse"]["chests"])
        elif kind == "treasury":
            # Сокровищница завершает маршрут. Берём одну половину каждого двойного сундука.
            treasuries[doors[0]] = room["treasury"]["chests"][::2]

    def supply_chests(gate, returning):
        level = gate[0]
        # До двора ищем в сторону входа, после него — к сокровищнице.
        # В подземелье путь от входа идёт сверху вниз.
        step = 1 if returning != dungeon else -1
        seen = {gate}
        queue = [gate]
        for door in queue:
            for neighbor in graph[door]:
                if (neighbor[0] - level) * step >= 0 and neighbor not in seen:
                    seen.add(neighbor)
                    queue.append(neighbor)
        found = [chests for door in queue if door[0] == level for chests in supplies.get(door, ())]
        if found:
            return found
        for door in queue:
            if door in supplies:
                return supplies[door][:1]
        if returning:
            for door in queue:
                if door in treasuries:
                    return [treasuries[door]]
        return []

    # Сначала резервируем люки для пути вперёд. На обратном пути при
    # отсутствии местного склада ищем ближайший за межэтажной лестницей.
    reserved = set()
    missing = []
    for level, side, gate in sorted(gates, key=lambda g: g[1] == "после"):
        stores = supply_chests(gate, side == "после")
        free = [chest for store in stores for chest in store if id(chest) not in reserved]
        if not free:
            missing.append((level, side))
            continue
        chest = next((c for c in free if ("oak_trapdoor", 1) in c["items"]), None)
        if chest is None:
            chest = free[0]
            if "slots" in chest:
                # Последний слот закреплён за зачарованной книгой.
                slots = chest["slots"]
                slot = next(i for i in range(27) if i not in slots and i != chest.get("guide_slot"))
                slots.insert(-1, slot)
            chest["items"].append(("oak_trapdoor", 1))
        reserved.add(id(chest))
    return sorted(missing, key=lambda pair: pair[0])


def _auto_yard_keys(room_count):
    extra = max(0, room_count - MAZE_MIN_ROOMS) // 4
    return [f"yard:{kind}" for kind in MAZE_COURTYARD_TYPES] + [f"yard:{i}" for i in range(extra)]


def _passage_count(kind):
    if kind in MAZE_COURTYARD_TYPES:
        return 4
    if kind == "living_room":
        return 2
    return 1


_CORRIDOR_NAMES = translated_table(lambda: {
    **{kind: Text("Мост {0}", "Bridge {0}").format(i) for i, kind in enumerate(MAZE_BRIDGE_TYPES, 1)},
    CORRIDOR_FUNCTION_NAME: Text("Прямой коридор", "Straight corridor"),
    CORRIDOR2_FUNCTION_NAME: Text("Перекрёсток", "Junction"),
    CORRIDOR3_FUNCTION_NAME: Text("Коридор с боковыми проходами", "Corridor with side openings"),
    CORRIDOR4_FUNCTION_NAME: Text("Коридор с двойной дверью", "Double-door corridor"),
    CORRIDOR5_FUNCTION_NAME: Text("Г-образный коридор", "L-shaped corridor"),
})


def _corridor_sizes(kind):
    if kind in MAZE_BRIDGE_TYPES:
        return [(BRIDGE_WIDTHS[kind], n) for n in range(BRIDGE_MIN_LENGTH, BRIDGE_MAX_LENGTH + 1)]
    if kind == CORRIDOR2_FUNCTION_NAME:
        return PLAN_JUNCTION_SIZES
    if kind == CORRIDOR4_FUNCTION_NAME:
        return [(CORRIDOR4_WIDTH, n) for n in (4, *CORRIDOR4_LENGTHS)]
    if kind == CORRIDOR5_FUNCTION_NAME:
        # Preserve the original two-number representation for equal arms.
        return [(w, a) if a == b else (w, a, b)
                for w, a, b in product(CORRIDOR5_WIDTHS, PLAN_BEND_LENGTHS, PLAN_BEND_LENGTHS)
                if min(a, b) > w]
    return [(3, n) for n in range(CORRIDOR_MIN_LENGTH, CORRIDOR_MAX_LENGTH+1)]


def _corridor_center(room):
    x, z, u, v = _maze_bounds([room])
    return (x+u)//2, (z+v)//2


def _corridor_spec(room):
    """Keep only local dimensions and openings. Never save generated blocks."""
    kind, face = room["type"], room["face"]
    width = room.get("width") or (5 if kind == CORRIDOR4_FUNCTION_NAME else 3)
    sides = []
    if kind == CORRIDOR3_FUNCTION_NAME:
        x, z = room["doors"][0]["cell"]
        dx, dz = DIR_VECTORS[face]
        for door in room["doors"][2:]:
            u, v = door["cell"]
            side = "left" if door["dir"] == LEFT_DIRECTIONS[face] else "right"
            sides.append([side, (u-x)*dx + (v-z)*dz])
    size = [width, room["length"]]
    if "second_length" in room:
        size.append(room["second_length"])
    return dict(type=kind, size=size, face=face,
                position=list(_corridor_center(room)), sides=sides,
                side=room.get("turn_side") or room.get("door_side") or "right",
                **({"positions": list(room["door_positions"])} if "door_positions" in room else {}),
                enabled=[i for i, d in enumerate(room["doors"]) if d["used"]])


def _fixed_corridor(spec, level, key):
    if not isinstance(spec, dict):
        raise ValueError(tr("Неверные параметры коридора.", "Invalid corridor settings."))
    kind, size, face = (spec.get(k) for k in ("type", "size", "face"))
    point, side = spec.get("position"), spec.get("side", "right")
    sides, enabled = spec.get("sides", []), spec.get("enabled")
    if (not isinstance(kind, str) or kind not in _CORRIDOR_NAMES or face not in DIR_ORDER
            or not isinstance(size, (tuple, list)) or any(type(n) is not int for n in size)
            or tuple(size) not in _corridor_sizes(kind) or side not in ("left", "right")
            or not isinstance(point, (tuple, list)) or len(point) != 2
            or any(type(n) is not int or abs(n) > 512 for n in point)
            or not isinstance(spec.get("automatic", False), bool)
            or not isinstance(sides, list) or bool(sides) != (kind == CORRIDOR3_FUNCTION_NAME)):
        raise ValueError(tr("Этаж {0}. Проверьте тип, размер и координаты коридора (±512).",
                            "Floor {0}. Check the corridor type, size and coordinates (±512).").format(level+1))
    width, length = size[:2]
    positions = spec.get("positions")
    if "positions" in spec and (kind != CORRIDOR2_FUNCTION_NAME or not isinstance(positions, list)
                                or len(positions) != 4 or any(type(n) is not int or not 2 <= n < size[i//2]
                                                            for i, n in enumerate(positions))):
        raise ValueError(tr("Оставьте проёмы перекрёстка хотя бы в двух блоках от углов.",
                            "Keep junction openings at least two blocks from corners."))
    room = _room_geometry(kind, face, (0, 0), length, width, door_side=side, turn_side=side,
                          second_length=size[2] if len(size) == 3 else None, positions=positions)
    if sides:
        room["doors"] = room["doors"][:2]
        for entry in sides:
            if (not isinstance(entry, list) or len(entry) != 2 or entry[0] not in ("left", "right")
                    or type(entry[1]) is not int or not 2 <= entry[1] < length or sides.count(entry) > 1):
                raise ValueError(tr("Боковые проходы должны быть разными и отстоять от торцов хотя бы на 2 блока.",
                                    "Side openings must be distinct and at least 2 blocks from either end."))
            direction = (LEFT_DIRECTIONS if entry[0] == "left" else RIGHT_DIRECTIONS)[face]
            _add_side_opening(room, _advance(room["doors"][0]["cell"], face, entry[1]), direction)
    if (not isinstance(enabled, list) or not enabled
            or any(type(i) is not int or not 0 <= i < len(room["doors"]) for i in enabled)
            or len(set(enabled)) != len(enabled)):
        raise ValueError(tr("Оставьте хотя бы один проход в коридоре.", "Keep at least one corridor opening."))
    if kind in MAZE_BRIDGE_TYPES and len(enabled) != 2:
        raise ValueError(tr("У моста должны быть открыты оба прохода.", "Both ends of a bridge must be open."))
    x, z = _corridor_center(room)
    room, = _transform_placements([room], face, face, (point[0]-x, point[1]-z))
    for i, door in enumerate(room["doors"]):
        door["used"] = False
        if i not in enabled:
            door["disabled"] = True
    room.update(design_key=(level, key), anchor=tuple(point), fixed=True)
    return room


class DesignedPlan(list):
    """Room rows with optional X/Z anchors and orientations for each floor's objects."""

    def __init__(self, floors, positions, auto_yards=None, treasury=True, facings=None, stair_keys=None,
                 passages=None, saved_positions=None, room_seeds=None, object_moves=None, corridors=None,
                 yard_axes=None, optimized_routes=None):
        super().__init__(floors)
        plan_count(self)
        if not isinstance(treasury, bool):
            raise ValueError(tr("Неверная настройка сокровищницы", "Invalid treasury setting"))
        self.treasury = treasury
        self.preview_floor = 0
        self.cameras = [None for _ in self]
        # Inactive manual placements are editor state. Only positions affect generation.
        self.saved_positions = [{} for _ in self] if saved_positions is None else saved_positions
        if any(not isinstance(data, list) or len(data) != len(self) for data in (positions, self.saved_positions)):
            raise ValueError(tr("Неверные позиции этажей", "Invalid floor positions"))
        self.facings = [{} for _ in self] if facings is None else facings
        if not isinstance(self.facings, list) or len(self.facings) != len(self):
            raise ValueError(tr("Неверные направления комнат", "Invalid room orientations"))
        yard_keys = set(_auto_yard_keys(gui_room_limit(GUI_MAX_FLOORS)))
        # None follows the default distribution. An empty selection means no courtyards.
        if auto_yards is not None and (not isinstance(auto_yards, list)
                                       or any(not isinstance(k, str) or k not in yard_keys for k in auto_yards)):
            raise ValueError(tr("Неверный список дворов", "Invalid courtyard selection"))
        self.auto_yards = auto_yards
        # Door indices turn with the template. For two-door mazes the first
        # selected index is the entrance, so old sorted lists keep their direction.
        self.passages = [{} for _ in self] if passages is None else passages
        if not isinstance(self.passages, list) or len(self.passages) != len(self):
            raise ValueError(tr("Неверные настройки проходов", "Invalid passage settings"))
        self.yard_axes = [{} for _ in self] if yard_axes is None else yard_axes
        if not isinstance(self.yard_axes, list) or len(self.yard_axes) != len(self):
            raise ValueError(tr("Неверные направления дворов", "Invalid courtyard axes"))
        self.room_seeds = [{} for _ in self] if room_seeds is None else room_seeds
        if not isinstance(self.room_seeds, list) or len(self.room_seeds) != len(self):
            raise ValueError(tr("Неверные сиды комнат", "Invalid room seeds"))
        self.object_moves = [{} for _ in self] if object_moves is None else object_moves
        if not isinstance(self.object_moves, list) or len(self.object_moves) != len(self):
            raise ValueError(tr("Неверные позиции объектов", "Invalid object positions"))
        for floor in self.object_moves:
            if not isinstance(floor, dict):
                raise ValueError(tr("Неверные позиции объектов", "Invalid object positions"))
            for key, moves in floor.items():
                if not isinstance(key, str) or not isinstance(moves, dict):
                    raise ValueError(tr("Неверные позиции объектов", "Invalid object positions"))
                for name, point in moves.items():
                    if (not isinstance(name, str) or not re.fullmatch(r"\w+:(?:(?:chest|stand):\d+|mob:\d+:\w+:\d+)", name)
                            or not isinstance(point, (list, tuple))
                            or not (len(point) == 2 or (len(point) == 3 and ":mob:" in name
                                                       and type(point[2]) is int and point[2] in range(4)))
                            or any(type(n) is not int and not (":mob:" in name and type(n) is float
                                                             and (2*n).is_integer()) for n in point)):
                        raise ValueError(tr("Неверные позиции объектов", "Invalid object positions"))
        # Each pair of adjacent floors shares its shafts. Keep stable keys so
        # deleting one staircase doesn't change another's seeded position.
        self.stair_keys = [["stairs"] for _ in self[1:]] if stair_keys is None else stair_keys
        if (not isinstance(self.stair_keys, list) or len(self.stair_keys) != len(self)-1
                or any(not isinstance(keys, list) or not keys
                       or any(not isinstance(k, str) or not re.fullmatch(r"stairs(?::[1-9][0-9]*)?", k) for k in keys)
                       or len(set(keys)) != len(keys) for keys in self.stair_keys)):
            raise ValueError(tr("Неверный список лестниц", "Invalid staircase list"))
        for level, pins in enumerate(positions):
            entries = [row[0] for row in self[level] for _ in range(row[2])]
            keys = {str(i) for i in range(len(entries))}
            axes = self.yard_axes[level]
            if (not isinstance(axes, dict) or not keys.issuperset(axes)
                    or any(entries[int(key)] not in (COURTYARD_FUNCTION_NAME, COURTYARD2_FUNCTION_NAME)
                           or axis not in ("width", "length") for key, axis in axes.items())):
                raise ValueError(tr("Неверные направления дворов", "Invalid courtyard axes"))
            seeds = self.room_seeds[level]
            if (not isinstance(seeds, dict) or not (keys | yard_keys).issuperset(seeds)
                    or any(type(value) is not int for value in seeds.values())):
                raise ValueError(tr("Неверные сиды комнат", "Invalid room seeds"))
            settings = self.passages[level]
            if not isinstance(settings, dict) or not (keys | yard_keys).issuperset(settings):
                raise ValueError(tr("Неверные настройки проходов", "Invalid passage settings"))
            for key, enabled in settings.items():
                kind = entries[int(key)] if key.isdigit() else key.removeprefix("yard:")
                count = 4 if kind.isdigit() else _passage_count(kind)
                if (not isinstance(enabled, list) or not enabled
                        or any(type(i) is not int or not 0 <= i < count for i in enabled)
                        or len(set(enabled)) != len(enabled)):
                    raise ValueError(tr("Оставьте хотя бы один доступный проход.",
                                        "Keep at least one available passage open."))
            if level + 1 < len(self):
                keys.update(self.stair_keys[level])
            else:
                keys.add("exit")
            if level == 0:
                keys.add("entrance")
            keys.update(yard_keys)
            directions = self.facings[level]
            if (not isinstance(directions, dict) or not keys.issuperset(directions)
                    or any(face not in DIR_ORDER for face in directions.values())):
                raise ValueError(tr("Неверный поворот комнаты", "Invalid room rotation"))
            saved = self.saved_positions[level]
            if any(not isinstance(data, dict) or not keys.issuperset(data) for data in (pins, saved)):
                raise ValueError(tr("Неизвестный объект на плане", "Unknown object on plan"))
            for entry in saved.values():
                if (not isinstance(entry, (tuple, list)) or len(entry) != 2 or
                        entry[1] is not None and entry[1] not in DIR_ORDER):
                    raise ValueError(tr("Неверная сохранённая позиция", "Invalid saved position"))
            for point in [*pins.values(), *(entry[0] for entry in saved.values())]:
                if (not isinstance(point, (list, tuple)) or len(point) != 2 or
                        not all(type(v) is int and abs(v) <= 512 for v in point)):
                    raise ValueError(tr("Координаты должны быть в пределах ±512", "Coordinates must be within ±512"))
        self.corridors = [{} for _ in self] if corridors is None else corridors
        if not isinstance(self.corridors, list) or len(self.corridors) != len(self):
            raise ValueError(tr("Неверный список коридоров.", "Invalid corridor list."))
        for level, items in enumerate(self.corridors):
            if not isinstance(items, dict) or any(not isinstance(k, str) or not re.fullmatch(
                    r"corridor:[1-9][0-9]*", k) for k in items):
                raise ValueError(tr("Неверный список коридоров.", "Invalid corridor list."))
            for key, spec in items.items():
                _fixed_corridor(spec, level, key)
        self.positions = positions
        self.optimized_routes = [None for _ in self] if optimized_routes is None else optimized_routes
        if (not isinstance(self.optimized_routes, list) or len(self.optimized_routes) != len(self)
                or any(r is not None and not _valid_route(r) for r in self.optimized_routes)):
            raise ValueError(tr("Неверные параметры оптимизации коридоров.", "Invalid corridor optimization settings."))


def _plan_payload(plan):
    if isinstance(plan, DesignedPlan):
        return dict(floors=list(plan), positions=plan.positions, auto_yards=plan.auto_yards,
                    treasury=plan.treasury, facings=plan.facings, stair_keys=plan.stair_keys,
                    passages=plan.passages, room_seeds=plan.room_seeds, object_moves=plan.object_moves,
                    corridors=plan.corridors, yard_axes=plan.yard_axes,
                    **({"optimized_routes": plan.optimized_routes} if any(plan.optimized_routes) else {}))
    return plan


def _design_dimensions(kind, size, rng, room_seed=None, yard_axis=None):
    face = rng.choice(DIR_ORDER)
    side = None
    if kind in MAZE_COURTYARD_TYPES:
        options = [option for option in courtyard_options(kind)
                   if not size or tuple(sorted(option[:2])) == size]
        length, width, side = rng.choice(options)
        if room_seed is not None:
            # The size menu combines both orientations of rectangular courtyards.
            if size:
                options = [option for option in options if option[:2] == (length, width)]
            length, width, side = random.Random(room_seed).choice(options)
        # The menu merges both orientations. Preserve the long side chosen
        # in the editor without changing the seeded door or old saved plans.
        if size and yard_axis:
            length, width = size if yard_axis == "width" else size[::-1]
    elif kind in ROOM_SIZES:
        width, length = size or rng.choice(ROOM_SIZES[kind])
        if size is None and room_seed is not None:
            width, length = random.Random(room_seed).choice(ROOM_SIZES[kind])
    else:
        width = length = None
    return face, length, width, side


def _maze_reversed(room):
    return room.get("maze_entry", 0) > room.get("maze_exit", 1)


def _yard_openings(room):
    points = [_object_point(room, door["cell"], local=True)
              for door in room["doors"] if not door.get("disabled")]
    if _maze_reversed(room):
        points.reverse()
    return points


def _extra_yard_doors(room):
    """Keep the original doors first so saved passage indices stay valid."""
    kind, length, width, side = (room[k] for k in ("type", "length", "width", "door_side"))
    face = room["face"]
    far = length + 2
    if kind == SHOOTING_RANGE:
        left, right = -side-1, width-side
        # The outer strip alongside the first fence leads past the targets.
        extra = [(far, left+1, face), (3, left, LEFT_DIRECTIONS[face]),
                 (3, right, RIGHT_DIRECTIONS[face])]
    elif kind == COURTYARD4_FUNCTION_NAME:
        shape = corridor5_geometry(width, length, side)
        opposite = "rw_min" if side == "right" else "rw_max"
        extra = [(far, 0, face), (shape["exit_door"][0], shape[opposite],
                                  OPPOSITE_DIRECTIONS[room["doors"][1]["dir"]])]
    else:
        extra = [(*courtyard_exit(length, width, wall), direction)
                 for wall, direction in zip(COURTYARD_EXITS, (face, LEFT_DIRECTIONS[face], RIGHT_DIRECTIONS[face]))
                 if wall != side]
    for f, r, direction in extra:
        point = _object_point(room, (f, r))
        dx, dz = DIR_VECTORS[direction]
        wall = {pos for pos in room["footprint"] if (pos[0]-point[0])*dx + (pos[1]-point[1])*dz == 0}
        room["doors"].append(dict(cell=point, dir=direction, wall=wall, used=False, role=None))


def _design_group(entry, rng, color, pantry, final, treasury, passages=None, *, window_walls=None):
    """Build at the origin first so even asymmetric rooms can be packed by their bounds."""
    kind = entry.kind
    face, length, width, side = _design_dimensions(kind, entry.size, rng, entry.seed, entry.yard_axis)
    local = random.Random(f"{entry.seed}:interior") if entry.seed is not None else None
    living = None
    if kind == COURTYARD2_FUNCTION_NAME:
        # Keep all four possible doorways available for editing, including
        # the ones omitted by the seeded layout.
        if passages is None:
            passages = [0] + [i for i, wall in enumerate(COURTYARD_EXITS, 1) if wall in side]
        side = COURTYARD_EXITS
    elif kind in (TRAINING_HALL, COURTYARD_FUNCTION_NAME):
        if kind == COURTYARD_FUNCTION_NAME and passages is None:
            passages = [0, 1]
        # Keep the original seeded exit at index 1 for saved plans.
        side = (side, *(wall for wall in COURTYARD_EXITS if wall != side))
    if kind == "living_room":
        if passages is None:
            passages = [0]
        living = _room_roll(rng, local, roll_living_room_layout, width, length, color,
                            allow_balcony=False, require_extra_door=1 in passages, window_walls=window_walls)
    room = _room_geometry(kind, face, (0, 0), length, width, side, living)
    if kind in MAZE_COURTYARD_TYPES and len(room["doors"]) < 4:
        if passages is None:
            passages = list(range(len(room["doors"])))
        _extra_yard_doors(room)
    if passages is not None:
        for index, door in enumerate(room["doors"]):
            if index not in passages:
                door["disabled"] = True
        if kind in COURTYARDS_WITH_SIDE_LIST:
            room["door_side"] = tuple(wall for i, wall in enumerate(side, 1) if i in passages)
    group = [room]
    if kind == "kitchen":
        if pantry:
            pantry_rng = random.Random(pantry.seed) if pantry.seed is not None else None
            _attach_pantry(group, 0, set(), rng, kitchen_rng=local, pantry_rng=pantry_rng,
                           window_walls=window_walls)
        else:
            room[kind] = _room_roll(rng, local, roll_kitchen_layout, window_walls=window_walls)
    elif kind == "library":
        room[kind] = _room_roll(rng, local, roll_library_layout, width, length, window_walls=window_walls)
    elif kind == "warehouse":
        room[kind] = _room_roll(rng, local, roll_warehouse_layout, width, length)
    elif kind == "living_room":
        room[kind] = living
    elif kind == "barracks":
        room[kind] = _room_roll(rng, local, roll_barracks_layout, length, -1, color)
    elif kind == "armory":
        room[kind] = _room_roll(rng, local, roll_armory_layout)
    if kind in ROUTE_MAZES and len(passages) == 2:
        room["maze_entry"], room["maze_exit"] = passages
    if final:
        # The exit stays behind the Minotaur even without a treasury.
        end = room["maze_exit"]
        link = _attach_candidate(room, end, "corridor_type1", CORRIDOR_MIN_LENGTH, group)
        _commit_room(group, 0, end, link)
        if treasury:
            vault = _attach_candidate(link, 1, "treasury", None, group)
            _commit_room(group, 1, 1, vault)
        else:
            link["doors"][1]["role"] = "exit"
            link["protected"].update(_exit_clear_cells(link["doors"][1]))
    return group


class _MoveTimeout(TimeoutError):
    """Abort the whole edit, including any alternative corridor layouts."""


# Interactive geometry edits have a deadline. All routing retries share it.
_move_deadline = ContextVar("move_deadline", default=None)
_optimization_cancel = ContextVar("optimization_cancel", default=None)


class _OptimizationCancelled(Exception):
    pass


def _check_move_time(*_):
    cancel = _optimization_cancel.get()
    if cancel is not None and cancel.is_set():
        raise _OptimizationCancelled
    deadline = _move_deadline.get()
    if deadline is not None and monotonic() >= deadline:
        raise _MoveTimeout


def _design_slots(rng):
    # Expanding squares keep automatic rooms close to the centre.
    for radius in range(4, 513, 4):
        _check_move_time()
        for _ in range(12):
            x, z = radius, rng.randint(-radius, radius)
            yield _rotate_cell((x, z), rng.randrange(4))


class _PlacementError(ValueError):
    """Keep both sides of a conflict. Either one can be the room being edited."""

    def __init__(self, message, keys, cells=(), level=None):
        super().__init__(message)
        self.keys = keys
        self.cells = set(cells)
        self.level = level


def _placement_name(room):
    kind = room["type"]
    if kind == STAIRCASE_FUNCTION_NAME:
        return tr("Лестница", "Stairs")
    if kind == "treasury":
        return tr("Сокровищница", "Treasury")
    if kind in ROOM_LABELS:
        return ROOM_LABELS[kind].capitalize()
    if any(d["role"] == "entrance" for d in room["doors"]):
        return tr("Вход", "Entrance")
    if any(d["role"] == "exit" for d in room["doors"]):
        return tr("Выход", "Exit")
    return tr("Коридор", "Corridor")


def _placement_conflict(level, room, other):
    """Explain the same checks as _can_place_room, including which opening was covered."""
    title = tr("Этаж {0} — {1} ↔ {2}. ", "Floor {0} — {1} ↔ {2}. ").format(
        level+1, _placement_name(room), _placement_name(other))
    overlap = room["interior"] & other["footprint"] | room["footprint"] & other["interior"]
    if overlap:
        return title + tr("Помещения пересекаются около X={0}, Z={1}. "
                          "Совмещать можно только наружные стены.",
                          "The rooms overlap near X={0}, Z={1}. Only exterior walls can be shared.").format(*min(overlap))
    for source, neighbour in ((room, other), (other, room)):
        for door in source["doors"]:
            if not door.get("disabled") and (cells := set(_door_cells(door)) & neighbour["footprint"]):
                return title + tr("Перекрыт дверной проём помещения «{0}» в X={1}, Z={2}. "
                                  "Сдвиньте соседнюю стену или поверните помещение.",
                                  "The doorway of {0} at X={1}, Z={2} is blocked. "
                                  "Move the adjacent wall or rotate the room.").format(_placement_name(source), *min(cells))
        cells = source["protected"] & neighbour["footprint"]
        if not cells:
            continue
        if any(d["role"] for d in source["doors"]):
            reason = tr("Освободите площадку перед проёмом «{0}» в X={1}, Z={2}.",
                        "Clear the area in front of {0} at X={1}, Z={2}.")
        elif cells & source.get("balcony_cells", set()):
            reason = tr("Занято место для балкона помещения «{0}» в X={1}, Z={2}.",
                        "The balcony of {0} is blocked at X={1}, Z={2}.")
        else:
            clearance = {"barracks": BARRACKS_WINDOW_CLEARANCE,
                         "living_room": LIVING_ROOM_WINDOW_CLEARANCE}.get(source["type"], 1)
            reason = tr("У помещения «{0}» загорожено окно около X={1}, Z={2}.",
                        "A window of {0} is blocked near X={1}, Z={2}.")
            hint = (tr("Оставьте перед окном один свободный блок.", "Leave one block clear outside the window.")
                    if clearance == 1 else tr("Оставьте перед окном {0} свободных блоков.",
                                              "Leave {0} blocks clear outside the window.").format(clearance))
            return title + reason.format(_placement_name(source), *min(cells)) + " " + hint
        return title + reason.format(_placement_name(source), *min(cells))
    return title + tr("Освободите место у стены.", "Leave space by the wall.")


_WINDOW_ROOMS = {"bedroom", "barracks", "library", "kitchen", "living_room"}


def _fit_room_windows(room, neighbours):
    """Reserve only real openings. Return new wall choices if furniture must be rebuilt."""
    kind = room["type"]
    length, width = room["length"], room["width"]
    protected = room["protected"] = set()

    def zone(wall, centers, clearance):
        df, dr = {"far": (1, 0), "left": (0, -1), "right": (0, 1)}[wall]
        return {_object_point(room, (f+df*d, r+dr*d)) for f, r in centers for d in range(clearance+1)}

    def clear(cells):
        return all(cells.isdisjoint(r["footprint"]) for r in neighbours if r is not room)

    if kind == "barracks":
        # Prefer a single row of windows. If neither wall is free throughout,
        # keep a window above each bed pair that has at least one clear side.
        lo, hi = warehouse_r_extents(width)
        rows = {}
        for f in range(3, length+1, 2):
            rows[f] = {}
            for side, wall, r in ((-1, "left", lo-1), (1, "right", hi+1)):
                cells = zone(wall, [(f, r)], BARRACKS_WINDOW_CLEARANCE)
                if clear(cells):
                    rows[f][side] = cells
        layout = room[kind]
        side = max((-1, 1), key=lambda s: sum(s in choices for choices in rows.values()))
        layout["window_side"] = side
        layout["window_sides"] = {}
        for f, choices in rows.items():
            chosen = side if side in choices else next(iter(choices), None)
            if chosen != side:
                layout["window_sides"][f] = chosen
            if chosen is not None:
                protected.update(choices[chosen])
        return

    if kind == "bedroom":
        for wall, center in BEDROOM_WINDOWS.items():
            cells = zone(wall, [center], 1)
            if clear(cells):
                room["bedroom_window"] = wall
                protected.update(cells)
                return
        room["bedroom_window"] = None
        return

    if kind == "living_room":
        centers = living_room_wall_centers(length, width)
        clearance = LIVING_ROOM_WINDOW_CLEARANCE
    else:
        lo, hi = library_r_extents(width)
        middle = corridor_door_forward(length)
        centers = {"far": [(length+2, 0)], "left": [(middle, lo-1)], "right": [(middle, hi+1)]}
        clearance = 1
    doors = {cell for d in room["doors"] for cell in _door_cells(d)}
    available = {}
    for wall, points in centers.items():
        cells = zone(wall, points, clearance)
        if cells.isdisjoint(doors) and clear(cells):
            available[wall] = cells
    original = room[kind]["windows"]
    selected = [wall for wall in original if wall in available]
    spare = [wall for wall in available if wall not in selected]
    selected.extend(spare[:len(original)-len(selected)])
    for wall in selected:
        protected.update(available[wall])
    if selected != original:
        return selected


def _fit_floor_windows(plan, level, rooms, seed, color, corridors=()):
    neighbours = [*rooms, *corridors]
    entries = None
    for room in rooms:
        kind = room["type"]
        if kind not in _WINDOW_ROOMS:
            continue
        walls = _fit_room_windows(room, neighbours)
        if walls is None:
            continue
        # Replay only this room's seed so shelves, workbenches and paintings
        # follow the new openings without changing other rooms or their doors.
        _, key = room["design_key"]
        if entries is None:
            entries = _editable_floor(plan[level])
        entry = entries[int(key)]
        entry.seed = plan.room_seeds[level].get(key)
        pantry = _PlanRoom("pantry") if kind == "kitchen" and len(room["doors"]) > 1 else None
        rng = random.Random(f"{seed}:{level}:{key}:{kind}")
        group = _design_group(entry, rng, color, pantry, False, False,
                              plan.passages[level].get(key), window_walls=walls)
        room[kind] = group[0][kind]


def _join_courtyards(room, other):
    """Share only an open, opposing pair in an otherwise unobstructed wall."""
    if room["type"] not in JOINABLE_YARDS or other["type"] not in JOINABLE_YARDS:
        return False
    for door in room["doors"]:
        if door["used"] or door.get("disabled"):
            continue
        for mate in other["doors"]:
            if (mate["used"] or mate.get("disabled") or mate["cell"] != door["cell"]
                    or mate["dir"] != OPPOSITE_DIRECTIONS[door["dir"]]):
                continue
            if _can_place_room(room, [other], shared_door=door):
                door["used"] = mate["used"] = True
                return True
    return False


def _group_joined_yards(rooms, level):
    # A chain of directly connected courtyards needs an external opening.
    # Keep all its exits on one leg of the route through mandatory mazes.
    at = defaultdict(list)
    for room in rooms:
        if room["type"] in JOINABLE_YARDS:
            for door in room["doors"]:
                if door["used"]:
                    at[door["cell"]].append(room)
    while at:
        first = next(iter(at.values()))[0]
        group = first["design_key"]
        pending = [first]
        keys = set()
        external = False
        for room in pending:
            if room["design_key"] in keys:
                continue
            keys.add(room["design_key"])
            room["yard_group"] = group
            for door in room["doors"]:
                if door["used"]:
                    pending.extend(at.pop(door["cell"], ()))
                elif not door.get("disabled"):
                    external = True
        if not external:
            message = tr("Этаж {0}. Откройте хотя бы один проход из соединённых дворов в коридор.",
                         "Floor {0}. Open at least one passage from the joined courtyards to a corridor.")
            raise _PlacementError(message.format(level+1), keys, level=level)


def _design_rooms(plan, seed, color, dungeon, attempt=0):
    floors = [[] for _ in plan]
    automatic = not any(row[0] in MAZE_COURTYARD_TYPES for rows in plan for row in rows)
    objects = []
    for level, rows in enumerate(plan):
        entries = _editable_floor(rows)
        for key, value in plan.room_seeds[level].items():
            if key.isdigit():
                entries[int(key)].seed = value
        pantries = [r for r in entries if r.kind == "pantry"]
        for index, entry in enumerate(entries):
            entry.yard_axis = plan.yard_axes[level].get(str(index))
            if entry.kind == "pantry":
                continue
            pantry = pantries.pop(0) if entry.kind == "kitchen" and pantries else None
            objects.append((level, str(index), entry, pantry))
        if level + 1 < len(plan):
            for key in plan.stair_keys[level]:
                objects.append((level, key, _PlanRoom(STAIRCASE_FUNCTION_NAME), None))
    if automatic:
        # Keep each pinned automatic courtyard on its floor when the seed changes.
        rng = random.Random(seed)
        pinned = {key: level for data in (plan.room_seeds, plan.passages, plan.facings, plan.positions)
                  for level, items in enumerate(data) for key in items}
        repeatable = tuple(kind for kind in MAZE_COURTYARD_TYPES if kind != MINOTAUR_YARD)
        for key in _auto_yard_keys(plan_count(plan)):
            kind = key.removeprefix("yard:")
            level = len(plan)-1 if kind == MINOTAUR_YARD else pinned.get(key, rng.randrange(len(plan)))
            if kind.isdigit():
                kind = rng.choice(repeatable)
            # Consume the same random draws so deleting one yard doesn't shuffle the others.
            if plan.auto_yards is None or key in plan.auto_yards:
                objects.append((level, key, _PlanRoom(kind, seed=plan.room_seeds[level].get(key)), None))
    # A single-door arena is a branch. Keep the exit reachable independently.
    final = next((entry for owner, key, entry, _ in reversed(objects)
                  if entry.kind == MINOTAUR_YARD and len(plan.passages[owner].get(key, [0, 1])) == 2), None)
    if final is None and plan.treasury:
        objects.append((len(plan)-1, "exit", _PlanRoom("treasury"), None))
    last = len(plan)-1
    groups = []
    if "entrance" in plan.positions[0]:
        start = _room_geometry("corridor_type1", "east", (0, 0), 5)
        start["doors"][0]["role"] = "entrance"
        start["protected"].update(_exit_clear_cells(start["doors"][0]))
        groups.append((0, "entrance", [start], None, False))
    pinned_exit = "exit" in plan.positions[last]
    # A pinned arena may have no space for the vault beside the new outlet.
    # In that case place the exit separately and route a dedicated corridor.
    separate_exit = pinned_exit or any(entry is final and key in plan.positions[owner]
                                       for owner, key, entry, _ in objects)
    if pinned_exit and final is None and not plan.treasury:
        end = _room_geometry("corridor_type1", "east", (0, 0), 5)
        end["doors"][1]["role"] = "exit"
        end["protected"].update(_exit_clear_cells(end["doors"][1]))
        groups.append((last, "exit", [end], None, False))
    for owner, key, entry, pantry in objects:
        kind = entry.kind
        rng = random.Random(f"{seed}:{owner}:{key}:{kind}")
        passages = plan.passages[owner].get(key)
        if passages and max(passages) >= _passage_count(kind):
            # A numbered automatic yard can change template with the seed.
            passages = None
        group = _design_group(entry, rng, color, pantry, entry is final, plan.treasury, passages)
        if kind in MAZE_COURTYARD_TYPES:
            # Corridor lengths and other yards must not affect the paths inside this yard.
            ground_seed = entry.seed if entry.seed is not None else f"{seed}:{owner}:{key}:ground"
            if kind in ROUTE_MAZES and passages and passages != [0, 1]:
                # Only a through maze has a direction. Reopening the same doors
                # restores its layout without changing the room size or rotation.
                indices = passages if len(passages) == 2 else sorted(passages)
                ground_seed = f"{ground_seed}:passages:{indices}"
            group[0]["room_seed"] = ground_seed
        elif kind in ("bedroom", "forge", "laboratory") and entry.seed is not None:
            group[0]["room_seed"] = entry.seed
        if group[-1]["type"] == "treasury":
            group[-1]["doors"][0]["role"] = "exit"
        for room, spec in zip(group, [entry, pantry] if pantry else [entry]):
            row = spec.entry()
            room["monsters"] = row[3] if len(row) == 4 else None
        if entry is final and separate_exit:
            # Replace the fixed link behind the arena with a separate routed passage.
            end = group[-1]
            group = group[:1]
            outlet = group[0]["maze_exit"]
            group[0]["doors"][outlet]["used"] = end["doors"][0]["used"] = False
            groups.append((last, "exit", [end], rng, False))
        groups.append((owner, key, group, rng, entry is final))

    occupied = [[] for _ in plan]
    groups.sort(key=lambda item: item[1] not in plan.positions[item[0]])
    for owner, key, group, rng, arena in groups:
        _check_move_time()
        kind = group[0]["type"]
        face = plan.facings[owner].get(key)
        if face and face != group[0]["face"]:
            group = _transform_placements(group, group[0]["face"], face, (0, 0))
        x0, z0, x1, z1 = _maze_bounds(group[:1])
        cx, cz = (x0+x1)//2, (z0+z1)//2
        pin = plan.positions[owner].get(key)
        if pin and key in ("entrance", "exit"):
            # Portal pins are door coordinates, even when the exit includes a vault.
            cx, cz = next(d["cell"] for d in group[0]["doors"] if d["role"] == key)
        # Windows adapt to neighbours once all pinned footprints are known.
        if pin and kind in _WINDOW_ROOMS:
            group[0]["protected"] = set()
        level = len(plan)-1 if kind == MINOTAUR_YARD else owner
        levels = [level]
        staircase = kind == STAIRCASE_FUNCTION_NAME
        if staircase:
            levels.append(level+1)
        if key == "entrance" or any(r["type"] == "treasury" for r in group):
            # Keep upper floors clear of the entrance approach and beacon shaft.
            levels = range(len(plan))
        left, top, right, bottom = _maze_bounds(
            {"footprint": r["footprint"] | r["protected"]} for r in group
        )
        if attempt:
            rng = random.Random(f"{seed}:position:{owner}:{key}:{attempt}")
        gap = 0 if pin else 12 + 2*attempt
        room_levels = (level, level+1) if staircase else (level,)
        for x, z in ([pin] if pin else _design_slots(rng)):
            dx, dz = x-cx, z-cz
            bounds = left+dx, top+dz, right+dx, bottom+dz
            # Pinned rooms on the same floor can share exterior walls and corners.
            # Keep bounding boxes for automatic spacing and vertical reservations.
            conflict = next(((i, other) for i in levels for x0, z0, x1, z1, reserved, other in occupied[i]
                             if (not pin or reserved or i not in room_levels)
                             and bounds[2]+gap >= x0 and z1+gap >= bounds[1]
                             and x1+gap >= bounds[0] and bounds[3]+gap >= z0), None)
            if conflict is None:
                break
        else:
            i, other = conflict
            neighbour = next(g[0] for a, k, g, *_ in groups if (a, k) == other)
            raise _PlacementError(
                tr("Этаж {0} — {1} (этаж {2}) и {3} (этаж {4}). "
                   "Пересекаются зоны, зарезервированные на нескольких этажах. "
                   "Проверьте место для лестницы, входа или шахты маяка.",
                   "Floor {0} — {1} (floor {2}) and {3} (floor {4}). "
                   "Their reserved areas overlap across floors. Check the stairs, entrance or beacon shaft.").format(
                       i+1, _placement_name(group[0]), level+1, _placement_name(neighbour), other[0]+1),
                {(owner, key), other})
        shifted = _transform_placements(group, "east", "east", (dx, dz))
        if pin:
            for i in room_levels:
                if not all(_can_place_room(room, floors[i]) for room in shifted):
                    conflicts = []
                    for room in shifted:
                        for other in floors[i]:
                            if _can_place_room(room, [other]) or _join_courtyards(room, other):
                                continue
                            conflicts.append((room, other))
                    if not conflicts:
                        continue
                    keys = {r["design_key"] for _, r in conflicts if "design_key" in r}
                    raise _PlacementError(_placement_conflict(i, *conflicts[0]), keys | {(owner, key)})
        for i in levels:
            occupied[i].append((*bounds, i != level and not staircase, (owner, key)))
        for room in shifted:
            room.update(y=0, floor_y=0)
            if room["type"] == "treasury":
                room["design_key"] = (level, "treasury")
            elif room is shifted[0] or room["type"] == "pantry":
                room.update(design_key=(owner, key), anchor=(x, z))
        if arena and separate_exit:
            shifted[0]["exit_branch"] = shifted[0]["maze_exit"]
        if key == "exit" and final is not None:
            shifted[0]["exit_branch"] = 0
        floors[level].extend(shifted)
        if staircase:
            shifted[0]["stair_number"] = plan.stair_keys[level].index(key)+1
            floors[level+1].append(shifted[0])
    if "entrance" not in plan.positions[0]:
        west = min((r[0] for floor in occupied for r in floor), default=0)
        start = _room_geometry("corridor_type1", "east", (west-24, 0), 5)
        start["doors"][0]["role"] = "entrance"
        floors[0].insert(0, start)
    if final is None and not plan.treasury and not pinned_exit:
        east = max((r[2] for floor in occupied for r in floor), default=0)
        end = _room_geometry("corridor_type1", "east", (east+16, 0), 5)
        end["doors"][1]["role"] = "exit"
        floors[-1].append(end)
    for level in {0, last}:
        for room in floors[level]:
            for door in room["doors"]:
                if door["role"] and room["type"] != "treasury":
                    room.update(design_key=(level, door["role"]), anchor=door["cell"])
    for level, rooms in enumerate(floors):
        _group_joined_yards(rooms, level)
        if not _edited_floor(plan, level):
            continue
        if dungeon:
            for room in rooms:
                if room["type"] in _WINDOW_ROOMS:
                    room["protected"] = set()
        else:
            _fit_floor_windows(plan, level, rooms, seed, color)
    return floors, occupied


def _edited_floor(plan, level):
    return bool(plan.positions[level] or (level and any(
        key in plan.positions[level-1] for key in plan.stair_keys[level-1])))


class _NoPassage(_PlacementError):
    def __init__(self, cells, level=None, keys=(), detail=""):
        self.detail = detail
        message = tr("Нет места для коридора.", "No room for a corridor.")
        if level is not None:
            message = tr("Этаж {0} — нет места для коридора.",
                         "Floor {0} — no room for a corridor.").format(level+1)
        if detail:
            message += " " + detail
        super().__init__(message, keys, cells, level)


def _advance(point, face, distance):
    x, z = point
    dx, dz = DIR_VECTORS[face]
    return x + dx*distance, z + dz*distance


def _around(cells, radius):
    offsets = range(-radius, radius+1)
    return {(x+a, z+b) for x, z in cells for a in offsets for b in offsets}


def _passage_path(start, goals, blocked, target, limits, start_face, occupied, *,
                  track_direction=False, allow_short=False, search_limit=None):
    """A* between centres of standard 3×3 sections, including their shared walls."""
    import heapq

    # Centres four blocks apart share a wall. A separate straight needs at least
    # eight. A final step of 5..7 can fit if a junction later absorbs the gap.
    left, top, right, bottom = limits
    # On the editor's first pass any extra block costs more than all the
    # turns in a simple path. Keep the bend-averse search for fallback routes.
    unit = (right-left+1)*(bottom-top+1) if allow_short else 1
    tx, tz = target
    obstacles = blocked | occupied
    retry = not track_direction and not search_limit
    first = (*start, *DIR_VECTORS[start_face]) if track_direction else start
    previous = {first: None}
    costs = {first: 0}
    queue = [(0, 0, first)]

    def clear_path(path):
        # A detour to match offset doorways can double back over its own first span.
        used = set()
        for (x, z), (u, v) in zip(path, path[1:]):
            length = abs(x-u)+abs(z-v)
            dx, dz = (u-x)//length, (v-z)//length
            cells = [(x+n*dx, z+n*dz) for n in range(length+1)]
            if not used.isdisjoint(cells[4:]):
                return False
            used.update(_around(cells, 3))
        return True

    while queue and (not search_limit or len(previous) < search_limit):
        _check_move_time()
        _, cost, point = heapq.heappop(queue)
        if costs[point] != cost:
            continue
        x, z = point[:2]
        parent = previous[point]
        # A bend needs a separate junction, whereas straight steps merge.
        incoming = (x-parent[0], z-parent[1]) if parent else DIR_VECTORS[start_face]
        for dx, dz in DIR_VECTORS.values():
            alignment = incoming[0]*dx + incoming[1]*dz
            if alignment < 0:
                continue
            turn = 0 if alignment else (1 if allow_short else 8)
            for n in range(12):
                step = x+n*dx, z+n*dz
                if n and (step in obstacles or not (left <= step[0] <= right and top <= step[1] <= bottom)):
                    break
                if n <= 7 and (allow_short or n == 0 or n >= 4):
                    # A flush connection may enter the network buffer, never a room or another approach.
                    goal = step[0]+4*dx, step[1]+4*dz
                    if goal in goals and all((step[0]+i*dx, step[1]+i*dz) not in blocked
                                             for i in (1, 2, 3)):
                        path = [goal]
                        node = point
                        while node is not None:
                            path.append(node[:2])
                            node = previous[node]
                        if clear_path(path):
                            return path
                        if 0 < n < 4:
                            # A rejected shortcut must not change the standard search.
                            continue
                        if retry:
                            # A cheaper arrival from the wrong side can force a loop.
                            # Keep alternate arrival directions only on this retry.
                            retry = False
                            try:
                                return _passage_path(start, goals, blocked, target, limits, start_face,
                                                     occupied, track_direction=True, allow_short=allow_short)
                            except _NoPassage:
                                pass  # Keep looking for a different goal in the original search.
                # A short first leg can share a type 3 section with its turn.
                if n < 4 or (4 < n < 8 and not (allow_short and parent is None and alignment)):
                    continue
                new = cost + (n*unit if allow_short else n+1) + turn
                if track_direction:
                    step = (*step, dx, dz)
                if new >= costs.get(step, math.inf):
                    continue
                costs[step] = new
                previous[step] = point
                distance = abs(tx-step[0])+abs(tz-step[1])
                heapq.heappush(queue, (new+distance*unit, new, step))
    raise _NoPassage(_around((start, target), 2), detail=tr(
        "Не найден свободный путь от {0} к сети проходов около {1}. "
        "Освободите место для прохода шириной 3 блока.",
        "No clear path from {0} to the passages near {1}. "
        "Leave room for a 3-block-wide passage.").format(start, target))


def _span_count(distance):
    return (distance + CORRIDOR_MAX_LENGTH) // (CORRIDOR_MAX_LENGTH+1)


def _straight_sections(wall, direction, distance):
    """Use the fewest standard spans, sharing the remainder across all of them."""
    if not distance:
        return
    count = _span_count(distance)
    span, extra = divmod(distance, count)
    for i in range(count):
        length = span + (i < extra) - 1
        part = _room_geometry(CORRIDOR_FUNCTION_NAME, direction, _advance(wall, direction, -1), length)
        for door in part["doors"]:
            door["used"] = True
        yield part
        wall = _advance(wall, direction, length+1)


def _align_passage_ends(links, blocked):
    """Extend a door approach to meet the line between two facing doors."""
    for along, axis in enumerate(("east", "south")):
        across = 1-along
        starts, ends = {}, {}
        for point, exits in links.items():
            line, pos = point[across], point[along]
            if OPPOSITE_DIRECTIONS[axis] in exits:
                starts[line] = min(starts.get(line, pos), pos)
            if axis in exits:
                ends[line] = max(ends.get(line, pos), pos)
        for node, exits in links.items():
            if len(exits) != 1:
                continue
            face, = exits
            if not DIR_VECTORS[face][across]:
                continue
            # Keep the crossing and the door within one standard section.
            tail = []
            for distance in range(1, CORRIDOR_MAX_LENGTH-2):
                crossing = _advance(node, face, -distance)
                if crossing in links or crossing in blocked:
                    break
                tail.append(_advance(node, face, 1-distance))
                line = crossing[across]
                if (line in starts and line in ends
                        and starts[line]+4 <= node[along] <= ends[line]-4):
                    return node, crossing, face, tail


def _straight_distance(a, b, blocked, maximum=None):
    """Wall-to-wall span if a straight passage fits between opposing doors."""
    wall, face = a["cell"], a["dir"]
    x, z = b["cell"]
    distance = abs(x-wall[0]) + abs(z-wall[1])
    if (distance >= CORRIDOR_MIN_LENGTH+1 and (maximum is None or distance <= maximum)
            and b["dir"] == OPPOSITE_DIRECTIONS[face] and _advance(wall, face, distance) == (x, z)
            and all(_advance(wall, face, n) not in blocked for n in range(2, distance-1))):
        return distance


def _junction_for_ports(ports, blocked):
    """Fit opposite and side doors to one junction, leaving room at the corners."""
    walls = {d["dir"]: d["cell"] for d in ports}
    if len(walls) != len(ports):
        return
    xs, zs = zip(*walls.values())
    if max(max(xs)-min(xs), max(zs)-min(zs)) > MAX_JUNCTION_SPAN:
        return

    def origins(axis, low, high, span):
        # A facing door fixes its wall. A side door constrains the usable
        # interval along that wall without forcing it to be centred.
        starts, ends = [], []
        for face, point in walls.items():
            if face in (low, high):
                start = end = point[axis] if face == low else point[axis]-span
            else:
                start, end = point[axis]-span+2, point[axis]-2
            starts.append(start)
            ends.append(end)
        return range(max(starts), min(ends)+1)

    for width, length in PLAN_JUNCTION_SIZES:
        for face in (("east",) if width == length else ("east", "south")):
            w, h = (length, width) if face == "east" else (width, length)
            for x, z in product(origins(0, "east", "west", w+1), origins(1, "south", "north", h+1)):
                if any((x+i, z+j) in blocked for i in range(2, w) for j in range(2, h)):
                    continue
                faces = (face, OPPOSITE_DIRECTIONS[face], RIGHT_DIRECTIONS[face], LEFT_DIRECTIONS[face])
                positions = list(_junction_positions(length, width))
                corner = (x, z) if face == "east" else (x+w+1, z)
                origin = _advance(_advance(corner, face, -1), RIGHT_DIRECTIONS[face], positions[0])
                for i, direction in enumerate(faces):
                    if direction in walls:
                        u, v = walls[direction]
                        dx, dz = DIR_VECTORS[RIGHT_DIRECTIONS[face] if i < 2 else face]
                        positions[i] = (u-corner[0])*dx + (v-corner[1])*dz
                part = _room_geometry(CORRIDOR2_FUNCTION_NAME, face, origin, length, width, positions=positions)
                for direction, door in zip(faces, part["doors"]):
                    door["used"] = direction in walls
                return part


def _direct_bend(a, b, along, across, blocked):
    """Turn once at the intersection of the two door axes."""
    if min(along, across) < 2:
        return
    if any(_advance(d["cell"], d["dir"], n) in blocked
           for d, span in ((a, along), (b, across)) for n in range(2, span+1)):
        return
    if along == 2:
        a, b, along, across = b, a, across, along
    face = a["dir"]
    side = OPPOSITE_DIRECTIONS[b["dir"]]
    if across == 2:
        # A capped type 3 has its side opening exactly two blocks from the end.
        corner = _advance(a["cell"], face, along)
        parts = _straight_with_branches(a["cell"], face, along+2, [(corner, side)])
        parts[-1]["doors"][1]["used"] = False
        return parts

    def extension(distance):
        # A width-three arm includes the block beyond the turning axis.
        extra = distance + 1 - max(PLAN_BEND_LENGTHS)
        return max(CORRIDOR_MIN_LENGTH+1, extra) if extra > 0 else 0

    first, last = extension(along), extension(across)
    wall = _advance(a["cell"], face, first)
    turn = "left" if LEFT_DIRECTIONS[face] == side else "right"
    bend = _room_geometry(CORRIDOR5_FUNCTION_NAME, face, _advance(wall, face, -1),
                          along-first+1, 3, turn_side=turn, second_length=across-last+1)
    for door in bend["doors"]:
        door["used"] = True
    return [*_straight_sections(a["cell"], face, first), bend,
            *_straight_sections(bend["doors"][1]["cell"], side, last)]


def _offset_passage(a, b, along, side, offset, blocked):
    """Use opposite side openings of a transverse corridor with capped ends."""
    if along < 4 or not offset:
        return
    # Try the two ends first. A middle position can avoid a blocked turn.
    span = along-4
    if 0 < span < CORRIDOR_MIN_LENGTH+1:
        return
    face = a["dir"]
    # Find the first obstacle on each axis once, even if many transverse
    # positions need checking on a long run.
    def reach(door):
        for n in range(span+1):
            if _advance(door["cell"], door["dir"], n+2) in blocked:
                return n-1
        return span

    left, right = reach(a), reach(b)
    if left + right < span:
        return
    for first in (0, span, *range(4, span-3)):
        last = span-first
        if first > left or last > right:
            continue
        _check_move_time()
        start = _advance(a["cell"], face, first+2)
        end = _advance(start, side, offset)
        if any(_advance(start, side, n) in blocked for n in range(1, offset)):
            continue
        cross = _straight_with_branches(_advance(start, side, -2), side, offset+4,
                                        [(start, b["dir"]), (end, face)])
        cross[0]["doors"][0]["used"] = cross[-1]["doors"][1]["used"] = False
        return [*_straight_sections(a["cell"], face, first), *cross,
                *_straight_sections(_advance(end, face, 2), face, last)]


def _shared_passage(ports, blocked):
    """Connect a row of doors, including staggered pairs too close for junctions."""
    approaches = [(_advance(d["cell"], d["dir"], 2), d["dir"]) for d in ports]
    for axis, face in enumerate(("east", "south")):
        across = 1-axis
        if any(p[across] != approaches[0][0][across] for p, _ in approaches):
            continue
        first = min(p for p, _ in approaches)
        last = max(p for p, _ in approaches)
        if first == last:
            return
        reverse = OPPOSITE_DIRECTIONS[face]
        if any((d == face and p != first) or (d == reverse and p != last) for p, d in approaches):
            return
        span = last[axis]-first[axis]
        if any(_advance(first, face, n) in blocked for n in range(span+1)):
            return
        branches = [(p, OPPOSITE_DIRECTIONS[d]) for p, d in approaches if d not in (face, reverse)]
        try:
            parts = _straight_with_branches(_advance(first, face, -2), face, span+4, branches)
        except _NoPassage:
            return  # A side door fell on a seam between sections.
        parts[0]["doors"][0]["used"] = (first, face) in approaches
        parts[-1]["doors"][1]["used"] = (last, reverse) in approaches
        return parts


def _compact_passage(ports, blocked):
    if len(ports) == 2:
        a, b = ports
        face = a["dir"]
        x, z = a["cell"]
        u, v = b["cell"]
        dx, dz = DIR_VECTORS[face]
        along = (u-x)*dx + (v-z)*dz
        across = (v-z)*dx - (u-x)*dz
        side = (RIGHT_DIRECTIONS if across > 0 else LEFT_DIRECTIONS)[face]
        if b["dir"] == OPPOSITE_DIRECTIONS[side]:
            parts = _direct_bend(a, b, along, abs(across), blocked)
        elif b["dir"] == OPPOSITE_DIRECTIONS[face] and across:
            parts = _offset_passage(a, b, along, side, abs(across), blocked)
        else:
            return
        if parts:
            return parts
    elif len(ports) > 2 and (parts := _shared_passage(ports, blocked)):
        return parts
    if 2 <= len(ports) <= 4 and (part := _junction_for_ports(ports, blocked)):
        return [part]


def _passage_sections(ports, blocked, limits, clearance=3, short_links=None, search_limit=None, *,
                      hall_ends=(), compact=True):
    """Connect door approaches, then use the actual corridor templates at each junction."""
    if len(ports) == 2:
        # Facing doors don't require a 3×3 junction at each end. In particular
        # a short gap may fit one straight section but not two junctions.
        a, b = ports
        if distance := _straight_distance(a, b, blocked):
            return list(_straight_sections(a["cell"], a["dir"], distance))
    if compact and (parts := _compact_passage(ports, blocked)):
        return parts
    links = defaultdict(dict)
    for door in ports:
        node = _advance(door["cell"], door["dir"], 2)
        if node in blocked:
            raise _NoPassage(_around((node,), 2), detail=tr(
                "Перед дверью в X={0}, Z={1} не помещается проход шириной 3 блока.",
                "There is no space for a 3-block-wide passage outside the door at X={0}, Z={1}.").format(*door["cell"]))
        links[node][OPPOSITE_DIRECTIONS[door["dir"]]] = None

    # A 1..3 block gap cannot hold a separate section. Let the straight
    # continue to the door and put the side openings at the crossing instead.
    extension = None
    if short_links is not None and len(links) >= 3:
        extension = _align_passage_ends(links, blocked)
        if extension:
            node, crossing, face, tail = extension
            short_links.append((node, crossing))
            reserved = _around(tail, 3) - _around([crossing], 3)
            if not reserved.isdisjoint(links.keys() - {node}):
                raise _NoPassage(reserved)
            blocked = blocked | reserved
            links = defaultdict(dict, ((crossing if p == node else p, exits) for p, exits in links.items()))

    # A single junction can serve coincident approaches. Distinct junctions
    # need at least four blocks between centres to share only a wall.
    for a, b in combinations(links, 2):
        if max(abs(a[0]-b[0]), abs(a[1]-b[1])) < 4:
            raise _NoPassage(_around((a, b), 2), detail=tr(
                "Центры проходов {0} и {1} слишком близко. Совместите их или разнесите "
                "хотя бы на 4 блока по X или Z.",
                "Passage centres {0} and {1} are too close. Align them or separate them "
                "by at least 4 blocks along X or Z.").format(a, b))
    pending = list(links)
    connected = {pending.pop(0)}
    occupied = _around(connected, 3)
    while pending:
        _, start, target = min(
            (abs(x-u)+abs(z-v), (x, z), (u, v)) for x, z in pending for u, v in connected)
        pending.remove(start)
        if start in occupied:
            raise _NoPassage(_around((start, target), 2), detail=tr(
                "Подход к двери в X={0}, Z={1} пересекает соседний проход. "
                "Совместите двери по одной оси или раздвиньте их.",
                "The approach at X={0}, Z={1} overlaps a nearby passage. "
                "Align the doors or move them farther apart.").format(*start))
        obstacles = blocked | _around(pending, clearance) if pending else blocked
        start_face = OPPOSITE_DIRECTIONS[next(iter(links[start]))]
        path = _passage_path(start, connected, obstacles, target, limits, start_face, occupied,
                             allow_short=short_links is not None, search_limit=search_limit)
        for a, b in zip(path, path[1:]):
            x, z = a
            u, v = b
            length = abs(x-u)+abs(z-v)
            if short_links is not None and 4 < length < 8:
                short_links.append((a, b))
            direction = ((u-x)//length, (v-z)//length)
            face = next(name for name, vector in DIR_VECTORS.items() if vector == direction)
            reverse = OPPOSITE_DIRECTIONS[face]
            if face in links[a] or reverse in links[b] or b in occupied:
                raise _NoPassage(_around((a, b), 2))
            links[a][face] = b
            links[b][reverse] = a
            connected.add(b)
            occupied.update(_around((_advance(a, face, n) for n in range(1, length+1)), 3))

    if extension:
        node, crossing, face, _ = extension
        links[crossing][face] = node
        links[node] = {OPPOSITE_DIRECTIONS[face]: crossing, face: None}

    if short_links is None or not any(len(exits) >= 3 for exits in links.values()):
        return _passage_templates(links, hall_ends=hall_ends)

    # A crossing can belong to either of the two continuous runs. Keep the
    # ordinary junctions as candidates when a cut would fall on a side door.
    choices = []
    crossings = [node for node, exits in links.items() if len(exits) == 4]
    axes = ("east", "south")
    variants = product(axes, repeat=len(crossings)) if len(crossings) <= 3 else (
        (axis,)*len(crossings) for axis in axes)
    for directions in variants:
        try:
            choices.append(_passage_templates(links, dict(zip(crossings, directions)), hall_ends=hall_ends))
        except _NoPassage:
            pass
    try:
        choices.append(_passage_templates(links, hall_ends=hall_ends))
    except _NoPassage:
        if not choices:
            raise
    return min(choices, key=_corridor_score)


def _corridor_score(parts):
    """Measure routes between open doors, excluding dead space behind a turn."""
    distance = turns = 0
    footprint = set()
    for part in parts:
        footprint.update(part["footprint"])
        doors = [d for d in part["doors"] if d["used"]]
        if len(doors) == 2:
            a, b = doors
            x, z = a["cell"]
            u, v = b["cell"]
            if b.get("extra_cells"):
                # The last opening of a type 4 spans two blocks.
                distance += min(abs(x-i)+abs(z-j) for i, j in _door_cells(b))
            else:
                distance += abs(x-u) + abs(z-v)
            if a["dir"] != OPPOSITE_DIRECTIONS[b["dir"]]:
                turns += 1
            elif x != u and z != v:
                turns += 2
        elif len(doors) > 2:
            # Count a shared run once, plus each spur from its centre line.
            xs, zs = zip(*(d["cell"] for d in doors))
            distance += max(xs)-min(xs) + max(zs)-min(zs)
            if part["type"] == CORRIDOR3_FUNCTION_NAME:
                sides = [d["dir"] for d in part["doors"][2:] if d["used"]]
                distance += 2*(len(sides)-len(set(sides)))
    return distance, turns, len(footprint), len(parts)


def _straight_with_branches(wall, direction, distance, branches):
    """Use the same footprint as a straight, with side doors clear of end walls."""
    sections = list(_straight_sections(wall, direction, distance))
    for node, side in branches:
        cell = _advance(node, side, 2)
        part = next((r for r in sections if cell in r["footprint"]
                     and _advance(node, direction, -1) in r["interior"]
                     and _advance(node, direction, 1) in r["interior"]), None)
        if part is None:
            raise _NoPassage(_around((cell,), 2))
        _add_side_opening(part, node, side)
    return sections


def _add_side_opening(part, node, side):
    direction = part["face"]
    if part["type"] == CORRIDOR_FUNCTION_NAME:
        part["type"] = CORRIDOR3_FUNCTION_NAME
        part["door_side"] = "left" if side == LEFT_DIRECTIONS[direction] else "right"
    edge = _advance(part["doors"][0]["cell"], side, 2)
    part["doors"].append(dict(cell=_advance(node, side, 2), dir=side, used=True, role=None,
                              wall={_advance(edge, direction, i) for i in range(part["length"]+2)}))


def _short_approach_turn(node, exits, links, runs, hall_ends):
    """Absorb a short straight ending at a door into the adjoining corner."""
    for direction, neighbour in exits.items():
        if neighbour is None or links[neighbour] != {OPPOSITE_DIRECTIONS[direction]: node, direction: None}:
            continue
        span = abs(node[0]-neighbour[0]) + abs(node[1]-neighbour[1])
        # Double-door halls can change length. Do not favour a longer hall
        # merely because it leaves a gap small enough to merge with the turn.
        if not 5 <= span <= 7 or _advance(neighbour, direction, 2) in hall_ends:
            continue
        wall = _advance(node, direction, 2)
        finish = runs.pop(wall)
        del runs[finish]
        # Keep the same footprint, with a solid end wall beyond the turn.
        side, = exits.keys() - {direction}
        part, = _straight_with_branches(_advance(node, direction, -2), direction, span+4, [(node, side)])
        part["doors"][0]["used"] = False
        return part


def _passage_templates(links, through=None, *, hall_ends=()):
    # Each straight run is indexed at both ends so a junction may absorb
    # part of either run without disturbing the junction at its far end.
    runs = {}
    branches = {}
    junctions = []
    axes = {}
    for node, exits in links.items():
        face = next((d for d in DIR_ORDER if d in exits and OPPOSITE_DIRECTIONS[d] in exits), None)
        if face and (len(exits) == 2 or through is not None):
            axes[node] = through[node] if len(exits) == 4 else face
        else:
            junctions.append((node, face or "east", exits))
    for node, exits in links.items():
        for direction in ("east", "south"):
            if direction not in exits:
                continue
            straight = axes.get(node) == direction
            if straight and exits[OPPOSITE_DIRECTIONS[direction]] is not None:
                continue
            if not straight and exits[direction] is None:
                continue
            wall = _advance(node, direction, -2 if straight else 2)
            end = node
            sides = []
            while True:
                if axes.get(end) == direction:
                    sides.extend((end, side) for side in links[end]
                                 if side not in (direction, OPPOSITE_DIRECTIONS[direction]))
                if links[end][direction] is None:
                    break
                end = links[end][direction]
                if axes.get(end) != direction:
                    break
            at_room = axes.get(end) == direction
            finish = _advance(end, direction, 2 if at_room else -2)
            if wall != finish:
                runs[wall] = finish
                runs[finish] = wall
                if sides:
                    branches[wall] = sides

    sections = []
    for node, face, exits in junctions:
        if len(exits) == 2 and (turn := _short_approach_turn(node, exits, links, runs, hall_ends)):
            sections.append(turn)
            continue
        length = 3
        kind, side = CORRIDOR2_FUNCTION_NAME, None
        if len(exits) == 3:
            kind = CORRIDOR3_FUNCTION_NAME
            side = "left" if LEFT_DIRECTIONS[face] in exits else "right"
            length = _extend_junction(node, face, runs)
        origin = _advance(node, face, -corridor_door_forward(length))
        part = _room_geometry(kind, face, origin, length, door_side=side)
        for door in part["doors"]:
            door["used"] = door["dir"] in exits
        sections.append(part)
    for wall, finish in runs.items():
        if wall < finish:
            direction = "east" if wall[0] != finish[0] else "south"
            distance = finish[0]-wall[0] + finish[1]-wall[1]
            # A short link is legal only if merging runs or extending a type 3
            # has removed the gap. Never build a one- or two-block corridor.
            if distance < CORRIDOR_MIN_LENGTH+1:
                raise _NoPassage(_around((wall, finish), 2))
            if wall in branches:
                sections.extend(_straight_with_branches(wall, direction, distance, branches[wall]))
            else:
                sections.extend(_straight_sections(wall, direction, distance))
    return sections


def _extend_junction(node, face, runs):
    """Stretch a type 3 along its axis, keeping the side door at the same cell."""
    walls = [_advance(node, face, offset) for offset in (-2, 2)]
    ends = [runs.get(wall, wall) for wall in walls]
    spans = [abs(x-u)+abs(z-v) for (x, z), (u, v) in zip(walls, ends)]
    best = sum(map(_span_count, spans))
    length = 3
    for size in range(4, CORRIDOR_MAX_LENGTH+1):
        back = corridor_door_forward(size)-3
        remaining = spans[0]-back, spans[1]-(size-3-back)
        if any(d != 0 and d < CORRIDOR_MIN_LENGTH+1 for d in remaining):
            continue
        count = sum(map(_span_count, remaining))
        if count < best:
            best, length = count, size
    if length > 3:
        back = corridor_door_forward(length)-3
        for wall, end, delta in zip(walls, ends, (-back, length-3-back)):
            if delta:
                del runs[wall], runs[end]
                moved = _advance(wall, face, delta)
                if moved != end:
                    runs[moved], runs[end] = end, moved
    return length


def _link_nearby_yards(ports, blocked, short_links):
    """Try a straight where two facing junctions would overlap or touch."""
    yards = [openings for room, openings in ports if room["type"] in JOINABLE_YARDS]
    parts = []

    def connect(pairs):
        for a, b in pairs:
            distance = _straight_distance(a, b, blocked, maximum=8)
            # At four blocks one junction fits, at eight two share a wall.
            # Keep those options in case another door needs a side branch.
            alternative = distance in (4, 8)
            if not distance or (alternative and short_links is None):
                continue
            part, = _straight_sections(a["cell"], a["dir"], distance)
            parts.append(part)
            blocked.update(_around(part["footprint"], 1))
            if alternative:
                short_links.append((a["cell"], b["cell"]))
            return a, b

    for left, right in combinations(yards, 2):
        # Keep at least one external opening for the combined branch.
        if not left or not right or len(left) + len(right) <= 2:
            continue
        if pair := connect(product(left, right)):
            # Carry all external doors forward together so another yard can
            # join the chain without bypassing a mandatory maze.
            a, b = pair
            left.remove(a)
            right.remove(b)
            right.extend(left)
            left.clear()

    # A ring of yards can face the same fountain on both sides. Close
    # short gaps within the group while preserving a way out to the floor.
    for openings in yards:
        while len(openings) > 2 and (pair := connect(combinations(openings, 2))):
            for door in pair:
                openings.remove(door)
    return parts


def _nearby_maze_link(maze_ports, openings):
    """Find opposing doors that fit a single corridor in a three-block gap."""
    candidates = []
    for (door, section), other in product(maze_ports, openings):
        if door["dir"] != OPPOSITE_DIRECTIONS[other["dir"]]:
            continue
        a = _advance(door["cell"], door["dir"], 2)
        b = _advance(other["cell"], other["dir"], 2)
        axis = 0 if door["dir"] in ("east", "west") else 1
        offset = abs(a[1-axis] - b[1-axis])
        if a[axis] == b[axis] and offset+3 <= CORRIDOR_MAX_LENGTH:
            candidates.append((offset, door, section, other))
    return min(candidates, key=lambda c: c[0], default=None)


def _route_sections(ports, level, short_links=None, *, via_yards=False):
    """Split the floor at each two-door maze. Keep every other room in one section."""
    start, finish, yards, branches = [], [], [], []
    for room, openings in ports:
        if not openings:
            continue
        kind = room["type"]
        if kind in ROUTE_MAZES and len(openings) == 2:
            entry = int(_maze_reversed(room))
            yards.append((kind, openings[entry], openings[1-entry]))
        elif kind == STAIRCASE_FUNCTION_NAME:
            (finish if room["design_key"][0] == level else start).extend(openings)
        elif any(d["role"] == "entrance" for d in room["doors"]):
            start.extend(openings)
        elif (kind == "treasury" or any(d["role"] == "exit" for d in room["doors"])
              or (kind == MINOTAUR_YARD and sum(not d.get("disabled") for d in room["doors"]) == 2)):
            # The final arena already has its own link to the exit.
            finish.extend(openings)
        else:
            branches.append((kind, openings))
    if not yards:
        return [[door for _, openings in ports for door in openings]]

    def distance(a, b):
        return min(abs(x-u) + abs(z-v) for x, z in (d["cell"] for d in a)
                   for u, v in (d["cell"] for d in b))

    sections = [start]
    maze_ports = []
    stores = [doors for kind, doors in branches if kind == "warehouse"]
    while yards:
        yard = min(yards, key=lambda item: distance(sections[-1], [item[1]]))
        yards.remove(yard)
        kind, entry, outlet = yard
        sections[-1].append(entry)
        maze_ports.append((entry, sections[-1]))
        if kind == MAZE_YARD5_FUNCTION_NAME and stores:
            store = min(stores, key=lambda doors: distance(doors, sections[-1]))
            stores.remove(store)
            branches.remove(("warehouse", store))
            sections[-1].extend(store)
        sections.append([outlet])
        maze_ports.append((outlet, sections[-1]))
    sections[-1].extend(finish)
    links = []
    for kind, openings in branches:
        # In a three-block gap, offset doors can share one transverse
        # corridor. A different door of the yard may be closer to a room
        # on the wrong side of the maze. Keep the whole yard on this leg.
        if short_links is not None and kind in JOINABLE_YARDS and len(openings) > 1:
            if link := _nearby_maze_link(maze_ports, openings):
                _, door, section, other = link
                maze_ports.remove((door, section))
                section.remove(door)
                section.extend(d for d in openings if d is not other)
                links.append([door, other])
                short_links.append((door["cell"], other["cell"]))
                continue
        min(sections, key=lambda section: distance(section, openings)).extend(openings)
    if via_yards:
        # A courtyard (or a chain of joined yards) already connects its
        # openings. Try reaching the maze through it instead of routing a
        # second path around it. Never move a yard across a mandatory maze.
        for door, section in maze_ports:
            if len(section) < 4:
                continue
            candidates = []
            for kind, openings in branches:
                if kind in JOINABLE_YARDS:
                    available = [d for d in openings if d in section]
                    if len(available) >= 2:
                        candidates.extend(available)
            if candidates:
                other = min(candidates, key=lambda d: distance([door], [d]))
                section.remove(door)
                section.remove(other)
                links.append([door, other])
    return sections + links


def _fixed_connections(rooms, reserved, doors, level):
    """Group touching corridors. A shared opening is already connected."""
    fixed = [r for r in rooms if r.get("fixed")]
    if not fixed:
        return None
    groups = {r["design_key"]: i for i, r in enumerate(fixed)}
    pairs = {}
    for room in fixed:
        cells = room["footprint"] & reserved
        if cells:
            raise _NoPassage(cells, detail=tr(
                "Закреплённый коридор перекрывает место для входа, окна или шахты маяка.",
                "A locked corridor covers space reserved for an entrance, window or beacon shaft."))
        for other in rooms:
            if room is other:
                continue
            overlap = (room["interior"] & other["footprint"]) | (other["interior"] & room["footprint"])
            if overlap:
                raise _PlacementError(tr("Этаж {0}. Закреплённый коридор пересекает «{1}» в X={2}, Z={3}.",
                                         "Floor {0}. A locked corridor overlaps {1} at X={2}, Z={3}.").format(
                    level+1, _placement_name(other), *min(overlap)),
                    {room["design_key"], other["design_key"]}, overlap, level)
    for room, _, door in doors:
        cells = set(_door_cells(door))
        for other in rooms if room.get("fixed") else fixed:
            if room is other or cells.isdisjoint(other["footprint"]):
                continue
            mate = next((d for r, _, d in doors if r is other and d["dir"] == OPPOSITE_DIRECTIONS[door["dir"]]
                         and set(_door_cells(d)) == cells), None)
            if mate is None:
                raise _NoPassage(cells, detail=tr(
                    "В X={0}, Z={1} проход упирается в стену. Совместите проёмы или откройте проход напротив.",
                    "The opening at X={0}, Z={1} meets a wall. Align the openings or open the opposite side.").format(
                        *door["cell"]))
            if other.get("fixed"):
                pairs[id(door)] = other["design_key"]
                if room.get("fixed"):
                    old, new = groups[room["design_key"]], groups[other["design_key"]]
                    groups = {k: new if v == old else v for k, v in groups.items()}
            else:
                pairs[id(door)] = room["design_key"]
    return groups, pairs


def _yard_connections(ports, groups, pairs, free):
    """Count paths through courtyards and their attached corridors as already connected."""
    groups = groups.copy()
    for room, openings in ports:
        if room["type"] not in JOINABLE_YARDS or len(openings) < 2:
            continue
        # Direct joins and short links have already pooled the yard's doors.
        # A locked corridor touching any of them extends the same network.
        attached = {groups[pairs[id(d)]] for d in openings if id(d) in pairs}
        group = min(attached, default=len(groups))
        if len(attached) > 1:
            for old in sorted(attached - {group}):
                free[group].extend(free.pop(old, []))
            groups = {key: group if g in attached else g for key, g in groups.items()}
        key = room["design_key"]
        groups[key] = group
        for door in openings:
            if id(door) not in pairs:
                free[group].append(door)
                pairs[id(door)] = key
    return groups, pairs


def _fixed_sections(sections, network, free, split, *, pair_locked=False):
    """Connect each locked component within one leg of the mandatory maze route."""
    groups, pairs = network
    targets = {}
    remaining = [[] for _ in sections]
    for i, section in enumerate(sections):
        for door in section:
            if id(door) not in pairs:
                remaining[i].append(door)
                continue
            group = groups[pairs[id(door)]]
            if targets.setdefault(group, i) != i:
                raise _NoPassage(_door_cells(door), detail=tr(
                    "Закреплённый коридор обходит обязательный двор-лабиринт.",
                    "A locked corridor bypasses a required courtyard maze."))

    def distance(a, b):
        x, z = a["cell"]
        u, v = b["cell"]
        return abs(x-u)+abs(z-v)

    attached = [set() for _ in sections]
    for group in sorted(set(groups.values())):
        ends = free[group]
        i = targets.get(group)
        if i is None:
            if not ends:
                raise _NoPassage((), detail=tr("У закреплённых коридоров нет выхода к комнатам.",
                                               "The locked corridors have no opening to the rooms."))
            i = min(range(len(sections)), key=lambda j: min(
                (distance(a, b) for a in ends for b in sections[j]), default=math.inf))
        attached[i].add(group)

    result = []
    for other, components in zip(remaining, attached):
        if not components:
            result.append(other)
            continue
        for group in sorted(components):
            if not free[group] and (other or len(components) > 1):
                raise _NoPassage((), detail=tr(
                    "Все проходы закреплённого коридора заняты. Откройте ещё один для остальных комнат.",
                    "All locked corridor openings are occupied. Open another for the remaining rooms."))
        # Reserve links between separate components before routing branches.
        # Pairing even offset doors lets a locked corridor carry the route
        # between two landings without a parallel path around it. Never use
        # the last two openings if other components still need a connection.
        groups_left = [free[g].copy() for g in sorted(components)]
        while split and len(groups_left) > 1:
            links = ((distance(a, b), i, j, a, b)
                     for i, left in enumerate(groups_left)
                     for j, right in enumerate(groups_left) if j > i
                     and (len(left)+len(right) > 2 or (len(groups_left) == 2 and not other))
                     for a in left for b in right
                     if pair_locked or (a["dir"] == OPPOSITE_DIRECTIONS[b["dir"]]
                                        and distance(a, b) > CORRIDOR_MIN_LENGTH
                                        and _advance(a["cell"], a["dir"], distance(a, b)) == b["cell"]))
            link = min(links, key=lambda l: l[0], default=None)
            if link is None:
                break
            _, i, j, a, b = link
            result.append([a, b])
            groups_left[i].extend(groups_left.pop(j))
            groups_left[i].remove(a)
            groups_left[i].remove(b)
        ends = [d for group in groups_left for d in group]
        if not ends:
            continue
        if len(ends)+len(other) < 2:
            raise _NoPassage(_door_cells(ends[0]), detail=tr(
                "Лишний проход ведёт наружу. Закройте его или добавьте помещение.",
                "An unconnected opening leads outside. Close it or add another room."))
        # When both ends of a locked straight are free, route each side
        # independently instead of building a second path around the straight.
        if split and len(groups_left) == 1 and 1 < len(ends) <= len(other):
            branches = [[end] for end in ends]
            for branch in branches:
                door = min(other, key=lambda d: distance(branch[0], d))
                other.remove(door)
                branch.append(door)
            for door in other:
                min(branches, key=lambda b: distance(b[0], door)).append(door)
            # Facing openings five to seven blocks apart fit one straight,
            # but their approach centres are too close for two junctions.
            # Keep each branch's natural order and reroute only the excess.
            available = [b for b in branches if _straight_distance(b[0], b[1], (), maximum=7) not in (5, 6, 7)]
            if available:
                for branch in branches:
                    if branch not in available:
                        for door in branch[2:]:
                            min(available, key=lambda b: distance(b[0], door)).append(door)
                        del branch[2:]
            result.extend(branches)
        else:
            result.append(other + ends)
    return result


def _corridor_inputs(rooms, bounds):
    """Collect fixed obstacles and doorways once per floor."""
    reserved = {(x, z) for a, b, c, d, other, _ in bounds if other
                for x in range(a, c+1) for z in range(b, d+1)}
    solid = {cell for r in rooms for cell in r["footprint"]}
    reserved.update(cell for r in rooms for cell in r["protected"])
    doors = []
    for room in rooms:
        for i, door in enumerate(room["doors"]):
            if door["role"] and room["type"] != "treasury":
                reserved.update(_exit_clear_cells(door))
                continue
            if door["used"] and room["type"] != STAIRCASE_FUNCTION_NAME:
                continue
            if room["type"] == "pantry" or door.get("disabled"):
                continue
            doors.append((room, i, door))

    obstacles = _around(solid, 1) | _around(reserved, 2)
    # A bridge has no side walls to share with an adjacent corridor.
    for room in rooms:
        if room["type"] in MAZE_BRIDGE_TYPES:
            obstacles.update(_around(room["interior"], 2))
    return solid, reserved, doors, obstacles


def _door_hall(door, length):
    """Align the double door with the middle of the long wall of a type 4."""
    face = LEFT_DIRECTIONS[door["dir"]]
    template = _room_geometry(CORRIDOR4_FUNCTION_NAME, face, (0, 0), length, door_side="left")
    x, z = min(_door_cells(door))
    u, v = min(_door_cells(template["doors"][2]))
    hall = _room_geometry(CORRIDOR4_FUNCTION_NAME, face, (x-u, z-v), length, door_side="left")
    hall["doors"][2]["used"] = True
    return hall


def _hall_options(door, solid, reserved, obstacles, landings=None):
    options = []
    blocked = set()
    for length in (*CORRIDOR4_LENGTHS, 4):
        # Only try the compact landing in tight spaces. Adding another pair
        # of ends to every staircase multiplies the hall combinations.
        if length == 4 and options:
            break
        hall = _door_hall(door, length)
        if hall["interior"] & solid or hall["footprint"] & reserved:
            blocked.update(hall["footprint"])
            continue
        for end in range(2):
            port = hall["doors"][end]
            node = _advance(port["cell"], port["dir"], 2)
            landing = (port["cell"], OPPOSITE_DIRECTIONS[port["dir"]])
            flush = landings and landing in landings
            if not flush and node in obstacles:
                blocked.update(_around((node,), 2))
                continue
            # Each candidate retains its own set of open doors.
            doors = [d.copy() for d in hall["doors"]]
            doors[end]["used"] = True
            if flush:
                return [(dict(hall, doors=doors), end)]
            options.append((dict(hall, doors=doors), end))
    if not options:
        raise _NoPassage(blocked, detail=tr(
            "У двойной двери в X={0}, Z={1} нет места для секции типа 4 с доступным выходом. "
            "Освободите место перед дверью и у одного из торцов секции.",
            "The double door at X={0}, Z={1} needs a type 4 corridor with an accessible end. "
            "Clear the doorway and one end of the corridor.").format(*door["cell"]))
    return options


def _design_corridors(rooms, inputs, rng, bend_chance, clearance, level, halls=None, reverse=False,
                      from_exit=False, short_links=None, search_limit=None, network=None, split=False, start=0,
                      via_yards=False, pair_locked=False):
    solid, reserved, doors, obstacles = inputs
    solid = solid.copy()
    choices = iter(halls) if halls is not None else None
    parts, ports, branch = [], [], []
    free = defaultdict(list)
    joined = {}
    paired = network[1] if network else {}
    for room, index, door in doors:
        port = door
        if id(door) in paired and room.get("fixed"):
            continue
        if door.get("extra_cells") and id(door) not in paired:
            if choices is None:
                hall = _door_hall(door, rng.choice(CORRIDOR4_LENGTHS))
            else:
                hall, end = next(choices)
            if hall["interior"] & solid or hall["footprint"] & reserved:
                raise _NoPassage(hall["footprint"])
            port = hall["doors"][rng.randrange(2) if choices is None else end]
            parts.append(hall)
            solid.update(hall["footprint"])
        elif (bend_chance and room["type"] in (*MAZE_ROOM_TYPES, *MAZE_COURTYARD_TYPES)
              and index != room.get("exit_branch") and rng.random() < bend_chance):
            # A bend goes directly from a room door to the network. Its second
            # opening is mandatory, including when both doors of a yard get bends.
            for turn in rng.sample(CORRIDOR5_TURN_SIDES, 2):
                bend = _attach_candidate(room, index, CORRIDOR5_FUNCTION_NAME,
                                         rng.choice(CORRIDOR5_LENGTHS), rooms + parts,
                                         width=rng.choice(CORRIDOR5_WIDTHS), turn_side=turn)
                if bend is None or bend["footprint"] & reserved:
                    continue
                port = bend["doors"][1]
                bend["doors"][0]["used"] = True
                parts.append(bend)
                solid.update(bend["footprint"])
                break
        if port is not door:
            port["used"] = True
        if room.get("fixed"):
            free[network[0][room["design_key"]]].append(port)
        elif index == room.get("exit_branch"):
            branch.append(port)
        elif "yard_group" in room:
            group = room["yard_group"]
            if group not in joined:
                joined[group] = []
                ports.append((room, joined[group]))
            joined[group].append(port)
        else:
            if not ports or ports[-1][0] is not room:
                ports.append((room, []))
            ports[-1][1].append(port)

    blocked = obstacles | _around((cell for part in parts for cell in part["footprint"]), 1)
    if halls is not None:
        parts.extend(_link_nearby_yards(ports, blocked, short_links))
    left, top, right, bottom = _maze_bounds([{"footprint": blocked}])
    limits = left-16, top-16, right+16, bottom+16
    sections = _route_sections(ports, level, short_links, via_yards=via_yards)
    if halls is None and clearance > 3:
        for section in sections:
            rng.shuffle(section)
        rng.shuffle(sections)
    elif from_exit:
        # A passage laid first may cut off a later pair of maze openings.
        sections.reverse()
    if branch:
        sections.insert(0, branch)
    if network:
        # A hall against a locked corridor already has its connection. Route
        # the remaining openings instead of putting a junction inside the hall.
        groups, pairs = network
        attached = {d["cell"]: (r["design_key"], d) for r, _, d in doors
                    if r.get("fixed") and id(d) not in pairs and not d.get("extra_cells")}
        pairs = pairs.copy()
        for section in sections:
            for port in section:
                if port["cell"] in attached:
                    key, mate = attached[port["cell"]]
                    pairs[id(port)] = key
                    free[groups[key]].remove(mate)
        network = groups, pairs
    if via_yards and len(sections) == 1:
        # With no mandatory maze, route separate branches to the different
        # sides of a yard just as we do for the ends of a locked corridor.
        groups, pairs = network or ({}, {})
        network = _yard_connections(ports, groups, pairs, free)
        split = True
    if network:
        sections = _fixed_sections(sections, network, free, split, pair_locked=pair_locked)
    hall_ends = {d["cell"] for part in parts if part["type"] == CORRIDOR4_FUNCTION_NAME
                 for d in part["doors"][:2] if d["used"]}
    for i, section in enumerate(sections):
        if reverse:
            section.reverse()
        if start and len(section) > 2:
            index = start % len(section)
            section = section[index:] + section[:index]
        # Reserve the approaches of the remaining sections before routing this one.
        approaches = _around((_advance(d["cell"], d["dir"], 2)
                              for later in sections[i+1:] for d in later), clearance)
        passage = _passage_sections(section, blocked | approaches, limits, clearance, short_links, search_limit,
                                    hall_ends=hall_ends, compact=halls is not None)
        parts.extend(passage)
        if i+1 < len(sections):
            blocked.update(_around((cell for r in passage for cell in r["footprint"]), 1))
    # Double-door halls and compact links can be placed outside the path search.
    for room in rooms:
        if room["type"] in MAZE_BRIDGE_TYPES:
            for part in parts:
                if overlap := room["interior"] & part["footprint"]:
                    raise _NoPassage(overlap)
    for part in parts:
        part.update(y=0, floor_y=0)
    return parts


def _routing_options(inputs, network):
    solid, reserved, doors, obstacles = inputs
    paired = network[1] if network else {}
    landings = {(d["cell"], d["dir"]) for r, _, d in doors if r.get("fixed")
                and id(d) not in paired and not d.get("extra_cells")}
    return [_hall_options(d, solid, reserved, obstacles, landings) for _, _, d in doors
            if d.get("extra_cells") and id(d) not in paired]


def _best_design_corridors(rooms, bounds, level, rng=None):
    """Use seeded variety on automatic floors and fixed routing choices on edited floors."""
    inputs = _corridor_inputs(rooms, bounds)
    doors = [door for _, _, door in inputs[2]]
    network = _fixed_connections(rooms, inputs[1], inputs[2], level)
    multiple_groups = network and len(set(network[0].values())) > 1
    best = None
    failure = None

    def consider(chance, clearance, halls=None, reverse=False, from_exit=False, search_limit=None):
        nonlocal best, failure
        # On edited floors also try joining a branch close to a junction. Only
        # repeat the search with standard spans if a short link changed a path.
        if multiple_groups and rng is None:
            try_spans(chance, clearance, halls, reverse, from_exit, search_limit, True, pair_locked=True)
        for split in ((True, False) if network else (False,)):
            try_spans(chance, clearance, halls, reverse, from_exit, search_limit, split)

    def try_spans(chance, clearance, halls, reverse, from_exit, search_limit, split, *, pair_locked=False):
        nonlocal best, failure
        for short_links in (([], None) if rng is None else (None,)):
            _check_move_time()
            try:
                parts = _design_corridors(rooms, inputs, rng, chance, clearance, level, halls, reverse,
                                          from_exit, short_links, search_limit, network, split, pair_locked=pair_locked)
            except _NoPassage as error:
                if not search_limit and not short_links and not chance and clearance == 3 and failure is None:
                    failure = error.cells, error.detail
            else:
                score = _route_score(parts) if multiple_groups else _corridor_score(parts)
                if best is None or score < best[0]:
                    best = score, parts, halls
            if not short_links:
                break

    if rng is not None:
        for chance, clearance in ((0.5, 3), (0, 3), (0.25, 5), (0, 6)):
            consider(chance, clearance)
            if best:
                break
    else:
        # Fixed order also breaks equal scores independently of the seed.
        options = _routing_options(inputs, network)
        mazes = [r for r in rooms if r["type"] in ROUTE_MAZES]
        # Only a through maze splits the route into sections whose order matters.
        directions = (False, True) if any("maze_entry" in r for r in mazes) else (False,)
        count = math.prod(map(len, options))
        variants = 2 * len(CORRIDOR4_LENGTHS)
        # Even a dead-end maze can require a long detour around its walls.
        # Try both ends of the shortest halls before varying every length.
        if mazes and count > variants:
            shortest = [[option for option in group if option[0]["length"] == group[0][0]["length"]]
                        for group in options]
            if math.prod(map(len, shortest)) <= 8:
                for from_exit in directions:
                    for halls in product(*shortest):
                        for reverse in (False, True):
                            consider(0, 3, halls, reverse, from_exit, search_limit=4096)
                    if best:
                        return best[1], doors
        orders = [(3, from_exit) for from_exit in directions] + [(5, False), (6, False)]
        for clearance, from_exit in orders:
            if count <= variants ** 3:
                # With three halls the best combination can require changing
                # every hall at once. Bound the work per path, not by wall time.
                for halls in product(*options):
                    for reverse in (False, True):
                        consider(0, clearance, halls, reverse, from_exit,
                                 search_limit=512 if count > variants ** 2 else None)
            if best:
                break
            if count <= variants ** 2:
                continue
            # With more combinations, allow a deeper search per hall instead
            # of trying every combination. Retry without a cap if none connected.
            for search_limit in ((3072, None) if count > variants ** 3 else (None,)):
                # Start with individually usable openings, then optimise one hall at a time.
                halls = tuple(group[0] for group in options)
                for i, group in enumerate(options):
                    for option in group:
                        if best and halls is best[2] and option is halls[i]:
                            continue
                        trial = halls[:i] + (option,) + halls[i+1:]
                        for reverse in (False, True):
                            consider(0, clearance, trial, reverse, from_exit, search_limit=search_limit)
                    if best:
                        halls = best[2]
                if best:
                    break
            if best:
                break
    if not best:
        cells, detail = failure
        raise _NoPassage(cells, detail=detail)
    return best[1], doors


def _route_edited_floor(plan, level, rooms, bounds, seed, color):
    """Keep windows where possible, but never reject a valid passage for a window."""
    try:
        return _best_design_corridors(rooms, bounds, level)
    except _NoPassage:
        windowed = [r for r in rooms if r["type"] in _WINDOW_ROOMS and r["protected"]]
        if not windowed:
            raise
    for room in windowed:
        room["protected"] = set()
    parts, doors = _best_design_corridors(rooms, bounds, level)
    _fit_floor_windows(plan, level, rooms, seed, color, parts)
    return parts, doors


def _route_fixed_floor(plan, level, rooms, bounds, seed, color, dungeon, attempt):
    specs = plan.corridors[level]
    fixed = [_fixed_corridor(spec, level, key) for key, spec in specs.items()]
    # Locking sections of a valid layout must leave all their neighbours in
    # place. Reuse that layout if it still satisfies every fixed constraint.
    pinned = {k: s for k, s in specs.items() if s.get("automatic")}
    if pinned:
        trial = copy.deepcopy(rooms)
        original_rooms = trial.copy()
        manual = {k: s for k, s in specs.items() if k not in pinned}
        try:
            if manual:
                base = copy.copy(plan)
                base.corridors = plan.corridors.copy()
                base.corridors[level] = manual
                parts, doors = _route_fixed_floor(base, level, trial, bounds, seed, color, dungeon, attempt)
            elif _edited_floor(plan, level):
                parts, doors = _route_edited_floor(plan, level, trial, bounds, seed, color)
            else:
                parts, doors = _best_design_corridors(trial, bounds, level,
                                                      random.Random(f"{seed}:corridors:{level}:{attempt}"))
        except _PlacementError:
            pass
        else:
            matches = {_corridor_center(p): p for p in parts}
            if all(tuple(s["position"]) in matches
                   and _corridor_spec(matches[tuple(s["position"])]) == {k: v for k, v in s.items() if k != "automatic"}
                   for s in pinned.values()) and len({tuple(s["position"]) for s in pinned.values()}) == len(pinned):
                for room in fixed:
                    if room["design_key"][1] in pinned:
                        matches[room["anchor"]].update(design_key=room["design_key"], anchor=room["anchor"], fixed=True)
                # Preserve the shared shaft object across floors.
                for original, candidate in zip(rooms, original_rooms):
                    original.update(candidate)
                rooms[:0] = trial[:len(manual)]
                return parts, doors
    rooms[:0] = fixed
    if not _edited_floor(plan, level) and not dungeon:
        _fit_floor_windows(plan, level, rooms, seed, color)
    return _route_edited_floor(plan, level, rooms, bounds, seed, color)


class _DesignedLayout(list):
    """Keep the successful placement attempt and its replaceable sections for the editor."""

    def __init__(self, floors, attempt):
        super().__init__(floors)
        self.attempt = attempt
        self.routed = []

    def for_preview(self):
        # Keep the routed floors before the preview adds supplies, door roles
        # and per-floor stair heights. Geometry stays shared and read-only.
        preview = _DesignedLayout([], self.attempt)
        preview.source = self
        preview.routed = self.routed
        for floor in self:
            rooms = []
            for room in floor:
                item = dict(room, doors=[d.copy() for d in room["doors"]])
                kind = room["type"]
                if kind in ("armory", "library", "warehouse", "kitchen"):
                    item[kind] = copy.deepcopy(room[kind])
                rooms.append(item)
            preview.append(rooms)
        return preview


def _route_signature(rooms, bounds, fixed, dungeon):
    # Ignore furniture and other floors unless they affect this floor's obstacles.
    data = [(r["type"], r.get("design_key"), r["origin"], r["face"], r.get("width"), r.get("length"),
             r.get("maze_entry"), r.get("exit_branch"), sorted(r["protected"]),
             [(d["cell"], d["dir"], d.get("disabled", False), d["role"]) for d in r["doors"]])
            for r in rooms]
    raw = json.dumps([data, [b for b in bounds if b[4]], fixed, dungeon], sort_keys=True)
    return hashlib.sha256(raw.encode()).hexdigest()


def _valid_route(route):
    return (isinstance(route, dict) and isinstance(route.get("signature"), str)
            and isinstance(route.get("locks"), list) and all(isinstance(k, str) for k in route["locks"])
            and isinstance(route.get("halls"), list)
            and all(type(n) is int and n >= 0 for n in route["halls"])
            and type(route.get("start")) is int and route["start"] >= 0
            and type(route.get("via_yards", False)) is bool
            and type(route.get("pair_locked", False)) is bool
            and type(route.get("clearance")) is int and route["clearance"] in (3, 5, 6)
            and all(type(route.get(key)) is bool for key in
                    ("reverse", "from_exit", "short", "split", "refit")))


def _route_setup(rooms, bounds, fixed, level, refit):
    # Locked sections always remain obstacles, even if originally automatic.
    work = [_fixed_corridor(spec, level, key) for key, spec in fixed.items()]
    work.extend(dict(r, protected=set()) if refit and r["type"] in _WINDOW_ROOMS else r for r in rooms)
    inputs = _corridor_inputs(work, bounds)
    network = _fixed_connections(work, inputs[1], inputs[2], level)
    return work, inputs, network, _routing_options(inputs, network)


def _try_route(setup, level, route):
    work, inputs, network, options = setup
    if len(route["halls"]) != len(options) or any(i >= len(group) for i, group in zip(route["halls"], options)):
        raise _NoPassage(())
    halls = [group[i] for i, group in zip(route["halls"], options)]
    return _design_corridors(work, inputs, None, 0, route["clearance"], level, halls,
                             route["reverse"], route["from_exit"], [] if route["short"] else None,
                             4096, network, route["split"], start=route["start"],
                             via_yards=route.get("via_yards", False), pair_locked=route.get("pair_locked", False))


def _restore_route(plan, level, rooms, bounds, seed, color, dungeon):
    route = plan.optimized_routes[level]
    if not route:
        return
    # Locking an optimized section should not move its neighbours. Replay
    # the search with the original locks, then match any newly pinned parts.
    fixed = {k: s for k, s in plan.corridors[level].items() if k in route["locks"]}
    if route["signature"] != _route_signature(rooms, bounds, fixed, dungeon):
        return
    try:
        setup = _route_setup(rooms, bounds, fixed, level, route["refit"])
        parts = _try_route(setup, level, route)
    except _PlacementError:
        # A future change to the templates can invalidate a saved choice.
        return
    for key, spec in plan.corridors[level].items():
        if key in fixed:
            continue
        part = next((p for p in parts if not p.get("fixed") and _corridor_center(p) == tuple(spec["position"])), None)
        if (not spec.get("automatic") or not part
                or _corridor_spec(part) != {k: v for k, v in spec.items() if k != "automatic"}):
            return
        part.update(design_key=(level, key), anchor=tuple(spec["position"]), fixed=True)
    work, inputs, _, _ = setup
    if route["refit"]:
        _fit_floor_windows(plan, level, work, seed, color, parts)
    rooms[:] = work
    return parts, [door for _, _, door in inputs[2]]


def _route_score(parts):
    # For a connected graph, twice the cycle count differs from the sum
    # of degree minus two only by a constant. All room and locked doors stay fixed.
    cycles = sum(sum(d["used"] for d in p["doors"]) - 2 for p in parts)
    length, turns, _, count = _corridor_score(parts)
    return cycles, length, turns, count


def _window_score(rooms):
    return -sum(len(r["protected"] & r["footprint"]) for r in rooms if r["type"] in _WINDOW_ROOMS)


def _route_trials(setup, refit):
    work, inputs, network, options = setup
    directions = (False, True) if any("maze_entry" in r for r in work) else (False,)
    splits = (True, False) if network else (False,)
    multiple_groups = network and len(set(network[0].values())) > 1
    yard_doors = [r.get("yard_group", r["design_key"]) for r, _, _ in inputs[2] if r["type"] in JOINABLE_YARDS]
    through_yard = len(yard_doors) > len(set(yard_doors))
    # Explore both ends of each hall before varying several lengths at once.
    choices = [range(len(group)) for group in options]
    first = (0,) * len(options)
    singles = [first] + [first[:i] + (n,) + first[i+1:] for i, group in enumerate(choices) for n in group if n]
    starts = range(min(12, len(inputs[2]))) if len(inputs[2]) > 2 else (0,)
    for start in starts:
        for clearance in (3, 5, 6) if len(directions) > 1 or len(inputs[2]) > 3 else (3,):
            for halls in singles if start or clearance != 3 else _hall_trials(singles, choices):
                for reverse, from_exit, split, short in product((False, True), directions, splits, (True, False)):
                    trial = dict(halls=list(halls), clearance=clearance, start=start, reverse=reverse,
                                 from_exit=from_exit, short=short, split=split, refit=refit)
                    if split and multiple_groups:
                        yield dict(trial, pair_locked=True)
                    if through_yard and short and (len(directions) > 1 or split or not network):
                        yield dict(trial, via_yards=True)
                    yield trial


def _hall_trials(singles, choices):
    yield from singles
    for indices in product(*choices):
        if sum(i != 0 for i in indices) > 1:
            yield indices


def _optimize_floor(plan, level, rooms, bounds, layout, seed, color, dungeon):
    fixed = plan.corridors[level]
    best = _route_score(layout.routed[level]) + (_window_score(layout[level]),)
    winner = None
    searches = []
    try:
        for refit in (False, True):
            _check_move_time()
            if refit and (dungeon or not any(r["type"] in _WINDOW_ROOMS and r["protected"] for r in rooms)):
                continue
            try:
                setup = _route_setup(rooms, bounds, fixed, level, refit)
            except _PlacementError:
                continue
            searches.append((setup, _route_trials(setup, refit)))
        # Interleave window-preserving and window-refitting candidates.
        while searches:
            for setup, trials in searches.copy():
                _check_move_time()
                trial = next(trials, None)
                if trial is None:
                    searches.remove((setup, trials))
                    continue
                try:
                    parts = _try_route(setup, level, trial)
                except _NoPassage:
                    continue
                score = _route_score(parts)
                if score > best[:4]:
                    continue
                fitted = setup[0]
                if trial["refit"]:
                    fitted = copy.deepcopy(fitted)
                    _fit_floor_windows(plan, level, fitted, seed, color, parts)
                score += (_window_score(fitted),)
                if score < best:
                    winner, best = trial, score
    except _MoveTimeout:
        pass  # Use the best complete route found within this floor's budget.
    if winner:
        winner["locks"] = list(fixed)
        winner["signature"] = _route_signature(rooms, bounds, fixed, dungeon)
    return winner


def _optimized_plan(plan, layout, levels, seed, color, dungeon, progress, seconds=OPTIMIZE_FLOOR_SECONDS):
    """Return a separate plan. Cancellation must never commit a partial batch."""
    result = copy.copy(plan)
    result.optimized_routes = plan.optimized_routes.copy()
    rooms, bounds = _design_rooms(plan, seed, color, dungeon, layout.attempt)
    for level in levels:
        _check_move_time()
        progress(level)
        token = _move_deadline.set(monotonic() + seconds)
        try:
            winner = _optimize_floor(plan, level, rooms[level], bounds[level], layout, seed, color, dungeon)
        finally:
            _move_deadline.reset(token)
        if winner:
            result.optimized_routes[level] = winner
    _check_move_time()
    return result


def _design_layout(plan, seed, color, dungeon, *, previous=None, changed=None):
    attempts = (previous.attempt,) if previous is not None else range(4)
    for attempt in attempts:
        _check_move_time()
        floors, occupied = _design_rooms(plan, seed, color, dungeon, attempt)
        floors = _DesignedLayout(floors, attempt)
        try:
            for i, rooms in enumerate(floors):
                if previous is not None and i not in changed:
                    # A new corridor above a courtyard may change its roof.
                    # Retain the layout and recompute only the clearance below.
                    floors[i] = [r.copy() if r["type"] in MAZE_COURTYARD_TYPES else r for r in previous[i]]
                    for room in floors[i]:
                        if room["type"] in MAZE_COURTYARD_TYPES:
                            room.pop("clearance", None)
                    floors.routed.append(previous.routed[i])
                    continue
                try:
                    restored = _restore_route(plan, i, rooms, occupied[i], seed, color, dungeon)
                    if restored:
                        parts, doors = restored
                    elif plan.corridors[i]:
                        parts, doors = _route_fixed_floor(plan, i, rooms, occupied[i], seed, color, dungeon, attempt)
                    elif _edited_floor(plan, i):
                        parts, doors = _route_edited_floor(plan, i, rooms, occupied[i], seed, color)
                    else:
                        rng = random.Random(f"{seed}:corridors:{i}:{attempt}")
                        parts, doors = _best_design_corridors(rooms, occupied[i], i, rng)
                except _NoPassage as error:
                    blocked = error.cells
                    keys = {r["design_key"] for r in rooms if "design_key" in r
                            and (blocked & r["footprint"] or blocked & r["protected"])}
                    reserved = {key for a, b, c, d, other, key in occupied[i] if other
                                and any(a <= x <= c and b <= z <= d for x, z in blocked)}
                    names = [_placement_name(r) for r in rooms if r.get("design_key") in keys]
                    detail = error.detail or tr(
                        "Не удалось соединить проходы. Раздвиньте помещения у дверей.",
                        "Could not connect the passages. Leave more room by the doors.")
                    if names:
                        detail += tr(" Рядом — {0}.", " Nearby — {0}.").format(", ".join(names))
                    for owner, key in sorted(reserved):
                        name = tr("Вход", "Entrance") if key == "entrance" else tr("Шахта маяка", "Beacon shaft")
                        detail += tr(" Здесь зарезервировано место под «{0}» с этажа {1}.",
                                     " Space here is reserved for {0} on floor {1}.").format(name, owner+1)
                    raise _NoPassage(blocked, i, keys | reserved, detail)
                for door in doors:
                    door["used"] = True
                # Rooms finish their own doorways after the adjoining corridor walls.
                for room in rooms:
                    if "design_key" in room:
                        owner, key = room["design_key"]
                        room["object_moves"] = plan.object_moves[owner].get(key, {})
                floors.routed.append([p for p in parts if not p.get("fixed")])
                rooms[:0] = parts
            if not dungeon:
                _courtyard_clearance(floors)
            return floors
        except _NoPassage:
            if previous is not None or attempt == 3:
                raise


def _design_stair_base(room, dungeon):
    """The shaft starts on the physically lower of the two connected floors."""
    return room["design_key"][0] + int(dungeon)


def _design_build(plan, seed, face, rng, color, stage, dungeon, interior, roof_exit):
    floors = _design_layout(plan, seed, color, dungeon)
    for i, rooms in enumerate(floors):
        y = (-1 if dungeon else 1)*i*FLOOR_HEIGHT
        floors[i] = [room for room in rooms if room["type"] != STAIRCASE_FUNCTION_NAME
                     or _design_stair_base(room, dungeon) == i]
        for room in floors[i]:
            room.update(y=y, floor_y=y, dungeon=dungeon)
    rooms, total = _finish_maze_plan(floors, [], rng, color, seed, plan, stage, dungeon=dungeon)
    if interior:
        distribute_trapdoors(rooms, dungeon=dungeon)
    if roof_exit and not dungeon:
        _add_roof_exit(rooms)
    start = next(r for r in rooms if any(d["role"] == "entrance" for d in r["doors"]))
    # Align the whole plan with the player's gaze through the rotated entrance.
    x, z = _rotate_cell(start["origin"], DIR_INDEX[face] - DIR_INDEX[start["face"]])
    return _transform_placements(rooms, start["face"], face, (-x, -z)), total


def _plan_maze_for_build(
    seed: int | None,
    face: str,
    rooms_count: int | None,
    flag_color: str | None = None,
    progress: Callable[[int, int], None] | None = None,
    floors: int = MAZE_DEFAULT_FLOORS,
    retry: RetryPlanning | None = None,
    stage: StageReporter = _ignore_stage,
    room_plan: RoomPlan | None = None,
    roof_exit: bool = False,
    interior: bool = True,
    monsters: bool = False,
    dungeon: bool = False,
) -> tuple[list[dict], int]:
    """Планирует канонический лабиринт и возвращает (комнаты, число комнат).

    Число комнат считается без коридоров (--rooms).
    """
    if rooms_count is None:
        rooms_count = MAZE_MIN_ROOMS
    layout_rng = random.Random(seed) if seed is not None else random.Random()
    # При одном seed смена цвета не должна менять планировку и свечи.
    default_color = layout_rng.choice(BANNER_COLORS)
    resolved_flag_color = flag_color or default_color
    if floors < 1:
        raise ValueError(tr("Количество этажей должно быть положительным", "Floor count must be positive"))
    if room_plan is not None:
        rooms_count = plan_count(room_plan)
        floors = len(room_plan)
    if isinstance(room_plan, DesignedPlan):
        return _design_build(room_plan, seed if seed is not None else layout_rng.getrandbits(64),
                             face, layout_rng, resolved_flag_color, stage, dungeon, interior, roof_exit)
    distinct = min(floors - 1, len(SPIRAL_STAIRCASE_TYPES))
    transitions = layout_rng.sample(SPIRAL_STAIRCASE_TYPES, distinct)
    for _ in range(floors - 1 - distinct):
        transitions.append(layout_rng.choice(SPIRAL_STAIRCASE_TYPES))
    distribution = (_floor_rooms(rooms_count, floors, layout_rng) if room_plan is None
                    else planned_floors(room_plan, layout_rng))
    if interior:
        if room_plan is None:
            distribution = _place_overgrown_yards(distribution)
        distribution = [_warehouse_positions(floor) for floor in distribution]
    if dungeon:
        distribution = [replace(floor, dungeon=True) for floor in distribution]
    fallback = None
    completed = 0
    retried_trapdoors = False

    def search(on_retry):
        offset = completed

        def report(done, total):
            nonlocal completed
            completed = offset + done
            if progress is not None:
                progress(completed, offset + total)

        plans = _search_floor_plans(
            distribution, transitions, rooms_count, face, layout_rng, resolved_flag_color,
            report, on_retry, stage, require_short=room_plan is None, dungeon=dungeon,
        )
        result = _finish_maze_plan(
            plans, transitions, layout_rng, resolved_flag_color, seed, room_plan, stage,
            dungeon=dungeon, monsters=monsters,
        )
        return result, distribute_trapdoors(result[0], dungeon=dungeon) if interior else []

    while True:
        try:
            result, missing = search(retry if fallback is None else None)
        except FloorPlanningError:
            if fallback is None:
                raise
        else:
            if missing and not retried_trapdoors:
                retried_trapdoors = True
                try:
                    result, missing = search(None)
                except FloorPlanningError:
                    # Если новую планировку собрать не удалось, предлагаем первую.
                    pass
            if missing:
                if dungeon:
                    missing = [(floors + 1 - level, side) for level, side in missing]
                sides = ", ".join(
                    tr("{0} двора на этаже {1}", "{0} the courtyard on floor {1}").format(
                        tr(side, "before" if side == "до" else "after"), level)
                    for level, side in missing
                )
                reason = tr("Нет доступного люка {0}.", "No accessible trapdoor {0}.").format(sides)
                if retry is not None and retry(reason, floors * _passes_per_floor(floors)):
                    continue
                if retry is None:
                    print(tr("Предупреждение! {0}", "Warning! {0}").format(reason), file=sys.stderr)
            if dungeon:
                return _anchor_dungeon(result[0], face), result[1]
            if not roof_exit or floors == 1 or _add_roof_exit(result[0]):
                return result
            if fallback is None:
                fallback = result
        # Сохраняем готовый лабиринт. Новой серии нужны свежие кандидаты,
        # иначе сортировка может снова выбрать ту же компактную планировку.
        if retry is None or not retry(None, floors * _passes_per_floor(floors)):
            return fallback


def _finish_maze_plan(plans, transitions, layout_rng, resolved_flag_color, seed, room_plan, stage, *, dungeon=False, monsters=False):
    floors = len(plans)
    stage(71, Text("Размещение предметов и лестниц", "Placing items and stairs"))
    designed = isinstance(room_plan, DesignedPlan)
    if room_plan is not None and not designed:
        room_plan = _final_yards(room_plan)
    for level, plan in enumerate(plans):
        if room_plan is not None and not designed:
            _assign_monsters(plan, room_plan[level])
        distribute_floor_supplies(plan)
        for room in plan:
            for door in room["doors"]:
                if ((door["role"] == "entrance" and level > 0)
                        or (door["role"] == "exit" and level < floors - 1)):
                    door["role"] = None
    # Строим сверху вниз, шахту после стен обоих этажей.
    placements = [room for plan in (plans if dungeon else reversed(plans)) for room in plan]
    required = {*MAZE_CORRIDOR_ROOM_TYPES, *transitions}
    if designed:
        # A manually connected floor may consist entirely of bends and junctions.
        required = set()
        if room_plan.treasury:
            required.add("treasury")
        if floors > 1:
            required.add(STAIRCASE_FUNCTION_NAME)
    elif room_plan is None:
        required.update(MAZE_ROOM_TYPES)
    else:
        planned_yards = {kind for rows in room_plan for kind, *_ in rows
                         if kind in MAZE_COURTYARD_TYPES}
        if planned_yards:
            required.difference_update(MAZE_COURTYARD_TYPES.keys() - planned_yards)
    if floors > 1:
        _add_short_stairs(placements, layout_rng, dungeon=dungeon)
        if room_plan is None:
            required.add(STAIRCASE3_FUNCTION_NAME)
    missing = required.difference(room["type"] for room in placements)
    if missing:
        raise RuntimeError(f"В лабиринте отсутствуют обязательные типы: {sorted(missing)}")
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
    torch_rng = random.Random(f"{seed}:maze_torches" if seed is not None else None)
    # Один рычаг на весь лабиринт. В ручном плане складов может не быть.
    warehouse_chests = [chest for room in placements if room["type"] == "warehouse"
                        for chest in room["warehouse"]["chests"]]
    for placement in placements:
        local = (random.Random(placement["room_seed"]) if "room_seed" in placement
                 and placement["type"] not in MAZE_COURTYARD_TYPES else None)
        if placement["type"] == "bedroom":
            placement["torches"] = _room_roll(torch_rng, local, random.Random.randint, 1, 3)
            placement["bed_color"] = resolved_flag_color
            placement["chest_loot"] = _room_roll(chest_rng, local, roll_chest_loot)
            placement["armor_loot"] = _room_roll(armor_rng, local, roll_armor_loot)
        elif placement["type"] == "treasury":
            placement["treasury"] = roll_treasury_layout(chest_rng, include_lever=not warehouse_chests)
        elif placement["type"] == "forge":
            placement["forge"] = _room_roll(layout_rng, local, roll_forge_layout, resolved_flag_color)
        elif placement["type"] == "laboratory":
            placement["laboratory_crates"] = _room_roll(layout_rng, local, roll_laboratory_crates)
    distribute_door_buttons(placements, chest_rng)
    if warehouse_chests and any(room["type"] == "treasury" for room in placements):
        chest_rng.choice(warehouse_chests)["items"].append(("lever", 1))
    counted = MAZE_ROOM_TYPES if room_plan is None else (*MAZE_ROOM_TYPES, "pantry")
    return _separate_balconies(placements), sum(r["type"] in counted for r in placements)


def _separate_balconies(placements: list[dict]) -> list[dict]:
    """После подбора планировки отделяем зарезервированный балкон от гостиной."""
    result = []
    for room in placements:
        cells = room.get("balcony_cells")
        if not cells:
            result.append(room)
            continue
        deck = _balcony_geometry(room["face"], room["origin"], room["length"],
                                 room["width"], room["living_room"]["balcony"])
        deck.update(y=room["y"], floor_y=room["floor_y"])
        door = deck["doors"][0]
        exit_door = dict(door, dir=deck["face"])
        result.append(dict(room, footprint=room["footprint"] - cells,
                           protected=room["protected"] - cells, balcony_cells=set(),
                           doors=[*room["doors"], exit_door]))
        result.append(deck)
    return result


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
                **({"disabled": True} if door.get("disabled") else {}),
                "extra_cells": [
                    tr(cell) for cell in door.get("extra_cells", [])
                ],
            }
            for door in placement["doors"]
        ]
        transformed.append(
            {
                "type": placement["type"],
                "y": placement.get("y", 0),
                "floor_y": placement.get("floor_y", placement.get("y", 0)),
                "dungeon": placement.get("dungeon", False),
                "roof_exit": placement.get("roof_exit", False),
                "roof_approach": placement.get("roof_approach"),
                "short_branch": placement.get("short_branch", False),
                "rise": placement.get("rise", 0),
                "face": _rotate_direction(placement["face"], steps),
                "origin": tr(placement["origin"]),
                "length": placement["length"],
                "width": placement.get("width"),
                "door_side": placement.get("door_side"),
                "turn_side": placement.get("turn_side"),
                "outer_far": placement["outer_far"],
                "doors": doors,
                "footprint": {tr(cell) for cell in placement["footprint"]},
                "interior": {tr(cell) for cell in placement["interior"]},
                "balcony_cells": {tr(c) for c in placement.get("balcony_cells", ())},
                "protected": {tr(cell) for cell in placement["protected"]},
                "object_moves": placement.get("object_moves", {}),
                "monsters": placement.get("monsters"),
                "chest_loot": placement.get("chest_loot"),
                "torches": placement.get("torches", 1),
                "armor_loot": placement.get("armor_loot"),
                "bed_color": placement.get("bed_color"),
                "library": placement.get("library"),
                "treasury": placement.get("treasury"),
                "warehouse": placement.get("warehouse"),
                "kitchen": placement.get("kitchen"),
                "pantry": placement.get("pantry"),
                "barracks": placement.get("barracks"),
                "forge": placement.get("forge"),
                "armory": placement.get("armory"),
                "laboratory_crates": placement.get("laboratory_crates"),
                "living_room": placement.get("living_room"),
            }
        )
        for key in ("stair_number", "maze_entry", "maze_exit", "room_seed", "clearance", "bedroom_window",
                    "second_length", "door_positions"):
            if key in placement:
                transformed[-1][key] = placement[key]
    return transformed


def _inline_block_height(line: str) -> str:
    """Переносим Y в координаты блоков, не меняя NBT и команды сущностей."""
    if not line.startswith("execute positioned ~ ~"):
        return line
    prefix, _, command = line.partition(" run ")
    if not _BLOCK_COMMAND.fullmatch(command):
        return line
    tokens = prefix.split()
    if len(tokens) != 5 or tokens[4] != "~" or not re.fullmatch(r"~(?:-?\d+)?", tokens[3]):
        return line
    y = int(tokens[3][1:] or 0)
    parts = command.split(" ", 7 if command.startswith("fill ") else 4)
    for index in (2, 5) if parts[0] == "fill" else (2,):
        parts[index] = f"~{y + int(parts[index][1:] or 0)}"
    return " ".join(parts)


# Отдельные комнаты используют один и тот же якорь для всех команд направления.
_YAW_PREFIX = re.compile(
    r"execute if entity @s\[y_rotation=[.0-9-]+\] positioned ~ ~0\.5 ~ align xyz run "
)
_BLOCK_COMMAND = re.compile(
    r"(?:setblock ((?:~(?:-?\d+)? ){3})|fill ((?:~(?:-?\d+)? ){6}))(.+)"
)
_STAIRS = r"minecraft:[a-z_]+_stairs"
_MERGE_STATE = re.compile(
    rf"(?:{_STAIRS}\[facing=(?:east|west|north|south),half=bottom\](?: keep)?"
    rf"|minecraft:[a-z_]+_leaves\[persistent=true\]"
    r"|minecraft:air replace minecraft:[a-z_]+)"
)


def _can_move_block(boxes, start, end):
    """Можно ли выполнить команду end сразу после start без изменения результата?"""
    low, high, _ = boxes[end]
    for i in range(start + 1, end):
        other = boxes.get(i)
        if other is None:
            continue
        a, b, material = other
        # У декора и блоков с NBT не меняем также соседей (опоры, двери и т.п.).
        margin = 0 if material else 1
        if all(a[d] <= high[d] + margin and low[d] <= b[d] + margin for d in range(3)):
            return False
    return True


def _merge_region(lines, boxes, prefix):
    """В пределах одного контекста execute ищем полные общие грани и перекрытия."""
    changed = True
    while changed:
        changed = False
        for axis in (0, 2, 1):
            rows = defaultdict(list)
            for i, (low, high, block) in boxes.items():
                if block:
                    cross = tuple((low[d], high[d]) for d in range(3) if d != axis)
                    rows[block, cross].append((low[axis], i))
            for row in rows.values():
                if len(row) < 2:
                    continue
                row.sort()
                prev = row[0][1]
                for offset, i in row[1:]:
                    a, b, block = boxes[prev]
                    if offset > b[axis] + 1:
                        prev = i
                        continue
                    high = tuple(map(max, b, boxes[i][1]))
                    first, last = sorted((prev, i))
                    if (math.prod(v - u + 1 for u, v in zip(a, high)) > 32768
                            or not _can_move_block(boxes, first, last)):
                        prev = i
                        continue
                    boxes[first] = (a, high, block)
                    del boxes[last]
                    coords = " ".join(f"~{v}" for v in (*a, *high))
                    lines[first] = f"{prefix}fill {coords} {block}"
                    lines[last] = None
                    prev = first
                    changed = True


def _merge_blocks(commands: list[str]) -> list[str]:
    """Оптимизирует строки одной mcfunction, не переставляя команды через неизвестные операции."""
    lines = list(commands)
    boxes = {}
    prefix = ""
    for i, line in enumerate(commands):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        yaw = _YAW_PREFIX.match(line)
        context = yaw[0] if yaw else ""
        command = _inline_block_height(line[len(context):])
        match = _BLOCK_COMMAND.fullmatch(command)
        if not match or context != prefix:
            if boxes:
                _merge_region(lines, boxes, prefix)
                boxes.clear()
            prefix = context
            if not match:
                continue
        lines[i] = context + command
        xyz = [int(token[1:] or 0) for token in (match[1] or match[2]).split()]
        bounds = list(zip(xyz[:3], xyz[-3:]))
        block = match[3]
        if block not in _MERGE_BLOCKS and not _MERGE_STATE.fullmatch(block):
            block = None
        boxes[i] = (tuple(map(min, bounds)), tuple(map(max, bounds)), block)
    if boxes:
        _merge_region(lines, boxes, prefix)
    return [line for line in lines if line is not None]


def _dark_traps(commands, traps, torches, dungeon, lava=False):
    """Проверяем свет у ловушек после заделки лишних проёмов."""
    from preview.maze_preview import block_map

    sources = {}
    blocks = block_map(commands, sources=sources)
    tops = {}
    if not dungeon:
        for x, y, z in blocks:
            tops[x, z] = max(y, tops.get((x, z), y))

    source, strength = ("lava_cauldron", 15) if lava else ("wall_torch", 14)

    def guards(cell, height, plate):
        # При пороге 7 даже источник уровня 15 не мешает дальше семи шагов.
        frontier = {cell}
        seen = set()
        checks = []
        for distance in range(8):
            following = set()
            for pos in sorted(frontier):
                x, y, z = pos
                light = sources.get(pos, 0)
                if any(((light >> shift) & 15) > 7 + distance for shift in (0, 4, 8)):
                    return None
                if not dungeon and tops.get((x, z), y-1) < y:
                    return None
                if pos in torches and strength - distance > 7:
                    # Собственные источники света уже проверяются при выборе числа ловушек.
                    point = f"~{x} ~{y-height} ~{z}"
                    if f"if block {point} minecraft:air" not in plate and f"unless block {point} minecraft:{source}" not in plate:
                        checks.append(f"unless block {point} minecraft:{source}")
                block = blocks.get(pos)
                if block and block not in ("glass", "iron_bars", "water", "cobweb", "ladder") and not (
                    block.endswith(("_door", "_button", "_fence", "_pressure_plate", "candle", "_pot"))
                ):
                    continue
                following.update(((x+1,y,z), (x-1,y,z), (x,y+1,z), (x,y-1,z), (x,y,z+1), (x,y,z-1)))
            seen.update(frontier)
            frontier = following - seen
        return " ".join(checks)

    for height, group in traps:
        roll = []
        pending = []
        for command in group:
            if "count int 1 run random" in command:
                roll.append(command)
                continue
            pending.append(command)
            if command.endswith(TRAP_BLOCKS):
                x, y, z = (int(v[1:] or 0) for v in command.split()[-4:-1])
                # Свет проверяем на уровне ног, на блок выше магмы.
                foot_y = y + height + int(command.endswith(" minecraft:magma_block"))
                guard = guards((x, foot_y, z), height, command)
                if guard is not None:
                    yield from roll
                    roll.clear()
                    for line in pending:
                        if guard:
                            marker = "minecraft:lava_cauldron " if lava else "minecraft:air "
                            line = line.replace(marker, f"{marker}{guard} ", 1)
                        yield line
                pending.clear()


def _object_point(room, point, *, local=False):
    """Coordinates relative to block centres, including half steps for wide mobs."""
    x, z = point
    a, b = room["origin"]
    turns = DIR_INDEX[room["face"]]
    if local:
        return _rotate_cell((x-a, z-b), -turns)
    u, v = _rotate_cell(point, turns)
    return a+u, b+v


def _furniture_commands(room, lines, targets):
    from preview.maze_preview import block_map

    moves = room.get("object_moves", {})
    if not moves and targets is None:
        return lines
    groups = {}
    halves = {}
    for i, line in enumerate(lines):
        if line.startswith("setblock ") and "chest[" in line:
            _, x, y, z, state = line.split(maxsplit=4)
            if not state.partition("[")[0].endswith("chest"):
                continue
            kind = "chest"
        elif "run summon minecraft:armor_stand " in line:
            x, y, z = line.partition("positioned ")[2].split()[:3]
            kind = "stand"
        else:
            continue
        cell = tuple(math.floor(float(n[1:] or 0)) for n in (x, y, z))
        groups.setdefault((kind, cell), []).append(i)
        if kind == "chest" and "type=left" in state:
            face = state.partition("facing=")[2].split(",")[0].split("]")[0]
            u, h, v = cell
            a, b = _advance((u, v), RIGHT_DIRECTIONS[face], 1)
            halves[cell] = a, h, b
    for left, right in halves.items():
        groups["chest", left].extend(groups.pop(("chest", right), []))
    if not groups:
        return lines
    blocks = block_map(lines) if moves else {}
    # Resolve all destinations together so a vacated cell can be reused,
    # even when its old occupant appears later in the command stream.
    objects = {}
    counts = defaultdict(int)
    for (kind, cell), indices in groups.items():
        key = f"{room['type']}:{kind}:{counts[kind]}"
        counts[kind] += 1
        cells = {cell}
        if cell in halves:
            cells.add(halves[cell])
        objects[key] = kind, cell, cells, indices
        if kind == "chest":
            for pos in cells:
                blocks.pop(pos, None)

    destinations = {}
    for key, (_, (x, y, z), cells, _) in objects.items():
        if key not in moves:
            continue
        a, b = _object_point(room, moves[key])
        dest = {(u+a-x, h, v+b-z) for u, h, v in cells}
        if all((u, v) in room["interior"] and (u, h-1, v) in blocks
               and (u, h+1, v) not in blocks and (u, h, v) not in blocks for u, h, v in dest):
            destinations[key] = dest
    while destinations:
        occupied = Counter(pos for key, (_, _, cells, _) in objects.items()
                           for pos in destinations.get(key, cells))
        conflicts = [key for key, cells in destinations.items() if any(occupied[p] > 1 for p in cells)]
        if not conflicts:
            break
        for key in conflicts:
            del destinations[key]

    for key, (kind, (x, y, z), cells, indices) in objects.items():
        if key in destinations:
            a, b = _object_point(room, moves[key])
            for i in indices:
                parts = lines[i].split(" ")
                start = 1 if kind == "chest" else parts.index("positioned")+1
                for j, delta in ((start, a-x), (start+2, b-z)):
                    number = parts[j][1:] or "0"
                    parts[j] = "~" + str((float(number) if "." in number else int(number)) + delta)
                lines[i] = " ".join(parts)
            x, z = a, b
        if targets is not None:
            for pos in destinations.get(key, cells):
                targets[pos] = room, key, (x, z)
    return lines


def _palace_finish(kind, lines, room=None):
    """Отделка стен после закрытия лишних проходов и защиты железных дверей."""
    # У отдельных функций комнат нет плана. Восстанавливаем контур по тем же
    # командам кладки, включая оба крыла Г-образного коридора.
    footprint = set()
    openings = set()
    heights = {}
    corridor = kind.startswith("corridor_type")
    for i, line in enumerate(lines):
        if not corridor and line.endswith(" minecraft:oak_planks"):
            lines[i] = line.removesuffix("oak_planks") + "jungle_planks"
        if room is not None and kind not in (*STAIRCASE_TYPES, *MAZE_COURTYARD_TYPES):
            continue
        match = _BLOCK_COMMAND.fullmatch(line)
        if not match:
            continue
        block = match[3]
        if block not in ("minecraft:stone_bricks", "minecraft:air") and "_door[half=lower" not in block:
            continue
        coords = [int(v[1:] or 0) for v in (match[1] or match[2]).split()]
        (x0, x1), (y0, y1), (z0, z1) = [sorted(pair) for pair in zip(coords[:3], coords[-3:])]
        if block == "minecraft:stone_bricks":
            if kind in MAZE_COURTYARD_TYPES and match[1] and y0 == 5:
                lines[i] = line.removesuffix("stone_bricks") + "cut_sandstone"
            if kind == STAIRCASE3_FUNCTION_NAME:
                # Вдоль короткой лестницы рёбра следуют за ступенями.
                for x in range(x0, x1+1):
                    for z in range(z0, z1+1):
                        heights[x, z] = y1 - 4
            elif room is None and y0 <= 0 and y1 >= 3:
                footprint.update((x, z) for x in range(x0, x1+1) for z in range(z0, z1+1))
        elif y1 - y0 <= 2 and x1 - x0 + z1 - z0 <= 1:
            openings.update((x, y0, z) for x in range(x0, x1+1) for z in range(z0, z1+1))

    if kind in (*MAZE_BRIDGE_TYPES, BALCONY_TYPE1):
        return []
    if heights:
        footprint = set(heights)
    if room is not None:
        footprint = room["footprint"] - room.get("balcony_cells", set())
        if kind not in STAIRCASE_TYPES:
            openings = {(x, 0, z) for door in room["doors"] if door["used"] or door["role"]
                        for x, z in _door_cells(door)}
    # Рёбра по периметру пола и крыши, а также вертикальные углы остаются
    # из обычного песчаника. Меняем только сплошную кладку между ними.
    trim = []
    ceiling = _vertical_bounds({"type": kind})[1] if kind != STAIRCASE3_FUNCTION_NAME else 4
    if kind in MAZE_COURTYARD_TYPES:
        ceiling = 4
    corners = _facade_corners(footprint)
    for dx, dz in DIR_VECTORS.values():
        sx, sz = -dz, dx
        side = {(x, z) for x, z in footprint - corners if (x+dx, z+dz) not in footprint}
        for x, z in sorted(side):
            base = heights.get((x, z), 0)
            if (x-sx, z-sz) in side and heights.get((x-sx, z-sz), 0) == base:
                continue
            a, b = x, z
            while (a+sx, b+sz) in side and heights.get((a+sx, b+sz), 0) == base:
                a, b = a+sx, b+sz
            trim.append(f"fill ~{x} ~{base} ~{z} ~{a} ~{base+ceiling-1} ~{b} "
                        "minecraft:smooth_sandstone replace minecraft:sandstone")
    for x, y, z in sorted(openings):
        for dx, dz in DIR_VECTORS.values():
            if (x+dx, z+dz) in footprint or (x-dx, z-dz) not in footprint:
                continue
            h = 3 if kind in SPIRAL_STAIRCASE_TYPES else 2
            trim.append(f"fill ~{x-dz} ~{y} ~{z-dx} ~{x+dz} ~{y+h} ~{z+dx} "
                        "minecraft:cut_sandstone replace minecraft:smooth_sandstone")
            break
    return trim


def _maze_room_commands(
    placements: list[dict], decor_rng: random.Random | None, *, interior: bool = True, targets=None, palace=False, lava=False
) -> list[str]:
    commands: list[str] = []
    trim = []
    traps = []
    torches = set()
    has_jukebox = False
    # Общие стены коридоров должны сохранить кладку двора Минотавра.
    def build_last(entry):
        _, room = entry
        return room["type"] == MINOTAUR_YARD

    for index, placement in sorted(enumerate(placements, start=1), key=build_last):
        _check_move_time()
        if placement["type"] == "living_room":
            if has_jukebox:
                layout = {**placement["living_room"], "music_disc": None}
                placement = {**placement, "living_room": layout}
            has_jukebox = True
        origin = placement["origin"]
        commands.append(
            f"# Комната {index}: {placement['type']} "
            f"(face {placement['face']}, origin {origin[0]},{origin[1]})"
        )
        y = placement.get("y", 0)
        corridor = placement["type"].startswith("corridor_type")
        group = []
        lines = _room_build_commands(placement, decor_rng, interior=interior, palace=palace, lava=lava)
        if placement["type"] == "bedroom" and "room_seed" in placement:
            lines = _room_build_commands(placement, random.Random(placement["room_seed"]), interior=interior)
        if interior and "object_moves" in placement and placement["type"] not in MAZE_COURTYARD_TYPES:
            lines = _furniture_commands(placement, lines, targets)
        if palace:
            for line in _palace_finish(placement["type"], lines, placement):
                trim.append(f"execute positioned ~ ~{y} ~ run {line}" if y else line)
        for command in lines:
            if corridor and "corridor_light" in command and " run setblock " in command:
                x, h, z = (int(v[1:] or 0) for v in command.split()[-4:-1])
                torches.add((x, h + y, z))
            if y and not command.lstrip().startswith("#"):
                command = f"execute positioned ~ ~{y} ~ run {command}"
            if corridor and (TRAP_COVER in command or "minotaurus_trap:1b" in command
                             or ":corridor_traps" in command or command.endswith(TRAP_BLOCKS)):
                group.append(command)
            else:
                commands.append(command)
        if group and sum(bool(d["used"] or d["role"]) for d in placement["doors"]) >= 2:
            traps.append((y, group))
    # Соседние коридоры могут заменить тропинку под общими порогами.
    for room in placements:
        if room["type"] not in MAZE_COURTYARD_TYPES:
            continue
        y = room.get("y", 0)
        rng = random.Random(room["room_seed"]) if "room_seed" in room else decor_rng or random.Random()
        ground = courtyard_ground_commands(
            room["face"], room["origin"], room["length"], room["width"],
            room["door_side"], rng, room["type"], interior=interior,
            dungeon=room.get("dungeon", False),
            openings=_yard_openings(room),
            clearance=room.get("clearance"), dark_fortress=lava,
        )
        if interior and "object_moves" in room:
            ground = _furniture_commands(room, ground, targets)
        for command in ground:
            commands.append(f"execute positioned ~ ~{y} ~ run {command}" if y and not command.startswith("#") else command)
    # Закладываем неиспользованные проёмы, кроме входа и выхода.
    for placement in placements:
        for door in placement["doors"]:
            if door["used"] or door["role"] in ("entrance", "exit"):
                continue
            slate = placement.get("dungeon") and placement["type"] == MINOTAUR_YARD
            brick = "deepslate_bricks" if slate else "stone_bricks"
            for cell in _door_cells(door):
                for y in (0, 1):
                    commands.append(
                        f"setblock ~{cell[0]} ~{placement.get('y', 0) + y} ~{cell[1]} "
                        f"minecraft:{brick}"
                    )
    if traps:
        commands.extend(_dark_traps(commands, traps, torches, placements[0].get("dungeon"), lava=lava))
    # Отделка общих проёмов выполняется после стен и полов соседних помещений.
    commands.sort(key=lambda line: line.endswith((DOOR_FRAME, DEEPSLATE_FRAME, YARD_APPROACH)))
    commands.extend(trim)
    return commands


def _window_directions(room):
    """Для каждой клетки перед окном находим направление назад к его стене."""
    footprint = room["footprint"]
    protected = room["protected"]
    if room["type"] == BALCONY_TYPE1:
        return dict.fromkeys(protected, OPPOSITE_DIRECTIONS[room["face"]])
    directions = {}
    for x, z in protected & footprint:
        for facing, (dx, dz) in DIR_VECTORS.items():
            if (x + dx, z + dz) not in footprint and (x - dx, z - dz) in footprint:
                # Полоса перед выходом на балкон прерывается самим балконом.
                for d in range(LIVING_ROOM_WINDOW_CLEARANCE + 1):
                    cell = x + d * dx, z + d * dz
                    if cell in protected:
                        directions[cell] = OPPOSITE_DIRECTIONS[facing]
    return directions


def _corridor_supports(room, free, top, bridge_ends):
    """Три ступени к каждому торцу, включая выход после поворота."""
    reserved = set()
    for door in room["doors"][:2]:
        if (room.get("y", 0), door["cell"]) in bridge_ends:
            continue
        direction = door["dir"]
        dx, dz, rx, rz = FACE_VECTORS[direction]
        wall = sorted(door["wall"], key=lambda p: p[0]*rx + p[1]*rz)
        rows = []
        for x, z in wall[1:-1]:
            # Торец может уже лежать на нижнем помещении. Ищем край
            # свободного пролёта, оставаясь в пределах коридора.
            while (x, z) in room["footprint"] and (x, z) not in free:
                x, z = x - dx, z - dz
            run = [(x - d*dx, top - 2 + d, z - d*dz) for d in (2, 1, 0)]
            if any((a, b) not in free or y < free[a, b] or (a, b) in reserved
                   for a, y, b in run):
                continue
            rows.append((run, direction, top, (x + dx, top - 2, z + dz)))
        # При длине в пять блоков встречные марши делят центральный ряд.
        # Берём по одной подпорке с противоположных сторон.
        if room["length"] == 3:
            rows = rows[:1]
        for run, _, _, _ in rows:
            reserved.update((x, z) for x, _, z in run)
        yield rows


def _diagonal_supports(placements, gaps, directions, anchors, remove):
    """Два ряда подпорок от середины подпола вниз к стене с окном."""
    bridge_ends = {
        (room.get("y", 0), door["cell"])
        for room in placements if room["type"] in MAZE_BRIDGE_TYPES
        for door in room["doors"]
    }
    options = defaultdict(list)
    for index in sorted(gaps):
        room = placements[index]
        free = gaps[index]
        top = _vertical_bounds(room)[0] - 1
        if room["type"].startswith("corridor_type"):
            for end, rows in enumerate(_corridor_supports(room, free, top, bridge_ends)):
                options[index, end] = rows
            continue
        face = room.get("face", "east")
        # При нескольких окнах выбираем стену с наибольшим пересечением.
        votes = directions[index]
        if not votes:
            continue
        direction = max((face, RIGHT_DIRECTIONS[face], OPPOSITE_DIRECTIONS[face],
                         LEFT_DIRECTIONS[face]), key=lambda d: votes[d])
        dx, dz, rx, rz = FACE_VECTORS[direction]
        along, across = zip(*((x*dx + z*dz, x*rx + z*rz) for x, z in room["footprint"]))
        if max(across) - min(across) < 2:
            continue
        # Округляем к стене, в том числе при отрицательных координатах.
        middle = (min(along) + max(along) + 1) // 2
        left, right = min(across) + 1, max(across) - 1
        for offset in range(left, right + 1):
            run = []
            for f in range(middle, max(along) + 1):
                x, z = f*dx + offset*rx, f*dz + offset*rz
                y = top - (f - middle)
                if (x, z) not in free or y < free[x, z]:
                    break
                run.append((x, y, z))
            if len(run) < 2:
                continue
            x, y, z = run[-1]
            options[index].append((run, direction, top, (x + dx, y, z + dz)))

    # Пробуем крайние допустимые ряды. Если один из них повисает в
    # воздухе, убираем его из вариантов и сдвигаемся на ряд внутрь.
    # В каждом раунде заново проверяем и взаимную опору подпорок.
    while True:
        supports = []
        columns = defaultdict(list)
        for index, rows in options.items():
            for support in (rows if len(rows) <= 2 else (rows[0], rows[-1])):
                run, _, top, _ = support
                supports.append((index, support))
                for x, y, z in run:
                    columns[x, z].append((y, top))
        rejected = False
        for index, support in supports:
            x, y, z = support[3]
            if (any(lo <= y <= hi for lo, hi in anchors.get((x, z), ()))
                    or any(lo <= y <= hi for lo, hi in columns.get((x, z), ()))):
                continue
            options[index].remove(support)
            rejected = True
        if not rejected:
            break

    commands = []
    for _, (run, direction, top, _) in supports:
        stair = "air" if remove else f"stone_brick_stairs[half=top,facing={direction}]"
        brick = "air" if remove else "stone_bricks"
        for x, y, z in run:
            commands.append(f"setblock ~{x} ~{y} ~{z} minecraft:{stair}")
            if y < top:
                commands.append(f"fill ~{x} ~{y+1} ~{z} ~{x} ~{top} ~{z} minecraft:{brick}")
    return commands


def _fill_bottom(fill_under: int) -> int:
    # Якорь на Y=-1. Без заполнения подпорки по-прежнему ограничены подполом.
    # Нижняя граница расчёта геометрии за пределами высоты мира.
    # Фактическую глубину открытых столбцов определяет игра.
    if fill_under == FILL_TO_GROUND:
        return -385
    return ANCHOR_Y - max(1, fill_under)


def _wide_base(cells):
    """Клетки, входящие хотя бы в один свободный квадрат 4×4."""
    corners = cells
    for _ in range(3):
        corners = _wide_cells(corners)
    return {(x+dx, z+dz) for x, z in corners for dx in range(4) for dz in range(4)}


def _inset_base(cells):
    """Отступаем от стен на блок и срезаем выпуклые углы основания."""
    cells = _wide_base(cells)
    inner = {(x, z) for x, z in cells if all(
        (x+dx, z+dz) in cells for dx, dz in DIR_VECTORS.values()
    )}
    if not _wide_cells(_wide_cells(inner)):
        return inner
    return {(x, z) for x, z in inner if
            ((x-1, z) in inner and (x+1, z) in inner) or
            ((x, z-1) in inner and (x, z+1) in inner)}


def _base_stairs(edge, core, y, remove):
    for x, z in sorted(edge):
        straight = any((x+dx, z+dz) in core for dx, dz in DIR_VECTORS.values())
        for facing, (dx, dz, rx, rz) in FACE_VECTORS.items():
            if (x+dx, z+dz) in core:
                shape = ",shape=inner_left" if (x-rx, z-rz) in core else ""
                if (x+rx, z+rz) in core:
                    shape = ",shape=inner_right"
            elif not straight and (x+dx-rx, z+dz-rz) in core:
                shape = ",shape=outer_left"
            else:
                continue
            block = "air" if remove else f"stone_brick_stairs[half=top,facing={facing}{shape}]"
            yield f"setblock ~{x} ~{y} ~{z} minecraft:{block}"
            break


def _under_layout(placements, fill_under, remove, *, reserve_entrance=True, covered=None):
    """Рассчитывает кладку и места для подпорок до выпуска команд."""
    columns = defaultdict(list)
    owners = defaultdict(list)
    windows = defaultdict(list)
    spans = []
    anchors = defaultdict(list)
    for index, room in enumerate(placements):
        bottom, top = _vertical_bounds(room)
        y = room.get("y", 0)
        courtyard = room["type"] in MAZE_COURTYARD_TYPES
        if room["type"] not in (BALCONY_TYPE1, *MAZE_BRIDGE_TYPES):
            wall_top = y + 4 if courtyard else top
            openings = {cell for door in room["doors"] for cell in _door_cells(door)}
            for cell in room["footprint"]:
                if cell in room.get("interior", ()):
                    continue
                if cell in room["protected"]:
                    anchors[cell].append((bottom, y - 1))
                elif cell in openings:
                    anchors[cell].extend(((bottom, y - 1), (y + 2, wall_top)))
                else:
                    anchors[cell].append((bottom, wall_top))
        if courtyard:
            top = y + COURTYARD_CLEAR_TOP
        for cell in room["footprint"]:
            if room["type"] in (BALCONY_TYPE1, STAIRCASE3_FUNCTION_NAME) or (
                room["type"] in MAZE_BRIDGE_TYPES and cell in room["interior"]
            ):
                spans.append((cell, bottom))
            columns[cell].append((bottom, top, True, courtyard))
            # Порог принадлежит соседнему помещению. Сам мост не требует
            # заполнения ни под настилом, ни под общими порогами.
            if room["type"] not in MAZE_BRIDGE_TYPES:
                owners[cell, bottom].append(index)
        # Добавляем один блок запаса вокруг защищённой зоны окна.
        inward = _window_directions(room)
        for x, z in room["protected"]:
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    windows[x + dx, z + dz].append((y, top, inward.get((x, z))))
        for door in room["doors"]:
            if door["role"] == "exit" or (reserve_entrance and door["role"] == "entrance"):
                for cell in _exit_clear_cells(door):
                    columns[cell].append((y, top, False, False))

    base = _fill_bottom(fill_under)
    # Сохраняем воздух под мостом, короткой лестницей или балконом до крыши ближайшего нижнего помещения.
    for cell, deck in spans:
        roof = max((top for _, top, structure, _ in columns[cell]
                    if structure and top < deck), default=base - 1)
        columns[cell].append((roof + 1, deck, False, False))

    # Каждый промежуток относится к ближайшей постройке над ним.
    # Проёмы могут разделить его на несколько участков.
    candidates = []
    square_yards = {
        i for i, room in enumerate(placements) if room["type"] in FOUR_WAY_COURTYARDS
    }
    supports_only = {
        i for i, room in enumerate(placements)
        if room["type"].startswith("corridor_type")
        and not (fill_under and room["type"] == CORRIDOR2_FUNCTION_NAME)
    }
    blocked = set()
    directions = defaultdict(Counter)
    for cell, intervals in columns.items():
        start = base
        above_courtyard = False
        gaps = []
        for bottom, top, structure, courtyard in sorted(intervals):
            if not above_courtyard and start < bottom:
                gaps.append((start, bottom - 1))
            if structure:
                rooms = owners[cell, bottom]
                for low, high in gaps:
                    clear_from = low
                    for begin, end, direction in windows.get(cell, ()):
                        if low <= end and high >= begin:
                            blocked.update(rooms)
                            clear_from = max(clear_from, end + 1)
                            if direction:
                                for index in rooms:
                                    directions[index][direction] += 1
                    if clear_from <= high:
                        candidates.append((cell, clear_from, high, rooms))
                gaps.clear()
                above_courtyard = courtyard
            start = max(start, top + 1)

    # Если кладка мешает окну, оставляем для подпорок только свободные
    # промежутки, примыкающие к подполу.
    fill_ranges = defaultdict(list)
    gaps = defaultdict(dict)
    supports = blocked | supports_only
    # Полностью перекрытая крыша становится основанием кладки вверх.
    # Берём свободные столбцы до ближайшего перекрытия на любом этаже.
    # Окна уже учтены в low. Запрет заполнения вниз под всей верхней
    # комнатой (blocked) не должен мешать кладке вверх вне зоны окна.
    upward = defaultdict(set)
    if fill_under:
        available = {(cell, low) for cell, low, high, rooms in candidates
                     if any(high == _vertical_bounds(placements[i])[0]-1 for i in rooms)}
        for room in placements:
            if room["type"] in (*MAZE_COURTYARD_TYPES, *MAZE_BRIDGE_TYPES,
                                BALCONY_TYPE1, STAIRCASE3_FUNCTION_NAME):
                continue
            low = _vertical_bounds(room)[1] + 1
            # Не принимаем узкие полосы и одиночные опоры за крышу помещения.
            if (all((cell, low) in available for cell in room["footprint"])
                    and _wide_cells(_wide_cells(room["footprint"]))):
                upward[low].update(room["footprint"])
                if covered is not None:
                    covered.update((cell, low-1) for cell in room["footprint"])

    cores = {}
    bases = defaultdict(set)
    rising = defaultdict(set)
    caps = defaultdict(set)
    for cell, low, high, rooms in candidates:
        if cell in upward.get(low, ()):
            rising[low, high].add(cell)
            caps[high].add(cell)
            # Кладка вверх тоже входит в свободную площадку 4×4.
            fill_ranges[low, high].append(cell)
        elif fill_under and blocked.isdisjoint(rooms) and not supports_only.issuperset(rooms):
            fill_ranges[low, high].append(cell)
            for index in rooms:
                if index in supports_only:
                    # За счёт отступа торец коридора теперь свободен для марша.
                    if high == _vertical_bounds(placements[index])[0] - 1:
                        gaps[index][cell] = low
                    continue
                if index not in cores:
                    cores[index] = _inset_base(placements[index]["footprint"])
                if not reserve_entrance or cell in cores[index]:
                    bases[low, high].add(cell)
        else:
            for index in rooms:
                if index in supports and high == _vertical_bounds(placements[index])[0] - 1:
                    gaps[index][cell] = low
    commands = []
    pillars = [(low, high, cells) for (low, high), cells in rising.items()]
    # Ступени окружают кладку снаружи. Под стеной верхнего помещения
    # и за пределами свободного пролёта оставляем край без ступеней.
    rims = defaultdict(set)
    for (x, z), _, high, rooms in candidates:
        if high not in caps or (x, z) in caps[high]:
            continue
        for index in rooms:
            footprint = placements[index]["footprint"]
            if (high == _vertical_bounds(placements[index])[0] - 1
                    and all((x+dx, z+dz) in footprint for dx, dz in DIR_VECTORS.values())
                    and any((x+dx, z+dz) in caps[high] and (x+dx, z+dz) in footprint
                            for dx in (-1, 0, 1) for dz in (-1, 0, 1))):
                rims[high].add((x, z))
                break
    for index in sorted(square_yards & blocked):
        room = placements[index]
        free = gaps.pop(index, {})
        if not free:
            continue
        top = _vertical_bounds(room)[0] - 1
        # Оси проходов задают центр и при чётной стороне двора.
        ox, oz = room["origin"]
        fx, fz = DIR_VECTORS[room["face"]]
        mid = corridor_door_forward(room["length"])
        cx, cz = ox + mid * fx, oz + mid * fz
        pillar = [(x, z) for x in range(cx - 1, cx + 2) for z in range(cz - 1, cz + 2)]
        if not all(cell in free for cell in pillar):
            continue
        # Столб заканчивается там, где перестаёт помещаться целиком.
        pillars.append((max(free[cell] for cell in pillar), top, pillar))

        # Четыре стороны юбки, каждая включает один внешний угол.
        for facing, (dx, dz, rx, rz) in FACE_VECTORS.items():
            for offset in range(-1, 3):
                x = cx - 2 * dx + offset * rx
                z = cz - 2 * dz + offset * rz
                if (x, z) not in free:
                    continue
                shape = ",shape=outer_left" if offset == 2 else ""
                stair = "air" if remove else f"stone_brick_stairs[half=top,facing={facing}{shape}]"
                commands.append(f"setblock ~{x} ~{top} ~{z} minecraft:{stair}")

    # Между границами промежутков сечение кладки постоянно.
    levels = {y for low, high in fill_ranges for y in (low, high + 1)}
    levels.update(high for low, high in fill_ranges)
    levels.update(y for low, high, _ in pillars for y in (low, high + 1))
    rows = defaultdict(list)
    active = {}
    for y in sorted(levels):
        layer = {cell for (low, high), cells in fill_ranges.items()
                 if low <= y <= high for cell in cells}
        wide = _wide_base(layer)
        core = {cell for (low, high), cells in bases.items() if low <= y <= high
                for cell in cells} & wide
        edge = {cell for (low, high), cells in fill_ranges.items() if y == high
                for cell in cells if cell in wide and cell not in core and cell not in rising.get((low, high), ())}
        commands.extend(_base_stairs(edge - rims.get(y, set()), core, y, remove))
        wide = core
        for low, high, pillar in pillars:
            if low <= y <= high:
                wide.update(pillar)
        if y in rims:
            commands.extend(_base_stairs(rims[y] - wide, caps[y], y, remove))
        # Объединяем соседние по высоте участки и учитываем их как опору.
        for x, z in active.keys() - wide:
            bottom = active.pop((x, z))
            rows[bottom, y - 1, z].append(x)
            anchors[x, z].append((bottom, y - 1))
        for cell in wide:
            active.setdefault(cell, y)

    return rows, gaps, directions, anchors, commands


def _ground_functions(wall):
    # Двойная плита выглядит как блок стены, но при сносе отличима от породы.
    stem = wall.removesuffix("_planks") if wall in PLANKS else wall.removesuffix("s")
    slab = f"minecraft:{stem}_slab[type=double]"
    # До двух блоков на столбец за такт. Даже две очереди по 1024 маркера
    # не расходуют лимит команд maze и не зависят от глубины водоёма.
    functions = {"foundation_tick": []}
    for name, condition, block in (
        ("foundation", f"#{NAMESPACE}:foundation_replaceable", slab),
        ("remove_foundation", slab, "minecraft:air"),
    ):
        functions["foundation_tick"].append(
            f"execute as @e[type=minecraft:marker,tag={NAMESPACE}_{name},limit=1024] "
            f"at @s run function {NAMESPACE}:{name}"
        )
        # Последняя пара может захватить один блок грунта. Не переносим
        # маркер за эту пару, даже если под ней сразу начинается пещера.
        pair = f"fill ~ ~ ~ ~ ~-1 ~ {block}"
        last = (f"{pair} replace #{NAMESPACE}:foundation_base" if name == "foundation"
                else f"setblock ~ ~ ~ {block}")
        functions[name] = [
            f"execute unless entity @s[type=minecraft:marker,tag={NAMESPACE}_{name}] run return 0",
            f"execute unless block ~ ~ ~ {condition} run return run kill @s",
            f"execute unless block ~ ~-1 ~ {condition} run return run {last}",
            pair,
            "tp @s ~ ~-2 ~",
        ]
    return functions


def _foundation_queue(columns, remove):
    queue = []
    # При повторном maze или немедленном demaze остановить ещё идущие
    # работы в пределах этого замка, не затрагивая другие постройки.
    xs, ys, zs = zip(*columns)
    for task in ("foundation", "remove_foundation"):
        queue.append(
            f"execute positioned ~{min(xs)-1} ~{max(ys)} ~{min(zs)-1} run kill "
            f"@e[type=minecraft:marker,tag={NAMESPACE}_{task},"
            f"dx={max(xs)-min(xs)+1},dy=-384,dz={max(zs)-min(zs)+1}]"
        )
    name = "remove_foundation" if remove else "foundation"
    queue.extend(
        f'summon minecraft:marker ~{x} ~{y} ~{z} {{Tags:["{NAMESPACE}_{name}"]}}'
        for x, y, z in columns
    )
    return queue


def _fill_under_commands(
    placements: list[dict], material: str, *, fill_under: int = 1, covered=None, deferred=None
) -> list[str]:
    """Строит подпорки и, по запросу, заполнение под помещениями."""
    if all(_vertical_bounds(room)[0] <= _fill_bottom(fill_under) for room in placements):
        return []
    remove = material in ("air", "minecraft:air")
    rows, gaps, directions, anchors, commands = _under_layout(placements, fill_under, remove, covered=covered)
    if fill_under == FILL_TO_GROUND:
        # Ступени по краю подпола тоже могут оказаться внутри склона.
        condition = "#minecraft:stairs[half=top]" if remove else f"#{NAMESPACE}:foundation_replaceable"
        commands = [
            f"execute if block {' '.join(cmd.split()[1:4])} {condition} run {cmd}"
            if int(cmd.split()[2][1:]) < ANCHOR_Y else cmd
            for cmd in commands
        ]
    columns = []
    # Соседние столбцы одинаковой высоты объединяем в одну команду fill.
    for (bottom, top, z), xs in sorted(rows.items()):
        xs.sort()
        if fill_under == FILL_TO_GROUND and bottom == _fill_bottom(fill_under):
            # До якоря включительно строим сразу обычной кладкой.
            # У низких помещений начало столбца уже ниже якоря.
            columns.extend((x, min(top, ANCHOR_Y - 1), z) for x in xs)
            if top < ANCHOR_Y:
                continue
            bottom = ANCHOR_Y
        left = xs[0]
        for i, x in enumerate(xs):
            if i + 1 == len(xs) or xs[i + 1] != x + 1:
                commands.append(f"fill ~{left} ~{bottom} ~{z} ~{x} ~{top} ~{z} {material}")
                if i + 1 < len(xs):
                    left = xs[i + 1]
    commands += _diagonal_supports(placements, gaps, directions, anchors, remove)
    if columns:
        queue = commands if deferred is None else deferred
        queue.extend(_foundation_queue(columns, remove))
    return commands


def _palace_corners(edges, columns):
    """У выпуклого угла обе ступени поднимаются к общему блоку."""
    corners, stairs = {}, {}
    for (x, z), level in edges:
        sides = []
        for direction, (dx, dz) in DIR_VECTORS.items():
            if not any(a <= level <= b for a, b in columns.get((x + dx, z + dz), ())):
                sides.append(direction)
        if len(sides) != 2 or OPPOSITE_DIRECTIONS[sides[0]] == sides[1]:
            continue
        corners[(x, z), level] = "stone_bricks"
        for direction in sides:
            dx, dz = DIR_VECTORS[direction]
            key = (x - dx, z - dz), level
            if key in edges:
                stairs[key] = f"stone_brick_stairs[facing={direction},half=bottom]"
    return stairs | corners


def _dome_stair(dx, dz, *, inside=False):
    """Снаружи ступени поднимаются к центру, изнутри спускаются к стенам."""
    if inside:
        dx, dz = -dx, -dz
    horizontal = "east" if dx > 0 else "west"
    vertical = "south" if dz > 0 else "north"
    facing = horizontal if abs(dx) >= abs(dz) else vertical
    shape = ""
    if abs(dx) == abs(dz):
        corner = "inner" if inside else "outer"
        side = "right" if RIGHT_DIRECTIONS[facing] == vertical else "left"
        shape = f",shape={corner}_{side}"
    half = "top" if inside else "bottom"
    return f"stone_brick_stairs[facing={facing},half={half}{shape}]"


def _palace_domes(placements, tops, covered, passages, blocks, remove, fixtures):
    """Два круглых яруса над свободной частью крыши. Координаты центра удвоены."""
    openings = []
    for room in placements:
        kind = room["type"]
        if kind in (*MAZE_COURTYARD_TYPES, *MAZE_BRIDGE_TYPES, *STAIRCASE_TYPES, BALCONY_TYPE1):
            continue
        xs, zs = zip(*room["footprint"])
        width, depth = max(xs) - min(xs) + 1, max(zs) - min(zs) + 1
        if min(width, depth) < 9 or len(room["footprint"]) != width * depth:
            continue
        diameter = min(width, depth) - 3
        cx, cz = min(xs) + max(xs), min(zs) + max(zs)
        top = _vertical_bounds(room)[1]
        disk = {}
        for x, z in sorted(room["footprint"]):
            distance = (2 * x - cx)**2 + (2 * z - cz)**2
            if distance <= diameter**2:
                disk[x, z] = distance
        if any(tops.get(cell) != top or (cell, top) in covered or cell in passages
               or (cell, top + 1) in blocks for cell in disk):
            continue
        beacon = _beacon_column(room) if kind == "treasury" else None
        for cell, distance in disk.items():
            inner = distance <= (diameter - 2)**2
            cap = distance <= (diameter - 4)**2
            if cell == beacon:
                blocks[cell, top + 2] = "glass"
                continue
            x, z = cell
            fixture = (x, top - 1, z) in fixtures
            # Скругляем сплошную кладку снаружи каждого проёма, сохраняя
            # весь просвет обоих ярусов и опору для подвесных фонарей.
            if not inner:
                blocks[cell, top + 1] = _dome_stair(cx - 2*x, cz - 2*z)
                if beacon is None and not fixture:
                    blocks[cell, top] = _dome_stair(cx - 2*x, cz - 2*z, inside=True)
                continue
            if not cap:
                blocks[cell, top + 1] = ("stone_bricks" if beacon is not None else
                                         _dome_stair(cx - 2*x, cz - 2*z, inside=True))
                blocks[cell, top + 2] = "stone_brick_slab[type=bottom]"
            elif distance > max(2, diameter - 6)**2:
                blocks[cell, top + 2] = _dome_stair(cx - 2*x, cz - 2*z)
            else:
                blocks[cell, top + 2] = "stone_bricks"
            # Под крышей сокровищницы скрыта поршневая заслонка маяка.
            if beacon is not None:
                continue
            if remove:
                if cap:
                    pos = f"~{x} ~{top + 1} ~{z}"
                    openings.append(f"fill {pos} {pos} minecraft:air replace minecraft:iron_chain")
            else:
                material = "iron_chain" if fixture else "air"
                openings.append(f"fill ~{x} ~{top} ~{z} ~{x} ~{top + int(cap)} ~{z} minecraft:{material}")
    return openings


def _roof_commands(
    placements: list[dict], *, remove: bool = False, covered=(), palace=False, fixtures=()
) -> list[str]:
    """Зубцы на открытых краях и проходы между соседними крышами."""
    tops = {}
    roofs = set()
    columns = defaultdict(list)
    surfaces = set()
    clearance = defaultdict(list)
    for room in placements:
        bottom, top = _vertical_bounds(room)
        kind = room["type"]
        y = room.get("y", 0)
        for cell in room["protected"]:
            clearance[cell].append((y, top))
        for door in room["doors"]:
            if door["role"] in ("entrance", "exit"):
                for cell in _exit_clear_cells(door):
                    clearance[cell].append((y, top))
        for cell in room["footprint"]:
            if kind == BALCONY_TYPE1:
                continue
            height = top
            wall = False
            if kind in MAZE_BRIDGE_TYPES:
                # Пороги принадлежат соседним комнатам, над настилом нет крыши.
                if cell not in room["interior"]:
                    continue
                height = y
            elif kind in MAZE_COURTYARD_TYPES:
                # Верх арок выше стен на блок. Зубцы ставим только на стены.
                wall = cell not in room["interior"]
                height = y + 4 if wall else y
            elif kind == STAIRCASE3_FUNCTION_NAME:
                # Повторяем профиль потолка короткой лестницы с обоих концов.
                dx, dz = DIR_VECTORS[room["face"]]
                ox, oz = room["origin"]
                f = (cell[0] - ox) * dx + (cell[1] - oz) * dz
                if room["rise"] < 0:
                    f = room["length"] + 3 - f
                height = top - 2 + min(2, max(0, f - 2))
            columns[cell].append((bottom, height))
            flat = kind not in (*MAZE_COURTYARD_TYPES, *MAZE_BRIDGE_TYPES)
            if flat or wall:
                surfaces.add((cell, height))
            if cell not in tops or height > tops[cell]:
                tops[cell] = height
                if flat:
                    roofs.add(cell)
                else:
                    roofs.discard(cell)

    # Нависающий этаж не закрывает край, если между ними есть воздух.
    teeth = {}
    for (x, z), level in sorted(surfaces):
        if ((x, z), level) in covered or any(a <= level + 1 <= b for a, b in columns[x, z]):
            continue
        if any(a <= level + 1 <= b for a, b in clearance.get((x, z), ())):
            continue
        for direction, (dx, dz) in DIR_VECTORS.items():
            neighbor = columns.get((x + dx, z + dz), ())
            if not any(a <= level <= b for a, b in neighbor):
                teeth[(x, z), level] = RIGHT_DIRECTIONS[direction]
                break

    # Группируем общие края по направлению, высотам и линии стыка.
    edges = defaultdict(list)
    for x, z in sorted(roofs):
        low = tops[x, z]
        for direction, (dx, dz) in DIR_VECTORS.items():
            neighbor = x + dx, z + dz
            high = tops.get(neighbor, low - 1)
            if 1 <= high - low <= 5 and neighbor in roofs:
                edges[high - low, low, direction, x if dx else z].append(z if dx else x)

    blocks = {}
    passages = set()
    for room in placements:
        if room.get("roof_exit"):
            x, z = room["doors"][1]["cell"]
            dx, dz = DIR_VECTORS[room["face"]]
            passages.update((x + i * dx, z + i * dz) for i in (1, 2))
    landings = set()
    for (rise, low, direction, line), offsets in sorted(edges.items()):
        dx, dz = DIR_VECTORS[direction]
        start = 0
        for end, offset in enumerate(offsets, 1):
            if end < len(offsets) and offsets[end] == offset + 1:
                continue
            # Один проход на непрерывный стык, по возможности в середине.
            middle = offsets[start] + offset
            candidates = sorted(offsets[start:end], key=lambda n: abs(2 * n - middle))
            start = end
            for n in candidates:
                x, z = (line, n) if dx else (n, line)
                landing = x + dx, z + dz
                run = [(x - i * dx, z - i * dz) for i in range(rise)]
                if landing in passages or any(cell in landings for cell in run[:-1]):
                    continue
                if any(cell not in roofs or tops[cell] != low or cell in passages
                       for cell in run):
                    continue
                if any(a <= low + rise and b > low for cell in run
                       for a, b in clearance.get(cell, ())):
                    continue
                for i, cell in enumerate(run):
                    step_y = low + rise - i
                    for level in range(low + 1, step_y):
                        blocks[cell, level] = "stone_bricks"
                    blocks[cell, step_y] = f"stone_brick_stairs[facing={direction},half=bottom]"
                passages.update(run)
                landings.add(landing)
                break

    ornaments = (_palace_corners(teeth, columns) if palace else {
        key: f"stone_brick_stairs[facing={facing},half=bottom]" for key, facing in teeth.items()
    })
    for (cell, level), ornament in ornaments.items():
        if level == tops[cell] and (cell in passages or cell in landings):
            continue
        # Под навесом возможны подпорки и сплошное заполнение.
        mode = " keep" if level < tops[cell] else ""
        blocks[cell, level + 1] = ornament + mode

    openings = _palace_domes(placements, tops, covered, passages | landings, blocks, remove, fixtures) if palace else []
    commands = []
    # Снимаем лестницы до удаления их опор.
    for (x, z), level in reversed(blocks) if remove else blocks:
        pos = f"~{x} ~{level} ~{z}"
        block = blocks[(x, z), level]
        if remove:
            material = block.split("[")[0].removesuffix(" keep")
            commands.append(f"fill {pos} {pos} minecraft:air replace minecraft:{material}")
        else:
            commands.append(f"setblock {pos} minecraft:{block}")
    return commands + openings


MONSTER_TAG = "minotaurus_monster"
def _worn_equipment_pool(slots, durability):
    """Копируем предметы со всеми чарами и меняем только прочность копий."""
    modifiers = [{"type": "minecraft:set_components", "components": {"!minecraft:unbreakable": {}}}]
    # set_damage округляет износ вниз. Выбираем целые границы остатка заранее,
    # иначе у золотого меча могут остаться 4 из 32 единиц (12,5%).
    for maximum in sorted(durability):
        # Отступ в 0,001 единицы защищает границы от округления float в игре.
        low = (maximum + 49) // 50
        high = maximum // 10
        modifiers.append({
            "type": "minecraft:filtered",
            "item_filter": {"components": {"minecraft:max_damage": maximum}},
            "on_pass": {
                "type": "minecraft:set_damage",
                "damage": {"type": "minecraft:uniform",
                           "min": (low - 0.999) / maximum, "max": (high - 0.001) / maximum},
            },
        })
    return {"rolls": 1, "entries": [{
        "type": "minecraft:slots",
        "slot_source": {"type": "minecraft:slot_range", "source": "this", "slots": slots},
        "modifier": modifiers,
    }]}


MONSTER_GEM_WEIGHTS = {
    "gold_nugget": 40,
    "lapis_lazuli": 25,
    "gold_ingot": 20,
    "emerald": 10,
    "diamond": 5,
}


def _monster_loot_tables():
    # Прочность мечей, топоров, лука и арбалета, затем четырёх частей каждого комплекта.
    weapons = {32, 59, 131, 190, 250, 384, 465, 1561}
    armor = {base * factor for base in (11, 16, 15, 13) for factor in (5, 7, 15, 33)}
    common = {"type": "minecraft:entity", "pools": [
        _worn_equipment_pool("weapon.mainhand", weapons),
        _worn_equipment_pool("armor.*", armor),
        {"rolls": 1, "entries": [
            {"type": "minecraft:item", "name": f"minecraft:{gem}", "weight": weight}
            for gem, weight in MONSTER_GEM_WEIGHTS.items()
        ]},
    ]}
    skeleton = {"type": "minecraft:entity", "pools": [
        {"rolls": 1, "entries": [{"type": "minecraft:loot_table", "value": f"{NAMESPACE}:monster"}]},
        {"rolls": 1, "entries": [{
            "type": "minecraft:item", "name": "minecraft:arrow",
            "modifier": [
                {"type": "minecraft:set_count",
                 "count": {"type": "minecraft:uniform", "min": 1, "max": 9}},
                {"type": "minecraft:set_components",
                 "components": {"minecraft:can_break": {"blocks": "minecraft:decorated_pot"}}},
            ],
        }]},
    ]}
    minotaur = {"type": "minecraft:entity", "pools": [
        {"rolls": 1, "entries": [{
            "type": "minecraft:item", "name": "minecraft:stone_button",
            "modifier": {"type": "minecraft:set_components",
                         "components": {"minecraft:can_place_on": {"blocks": "minecraft:iron_block"}}},
        }]},
        {"rolls": 1, "entries": [{"type": "minecraft:loot_table", "value": f"{NAMESPACE}:monster"}]},
        {"rolls": 1, "entries": [{
            "type": "minecraft:item", "name": "minecraft:redstone_torch",
            "modifier": [
                {"type": "minecraft:set_count", "count": 2},
                {"type": "minecraft:set_components",
                 "components": {"minecraft:can_place_on": {"blocks": TREASURY_LOCK}}},
            ],
        }]},
    ]}
    return {"monster": common, "skeleton": skeleton, "minotaur": minotaur, "empty": {"type": "minecraft:entity", "pools": []}}


def _monster_item(slot, item, rng, protect, enchanted=None):
    components = []
    if item in VASE_BREAKERS:
        components.append(BREAK_VASE)
    if protect and slot == "head":
        components.append('"minecraft:unbreakable":{}')
    if enchanted is None:
        enchanted = rng.random() < 0.25
    if enchanted:
        enchantment = "protection"
        if slot == "mainhand":
            enchantment = {"bow": "power", "crossbow": "quick_charge"}.get(item, "sharpness")
        components.append(f'"minecraft:enchantments":{{"minecraft:{enchantment}":{rng.randint(1, 3)}}}')
    extra = ",components:{" + ",".join(components) + "}" if components else ""
    return f'{slot}:{{id:"minecraft:{item}",count:1{extra}}}'


BOSS_TAG = "minotaurus_boss"
ARENA_TAG = "minotaurus_arena"
BOSS_HEALTH = 200
DIFFICULTIES = translated_table(lambda: {"easy": tr("Легко", "Easy"), "normal": tr("Нормально", "Normal"),
                "hard": tr("Сложно", "Hard")})


def _boss_health(difficulty):
    return BOSS_HEALTH * (2 if difficulty == "hard" else 1)



def _arena_center(room):
    xs, zs = zip(*room["interior"])
    return (min(xs)+max(xs)+1)//2, (min(zs)+max(zs)+1)//2


def _remove_arena(room):
    x, z = _arena_center(room)
    return (f"execute positioned ~{x} ~{room.get('y', 0)} ~{z} as "
            f"@e[type=minecraft:marker,tag={ARENA_TAG},distance=..0.1] "
            f"run function {NAMESPACE}:boss_remove with entity @s data")


def _boss_functions(dungeon, difficulty="normal"):
    """ID хранится в счёте разорителя и в данных неподвижного маркера в центре."""
    ns = NAMESPACE
    health = _boss_health(difficulty)
    bar = f"{ns}:minotaur_$(id)"
    marker = f"@e[type=minecraft:marker,tag={ARENA_TAG}]"
    boss = f"@e[type=minecraft:ravager,tag={BOSS_TAG},scores={{mino_id=$(id)}},limit=1]"
    half = MINOTAUR_SIZE // 2
    edge = MINOTAUR_SIZE - 1
    top = 4 if dungeon else COURTYARD_CLEAR_TOP
    inside = f"dx={edge},dy=$(top),dz={edge},nbt=!{{Health:0.0f}}"
    players = f"@a[{inside}]"
    fighters = f"@a[{inside},gamemode=!creative,gamemode=!spectator]"
    # Шаг не больше чанка, включая обе крайние колонки даже при смещении двора.
    samples = [*range(0, edge, 16), edge]
    loaded = " ".join(f"if loaded ~{x} ~ ~{z}" for x in samples for z in samples)
    store = f"{ns}:boss"
    functions = {
        "boss_load": [
            "scoreboard objectives add mino_id dummy",
            "scoreboard objectives add mino_roar dummy",
            "scoreboard objectives add mino_switch dummy",
            "scoreboard objectives add mino_prev dummy",
        ],
        "boss_init": [
            f"tag @s add {ARENA_TAG}",
            f"data modify entity @s data.top set value {top}",
            "scoreboard players add #next mino_id 1",
            "execute store result entity @s data.id int 1 run scoreboard players get #next mino_id",
            f"scoreboard players operation @e[type=minecraft:ravager,tag={BOSS_TAG},"
            "tag=minotaurus_new,distance=..0.1,limit=1] mino_id = #next mino_id",
            f"function {ns}:boss_create with entity @s data",
        ],
        "boss_create": [
            f"$tag {boss} remove minotaurus_new",
            f'$bossbar add {bar} "Минотавр"',
            f"$bossbar set {bar} color red",
            f"$bossbar set {bar} max {health}",
        ],
        "boss_tick": [
            # При телепортации маркер может выгрузиться раньше, чем обновится список зрителей.
            f"execute if data storage {store} active[0] run function {ns}:boss_check with storage {store} active[0]",
            f"execute as {marker} at @s positioned ~-{half} ~ ~-{half} run function {ns}:boss_update with entity @s data",
        ],
        "boss_check": [
            f"$execute unless entity @e[type=minecraft:marker,tag={ARENA_TAG},nbt={{data:{{id:$(id)}}}}] "
            f"run bossbar set {bar} players",
            f"data remove storage {store} active[0]",
            f"execute if data storage {store} active[0] run function {ns}:boss_check with storage {store} active[0]",
        ],
        "boss_update": [
            f"$execute unless entity {boss} run return run function {ns}:boss_missing with entity @s data",
            f"$execute store result bossbar {bar} value run data get entity {boss} Health",
            f"$bossbar set {bar} players {players}",
            f"$execute if entity {players} run data modify storage {store} active append from entity @s data",
            *([] if difficulty == "easy" else [
                f"$execute store result score #health mino_id run data get entity {boss} Health 1000",
                f"$execute if score #health mino_id matches ..{health*500} as {boss} "
                f"unless entity @s[tag=minotaurus_enraged] at @s run function {ns}:boss_rage",
            ]),
            # Позиция остаётся в углу двора для отбора игроков. Таймеры принадлежат боссу.
            f"$execute store result score #fighters mino_id if entity {fighters}",
            f"$execute if score #fighters mino_id matches 1.. as {boss} run function {ns}:boss_combat",
            # Завершаем смену цели, даже если за эти два тика двор опустел.
            f"$execute if score {boss} mino_switch matches ..0 run function {ns}:boss_switch with entity @s data",
        ],
        "boss_combat": [
            f"execute unless score @s mino_roar matches 0.. run function {ns}:boss_reset_roar",
            "execute if score @s mino_roar matches 1.. run scoreboard players remove @s mino_roar 1",
            # Последний тик оглушения запускает штатный рёв. Не прерываем блок щитом.
            "execute if score @s mino_roar matches 0 if entity @s[nbt={StunTick:0,RoarTick:0}] "
            "run data merge entity @s {StunTick:1}",
            f"execute if score @s mino_roar matches 0 run function {ns}:boss_reset_roar",
            "execute unless score #fighters mino_id matches 2.. run return 0",
            f"execute unless score @s mino_switch matches -2.. run function {ns}:boss_reset_switch",
            "execute if score @s mino_switch matches 1.. run scoreboard players remove @s mino_switch 1",
        ],
        "boss_reset_roar": [
            "execute if entity @s[tag=minotaurus_enraged] run scoreboard players set @s mino_roar 200",
            "execute unless entity @s[tag=minotaurus_enraged] run scoreboard players set @s mino_roar 400",
        ],
        "boss_reset_switch": [
            "execute if entity @s[tag=minotaurus_enraged] store result score @s mino_switch run random value 80..120",
            "execute unless entity @s[tag=minotaurus_enraged] store result score @s mino_switch run random value 160..240",
        ],
        "boss_switch": [
            # Пока действует прежняя ответная атака, разоритель игнорирует новую.
            # Даём ИИ два тика потерять цель, запоминая её отдельно для каждого двора.
            f"$execute if score {boss} mino_switch matches 0 as {boss} on target "
            "if entity @s[type=minecraft:player] run scoreboard players set @s mino_prev $(id)",
            f"$execute if score {boss} mino_switch matches 0 run attribute {boss} minecraft:follow_range "
            f"modifier add {ns}:switch -1 add_multiplied_total",
            f"$execute unless score {boss} mino_switch matches -2 run return run scoreboard players remove {boss} mino_switch 1",
            f"$attribute {boss} minecraft:follow_range modifier remove {ns}:switch",
            f"$tag {fighters} add minotaurus_candidate",
            "$tag @a[scores={mino_prev=$(id)}] remove minotaurus_candidate",
            "$scoreboard players reset @a[scores={mino_prev=$(id)}] mino_prev",
            # Как у пауков, вызываем ответную атаку без потери здоровья.
            f"$execute if score #fighters mino_id matches 2.. as {boss} run damage @s 0 minecraft:generic by "
            "@a[tag=minotaurus_candidate,sort=random,limit=1]",
            "tag @a[tag=minotaurus_candidate] remove minotaurus_candidate",
            f"$execute as {boss} run function {ns}:boss_reset_switch",
        ],
        "boss_rage": [
            "tag @s add minotaurus_enraged",
            f"attribute @s minecraft:movement_speed modifier add {ns}:rage 0.25 add_multiplied_base",
            f"attribute @s minecraft:attack_damage modifier add {ns}:rage 0.2 add_multiplied_base",
            "scoreboard players set @s mino_roar 0",
            f"execute unless score @s mino_switch matches ..0 run function {ns}:boss_reset_switch",
            "particle minecraft:angry_villager ~ ~2 ~ 0.7 0.4 0.7 0 24",
        ],
        "boss_missing": [
            f"$bossbar set {bar} players",
            f"execute {loaded} run function {ns}:boss_victory with entity @s data",
        ],
        "boss_victory": [
            f"$execute as {players} at @s run playsound minecraft:ui.toast.challenge_complete master @s",
            f"function {ns}:boss_remove with entity @s data",
        ],
        "boss_remove": [
            f'$data merge entity {boss} {{DeathLootTable:"{ns}:empty"}}',
            f"$kill {boss}",
            f"$bossbar remove {bar}",
            "kill @s",
        ],
    }
    if difficulty == "easy":
        del functions["boss_rage"]
    return {name: (lines, {}) for name, lines in functions.items()}


def _monster_nbt(mob, rng, weapon="random", armor_type="random", *, courtyard=False, minotaur=False,
                 trait="normal", difficulty="normal", yaw=None, cube_size=0):
    tags = [MAZE_ENTITY_TAG, MONSTER_TAG]
    if trait != "normal":
        tags.append(TRAIT_TAG + trait)
    if minotaur:
        tags.extend((BOSS_TAG, "minotaurus_new"))
    if mob in CASTER_ATTACKS:
        attacks = _attack_choices(mob, weapon)
        if attacks:
            tags.append(ATTACK_TAG + "_".join(attacks))
    fields = ["Tags:" + json.dumps(tags, separators=(",", ":")), "PersistenceRequired:1b"]
    if mob in ("piglin_brute", "hoglin"):
        fields.append("IsImmuneToZombification:1b")
    elif mob == "magma_cube":
        fields.append(f"Size:{cube_size}")
    if yaw is not None:
        fields.append(f"Rotation:[{yaw}f,0f]")
    table = "skeleton" if mob in SKELETON_TYPES else "monster"
    attributes = {}
    if trait == "guard":
        fields.extend(("home_radius:6", "home_pos:[I;0,0,0]"))
    elif trait in TRAIT_RANGE:
        attributes["follow_range"] = TRAIT_RANGE[trait]
    elif trait == "steady":
        attributes["knockback_resistance"] = 1
    elif trait == "stationary":
        attributes["movement_speed"] = 0
    if minotaur:
        table = "minotaur"
        health = _boss_health(difficulty)
        attributes["max_health"] = health
        fields.extend((f"Health:{health}.0f", 'CustomName:"Минотавр"'))
    if attributes:
        fields.append("attributes:[" + ",".join(
            f'{{id:"minecraft:{key}",base:{value}.0d}}' for key, value in attributes.items()) + "]")
    fields.append(f'DeathLootTable:"{NAMESPACE}:{table}"')
    if mob in RAIDER_LABELS:
        fields.extend(("PatrolLeader:0b", "CanJoinRaid:0b"))
    if mob not in UNARMED_MONSTERS:
        gear = {}
        if difficulty == "hard":
            armor_type = rng.choice(("iron", "diamond"))
            if mob == "pillager":
                weapon = "crossbow"
            elif mob not in CASTER_ATTACKS:
                kind = "axe" if mob == "vindicator" else rng.choice(("sword", "axe"))
                weapon = rng.choice(("iron", "diamond")) + "_" + kind
        if weapon == "random":
            weapon = RAIDER_WEAPONS.get(mob, weapon)
        if weapon == "random":
            weapons = (*MONSTER_WEAPONS, "bow") if mob in SKELETON_TYPES else tuple(MONSTER_WEAPONS)
            weapon = rng.choice(weapons)
        if mob not in CASTER_ATTACKS and weapon != "none":
            gear["mainhand"] = weapon
        protect = courtyard and mob in SUN_SENSITIVE_MONSTERS
        parts = armor_type if isinstance(armor_type, list) else [armor_type] * len(ARMOR_SLOTS)
        if "random" in parts:
            armor, mask = roll_armor_loot(rng)
            if protect:
                mask = 0b1111
        for i, (slot, material) in enumerate(zip(ARMOR_SLOTS, parts)):
            if material == "random":
                if mask & (1 << i):
                    gear[slot] = armor[i]
            elif material != "none":
                gear[slot] = MONSTER_ARMOR[material][i]
        enchanted = rng.sample(list(gear), rng.randint(2, 3)) if difficulty == "hard" else None
        items = [_monster_item(slot, item, rng, protect, None if enchanted is None else slot in enchanted)
                 for slot, item in gear.items()]
        fields.append("equipment:{" + ",".join(items) + "}")
        # Вся экипировка уже выпадает через таблицу добычи.
        fields.append("drop_chances:{" + ",".join(f"{slot}:0.0f" for slot in gear) + "}")
    return "{" + ",".join(fields) + "}"


def _chest_tooltip(data):
    from preview.resources import english_names, russian_names

    names = english_names() if localization.ENGLISH else russian_names()
    items = Counter()
    # Все стеки генератора начинаются с id, count и Slot.
    for item, count, components in re.findall(
            r'\{id:"minecraft:(\w+)",count:(\d+),Slot:\d+b(.*?)(?=,\{id:|$)', data, re.S):
        label = names.get(f"item.minecraft.{item}", names.get(f"block.minecraft.{item}", item))
        if custom := re.search(r'"minecraft:custom_name":"([^"]+)"', components):
            label = custom[1]
        elif item == "written_book" and (title := re.search(r'title:("(?:\\.|[^"\\])*")', components)):
            label = tr("Книга «{0}»", "Book “{0}”").format(json.loads(title[1]))
        elif item == "enchanted_book":
            for enchantment, level in re.findall(r'"minecraft:(\w+)":(\d+)', components):
                label += " · " + names.get(f"enchantment.minecraft.{enchantment}", enchantment) + " " + level
        elif potion := re.search(r'potion:"minecraft:(\w+)"', components):
            effect = potion[1].removeprefix("strong_").removeprefix("long_")
            label = names.get(f"item.minecraft.{item}.effect.{effect}", f"{label} · {effect}")
            if potion[1].startswith("strong_"):
                label += " II"
            elif potion[1].startswith("long_"):
                label += tr(" (продлённое)", " (extended)")
        items[label] += int(count)
    rows = [f"{label} × {count}" for label, count in sorted(items.items())]
    return tr("Сундук\n", "Chest\n") + ("\n".join(rows) or tr("Пусто", "Empty"))


def _monster_tooltip(mob, data):
    """Показываем итоговую экипировку после случайного выбора при сборке."""
    if mob == "armor_stand":
        return tr("Стойка для брони\n", "Armor stand\n") + "\n".join(_equipment_lines(mob, data))
    if mob.endswith("chest"):
        return _chest_tooltip(data)
    if mob == "trap":
        if data == "possible_magma":
            return tr("Возможный магмовый блок\nИгра выберет места при постройке.",
                      "Possible magma block\nMinecraft chooses the locations during construction.")
        if data == "possible":
            return tr("Возможная ловушка\nИгра выберет плиты и места выстрела при постройке.", "Possible trap\nMinecraft chooses the pressure plates and firing positions during construction.")
        shot = (tr("Выстрел из соседнего блока", "Shot from an adjacent block") if data == "adjacent"
                else tr("Выстрел из-под плиты", "Shot from under the plate"))
        return tr("Ловушка со стрелами\n", "Arrow trap\n") + shot
    name = MONSTER_LABELS[mob]
    if 'CustomName:"Минотавр"' in data:
        name = tr("Минотавр (разоритель)", "Minotaur (ravager)")
    match = re.search(TRAIT_TAG + r"(\w+)", data)
    name += tr("\nХарактер — ", "\nTrait — ") + TRAITS[match[1] if match else "normal"]
    if mob in UNARMED_MONSTERS:
        large_cube = mob == "magma_cube" and re.search(r"\bSize:[1-9]", data)
        size = "2×2" if mob in WIDE_MONSTERS or large_cube else "1×1"
        return tr("{0}\nПлощадка для призыва — {1}", "{0}\nSpawn area — {1}").format(name, size)
    lines = [name]
    if mob in CASTER_ATTACKS:
        tag = re.search(r'"' + ATTACK_TAG + r'(\w+)"', data)
        choices = [label for key, label in CASTER_ATTACKS[mob].items()
                   if tag and key in tag[1]]
        lines.append(tr("Атаки — ", "Attacks — ") + (", ".join(choices) or tr("автоматически", "automatic")))
    lines.extend(_equipment_lines(mob, data))
    return "\n".join(lines)


def _equipment_lines(mob, data):
    enchants = {"protection": tr("Защита", "Protection"), "sharpness": tr("Острота", "Sharpness"), "power": tr("Сила", "Power"), "quick_charge": tr("Быстрая зарядка", "Quick Charge")}
    gear = {}
    for slot, item, components in re.findall(
            r'(mainhand|head|chest|legs|feet):\{id:"minecraft:(\w+)"(.*?)(?=,\w+:\{id:|},drop_chances:|$)', data):
        if slot == "mainhand":
            text = _gear_options(mob, False)[0][item]
        else:
            text = _armor_material_label(item.split("_")[0], slot) + " " + ARMOR_SLOTS[slot].lower()
        for key, level in re.findall(r'"minecraft:(\w+)":(\d+)', components):
            if key in enchants:
                text += f" · {enchants[key]} {level}"
        if '"minecraft:unbreakable"' in components:
            text += tr(" · Неломаемый", " · Unbreakable")
        gear[slot] = text
    if mob != "armor_stand" and mob not in CASTER_ATTACKS:
        yield gear.pop("mainhand", tr("Без оружия", "Unarmed"))
    yield from gear.values() or [tr("Без брони", "No armor")]


def _wide_cells(free):
    """Нижние углы свободных площадок 2×2."""
    return {(x, z) for x, z in free if {(x+1, z), (x, z+1), (x+1, z+1)} <= free}


def _has_minotaur(room):
    groups = room.get("monsters")
    return room["type"] == MINOTAUR_YARD and (
        groups is None or any(mob == "ravager" and count for mob, count, *_ in groups)
    )


def _default_monster(kind, rng, *, dark_fortress=False):
    if kind == "bedroom":
        return None
    if kind.startswith("corridor_type"):
        mob = "zombie"
    elif kind in (SHOOTING_RANGE, TRAINING_HALL):
        mob = "skeleton"
    elif kind == COURTYARD5_FUNCTION_NAME:
        mob = "drowned"
    elif kind == MINOTAUR_YARD:
        mob = "ravager"
    elif kind in HEDGE_MAZES:
        passage_width, _, _ = HEDGE_MAZES[kind]
        mob = "cave_spider" if passage_width == 1 else "spider"
    elif kind in MAZE_COURTYARD_TYPES:
        mob = rng.choice(("husk", "skeleton"))
    elif kind in ("living_room", "barracks", "forge"):
        mob = "zombie_villager"
    elif kind == "warehouse":
        mob = rng.choice(("spider", "cave_spider"))
    elif kind == "library":
        mob = "cave_spider"
    elif kind == LABORATORY_FUNCTION_NAME:
        mob = "witch"
    elif kind == "pantry":
        mob = "stray"
    elif kind in MAZE_ROOM_TYPES:
        mob = rng.choice(("zombie", "skeleton"))
    else:
        return None
    if dark_fortress:
        if mob == "zombie":
            return rng.choice(("hoglin", "zoglin"))
        return {"zombie_villager": "piglin_brute", "skeleton": "blaze", "drowned": "magma_cube"}.get(mob, mob)
    return mob


def _wide_monster(mob, cube_size):
    return mob in WIDE_MONSTERS or (mob == "magma_cube" and cube_size > 0)


def _monster_positions(mob, free, amount, face, rng, *, supports=None, overhead=(), center=None, cube_size=0):
    """Резервируем занятые клетки сразу, в том числе для следующих строк плана."""
    wide = _wide_monster(mob, cube_size)
    cells = _wide_cells(free.difference(overhead)) if wide else free
    offset = 1 if wide else 0.5
    choices = [(x + offset, z + offset) for x, z in cells]
    # Одинаковый порядок кандидатов при любом повороте лабиринта.
    choices.sort(key=lambda p: _rotate_cell((p[0] - .5, p[1] - .5), -DIR_INDEX[face]))
    while amount and choices:
        if center is not None:
            index = choices.index(center)
            center = None
        else:
            index = rng.randrange(len(choices))
        choices[index], choices[-1] = choices[-1], choices[index]
        x, z = choices.pop()
        if wide:
            occupied = {(i, j) for i in (x-1, x) for j in (z-1, z)}
            if not occupied <= free or (supports is not None and occupied.isdisjoint(supports)):
                continue
        else:
            occupied = {(int(x - .5), int(z - .5))}
        free -= occupied
        yield x, z, occupied
        amount -= 1


def _monster_commands(placements, commands, seed, face, *, interior, placed_mobs=None, difficulty="normal",
                      include_roof=True, targets=None, dark_fortress=False):
    """Ищем свободные места после установки мебели и постройки верхних этажей."""
    from preview.maze_preview import block_map

    stands = defaultdict(set)
    if interior:
        entities = []
        block_map((line for line in commands if "run summon minecraft:armor_stand " in line), entities=entities)
        for (x, y, z), *_ in entities:
            stands[y].add((x, z))
    blocks = block_map(commands)
    tops = {}
    for x, y, z in blocks:
        tops[x, z] = max(y, tops.get((x, z), y))
    rng = random.Random(seed)
    result = []
    for room in placements:
        kind = room["type"]
        # Даже старые планы с монстрами в спальне не должны заселять её.
        custom = [] if kind == "bedroom" else room.get("monsters")
        if kind.startswith("corridor_type"):
            if sum(bool(d["used"] or d["role"]) for d in room["doors"]) != 1:
                continue
            groups = [(_default_monster(kind, rng, dark_fortress=dark_fortress), 1)]
        elif custom is None:
            mob = _default_monster(kind, rng, dark_fortress=dark_fortress)
            if mob is None:
                continue
            if kind == "barracks":
                beds = room.get("barracks", {}).get("beds", ())
                groups = [(mob, max(1, len(beds) // 2))]
            elif kind == "library":
                groups = [(mob, (len(room["interior"]) + 24) // 25)]
            elif kind in HEDGE_MAZES:
                groups = []
            elif kind == "living_room":
                groups = [(mob, rng.randint(1, 3), "diamond_sword", "golden")]
            elif mob == "blaze":
                minimum = 3 if kind == SHOOTING_RANGE else 2
                count = rng.randint(minimum, 5) if kind in (SHOOTING_RANGE, TRAINING_HALL) else 1
                groups = [(mob, count)]
            elif kind in ("forge", "armory") and mob not in UNARMED_MONSTERS:
                material = rng.choice(("iron", "diamond"))
                weapon = "axe" if kind == "forge" else "sword"
                groups = [(mob, 1, f"{material}_{weapon}", material)]
            elif kind == COURTYARD5_FUNCTION_NAME:
                basin_side = room["length"] - 4
                groups = [(mob, (basin_side - 1) // 2)]
            elif mob == "stray":
                groups = [(mob, 1, "bow")]
            elif kind == SHOOTING_RANGE:
                groups = [(mob, rng.randint(3, 5), "bow")]
            elif kind == TRAINING_HALL:
                swords = [item for item in MONSTER_WEAPONS if item.endswith("_sword")]
                groups = [(mob, 1, rng.choice(swords)) for _ in range(rng.randint(2, 5))]
            else:
                groups = [(mob, 1)]
            if kind in MAZE_COURTYARD_TYPES and kind != MINOTAUR_YARD:
                spider = mob if kind in HEDGE_MAZES else "spider"
                groups.append((spider, (len(room["interior"]) + 99) // 100))
        else:
            groups = custom

        cube_size = 0
        if dark_fortress and kind == COURTYARD5_FUNCTION_NAME:
            # При Size=3 куб уже шире двух блоков между чашей и стеной.
            side = room["length"] - 4
            cube_size = 0 if side <= 4 else 1 if side <= 8 else 2
        boss = _has_minotaur(room)
        cells = room["interior"]
        floor = room.get("y", 0)
        roof = _vertical_bounds(room)[1] + 1
        for y in (floor, roof):
            if y == roof:
                if not include_roof or kind in MAZE_COURTYARD_TYPES or kind.startswith("corridor_type") or room.get("dungeon"):
                    break
                groups = [("spider", 1)]
            # Обычному пауку и разорителю нужен участок 2×2.
            free = {(x, z) for x, z in cells
                    if blocks.get((x, y - 1, z)) not in (None, "lava_cauldron")
                    and blocks.get((x, y, z)) in PASSABLE_GROUND_COVER
                    and blocks.get((x, y + 1, z)) in (None, "tall_grass")
                    and (y != roof or tops[x, z] == y - 1)}
            if interior and y == floor:
                free -= stands.get(y, set())
            basin = None
            if kind == COURTYARD5_FUNCTION_NAME:
                # В больших чашах вода растекается уже после выполнения команд.
                basin = {(x, z) for x, z in cells
                         if blocks.get((x, y - 1, z)) in ("soul_sand", "sea_lantern")
                         and blocks.get((x, y, z)) in (None, "water")
                         and (x, y + 1, z) not in blocks}
                # Лава стекает с колонны после постройки. Оставляем всю чашу свободной.
                if dark_fortress:
                    free -= basin
                    basin = None
                elif any(mob == "drowned" for mob, *_ in groups):
                    free -= basin
            hedge_space = None
            moves = room.get("object_moves", {}) if y == floor else {}
            # Process the boss first without changing the row numbers saved by the editor.
            rows = list(enumerate(groups))
            if boss:
                rows.sort(key=lambda item: item[1][0] != "ravager")
            reserved = {}
            arena = set()
            if moves and boss:
                cx, cz = _arena_center(room)
                arena = {(cx-i, cz-j) for i in (0, 1) for j in (0, 1)}
            for row, (species, count, *_) in (rows if moves else ()):
                if custom is None and kind == "warehouse" and species == "spider" and not _wide_cells(free):
                    species = "cave_spider"
                space = basin if basin is not None and species == "drowned" else free
                for n in range(count):
                    key = f"{kind}:mob:{row}:{species}:{n}"
                    if key not in moves:
                        continue
                    a, b = _object_point(room, moves[key][:2])
                    wide = _wide_monster(species, cube_size)
                    offsets = (-.5, .5) if wide else (0,)
                    cells_needed = {(a+i, b+j) for i in offsets for j in offsets}
                    moving_boss = boss and row == rows[0][0] and n == 0
                    if not moving_boss and cells_needed & arena:
                        continue
                    if not cells_needed <= space or (species == "ravager" and any(
                            (i, y+2, j) in blocks for i, j in cells_needed)):
                        continue
                    if moving_boss:
                        arena.clear()
                    space -= cells_needed
                    x, z = (int(a+.5), int(b+.5)) if wide else (a+.5, b+.5)
                    reserved[row, n] = x, y, z, cells_needed
            for row, (mob, amount, *equipment) in rows:
                trait = equipment.pop() if len(equipment) == 3 else "auto"
                if trait == "auto":
                    trait = "normal" if y == roof else _default_trait(kind, mob)
                yard_spiders = custom is None and kind in MAZE_COURTYARD_TYPES and mob in ("spider", "cave_spider")
                positions = basin if basin is not None and mob == "drowned" else free
                if (custom is None and kind == "warehouse" and y == floor
                        and mob == "spider" and not _wide_cells(free)
                        and ((row, 0) not in reserved or len(reserved[row, 0][3]) == 1)):
                    mob = "cave_spider"
                overhead = {(x, z) for x, z in free if (x, y + 2, z) in blocks} if mob == "ravager" else ()
                center = _arena_center(room) if boss and (row, 0) not in reserved else None
                manual = {n: reserved[row, n] for n in range(amount) if (row, n) in reserved}
                # Keep the gear roll in step with automatic placement for single-cell mobs.
                if manual and not _wide_monster(mob, cube_size):
                    for i in range(len(manual)):
                        rng.randrange(len(positions) + len(manual) - i)
                amount -= len(manual)
                spots = [(x, y, z, occupied) for x, z, occupied in _monster_positions(
                    mob, positions, amount, face, rng, overhead=overhead, center=center, cube_size=cube_size)]
                remaining = amount - len(spots)
                if remaining and mob == "spider" and kind in HEDGE_MAZES:
                    height = floor + HEDGE_MAZES[kind][2]
                    if hedge_space is None:
                        hedge_space = {(x, z) for x, z in cells if (x, height, z) not in blocks}
                        leaves = {(x, z) for x, z in cells
                                  if blocks.get((x, height-1, z), "").endswith(("_leaves", "_mushroom_block"))}
                    spots.extend((x, height, z, occupied) for x, z, occupied in _monster_positions(
                        mob, hedge_space, remaining, face, rng, supports=leaves))

                automatic = iter(spots)
                for n in range(amount + len(manual)):
                    spot = manual.get(n) or next(automatic, None)
                    if spot is None:
                        continue
                    x, height, z, occupied = spot
                    index = n+1
                    key = f"{kind}:mob:{row}:{mob}:{n}"
                    if targets is not None and "design_key" in room and height == floor:
                        targets[x-.5, height, z-.5] = room, key, (x-.5, z-.5)
                    actual = "swift" if yard_spiders and index % 3 == 0 else trait
                    if difficulty == "easy":
                        actual = "lazy"
                    is_boss = boss and mob == "ravager"
                    move = moves.get(key, ())
                    yaw = (move[2] + DIR_INDEX[room["face"]]) % 4 * 90 if len(move) == 3 else None
                    nbt = _monster_nbt(mob, rng, *equipment, courtyard=kind in MAZE_COURTYARD_TYPES,
                                       minotaur=is_boss, trait=actual, difficulty=difficulty, yaw=yaw, cube_size=cube_size)
                    boss = False
                    summon = f"summon minecraft:{mob} ~{x} ~{height} ~{z} {nbt}"
                    if y == roof:
                        # На крыше могут остаться блоки исходного ландшафта.
                        checks = " ".join(f"if block ~{i} ~{y} ~{j} minecraft:air"
                                          for i, j in sorted(occupied))
                        summon = f"execute {checks} run {summon}"
                    if is_boss:
                        result.append(_remove_arena(room))
                    result.append(summon)
                    if actual == "guard" or actual in TRAIT_SPEED:
                        target = f"@e[type=minecraft:{mob},tag={TRAIT_TAG}{actual},distance=..0.1,limit=1,sort=nearest]"
                        action = (f"function {NAMESPACE}:guard_init" if actual == "guard" else
                                  f"attribute @s minecraft:movement_speed modifier add {NAMESPACE}:trait "
                                  f"{TRAIT_SPEED[actual]} add_multiplied_base")
                        result.append(f"execute positioned ~{x} ~{height} ~{z} as {target} run {action}")
                    if is_boss:
                        # The marker anchors the arena bounds. boss_init looks for the new
                        # ravager at the execution position while @s remains the marker.
                        cx, cz = _arena_center(room)
                        offset = f"positioned ~{x-cx} ~ ~{z-cz} " if (x, z) != (cx, cz) else ""
                        result.append(f"execute positioned ~{cx} ~{y} ~{cz} summon minecraft:marker "
                                      f"{offset}run function {NAMESPACE}:boss_init")
                    if placed_mobs is not None:
                        place = "roof" if y == roof else _poem_room(room)
                        placed_mobs.setdefault(place, set()).add("minotaur" if is_boss else mob)

    return result


START_CHEST_NAME = "Дары Минотавра"
START_ITEMS = (("iron_sword", 1), ("bow", 1), ("arrow", 10), ("apple", 1))


def _floor_count_words(count: int) -> str:
    small = ("ноль", "один", "два", "три", "четыре", "пять", "шесть", "семь", "восемь",
             "девять", "десять", "одиннадцать", "двенадцать", "тринадцать", "четырнадцать",
             "пятнадцать", "шестнадцать", "семнадцать", "восемнадцать", "девятнадцать")
    if count < 20:
        return small[count]
    tens = ("", "", "двадцать", "тридцать", "сорок", "пятьдесят", "шестьдесят",
            "семьдесят", "восемьдесят", "девяносто")
    ten, unit = divmod(count, 10)
    if ten >= len(tens):
        return str(count)
    return tens[ten] + (" " + small[unit] if unit else "")


def _poem_room(room):
    kind = room["type"]
    if kind in HEDGE_MAZES:
        return "hedges"
    if kind.startswith("corridor_type") and sum(
            bool(d["used"] or d["role"]) for d in room.get("doors", ())) == 1:
        return "dead_end"
    return kind


def _labyrinth_book(placements, mobs, *, traps=False):
    """По трёхстишию на тип помещения, с учётом размещённых в нём стражей."""
    poem = json.loads((BOOKS_DIR / "labyrinth.json").read_text(encoding="utf-8"))
    if placements and placements[0].get("dungeon"):
        variant = poem["dungeon"]
        poem.update(variant, rooms={**poem["rooms"], **variant["rooms"]})
    floors = len({room.get("floor_y", 0) for room in placements})
    kinds = {_poem_room(room) for room in placements}
    tiers = (poem["single_floor"] if floors == 1 else
             poem["floors"].format(floors=_floor_count_words(floors)))
    pages = [poem["prologue"], poem["welcome"], poem["gifts"], tiers, poem["simile"]]
    if traps:
        pages.append(poem["traps"])
    pages.append(poem["warning"] if mobs else poem["quiet"])

    guards = poem["monsters"]
    mentioned = set()
    for kind, couplet in poem["rooms"].items():
        if kind not in kinds and kind not in mobs:
            continue
        occupants = mobs.get(kind)
        if occupants:
            endings = poem["endings"].get(kind, {})
            # Сначала выбираем строку, написанную специально для этой комнаты.
            mob = next(m for m in (*endings, *guards) if m in occupants)
            last = endings.get(mob) or guards[mob]
            mentioned.add(mob)
        else:
            last = poem["peace"][kind]
        pages.append(couplet + "\n" + last)
        if kind == MINOTAUR_YARD and occupants and "minotaur" in occupants:
            pages.extend([poem["warriors"], poem["battle"]])

    # В ручном плане в одном зале могут собраться все виды стражей.
    others = set().union(*mobs.values()) - mentioned
    extra = [line for mob, line in guards.items() if mob in others]
    for i in range(0, len(extra), 3):
        lines = extra[i:i + 3]
        pages.append("\n".join(poem["more_guards"][:3 - len(lines)] + lines))
    if "treasury" in kinds:
        pages.extend([poem["prophecy"], poem["epilogue"]])
    else:
        pages.extend(poem["without_treasury"])
    return {"title": poem["title"], "author": poem["author"], "pages": pages}


def _spare_torches(placements, monsters):
    # Считаем от сокровищницы назад. В ручном плане первый выход может
    # быть заперт ещё до встречи с разорителем в следующем дворе.
    needed = int(any(room["type"] == "treasury" for room in placements))
    for room in reversed(placements):
        if room["type"] == MINOTAUR_YARD:
            needed += sum(not d.get("disabled") for d in room.get("doors", ())) == 2
            if monsters and _has_minotaur(room):
                needed = max(0, needed - 2)
    return needed


def _start_chest_commands(face, placements, mobs, *, traps=False):
    items = [chest_item_snbt(item, count, slot)
             for slot, (item, count) in enumerate(START_ITEMS)]
    items.append(_potion_entry(len(items), "healing"))
    if spare := _spare_torches(placements, "minotaur" in mobs.get(MINOTAUR_YARD, ())):
        items.append(chest_item_snbt("redstone_torch", spare, len(items)))
    items.append(written_book_nbt(len(items), _labyrinth_book(placements, mobs, traps=traps)))
    return [
        f"setblock {rel(face, 0, 1, 1)} minecraft:air",
        f"setblock {rel(face, 0, 0, 1)} minecraft:chest[facing={LEFT_DIRECTIONS[face]},type=single]"
        f'{{CustomName:"{START_CHEST_NAME}",Items:[{",".join(items)}]}}',
    ]


CRACKED_WALLS = {"stone_bricks", "deepslate_bricks", "nether_bricks"}
MOSSY_WALLS = {"stone_bricks": "mossy_stone_bricks", "cobblestone": "mossy_cobblestone"}


def _facade_corners(cells):
    """Выпуклые и вогнутые углы общего контура этажа."""
    corners = set()
    for x, z in cells:
        for dx, dz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            side = (x+dx, z) in cells
            front = (x, z+dz) in cells
            if (not side and not front) or (side and front and (x+dx, z+dz) not in cells):
                corners.add((x, z))
                break
    return corners


def _castle_moss_commands(rooms, seed, wall):
    moss = MOSSY_WALLS.get(wall)
    if not moss:
        return []
    open_types = (*MAZE_BRIDGE_TYPES, BALCONY_TYPE1, STAIRCASE3_FUNCTION_NAME)
    enclosed = [(i, room) for i, room in enumerate(rooms)
                if not room.get("dungeon") and room["type"] not in open_types]
    floors = defaultdict(set)
    for _, room in enclosed:
        floors[room.get("y", 0)].update(room["footprint"])
    turns = {y: _facade_corners(cells) for y, cells in floors.items()}
    commands = []
    for index, room in enclosed:
        kind = room["type"]
        if kind == MINOTAUR_YARD:
            continue
        # Локальные координаты сохраняют рисунок при повороте замка.
        walls = {_object_point(room, cell, local=True) for cell in room["footprint"] - room["interior"]}
        y = room.get("y", 0)
        corners = []
        for x, z in sorted(walls):
            u, v = _object_point(room, (x, z))
            if (u, v) in turns[y]:
                corners.append((x, z))
            elif (all((u+dx, v+dz) in floors[y] for dx, dz in DIR_VECTORS.values())
                  and ((x-1, z) in walls or (x+1, z) in walls)
                  and ((x, z-1) in walls or (x, z+1) in walls)):
                # Внутренний угол комнаты, скрытый от фасада.
                corners.append((x, z))
        rng = random.Random(f"moss:{room.get('room_seed', seed)}:{kind}:{index}")
        heights = {}
        # В трёх углах из четырёх мох поднимается выше и переходит на обе стены.
        for x, z in rng.sample(corners, len(corners) - len(corners)//4):
            heights[x, z] = rng.randint(2, 3)
            for dx, dz in DIR_VECTORS.values():
                cell = x+dx, z+dz
                if cell in walls:
                    heights.setdefault(cell, rng.choice((1, 1, 2)))
        for x, z in sorted(walls):
            if (x, z) not in heights and rng.random() < 0.005:
                heights[x, z] = 1
                for dx, dz in DIR_VECTORS.values():
                    cell = x+dx, z+dz
                    if cell in walls and rng.random() < 0.35:
                        heights.setdefault(cell, 1)
        for cell, height in heights.items():
            x, z = _object_point(room, cell)
            commands.append(f"fill ~{x} ~{y} ~{z} ~{x} ~{y+height-1} ~{z} "
                            f"minecraft:{moss} replace minecraft:{wall}")
    return commands


def _maze_variant_commands(
    placements: list[dict],
    seed: int | None,
    target_face: str,
    rooms_count: int,
    fill_under: int = 0,
    interior: bool = True,
    monsters: bool = False,
    difficulty: str = "normal",
    wall: str = "stone_bricks",
    palace: bool = False, dark_fortress=False,
) -> list[str]:
    commands = [
        f"# Лабиринт {NAMESPACE}:{FUNCTION_NAME}_{target_face}, "
        f"версия генератора {VERSION}",
        f"# Направление: {target_face}",
        f"# Комнат (не считая коридоров): {rooms_count} "
        f"(всего размещений, считая коридоры и вход/выход: {len(placements)})",
    ]
    if seed is not None:
        commands.append(f"# Seed: {seed}")
    decor_rng = random.Random(seed) if seed is not None else None
    dungeon = bool(placements) and placements[0].get("dungeon", False)
    deferred = []
    if not dungeon:
        covered = set()
        commands += _fill_under_commands(placements, "minecraft:stone_bricks", fill_under=fill_under,
                                         covered=covered, deferred=deferred)
    commands += _maze_room_commands(placements, decor_rng, interior=interior, palace=palace, lava=dark_fortress)
    if not dungeon:
        commands += _castle_moss_commands(placements, seed, wall)
        fixtures = ()
        if palace and interior:
            from preview.maze_preview import block_map
            fixtures = block_map(line for line in commands
                                 if "minecraft:lantern[hanging=true" in line or "minecraft:iron_chain[" in line)
        commands += _roof_commands(placements, covered=covered, palace=palace, fixtures=fixtures)
    elif interior:
        for room in placements:
            if room["type"] == "treasury":
                x, z = _beacon_column(room)
                # Оставляем стекло над заслонкой. Верх мира задаётся абсолютной высотой.
                commands.append(f"execute align xyz run fill ~{x} ~{room['y'] + 9} ~{z} ~{x} 319 ~{z} minecraft:air")
    mobs = {}
    if monsters:
        commands += _monster_commands(placements, commands, seed, target_face,
                                      interior=interior, placed_mobs=mobs, difficulty=difficulty, dark_fortress=dark_fortress)
    if interior and any(d["role"] == "entrance" for room in placements for d in room["doors"]):
        traps = any(" minecraft:dispenser[facing=up]" in command for command in commands)
        commands += _start_chest_commands(target_face, placements, mobs, traps=traps)
    commands.extend(deferred)
    return commands


# Смещение по Y для привязки к блоку под ногами: на dirt_path (высота 15/16)
# ноги игрока опускаются на 1/16 блока, и без выравнивания относительные
# координаты (~) съезжали бы на блок вниз, а координаты округлялись бы вниз.
ANCHOR_Y_OFFSET = 0.5


def _anchor_prefix() -> str:
    """Привязывает выполнение к целым координатам блока под ногами игрока."""
    return f"positioned ~ ~{ANCHOR_Y_OFFSET} ~ align xyz"


COMMAND_LIMIT = 65_536  # minecraft:max_command_sequence_length


def estimate_operations(
    floors: int, rooms: int, *, seeded: bool, fill_under: int, interior: bool = True,
    monsters: bool = False,
) -> int:
    """Приблизительная стоимость maze по пробным сборкам, без планирования этажей."""
    # К базовой стоимости с торцевыми комнатами добавляем спальни выше первого этажа.
    additional = floors - 1 + _total_rooms(rooms, floors) - _total_rooms(MAZE_MIN_ROOMS, floors)
    # Как в _floor_rooms, каждые четыре запрошенные комнаты добавляют двор и мост.
    yards = max(0, rooms - MAZE_MIN_ROOMS) // 4
    upper = floors - 1
    # В базовую сборку входят дворы с изгородями даже без интерьера.
    structure = 2_850 + 600 * upper + 75 * additional + 220 * yards
    if fill_under:
        # По пробным замкам основную стоимость дают контуры оснований и ступени.
        # На глубине 1 заполняются просветы под верхними этажами. На глубине
        # 2 добавляется первый этаж, до 4 — пониженные помещения.
        masonry = 1_550 + 45 * additional + 110 * yards
        first_floor = masonry // floors
        depth = min(fill_under, MAX_FILL_DEPTH)
        structure += masonry - first_floor
        if depth >= 2:
            structure += first_floor * min(10, 6 + depth) // 10
        # Высота fill почти не влияет на число операций. Оставляем небольшой
        # запас на разбиение крупных объёмов при ограничении 32 768 блоков.
        structure += depth * (1 + yards // 4)
        if fill_under == FILL_TO_GROUND:
            # В maze входят запуск столбцов и проверка ступеней у земли.
            # Последующие такты не расходуют лимит вызова maze.
            # При наложении этажей часть оснований упирается в крыши.
            structure += 3_500 + 3_300 // floors + (50 * additional + 400 * yards) // floors
    decor = 850 + 95 * upper + 55 * additional + 30 * yards
    if not seeded:
        # Игра выбирает освещение в коридорах независимо от интерьера.
        structure += 740 + 250 * upper + 55 * additional
        decor += 2_260 + 950 * upper + 155 * additional
    if monsters:
        structure += 6 * _total_rooms(rooms, floors) + yards
    return structure + (decor if interior else 0)


def operation_counts(lines: list[str]) -> dict[str, int]:
    """Верхняя оценка стоимости одного вызова функции для каждого направления."""
    common = 1  # CallFunction
    counts = dict.fromkeys(DIR_ORDER, 0)
    selectors = {f"@s[y_rotation={v}]": k for k, v in YAW_RANGES.items()}
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        direction = None
        # BuildContexts учитывает модификаторы даже после пустого выбора @s.
        # Без seed учитываем все возможные исходы случайного декора.
        while line.startswith("execute "):
            prefix, line = line.split(" run ", 1)
            tokens = prefix.split()
            common += sum(t in ("if", "positioned", "align", "store") for t in tokens)
            if tokens[1:3] == ["if", "entity"]:
                direction = selectors[tokens[3]]
        if direction is None:
            common += 1
        else:
            counts[direction] += 1
    return {face: common + n for face, n in counts.items()}


def operation_summary(operations: dict[str, dict[str, int]]) -> tuple[str, str]:
    """Текст для окна и консоли. Лимит применяется к каждой функции отдельно."""
    peaks = {name: max(costs.values()) for name, costs in operations.items()}
    summary = " · ".join(f"{name} ≤ {peak}" for name, peak in peaks.items())
    over = [name for name, peak in peaks.items() if peak > COMMAND_LIMIT]
    warning = ""
    if over:
        warning = (
            Text(
                "Оценка для {0} превышает стандартный лимит {1}. Minecraft может прервать выполнение. Уменьшите "
                "число этажей или комнат.",
                "The estimate for {0} exceeds the default limit of {1}. Minecraft may interrupt the function. "
                "Reduce the number of floors or rooms.").format(', '.join(over), COMMAND_LIMIT)
        )
    return summary, warning


def _direction_commands(name, variants, bodies):
    if bodies is None:
        # Совместимость с API, возвращающим одну автономную функцию.
        return _inline_yaw_commands(variants)
    commands = []
    bodies.update(variants)
    for face in variants:
        commands.append(
            f"execute if entity @s[y_rotation={YAW_RANGES[face]}] {_anchor_prefix()} "
            f"run function {NAMESPACE}:{name}_{face}"
        )
    return commands


def _optimize_functions(functions, stage=_ignore_stage, materials=None, *, dungeon=False):
    """Оптимизирует готовые строки каждой функции после замены материалов."""
    percent = 82
    for name, (entry, bodies) in functions.items():
        entry[:] = _merge_blocks(_function_text(entry, materials, dungeon=dungeon).splitlines())
        for i, (face, lines) in enumerate(bodies.items(), start=1):
            if name in (FUNCTION_NAME, DEMAZE_FUNCTION_NAME):
                stage(percent, Text("Оптимизация команд {0} · направление {1}/{2}", "Optimizing {0} commands · direction {1}/{2}").format(name, i, len(bodies)))
                percent += 1
            bodies[face] = _merge_blocks(_function_text(lines, materials, dungeon=dungeon).splitlines())


def _generate_maze_functions(seed, rooms, built, fill_under, stats, stage, *, interior, palace=False, wall="stone_bricks", monsters=False, difficulty="normal", dark_fortress=False):
    build, remove = {}, {}
    maze, _ = _maze_commands(
        seed, "east", rooms, stats, built=built, fill_under=fill_under, bodies=build, stage=stage, interior=interior, monsters=monsters, wall=wall, palace=palace, difficulty=difficulty, dark_fortress=dark_fortress,
    )
    demaze, _ = _demaze_commands(
        seed, "east", rooms, built=built, fill_under=fill_under, bodies=remove, stage=stage, monsters=monsters, palace=palace,
    )
    return {FUNCTION_NAME: (maze, build), DEMAZE_FUNCTION_NAME: (demaze, remove)}


def maze_functions(seed, rooms, built, fill_under, stats=None, stage=_ignore_stage, *, interior=True, monsters=False, difficulty="normal"):
    """Для проверки лабиринта без сборки остальных функций датапака."""
    functions = _generate_maze_functions(seed, rooms, built, fill_under, stats, stage, interior=interior, monsters=monsters, difficulty=difficulty)
    _optimize_functions(functions, stage)
    return functions


def function_costs(entry, bodies):
    costs = operation_counts(entry)
    for face, lines in bodies.items():
        costs[face] += operation_counts(lines)[face]
    return costs


def _inline_yaw_commands(variants: dict[str, list[str]]) -> list[str]:
    """Встраивает команды вариантов в одну функцию с выбором по yaw."""
    commands = ["# Выбор варианта по направлению взгляда игрока (yaw)"]
    for direction in DIR_ORDER:
        yaw_range = YAW_RANGES[direction]
        commands.append(f"# Направление {direction}: y_rotation={yaw_range}")
        for cmd in variants[direction]:
            if cmd.lstrip().startswith("#"):
                if cmd in (YARD_MASONRY_START, YARD_MASONRY_END):
                    commands.append(cmd)
                continue
            commands.append(
                f"execute if entity @s[y_rotation={yaw_range}] "
                f"{_anchor_prefix()} run {cmd}"
            )
    return commands


def _upper_shaft_opening(up):
    face = up["face"]
    x, z = up["origin"]
    if up["type"] == STAIRCASE2_FUNCTION_NAME:
        # Из верхнего коридора смотрим внутрь шахты через (3, -1) и (2, -1).
        fx, fz, rx, rz = FACE_VECTORS[face]
        x, z = x + 3 * fx - 2 * rx, z + 3 * fz - 2 * rz
        face = RIGHT_DIRECTIONS[face]
    return face, (x, z)


def _floor_alignment(down, up):
    face, (x, z) = _upper_shaft_opening(up)
    steps = (DIR_INDEX[face] - DIR_INDEX[down["face"]]) % 4
    ox, oz = _rotate_cell(down["origin"], steps)
    return face, steps, (x - ox, z - oz)


def _spiral_target(first_bounds, first_shaft, level):
    """Цель для следующей шахты на общей окружности вокруг центра первого этажа."""
    left, top, right, bottom = first_bounds
    cx, cz = (left + right) / 2, (top + bottom) / 2
    x, z = first_shaft
    dx, dz = _rotate_cell((x - cx, z - cz), level)
    return cx + dx, cz + dz


def _stack_score(bounds, candidate, down, up, target):
    # При повороте на кратный 90° угол достаточно двух противоположных углов.
    _, steps, (dx, dz) = _floor_alignment(down, up)
    x0, z0, x1, z1 = _maze_bounds(r for r in candidate if r is not down)
    a, b = _rotate_cell((x0, z0), steps)
    c, d = _rotate_cell((x1, z1), steps)
    left, top, right, bottom = bounds
    width = max(right, max(a, c) + dx) - min(left, min(a, c) + dx) + 1
    depth = max(bottom, max(b, d) + dz) - min(top, min(b, d) + dz) + 1
    # У последнего этажа вместо следующей шахты ориентируемся на выход.
    end = next((r["origin"] for r in candidate
                if r is not down and r["type"] == STAIRCASE_FUNCTION_NAME), None)
    if end is None:
        end = next(d["cell"] for r in candidate for d in r["doors"] if d["role"] == "exit")
    x, z = _rotate_cell(end, steps)
    deviation = (x + dx - target[0]) ** 2 + (z + dz - target[1]) ** 2
    area = width * depth
    return area + deviation, area, max(width, depth)


def _turned_floor_fits(plan, down, up, aligned):
    # После поворота прямоугольная шахта выходит за границы резерва.
    rooms = aligned.copy()
    reserve = rooms.pop(plan.index(down))
    opening = set(_door_cells(reserve["doors"][0]))
    for room in rooms:
        if room["type"] != CORRIDOR4_FUNCTION_NAME:
            continue
        for door in room["doors"]:
            if door["used"] and set(_door_cells(door)) == opening:
                shaft = dict(up, doors=[door])
                return _can_place_room(shaft, rooms, room, door)
    return False


def _beacon_column(room):
    x, z = room["origin"]
    dx, dz = DIR_VECTORS[room["face"]]
    return x + 9 * dx, z + 9 * dz


def _stack_floors(candidates: list[list[list[dict]]], transitions: list[str],
                  stage: StageReporter = _ignore_stage, *, require_short=True, dungeon=False) -> list[list[dict]]:
    """Подбираем совместимые планы от самого компактного с возвратом к нижним этажам."""
    plans = []
    layouts = set()
    checked = 0

    def lower_shaft(candidate):
        # В подземелье на промежуточный этаж приходят сверху и уходят вниз.
        rooms = reversed(candidate) if dungeon else candidate
        return next(r for r in rooms if r["type"] == STAIRCASE_FUNCTION_NAME)

    def place(level, up, direction):
        nonlocal checked
        if level == len(candidates):
            return True
        y = level * FLOOR_HEIGHT
        blocked = set()
        treasury_blocked = set()
        for lower in plans:
            for room in lower:
                if dungeon:
                    # Подземные дворы примыкают к подполу верхнего этажа.
                    # Только сокровищница и луч маяка выходят за перекрытие.
                    if room["type"] == "treasury":
                        blocked.add(_beacon_column(room))
                        if _vertical_bounds(room)[1] > y - 2:
                            blocked.update(room["footprint"])
                    continue
                top = _vertical_bounds(room)[1]
                if room["type"] in MAZE_COURTYARD_TYPES:
                    top = room["y"] + COURTYARD_CLEAR_TOP
                    if top >= y - 2:
                        blocked.update(room["footprint"])
                # Подпол сокровищницы на блок ниже обычного. С потолком
                # нижней комнаты может совпасть только каменный слой.
                if top > y - 3:
                    treasury_blocked.update(room["footprint"])

        options = candidates[level]
        if up is not None:
            bounds = _maze_bounds(r for plan in plans for r in plan)

            first = next(r for r in plans[0] if r["type"] in SPIRAL_STAIRCASE_TYPES)
            target = _spiral_target(_maze_bounds(plans[0]), first["origin"], direction * level)

            def score(candidate):
                down = lower_shaft(candidate)
                return _stack_score(bounds, candidate, down, up, target)

            options = sorted(options, key=score)
        for candidate in options:
            if len(candidates) > 1 and checked % 100 == 0:
                number = len(candidates) - level if dungeon else level + 1
                stage(None, Text("Стыковка этажей · этаж {0}/{1} · проверено {2}", "Aligning floors · floor {0}/{1} · checked {2}").format(number, len(candidates), checked))
            checked += 1
            layout = _corridor_layout(candidate)
            if layout in layouts:
                continue
            if up is None:
                plan = candidate.copy()
                if transitions and require_short:
                    probe = plan.copy()
                    _add_short_stairs(probe, random.Random(0), dungeon=dungeon)
                    if not any(r["type"] == STAIRCASE3_FUNCTION_NAME for r in probe):
                        continue
            else:
                down = lower_shaft(candidate)
                face, _, shift = _floor_alignment(down, up)
                plan = _transform_placements(candidate, down["face"], face, shift)
                if (up["type"] == STAIRCASE2_FUNCTION_NAME
                        and not _turned_floor_fits(candidate, down, up, plan)):
                    continue
                # Шахта уже входит в нижний этаж.
                plan.pop(candidate.index(down))
                if any(not blocked.isdisjoint(r["footprint"]) for r in plan):
                    continue
                if any(r["type"] == "treasury" and not treasury_blocked.isdisjoint(r["footprint"])
                       for r in plan):
                    continue

            if dungeon and level == len(candidates) - 1:
                if not _bring_dungeon_entrance_to_edge(plan, plans, blocked):
                    continue

            next_up = None
            if level < len(transitions):
                shaft = next(r for r in plan if r["type"] == STAIRCASE_FUNCTION_NAME)
                plan.remove(shaft)
                next_up = dict(shaft, type=transitions[level])
                plan.append(next_up)
            for room in plan:
                room["floor_y"] = room["y"] = y
            layouts.add(layout)
            plans.append(plan)
            if place(level + 1, next_up, direction):
                return True
            plans.pop()
            layouts.remove(layout)
        return False

    for level, options in enumerate(candidates, start=1):
        if not options:
            number = len(candidates) + 1 - level if dungeon else level
            raise FloorPlanningError(
                tr("Не удалось построить план этажа {0}. Попробуйте другой --seed или уменьшите --rooms", "Could not plan floor {0}. Try a different seed or fewer rooms.").format(number)
            )
    if not place(0, None, 1):
        raise FloorPlanningError(tr("Не удалось совместить этажи лабиринта. Попробуйте другое --seed", "Could not align the floors. Try another seed."))
    if not transitions:
        return plans

    def area(stack):
        width, depth = _maze_bbox([room for plan in stack for room in plan])
        return width * depth

    clockwise = plans
    plans = []
    layouts.clear()
    if place(0, None, -1) and area(plans) < area(clockwise):
        return plans
    return clockwise


def _add_roof_exit(placements: list[dict]) -> bool:
    """Один спуск из свободной стены коридора на открытую крышу."""
    columns = defaultdict(list)
    roofs = defaultdict(set)
    for room in placements:
        bottom, top = _vertical_bounds(room)
        kind = room["type"]
        if kind in MAZE_COURTYARD_TYPES:
            top = room.get("y", 0) + COURTYARD_CLEAR_TOP
        elif kind not in (BALCONY_TYPE1, *MAZE_BRIDGE_TYPES, STAIRCASE3_FUNCTION_NAME):
            roofs[top].update(room["footprint"])
        cells = room["footprint"] | room["protected"]
        for door in room["doors"]:
            if door["role"] in ("entrance", "exit"):
                cells.update(_exit_clear_cells(door))
        for cell in cells:
            columns[cell].append((bottom, top, room))

    for room in sorted(placements, key=lambda r: -r.get("y", 0)):
        if any(door["role"] == "exit" for door in room["doors"]):
            continue
        y = room.get("y", 0)
        # Пол коридора на y-1, после двух ступеней пол совпадает с крышей.
        roof = roofs.get(y - 3)
        if not roof or not room["type"].startswith("corridor_type"):
            continue
        doors = {cell for door in room["doors"] for cell in _door_cells(door)}
        walls = room["footprint"] - room["interior"]
        for face, (dx, dz) in DIR_VECTORS.items():
            # На стене напротив двойной двери висят картины.
            if room["type"] == CORRIDOR4_FUNCTION_NAME and face != room["doors"][-1]["dir"]:
                continue
            for x, z in sorted(walls - doors):
                origin = x - dx, z - dz
                if origin not in room["interior"]:
                    continue
                stairs = _room_geometry(STAIRCASE3_FUNCTION_NAME, face, origin)
                entry, exit_door = stairs["doors"]
                if not entry["wall"] <= walls or entry["wall"] & doors:
                    continue
                if stairs["footprint"] & room["footprint"] != entry["wall"]:
                    continue
                ex, ez = exit_door["cell"]
                landing = {(ex + i * dx, ez + i * dz) for i in (1, 2)}
                if not landing <= roof or any(
                    top > y - 3 for cell in landing for _, top, _ in columns[cell]
                ):
                    continue
                if any(other is not room and top > y - 3 and bottom <= y + 4
                       for cell in stairs["footprint"] for bottom, top, other in columns[cell]):
                    continue
                stairs.update(y=y, floor_y=y, rise=-2, roof_exit=True)
                entry["used"] = exit_door["used"] = True
                if room["type"] == CORRIDOR5_FUNCTION_NAME:
                    # Координаты для ваз локальные и не меняются при повороте плана.
                    ox, oz = room["origin"]
                    room["roof_approach"] = tuple(
                        (origin[0] - ox) * fx + (origin[1] - oz) * fz
                        for fx, fz in (DIR_VECTORS[room["face"]],
                                       DIR_VECTORS[RIGHT_DIRECTIONS[room["face"]]])
                    )
                placements.append(stairs)
                return True
    return False


def _extend_entrance(placements, face):
    """Выводит вход из-под кладки, сохраняя привязку двери к игроку."""
    entry = next(((room, i) for room in placements for i, door in enumerate(room["doors"])
                  if door["role"] == "entrance"), None)
    if entry is None or all(_vertical_bounds(r)[0] <= -2 for r in placements):
        return placements
    start, index = entry
    door = start["doors"][index]
    # Проверяем, где оказалась бы кладка без выреза перед старой дверью.
    rows, *_ = _under_layout(placements, True, False, reserve_entrance=False)
    masonry = {(x, z) for (low, high, z), xs in rows.items()
               if low <= 1 and high >= 0 for x in xs}

    # Для каждой полосы подхода находим внешний край кладки. Просвет
    # между двумя опорами ещё не означает, что вход вышел наружу.
    edges = defaultdict(dict)
    for dx, dz in DIR_VECTORS.values():
        edge = edges[dx, dz]
        for x, z in masonry:
            lane, depth = z * dx - x * dz, x * dx + z * dz
            edge[lane] = max(edge.get(lane, depth), depth)

    def blocked(portal):
        x, z = portal["cell"]
        dx, dz = DIR_VECTORS[portal["dir"]]
        lane, depth = z * dx - x * dz, x * dx + z * dz
        half = MAZE_EXIT_CLEAR_SIZE // 2
        edge = edges[dx, dz]
        return any(edge.get(i, depth - 1) >= depth
                   for i in range(lane - half, lane + half + 1))

    if not blocked(door):
        return placements
    ground = []
    occupied = set()
    stair_walls = set()
    for room in placements:
        bottom, top = _vertical_bounds(room)
        if bottom > 4 or top < -2:
            continue
        # У высокого марша с коридором могут совпасть только сплошные
        # боковые стены. Под ступенями и площадками строить нельзя.
        if room["type"] == STAIRCASE3_FUNCTION_NAME and bottom >= 3:
            axis = room["interior"] | {d["cell"] for d in room["doors"]}
            stair_walls.update(room["footprint"] - axis)
            occupied.update(axis)
            continue
        ground.append(room)
        occupied.update(room["footprint"], room["protected"])
        for d in room["doors"]:
            if d["role"] == "exit":
                occupied.update(_exit_clear_cells(d))

    chain = _entrance_chain(start, index, ground, occupied, stair_walls, blocked)
    if not chain:
        return placements

    outer = chain[-1]["doors"][1]
    for part in chain:
        part.update(y=0, floor_y=0)
    inward = OPPOSITE_DIRECTIONS[outer["dir"]]
    dx, dz = DIR_VECTORS[face]
    x, z = _rotate_cell(outer["cell"], DIR_INDEX[face] - DIR_INDEX[inward])
    return _transform_placements(placements + chain, inward, face, (dx - x, dz - z))


def _bring_dungeon_entrance_to_edge(plan, lower_plans, blocked):
    """Выводим вход из описывающего квадрата всех этажей до привязки к игроку."""
    start, index = next((room, i) for room in plan for i, door in enumerate(room["doors"])
                        if door["role"] == "entrance")
    xmin, zmin, xmax, zmax = _maze_bounds(room for floor in [*lower_plans, plan] for room in floor)
    # Удвоенные координаты сохраняют центр между блоками при нечётной
    # разнице сторон. Квадрат считаем до добавления входного коридора.
    center_x2, center_z2 = xmin + xmax, zmin + zmax
    side = max(xmax - xmin, zmax - zmin)

    def clearance(portal):
        x, z = portal["cell"]
        dx, dz = DIR_VECTORS[portal["dir"]]
        return (2 * x - center_x2) * dx + (2 * z - center_z2) * dz - side

    if clearance(start["doors"][index]) >= 0:
        return True
    # Сквозь коридор не должны проходить луч маяка и верх нижней лестницы.
    occupied = blocked.copy()
    if lower_plans:
        for room in lower_plans[-1]:
            if room["type"] in SPIRAL_STAIRCASE_TYPES:
                occupied.update(room["footprint"])
    for room in plan:
        occupied.update(room["footprint"], room["protected"])
    # Одноэтажный план может разделять двери с исходным кандидатом.
    start_copy = dict(start, doors=[d.copy() for d in start["doors"]])
    chain = _entrance_chain(start_copy, index, plan, occupied, set(),
                            lambda portal: clearance(portal) <= 0)
    if not chain:
        return False
    plan[plan.index(start)] = start_copy
    plan.extend(chain)
    return True


def _entrance_chain(start, index, ground, occupied, stair_walls, blocked):
    """Ищет прямой или поворотный проход и переносит дверь на его торец."""
    door = start["doors"][index]

    def fits(part, portal):
        return (part is not None
                and (part["footprint"] - portal["wall"]).isdisjoint(occupied)
                and part["interior"].isdisjoint(stair_walls))

    def straight(parent, side, chain):
        # Ищем ближайший свободный торец. Длинный участок разбиваем так,
        # чтобы у последней секции тоже хватило места для трёх блоков внутри.
        portal = parent["doors"][side]
        x, z = portal["cell"]
        dx, dz = DIR_VECTORS[portal["dir"]]
        minimum, maximum = CORRIDOR_MIN_LENGTH + 1, CORRIDOR_MAX_LENGTH + 1
        distance = minimum
        while True:
            end = dict(portal, cell=(x + dx * distance, z + dz * distance))
            if not blocked(end) and occupied.isdisjoint(_exit_clear_cells(end)):
                break
            distance += 1
        while distance:
            step = distance if distance <= maximum else min(maximum, distance - minimum)
            part = _attach_candidate(parent, side, "corridor_type1", step - 1, ground + chain)
            if not fits(part, portal):
                return None
            chain.append(part)
            parent, side = part, 1
            portal = part["doors"][side]
            distance -= step
        return chain

    def turned():
        junction = _attach_candidate(start, index, CORRIDOR2_FUNCTION_NAME, 3, ground)
        if not fits(junction, door):
            return None
        for side in (2, 3):
            chain = straight(junction, side, [junction])
            if chain:
                junction["doors"][side]["used"] = True
                return chain
        # В тесном кармане второй поворот выводит проход вдоль препятствия.
        for length in range(CORRIDOR_MIN_LENGTH, CORRIDOR_MAX_LENGTH + 1, 2):
            for side in (2, 3):
                for turn in CORRIDOR3_DOOR_SIDES:
                    bend = _attach_candidate(junction, side, CORRIDOR3_FUNCTION_NAME,
                                             length, ground + [junction], door_side=turn)
                    if not fits(bend, junction["doors"][side]):
                        continue
                    chain = straight(bend, 2, [junction, bend])
                    if chain:
                        junction["doors"][side]["used"] = True
                        bend["doors"][2]["used"] = True
                        return chain
        return None

    chain = straight(start, index, []) or turned()
    if not chain:
        return None

    door.update(role=None, used=True)
    for part in chain:
        part["doors"][0]["used"] = True
        if part["type"] == "corridor_type1":
            part["doors"][1]["used"] = True
    outer = chain[-1]["doors"][1]
    outer.update(role="entrance", used=False)
    return chain


def _anchor_dungeon(rooms, face):
    """После стыковки снизу вверх возвращаем верхний вход к ногам игрока."""
    entrance = next(d for room in rooms for d in room["doors"] if d["role"] == "entrance")
    inward = OPPOSITE_DIRECTIONS[entrance["dir"]]
    x, z = _rotate_cell(entrance["cell"], DIR_INDEX[face] - DIR_INDEX[inward])
    dx, dz = DIR_VECTORS[face]
    height = max(room["floor_y"] for room in rooms)
    for room in rooms:
        room["y"] -= height
        room["floor_y"] -= height
        room["dungeon"] = True
    return _transform_placements(rooms, inward, face, (dx - x, dz - z))


def _build_maze_variants(
    seed: int | None,
    canonical_face: str,
    rooms_count: int | None,
    flag_color: str | None = None,
    progress: Callable[[int, int], None] | None = None,
    floors: int = MAZE_DEFAULT_FLOORS,
    retry: RetryPlanning | None = None,
    stage: StageReporter = _ignore_stage,
    room_plan: RoomPlan | None = None,
    roof_exit: bool = False,
    fill_under: int = 0,
    interior: bool = True,
    monsters: bool = False,
    dungeon: bool = False,
) -> tuple[int, dict[str, list[dict]]]:
    """Строит размещения комнат для всех 4 направлений взгляда."""
    base_placements, planned_rooms = _plan_maze_for_build(
        seed, canonical_face, rooms_count, flag_color, progress=progress, floors=floors,
        retry=retry, stage=stage, room_plan=room_plan, roof_exit=roof_exit, interior=interior,
        dungeon=dungeon, monsters=monsters,
    )
    if fill_under and not dungeon and not (isinstance(room_plan, DesignedPlan) and "entrance" in room_plan.positions[0]):
        base_placements = _extend_entrance(base_placements, canonical_face)
    variants: dict[str, list[dict]] = {}
    stage(72, Text("Подготовка четырёх направлений", "Preparing four directions"))
    for target_face in DIR_ORDER:
        dx, dz = DIR_VECTORS[target_face][:2]
        shift = (dx * MAZE_LOOK_OFFSET, dz * MAZE_LOOK_OFFSET)
        variants[target_face] = _transform_placements(
            base_placements, canonical_face, target_face, shift
        )
    return planned_rooms, variants


def _stair_openings(room):
    # Roles are relative to the staircase. Entering it ends the route on this floor.
    lower, upper = ("exit", "entrance") if room.get("dungeon") else ("entrance", "exit")
    y = room["y"]
    for height, role, (face, (x, z)) in (
        (y, lower, (room["face"], room["origin"])),
        (y + FLOOR_HEIGHT, upper, _upper_shaft_opening(room)),
    ):
        # Середина двойного проёма между локальными клетками (1, 0) и (1, 1).
        fx, fz, rx, rz = FACE_VECTORS[face]
        yield height, (x + fx + rx / 2, height + 0.5, z + fz + rz / 2), (-fx, -fz), role


def _stair_marker_key(room, role):
    number = room.get("stair_number", 1)
    role = "stair_" + role
    return role if number == 1 else f"{role}:{number}"


def _stair_markers(rooms):
    markers = {}
    for room in rooms:
        if room["type"] in SPIRAL_STAIRCASE_TYPES:
            for height, point, _, role in _stair_openings(room):
                markers.setdefault(height, {})[_stair_marker_key(room, role)] = point
    return markers


def _door_point(door, height=0):
    x, z = (sum(axis)/len(axis) for axis in zip(*_door_cells(door)))
    return x, height+0.5, z


def _preview_passages(rooms, level=None):
    """Open door centres and outward normals, grouped by type and editor selection."""
    passages = defaultdict(list)
    # The final threshold is an exit from the corridor and an entrance into the treasury.
    vault_doors = {(room.get("y", 0), door["cell"]) for room in rooms if room["type"] == "treasury"
                   for door in room["doors"]}
    for room in rooms:
        kind = room["type"]
        key = room.get("design_key", room.get("editor_key"))
        if level is not None and kind == "treasury":
            key = level, "exit"
        y = room.get("y", 0)
        floor = room.get("floor_y", y)
        if kind in SPIRAL_STAIRCASE_TYPES:
            for passage in _stair_openings(room):
                if level is None or passage[0] == floor:
                    passages[kind].append(passage)
                    if level is not None and key is not None:
                        passages[key].append(passage)
            continue
        openings = [(i, door) for i, door in enumerate(room["doors"]) if door["used"] or door["role"]]
        # A terminal corridor has only one end available for connecting another room.
        roles = {i: door["role"] for i, door in openings}
        if kind.startswith("corridor_type"):
            for i, door in openings:
                if (y, door["cell"]) in vault_doors:
                    roles[i] = "exit"
            if len(openings) == 2:
                first, second = roles
                opposite = {"entrance": "exit", "exit": "entrance"}
                if roles[first] is None:
                    roles[first] = opposite.get(roles[second])
                elif roles[second] is None:
                    roles[second] = opposite.get(roles[first])
        for index, door in openings:
            role = roles[index]
            if len(openings) == 1:
                # The sole door leads into the room, even at the maze's final destination.
                role = "entrance"
            elif kind in ROUTE_MAZES and len(openings) == 2:
                role = "entrance" if index == room.get("maze_entry", 0) else "exit"
            elif room.get("roof_exit") and index == 1:
                role = "exit"
            height = y + (room.get("rise", 0) if index == 1 else 0)
            passage = floor, _door_point(door, height), DIR_VECTORS[door["dir"]], role
            passages[kind].append(passage)
            if level is not None and key is not None:
                passages[key].append(passage)
    return passages


def _maze_commands(
    seed: int | None,
    canonical_face: str,
    rooms_count: int | None,
    stats: dict | None = None,
    flag_color: str | None = None,
    built: tuple[int, dict[str, list[dict]]] | None = None,
    fill_under: int = 0,
    bodies: dict[str, list[str]] | None = None,
    stage: StageReporter = _ignore_stage,
    interior: bool = True,
    monsters: bool = False,
    difficulty: str = "normal",
    wall: str = "stone_bricks",
    palace: bool = False, dark_fortress=False,
) -> tuple[list[str], int]:
    """Возвращает (команды maze.mcfunction, N)."""
    if built is None:
        built = _build_maze_variants(
            seed, canonical_face, rooms_count, flag_color, fill_under=fill_under, interior=interior, monsters=monsters
        )
    planned_rooms, variants = built
    if stats is not None:
        entry = _stats_entry(stats, "maze")
        entry["floor_ys"] = [room.get("floor_y", room.get("y", 0)) for room in variants[canonical_face]]
        entry["regions"] = [
            (room["type"], *_vertical_bounds(room), list(room["footprint"]))
            for room in variants[canonical_face]
        ]
        entry["stair_markers"] = _stair_markers(variants[canonical_face])
        entry["passages"] = _preview_passages(variants[canonical_face])
        entry["markers"] = {
            door["role"]: (door["cell"][0], room.get("y", 0) + 0.5, door["cell"][1])
            for room in variants[canonical_face] for door in room["doors"]
            if door["role"] in ("entrance", "exit")
        }
        for room in variants[canonical_face]:
            if room.get("roof_exit"):
                x, z = room["doors"][1]["cell"]
                entry["markers"]["roof_exit"] = (x, room["y"] + room["rise"] + 0.5, z)
                break
        entry["roof_exit"] = "roof_exit" in entry["markers"]
        if interior and "entrance" in entry["markers"]:
            entry["start_items"] = dict(START_ITEMS, potion=1, written_book=1)
            if spare := _spare_torches(variants[canonical_face], monsters):
                entry["start_items"]["redstone_torch"] = spare
        entry["treasury_count"] = sum(
            room["type"] == "treasury" for room in variants[canonical_face]
        )
        entry["pantry_count"] = sum(
            room["type"] == "pantry" for room in variants[canonical_face]
        )
        entry["balcony_count"] = sum(
            room["type"] == BALCONY_TYPE1 for room in variants[canonical_face]
        )
        entry["bridge_counts"] = Counter(
            room["type"] for room in variants[canonical_face] if room["type"] in MAZE_BRIDGE_TYPES
        )
        entry.setdefault("courtyard_counts", Counter()).update(
            room["type"] for room in variants[canonical_face]
            if room["type"] in MAZE_COURTYARD_TYPES
        )
        entry.setdefault("room_counts", Counter()).update(
            room["type"] for room in variants[canonical_face] if room["type"] in MAZE_ROOM_TYPES
        )
    for placement in (variants[canonical_face] if interior else ()):
        if placement["type"] == "bedroom":
            _record_chest_stats(stats, "maze", placement["chest_loot"], placement["torches"])
            _record_armor_stats(stats, "maze", placement["armor_loot"])
        elif placement["type"] == "library":
            _record_library_stats(stats, "maze", placement["library"])
        elif placement["type"] == "warehouse":
            _record_warehouse_stats(stats, "maze", placement["warehouse"])
        elif placement["type"] in ("kitchen", "pantry", "forge", "treasury") and stats is not None:
            kind = placement["type"]
            items = _stats_entry(stats, "maze").setdefault(f"{kind}_items", Counter())
            layout = placement[kind]
            if any(layout.get("fuel", ())):
                items["coal"] += sum(layout["fuel"])
            if kind == "treasury":
                items["enchanted_book"] += len(layout["chests"])
                items["written_book"] += sum("guide" in chest for chest in layout["chests"])
            for container in (*layout["chests"], *layout.get("shelves", ())):
                for item, count in container["items"]:
                    items[item] += count
        elif placement["type"] == "laboratory":
            _record_laboratory_stats(stats, "maze")
        elif placement["type"] == "armory":
            _record_armory_stats(stats, "maze", placement["armory"])
        elif placement["type"] == "barracks":
            _record_barracks_stats(stats, "maze", placement["barracks"])
    commands = [
        f"# Лабиринт {NAMESPACE}:{FUNCTION_NAME}, версия генератора {VERSION}",
        f"# Комнат (не считая коридоров): {planned_rooms} "
        f"(всего размещений, считая коридоры и вход/выход: "
        f"{len(variants[canonical_face])})",
    ]
    if seed is not None:
        commands.append(f"# Seed: {seed}")
    commands += [
        "# Тропинка под ногами игрока — якорь для повторного запуска maze/demaze",
        f"execute {_anchor_prefix()} run setblock ~ ~-1 ~ minecraft:dirt_path",
        "# Лабиринт строится сразу от якоря (dirt_path под ногами игрока)",
    ]
    variant_commands = {}
    for i, direction in enumerate(DIR_ORDER):
        stage(73 + i, Text("Команды строительства · направление {0}/4", "Build commands · direction {0}/4").format(i + 1))
        variant_commands[direction] = _maze_variant_commands(
            variants[direction], seed, direction, planned_rooms, fill_under, interior=interior, monsters=monsters, wall=wall, palace=palace, difficulty=difficulty, dark_fortress=dark_fortress
        )
    commands += _direction_commands(FUNCTION_NAME, variant_commands, bodies)
    return commands, planned_rooms


def _demaze_commands(
    seed: int | None,
    canonical_face: str,
    rooms_count: int | None,
    flag_color: str | None = None,
    built: tuple[int, dict[str, list[dict]]] | None = None,
    fill_under: int = 0,
    bodies: dict[str, list[str]] | None = None,
    stage: StageReporter = _ignore_stage,
    monsters: bool = False,
    palace: bool = False,
) -> tuple[list[str], int]:
    """Возвращает (команды demaze.mcfunction, N)."""
    if built is None:
        built = _build_maze_variants(
            seed, canonical_face, rooms_count, flag_color, fill_under=fill_under
        )
    planned_rooms, variants = built
    commands = [
        f"# Удаление лабиринта {NAMESPACE}:{DEMAZE_FUNCTION_NAME}, "
        f"версия генератора {VERSION}",
        f"# Комнат (не считая коридоров): {planned_rooms}",
    ]
    if seed is not None:
        commands.append(f"# Seed: {seed}")
    commands += [
        "# Удаляем сущности, созданные maze",
        f"kill @e[type=minecraft:block_display,tag={MAZE_ENTITY_TAG}]",
        f"kill @e[type=minecraft:item_frame,tag={MAZE_ENTITY_TAG}]",
        f"kill @e[type=minecraft:painting,tag={MAZE_ENTITY_TAG}]",
        f"kill @e[type=minecraft:armor_stand,tag={MAZE_ENTITY_TAG}]",
        f"kill @e[type=minecraft:cushion,tag={MAZE_ENTITY_TAG}]",
        f"kill @e[type=minecraft:marker,tag={MAZE_ENTITY_TAG},tag={PANTRY_SNOW_TAG}]",
        f"kill @e[type=minecraft:marker,tag={MAZE_ENTITY_TAG},tag={SHUTTER_TAG}]",
        f"kill @e[type=minecraft:marker,tag={MAZE_ENTITY_TAG},tag={LOCK_TAG}]",
        "# Тропинку (dirt_path) под ногами игрока не трогаем (якорь)",
    ]
    if monsters:
        targets = f"@e[tag={MAZE_ENTITY_TAG},tag={MONSTER_TAG},tag=!{BOSS_TAG}]"
        commands.append(f'execute as {targets} run data merge entity @s {{DeathLootTable:"{NAMESPACE}:empty"}}')
        commands.append(f"kill {targets}")
    variant_commands: dict[str, list[str]] = {}
    for i, direction in enumerate(DIR_ORDER):
        stage(77 + i, Text("Команды удаления · направление {0}/4", "Removal commands · direction {0}/4").format(i + 1))
        body = ["# Очищаем объёмы помещений и лестниц с учётом перепадов высоты"]
        for placement in variants[direction]:
            bottom, top = _vertical_bounds(placement)
            if monsters and placement["type"] == MINOTAUR_YARD:
                body.append(_remove_arena(placement))
            if placement["type"] == COURTYARD4_FUNCTION_NAME:
                outer, _, _ = courtyard_layout(
                    placement["length"], placement["width"], placement["door_side"], placement["type"]
                )
                for f0, f1, r0, r1 in outer:
                    start = rel(placement["face"], f0, bottom, r0, placement["origin"])
                    end = rel(placement["face"], f1, top, r1, placement["origin"])
                    body.append(f"fill {start} {end} minecraft:air")
                continue
            footprint = placement["footprint"]
            if placement["type"] == CORRIDOR5_FUNCTION_NAME:
                shape = corridor5_geometry(placement["width"], placement["length"], placement["turn_side"],
                                           placement.get("second_length"))
                for f0, f1, r0, r1 in (shape["a_outer"], shape["b_outer"]):
                    start = rel(placement["face"], f0, bottom, r0, placement["origin"])
                    end = rel(placement["face"], f1, top, r1, placement["origin"])
                    body.append(f"fill {start} {end} minecraft:air")
                continue
            if placement["type"] == BALCONY_TYPE1:
                body += balcony_structure_commands(
                    placement["face"], placement["origin"], remove=True, y=placement["y"]
                )
                continue
            xs, zs = zip(*footprint)
            body.append(
                f"fill ~{min(xs)} ~{bottom} ~{min(zs)} "
                f"~{max(xs)} ~{top} ~{max(zs)} minecraft:air"
            )
        pos = rel(direction, 0, 0, 1)
        body.append(f'execute if block {pos} minecraft:chest{{CustomName:"{START_CHEST_NAME}"}} '
                    f'run setblock {pos} minecraft:air')
        if not variants[direction] or not variants[direction][0].get("dungeon"):
            covered = set()
            under = _fill_under_commands(variants[direction], "minecraft:air", fill_under=fill_under, covered=covered)
            body += _roof_commands(variants[direction], remove=True, covered=covered, palace=palace)
            body += under
        variant_commands[direction] = body
    commands += _direction_commands(DEMAZE_FUNCTION_NAME, variant_commands, bodies)
    return commands, planned_rooms


def generate_maze_commands(
    seed: int | None = None,
    face: str = "east",
    rooms_count: int | None = None,
    flag_color: str | None = None,
    fill_under: int = 0,
    monsters: bool = False,
) -> list[str]:
    """Возвращает строки корневой функции minotaurus:maze."""
    commands, _ = _maze_commands(
        seed, face, rooms_count, flag_color=flag_color, fill_under=fill_under, monsters=monsters
    )
    return commands


def generate_bedroom_commands(
    seed: int | None = None,
    face: str = "east",
    stats: dict | None = None,
    *,
    build_seed: int | None = None,
    color: str | None = None,
) -> list[str]:
    """Возвращает строки функции minotaurus:bedroom.

    seed — если задан, случайные элементы (свечи, броня)
    выбираются детерминированно при сборке датапака.
    face — сторона света, в которой от игрока строится спальня.
    stats — словарь статистики генерации (сундуки спален).
    """
    rng = random.Random(seed) if seed is not None else None
    # Содержимое сундука выбирается при сборке, чтобы попасть в статистику.
    loot_seed = seed if seed is not None else build_seed
    chest_rng = (
        random.Random(f"{loot_seed}:bedroom_chest_loot")
        if loot_seed is not None
        else random.Random()
    )
    chest_loot = roll_chest_loot(chest_rng)
    torches = chest_rng.randint(1, 3)
    _record_chest_stats(stats, "bedroom", chest_loot, torches)
    armor_rng = (
        random.Random(f"{loot_seed}:bedroom_armor_loot")
        if loot_seed is not None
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
    commands += bedroom_structure_commands(face, chest_loot=chest_loot, torches=torches)
    commands += bedroom_cobweb_commands(rng, face)
    commands += bedroom_clock_commands(rng, face)
    commands += bedroom_bed_commands(color or random.Random(loot_seed).choice(BANNER_COLORS), face)
    commands += bedroom_crate_commands(rng, face)
    commands += bedroom_armor_commands(rng, face, loot=armor_loot)
    return commands


def _remove_obsolete_functions(function_dir: Path) -> None:
    # Устаревшая вспомогательная макро-функция: удаляем, если осталась.
    (function_dir / f"{BEDROOM_FUNCTION_NAME}_clock.mcfunction").unlink(
        missing_ok=True
    )


STONE_BLOCKS = translated_table(lambda: {
    "stone_bricks": tr("Каменные кирпичи", "Stone bricks"), "bricks": tr("Кирпичи", "Bricks"), "stone": tr("Камень", "Stone"),
    "cobblestone": tr("Булыжник", "Cobblestone"), "deepslate_bricks": tr("Сланцевые кирпичи", "Deepslate bricks"),
    "sandstone": tr("Песчаник", "Sandstone"), "smooth_sandstone": tr("Гладкий песчаник", "Smooth sandstone"),
    "nether_bricks": tr("Незерские кирпичи", "Nether bricks"),
})
WOOD_TYPES = translated_table(lambda: {
    "default": tr("По умолчанию", "Default"), "oak": tr("Дуб", "Oak"), "spruce": tr("Ель", "Spruce"), "birch": tr("Берёза", "Birch"),
    "dark_oak": tr("Тёмный дуб", "Dark oak"), "jungle": tr("Тропическое дерево", "Jungle"), "acacia": tr("Акация", "Acacia"),
    "mangrove": tr("Мангр", "Mangrove"), "cherry": tr("Вишня", "Cherry"), "pale_oak": tr("Бледный дуб", "Pale oak"),
})

PLANKS = translated_table(lambda: {f"{wood}_planks": label for wood, label in WOOD_TYPES.items() if wood != "default"})
WALL_BLOCKS = translated_table(lambda: {**STONE_BLOCKS, **PLANKS})
FLOOR_BLOCKS = translated_table(lambda: {**PLANKS, **STONE_BLOCKS, "smooth_stone": tr("Гладкий камень", "Smooth stone")})
STAIR_MATERIALS = translated_table(lambda: {**WOOD_TYPES, **STONE_BLOCKS})

_MERGE_BLOCKS = {"minecraft:" + name for name in (*FLOOR_BLOCKS, "air", "cobweb", "gravel", "sand", "mushroom_stem",
                                                     "red_mushroom_block", "brown_mushroom_block", "dripstone_block")}

# Блоки постройки и фильтры удаления крыши, без предметов в сундуках.
_PLACED_BLOCK = re.compile(
    rf"(?m)^(?:{YARD_MASONRY_START}|{YARD_MASONRY_END})$|"
    r"^(?:execute [^\n]*? run )?(?:fill (?:~[-0-9]* ){6}|setblock (?:~[-0-9]* ){3})"
    r"(?:minecraft:(?:air|iron_block|smooth_stone) replace )?minecraft:([a-z_]+)"
)


def _material_map(wall, floor, wood, stairs="default", *, structure="castle"):
    wall, floor = STRUCTURE_MATERIALS.get(structure, (wall, floor))
    blocks = {}
    if wall != "stone_bricks":
        blocks["stone_bricks"] = wall
        blocks["cracked_stone_bricks"] = f"cracked_{wall}" if wall in CRACKED_WALLS else wall
        blocks["mossy_stone_bricks"] = MOSSY_WALLS.get(wall, wall)
        if wall in PLANKS:
            stem = wall.removesuffix("_planks")
            blocks["stone_brick_wall"] = f"{stem}_fence"
        else:
            stem = wall.removesuffix("s")
            railing = {"stone": "cobblestone", "smooth_sandstone": "sandstone"}.get(wall, stem)
            blocks["stone_brick_wall"] = f"{railing}_wall"
        for part in ("stairs", "slab"):
            blocks[f"stone_brick_{part}"] = f"{stem}_{part}"
    if structure == "dark_fortress":
        stairs = wall
        blocks["waxed_cut_copper_stairs"] = blocks["stone_brick_stairs"]
        blocks.update(mushroom_stem="nether_wart_block",
                      red_mushroom_block="nether_wart_block", brown_mushroom_block="warped_wart_block")
        blocks["chiseled_stone_bricks"] = "chiseled_nether_bricks"
        for suffix in ("s", "_stairs", "_slab"):
            blocks["deepslate_brick" + suffix] = "nether_brick" + suffix
        blocks["cracked_deepslate_bricks"] = "cracked_nether_bricks"
    if floor == "cut_sandstone":
        blocks["gravel"] = "sand"
        blocks["chiseled_stone_bricks"] = "chiseled_sandstone"
        blocks["cracked_stone_bricks"] = "chiseled_sandstone"
    if wood != "default":
        for original in ("oak", "birch", "spruce", "dark_oak"):
            for part in ("planks", "stairs", "door", "trapdoor", "fence", "shelf", "button", "pressure_plate", "log"):
                # Дубовые доски и ступени в исходных командах относятся к конструкции.
                if original == "oak" and part in ("planks", "stairs"):
                    continue
                blocks[f"{original}_{part}"] = f"{wood}_{part}"
    if structure == "dark_fortress":
        blocks["oak_fence"] = "crimson_fence"
    if stairs != "default":
        blocks["oak_stairs"] = stairs.removesuffix("s") + "_stairs"
    if floor not in ("planks", "oak_planks"):
        blocks["oak_planks"] = floor
    return blocks


def _function_text(commands, materials, *, dungeon=False):
    content = "\n".join(commands) + "\n"
    materials = materials or {}
    if dungeon:
        hedge = ("mushroom_stem", "red_mushroom_block", "brown_mushroom_block")
        supports = dict.fromkeys(materials.get(block, block) for block in hedge)
        ids = ",".join(f'"minecraft:{block}"' for block in supports)
        content = content.replace('blocks:"#minecraft:leaves"', f'blocks:[{ids}]')
        if "red_mushroom_block" in materials:
            content = re.sub(r"minecraft:[a-z_]+_leaves\[persistent=true\]",
                             "minecraft:" + materials["red_mushroom_block"], content)
    wall = materials.get("stone_bricks", "stone_bricks")
    moss = MOSSY_WALLS.get(wall)
    extra = (moss,) if moss and f"minecraft:{moss} replace minecraft:{wall}" in content else ()
    if materials.get("oak_planks") == "cut_sandstone":
        extra = ("smooth_sandstone", "cut_sandstone", "jungle_planks")
    if extra:
        content = content.replace(BUTTON_WALL, _can_place_on(wall, *extra))
    elif "stone_bricks" in materials:
        content = content.replace(BUTTON_WALL, BUTTON_WALL.replace("stone_bricks", wall))
    if LIGHT_PLACEMENT in content:
        content = content.replace(LIGHT_PLACEMENT, light_placement(
            wall, materials.get("oak_planks", "oak_planks"), materials.get("birch_planks", "birch_planks"), *extra
        ))
    if not materials:
        return content

    yard = False

    def replace_block(match):
        nonlocal yard
        block = match[1]
        if block is None:
            yard = match[0] == YARD_MASONRY_START
            return match[0]
        # У ловушки плита без явного состояния, у мебели — с powered=false.
        if block == "oak_pressure_plate" and match.string[match.end()] == "\n":
            floor = materials.get("oak_planks", "oak_planks")
            stem = floor.removesuffix("_planks") if floor in PLANKS else "stone"
            return match[0][:-len(block)] + f"{stem}_pressure_plate"
        # Защита стен и пола у двери учитывает материал стен коридора.
        if (yard and "chiseled_stone_bricks" not in materials
                and block in ("stone_bricks", "stone_brick_stairs", "stone_brick_slab",
                              "cracked_stone_bricks", "mossy_stone_bricks")
                and not match[0].endswith((DOOR_FRAME, YARD_APPROACH))):
            return match[0]
        return match[0][:-len(block)] + materials.get(block, block)

    # Люк со склада должен совпадать с люком у лаза. Остальную добычу не меняем.
    if "oak_trapdoor" in materials:
        content = content.replace('id:"minecraft:oak_trapdoor"',
                                  f'id:"minecraft:{materials["oak_trapdoor"]}"')
    if TRAP_COVER in content:
        floor = materials.get("oak_planks", "oak_planks")
        content = content.replace('block_state:{id:"minecraft:oak_planks"}',
                                  f'block_state:{{id:"minecraft:{floor}"}}')
    return _PLACED_BLOCK.sub(replace_block, content)


def _attack_functions(plan):
    """Один обработчик на каждый набор атак, независимо от количества монстров."""
    selected = set()
    for level in plan or ():
        for kind, _, _, *extra in level:
            if not extra or kind == "bedroom":
                continue
            for mob, _, *gear in extra[0]:
                if mob in CASTER_ATTACKS and gear:
                    attacks = _attack_choices(mob, gear[0])
                    # Оба заклинания доступны вызывателю без вмешательства датапака.
                    if attacks and not (mob == "evoker" and len(attacks) == 2):
                        selected.add((mob, attacks))
    functions = {}
    tick = []
    for mob, attacks in sorted(selected):
        key = "_".join(attacks)
        check = f"origin_{key}"
        functions[check] = ([
            f"execute on origin if entity @s[type=minecraft:{mob},tag={MONSTER_TAG},tag={ATTACK_TAG}{key}] run return 1",
            "return 0",
        ], {})
        if mob == "witch":
            target = "@e[type=minecraft:splash_potion,tag=!minotaurus_potion_set]"
            apply = f"potion_{key}"
            storage = f"{NAMESPACE}:potion"
            commands = []
            if len(attacks) > 1:
                commands.append(f"execute store result storage {storage} roll int 1 run random value 1..{len(attacks)}")
            for i, attack in enumerate(attacks, 1):
                prefix = (f"execute if data storage {storage} {{roll:{i}}} run " if len(attacks) > 1 else "")
                commands.append(prefix + 'data modify entity @s Item.components."minecraft:potion_contents" '
                                f'set value {{potion:"minecraft:{attack}"}}')
            # Зелье остаётся в полёте несколько тиков. Выбираем его эффект один раз.
            commands.append("tag @s add minotaurus_potion_set")
            functions[apply] = (commands, {})
            action = f"function {NAMESPACE}:{apply}"
        else:
            entity = "vex" if attacks[0] == "evoker_fangs" else "evoker_fangs"
            target = f"@e[type=minecraft:{entity}]"
            action = "kill @s"
        tick.append(f"execute as {target} if function {NAMESPACE}:{check} run {action}")
    if tick:
        functions["attacks"] = (tick, {})
    return functions


def _pantry_snow_functions():
    """Один таймер для всех кладовых, один бросок на кладовую независимо от числа игроков."""
    timer = f"{NAMESPACE}:pantry_snow"
    burst = f"{NAMESPACE}:pantry_flakes"
    marker = f"@e[type=minecraft:marker,tag={PANTRY_SNOW_TAG}]"
    snow = [
        f"schedule function {timer} 5s replace",
        f"execute as {marker} at @s unless block ~ ~2 ~ minecraft:snow_block run kill @s",
        f"execute at {marker} if entity @a[distance=..10] run function {burst}",
    ]
    commands = [f"execute store result storage {burst} count int 1 run random value 1..3"]
    for count in range(1, 4):
        commands.append(
            f"execute if data storage {burst} {{count:{count}}} run "
            f"particle minecraft:snowflake ~ ~1.35 ~ 0.18 0 0.18 0 {count} normal @a[distance=..10]"
        )
    return {"pantry_snow": (snow, {}), "pantry_flakes": (commands, {})}


def write_datapack(
    datapack_dir: Path,
    seed: int | None = None,
    rooms_count: int | None = None,
    stats: dict | None = None,
    flag_color: str | None = None,
    progress: Callable[[int, int], None] | None = None,
    floors: int = MAZE_DEFAULT_FLOORS,
    fill_under: int = 0,
    retry: RetryPlanning | None = None,
    stage: StageReporter = _ignore_stage,
    room_plan: RoomPlan | None = None,
    wall: str = "stone_bricks", floor: str = "oak_planks", wood: str = "default",
    roof_exit: bool = False,
    stairs: str = "default",
    interior: bool = True,
    monsters: bool = False,
    structure: str = "castle",
    difficulty: str = "normal",
) -> list[Path]:
    """Создаёт готовый к установке датапак и возвращает пути к его файлам.

    stats — необязательный словарь, в который записывается статистика
    сундуков спален по источникам (maze, bedroom).
    progress — необязательный обработчик прогресса планирования лабиринта
    (вызывается с (сделано, всего)).
    stage сообщает общий процент и название этапа после проходов.
    Для стыковки с неизвестным числом вариантов процент равен None.
    """
    if floors < 1:
        raise ValueError("Количество этажей должно быть положительным")
    meta_path = datapack_dir / "pack.mcmeta"
    function_dir = datapack_dir / "data" / NAMESPACE / "function"
    function_dir.mkdir(parents=True, exist_ok=True)
    _remove_obsolete_functions(function_dir)
    meta_path.write_text(
        pack_mcmeta(f"Minotaurus v{VERSION}"), encoding="utf-8"
    )
    if flag_color is None:
        flag_color = random.Random(seed).choice(BANNER_COLORS)
    dungeon = structure in DUNGEON_STRUCTURES
    palace = structure == "palace"
    dark_fortress = structure == "dark_fortress"
    wall, floor = STRUCTURE_MATERIALS.get(structure, (wall, floor))
    # План строится один раз и используется и для maze, и для demaze.
    canonical_face = "east"
    built_variants = _build_maze_variants(
        seed, canonical_face, rooms_count, flag_color, progress=progress, floors=floors,
        retry=retry, stage=stage, room_plan=room_plan, roof_exit=roof_exit, interior=interior, fill_under=fill_under,
        dungeon=dungeon, monsters=monsters,
    )
    functions = _generate_maze_functions(
        seed, rooms_count, built_variants, fill_under, stats, stage, interior=interior, monsters=monsters, wall=wall, palace=palace, difficulty=difficulty, dark_fortress=dark_fortress,
    )
    # Одно зерно для всех поворотов. Для декора, который выбирает сама
    # игра, сохраняем seed=None. Статистику собираем только на первом повороте.
    build_seed = seed if seed is not None else random.getrandbits(64)
    variants: dict[str, dict[str, list[str]]] = {}
    # Отдельные функции дворов выбирают листву независимо, сохраняя все повороты.
    yard_seeds = {
        kind: build_seed if kind == MAZE_YARD_FUNCTION_NAME
        else random.Random(f"{build_seed}:{kind}").getrandbits(64)
        for kind in HEDGE_MAZES
    }
    bridge_length = random.Random(build_seed).randint(BRIDGE_MIN_LENGTH, BRIDGE_MAX_LENGTH)
    forge = roll_forge_layout(random.Random(build_seed), flag_color)
    laboratory_crates = roll_laboratory_crates(random.Random(build_seed))
    stage(81, Text("Сборка функций комнат и служебных команд", "Building room and utility functions"))
    for face in DIR_ORDER:
        counts = stats if face == canonical_face else None
        _record_laboratory_stats(counts, LABORATORY_FUNCTION_NAME)
        rooms = {
            "forge": forge_structure_commands(face, (0, 0), forge, palace=palace),
            LABORATORY_FUNCTION_NAME: laboratory_structure_commands(face, (0, 0), laboratory_crates),
            BEDROOM_FUNCTION_NAME: generate_bedroom_commands(
                seed, face, counts, build_seed=build_seed, color=flag_color
            ),
            CORRIDOR_FUNCTION_NAME: generate_corridor_commands(seed, face, lava=dark_fortress),
            CORRIDOR2_FUNCTION_NAME: generate_corridor_type2_commands(seed, face, lava=dark_fortress),
            CORRIDOR3_FUNCTION_NAME: generate_corridor_type3_commands(seed, face, lava=dark_fortress),
            CORRIDOR4_FUNCTION_NAME: generate_corridor_type4_commands(
                seed, face, build_seed=build_seed, lava=dark_fortress
            ),
            CORRIDOR5_FUNCTION_NAME: generate_corridor_type5_commands(
                seed, face, build_seed=build_seed, lava=dark_fortress
            ),
            **{kind: generate_courtyard_commands(yard_seeds.get(kind, build_seed), face, kind,
                                                  dungeon=dungeon, monsters=monsters, difficulty=difficulty, dark_fortress=dark_fortress)
               for kind in MAZE_COURTYARD_TYPES},
            STAIRCASE_FUNCTION_NAME: generate_staircase_type1_commands(face),
            STAIRCASE2_FUNCTION_NAME: generate_staircase_type2_commands(face),
            BRIDGE_FUNCTION_NAME: generate_bridge_type1_commands(
                face, DIR_VECTORS[OPPOSITE_DIRECTIONS[face]], bridge_length
            ),
            BRIDGE2_FUNCTION_NAME: generate_bridge_type2_commands(
                face, DIR_VECTORS[OPPOSITE_DIRECTIONS[face]], bridge_length
            ),
            BRIDGE3_FUNCTION_NAME: generate_bridge_type3_commands(
                face, DIR_VECTORS[OPPOSITE_DIRECTIONS[face]], bridge_length
            ),
            STAIRCASE3_FUNCTION_NAME: generate_staircase_type3_commands(face),
            LIBRARY_FUNCTION_NAME: generate_library_commands(build_seed, face, counts),
            LIVING_ROOM_FUNCTION_NAME: generate_living_room_commands(
                build_seed, face, flag_color, allow_balcony=not dungeon
            ),
            WAREHOUSE_FUNCTION_NAME: generate_warehouse_commands(build_seed, face, counts),
            KITCHEN_FUNCTION_NAME: generate_kitchen_commands(build_seed, face, palace=palace),
            BARRACKS_FUNCTION_NAME: generate_barracks_commands(
                build_seed, face, counts, color=flag_color
            ),
            ARMORY_FUNCTION_NAME: generate_armory_commands(build_seed, face, counts),
        }
        for name, commands in rooms.items():
            if palace:
                commands.extend(_palace_finish(name, commands))
            variants.setdefault(name, {})[face] = _without_windows(commands, name) if dungeon else commands

    standalone = _pantry_snow_functions()
    standalone["copper_locks"] = (_copper_lock_tick_commands(), {})
    attacks = _attack_functions(room_plan) if monsters else {}
    standalone.update(attacks)
    tick_functions = [f"{NAMESPACE}:copper_locks"]
    if fill_under == FILL_TO_GROUND and not dungeon:
        tick_functions.append(f"{NAMESPACE}:foundation_tick")
    load_functions = [f"{NAMESPACE}:pantry_snow"]
    if monsters:
        standalone.update(_boss_functions(dungeon, difficulty))
        # home_pos хранит абсолютные целые координаты, известные лишь при постройке.
        standalone["guard_init"] = ([
            f"execute store result entity @s home_pos[{i}] int 1 run data get entity @s Pos[{i}] 1"
            for i in range(3)
        ], {})
        load_functions.append(f"{NAMESPACE}:boss_load")
        tick_functions.append(f"{NAMESPACE}:boss_tick")
        # Нулевой урон от игрока вызывает ответную атаку даже при ярком свете.
        radius = TRAIT_RANGE["lazy"] if difficulty == "easy" else 16
        players = f"@p[gamemode=!creative,gamemode=!spectator,distance=..{radius}]"
        standalone["spiders"] = ([
            f"execute as @e[type=minecraft:{mob},tag={MONSTER_TAG}] at @s "
            f"if entity {players} run function {NAMESPACE}:spider_target"
            for mob in ("spider", "cave_spider")
        ], {})
        standalone["spider_target"] = ([
            "execute on target run return 0",
            f"damage @s 0 minecraft:generic by {players}",
        ], {})
        tick_functions.append(f"{NAMESPACE}:spiders")
    if not dark_fortress:
        # Стрела появляется внутри стоящего над раздатчиком игрока. В 26.4.1
        # игра проверяет только вход в хитбокс. Для попадания в упор направляем
        # ту же стрелу сверху вниз, сохраняя ванильные эффекты, броню и урон.
        # Смена pickup исключает повторную обработку.
        trap_player = "@p[gamemode=!creative,gamemode=!spectator,dx=0,dy=0,dz=0]"
        standalone["trap_arrows"] = ([
            'execute as @e[type=minecraft:arrow,nbt={pickup:1b,item:{components:'
            '{"minecraft:custom_data":{minotaurus_trap:1b}}}}] at @s '
            f'positioned ~-0.5 ~-0.5 ~-0.5 run function {NAMESPACE}:trap_arrow'
        ], {})
        standalone["trap_arrow"] = ([
            "data merge entity @s {pickup:0b}",
            'execute if data entity @s item.components."minecraft:custom_data"{flaming:1b} '
            'run data merge entity @s {Fire:100s}',
            f"execute unless entity {trap_player} run return 0",
            f"execute at {trap_player} run tp @s ~ ~2 ~",
            "data merge entity @s {Motion:[0.0d,-1.1d,0.0d]}",
        ], {})
        tick_functions.append(f"{NAMESPACE}:trap_arrows")
    if attacks:
        tick_functions.append(f"{NAMESPACE}:attacks")
    if interior and any(r["type"] == "treasury" for r in built_variants[1][canonical_face]):
        standalone["treasury_shutter"] = (_shutter_tick_commands(), {})
        tick_functions.append(f"{NAMESPACE}:treasury_shutter")
    else:
        (function_dir / "treasury_shutter.mcfunction").unlink(missing_ok=True)
    # Сбрасываем достижение только у выпившего, чтобы сработала и следующая бутылка.
    standalone["library_level"] = ([
        f"advancement revoke @s only {NAMESPACE}:library_level",
        "experience add @s 1 levels",
    ], {})
    for name, directions in variants.items():
        header = [f"# {NAMESPACE}:{name}, версия генератора {VERSION}"]
        if seed is not None:
            header.append(f"# Seed: {seed}")
        standalone[name] = (header + _inline_yaw_commands(directions), {})

    materials = _material_map(wall, floor, wood, stairs, structure=structure)
    _optimize_functions(functions, stage, materials, dungeon=dungeon)
    stage(90, Text("Оптимизация команд комнат и служебных функций", "Optimizing room and utility commands"))
    _optimize_functions(standalone, materials=materials, dungeon=dungeon)
    stage(91, Text("Подсчёт операций", "Counting operations"))
    operations = {name: function_costs(*pair) for name, pair in functions.items()}
    if stats is not None:
        stats["maze"]["operations"] = operations
        if "oak_trapdoor" in materials:
            for source in ("maze", WAREHOUSE_FUNCTION_NAME):
                for field, items in stats.get(source, {}).items():
                    if field.endswith("_items") and "oak_trapdoor" in items:
                        items[materials["oak_trapdoor"]] = items.pop("oak_trapdoor")
    else:
        _, warning = operation_summary(operations)
        if warning:
            print(f"Предупреждение! {warning}", file=sys.stderr)

    stage(92, Text("Запись функций датапака", "Writing datapack functions"))
    load = datapack_dir / "data/minecraft/tags/function/load.json"
    load.parent.mkdir(parents=True, exist_ok=True)
    load.write_text(json.dumps({"values": load_functions}) + "\n", encoding="utf-8")
    # Пустой тег отключает обработку при установке поверх предыдущего плана.
    tick = load.with_name("tick.json")
    tick.write_text(json.dumps({"values": tick_functions}) + "\n", encoding="utf-8")
    level = datapack_dir / "data" / NAMESPACE / "advancement/library_level.json"
    level.parent.mkdir(parents=True, exist_ok=True)
    advancement = {
        "criteria": {"drink": {
            "trigger": "minecraft:consume_item",
            "conditions": {"item": {
                "items": "minecraft:potion",
                "predicates": {"minecraft:custom_data": "{minotaurus_level:1b}"},
            }},
        }},
        "rewards": {"function": f"{NAMESPACE}:library_level"},
    }
    level.write_text(json.dumps(advancement, indent=2) + "\n", encoding="utf-8")
    paths = [meta_path, load, tick, level]
    if monsters:
        loot_dir = datapack_dir / "data" / NAMESPACE / "loot_table"
        loot_dir.mkdir(parents=True, exist_ok=True)
        for name, table in _monster_loot_tables().items():
            path = loot_dir / f"{name}.json"
            path.write_text(json.dumps(table, indent=2) + "\n", encoding="utf-8")
            paths.append(path)
    files = {}
    if fill_under == FILL_TO_GROUND and not dungeon:
        tag = datapack_dir / "data" / NAMESPACE / "tags/block/foundation_replaceable.json"
        tag.parent.mkdir(parents=True, exist_ok=True)
        tag.write_text(json.dumps({"values": [f"minecraft:{b}" for b in GROUND_BLOCKS]}) + "\n",
                       encoding="utf-8")
        paths.append(tag)
        base = tag.with_name("foundation_base.json")
        values = [f"#{NAMESPACE}:foundation_replaceable", *(f"minecraft:{b}" for b in FOUNDATION_SOIL)]
        base.write_text(json.dumps({"values": values}) + "\n", encoding="utf-8")
        paths.append(base)
        files.update(_ground_functions(wall))
    for name, (entry, bodies) in functions.items():
        files[name] = entry
        files.update({f"{name}_{face}": lines for face, lines in bodies.items()})
    for name, (entry, _) in standalone.items():
        files[name] = entry
    for name, lines in files.items():
        path = function_dir / f"{name}.mcfunction"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        paths.append(path)
    return paths


def _chest_rows(stats: dict) -> list[tuple[Text, int, dict[str, int]]]:
    """Суммарное содержимое комнат каждого типа на всех этажах лабиринта."""
    entry = stats.get("maze", {})
    counts = {**entry.get("room_counts", {}), **entry.get("courtyard_counts", {})}
    counts["treasury"] = entry.get("treasury_count", 0)
    counts["pantry"] = entry.get("pantry_count", 0)
    rows = (
        ("bedroom", Text("Спальня", "Bedroom"), ("chest_items", "armor_items")),
        ("library", Text("Библиотека", "Library"), ("library_items",)),
        ("warehouse", Text("Склад", "Warehouse"), ("warehouse_items",)),
        ("kitchen", Text("Кухня", "Kitchen"), ("kitchen_items",)),
        ("pantry", Text("Кладовая", "Pantry"), ("pantry_items",)),
        ("living_room", Text("Гостиная", "Living room"), ()),
        ("forge", Text("Кузница", "Forge"), ("forge_items",)),
        ("laboratory", Text("Лаборатория", "Laboratory"), ("laboratory_items",)),
        ("armory", Text("Оружейная", "Armory"), (
            "armory_chest_items", "armory_armor_items", "armory_shelf_items",
        )),
        ("barracks", Text("Казарма", "Barracks"), ("barracks_items",)),
        ("treasury", Text("Сокровищница", "Treasury"), ("treasury_items",)),
        *((kind, Text(name, ROOM_LABELS[kind].translations[1]), ()) for kind, name in MAZE_COURTYARD_TYPES.items()),
    )
    result = []
    if entry.get("start_items"):
        result.append((Text("У входа", "Entrance"), 1, entry["start_items"]))
    for kind, name, fields in rows:
        if not counts.get(kind):
            continue
        items = Counter()
        for field in fields:
            items.update(entry.get(field, {}))
        result.append((name, counts[kind], dict(items)))
    if entry.get("balcony_count"):
        result.append((Text("Балкон 1", "Balcony 1"), entry["balcony_count"], {}))
    for number, kind in enumerate(MAZE_BRIDGE_TYPES, 1):
        count = entry.get("bridge_counts", {}).get(kind, 0)
        if count:
            result.append((Text("Мост {0}", "Bridge {0}").format(number), count, {}))
    return result


def _format_chest_stats(stats: dict) -> list[str]:
    lines = [f"{'Помещение':<10}  {'Шт.':>4}  Содержимое по всем этажам"]
    for name, count, items in _chest_rows(stats):
        content = ", ".join(f"{item}×{n}" for item, n in sorted(items.items())) or "—"
        prefix = f"{name:<10}  {count:>4}  "
        lines.extend(textwrap.wrap(
            content, width=100, initial_indent=prefix,
            subsequent_indent=" " * len(prefix), break_long_words=False,
        ))
    return lines


class ProgressBar:
    """Простой текстовый прогресс-бар для длительной генерации.

    Обновляет одну строку через возврат каретки, не чаще смены процента,
    и по завершении переводит строку.
    """

    def __init__(self, label: str, stream=None) -> None:
        self.label = label
        self.stream = stream if stream is not None else sys.stderr
        self.last_percent = -1
        self.last_done = -1
        self.last_total = 0
        self.started = False

    def update(self, done: int, total: int) -> None:
        if total <= 0:
            return
        done = min(max(done, 0), total)
        percent = int(100 * done / total)
        if done < total and percent == self.last_percent:
            return
        if total == self.last_total and done == self.last_done:
            return
        self.last_percent = percent
        self.last_done = done
        self.last_total = total
        self.started = True
        width = 30
        filled = int(width * done / total)
        bar = "#" * filled + "-" * (width - filled)
        self.stream.write(
            f"\r{self.label}: [{bar}] {percent:3d}% ({done}/{total})"
        )
        self.stream.flush()

    def close(self) -> None:
        if self.started:
            self.stream.write("\n")
            self.stream.flush()
            self.started = False


def _minecraft_saves_dir() -> Path:
    base = Path.home()
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA") or base / "AppData" / "Roaming")
    return base / ".minecraft" / "saves"


def _start_gui_build(command):
    import subprocess
    from tempfile import TemporaryDirectory

    # Publish only completed builds, even when stopped during file writes.
    staging = TemporaryDirectory(prefix="minotaurus-")
    try:
        process = subprocess.Popen(
            [*command, "--world", staging.name],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, errors="replace",
            start_new_session=os.name == "posix",
        )
    except OSError:
        staging.cleanup()
        raise
    return process, staging


def _stop_gui_build(process):
    import signal
    import subprocess

    if process.poll() is not None:
        return
    try:
        if os.name == "posix":
            os.killpg(process.pid, signal.SIGTERM)
        else:
            subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                           check=True, capture_output=True)
    except ProcessLookupError:
        pass


def _read_gui_build(process, updates):
    log = []
    report = None
    total = None
    with process:
        for line in process.stdout:
            if line.startswith("MINOTAURUS_PROGRESS "):
                _, done, total, floor, floors = line.split()
                updates.put((int(done), int(total), int(floor), int(floors)))
            elif line.startswith("MINOTAURUS_STAGE "):
                percent, translations = json.loads(line.split(" ", 1)[1])
                updates.put(BuildStage(percent, Text(*translations)))
            elif line.startswith("MINOTAURUS_RETRY "):
                updates.put(json.loads(line.split(" ", 1)[1]))
            elif line.startswith("MINOTAURUS_RESULT "):
                report = json.loads(line.split(" ", 1)[1])
            else:
                log.append(line)
    if process.returncode or report is None:
        raise RuntimeError("".join(log).strip() or tr("Нет результата сборки", "No build output"))
    # Keep the exact files shown in the preview even if dist is rebuilt later.
    source = Path(report["path"])
    report["files"] = {name: (source / name).read_bytes() for name in report["files"]}
    return report, total


def _install_datapack(world: Path, files: dict[str, bytes]) -> Path:
    if not world.is_dir():
        raise NotADirectoryError(tr("Папка мира не найдена: {0}", "World folder not found: {0}").format(world))
    destination = world / "datapacks" / NAMESPACE
    _write_files(destination, files)
    return destination


def _export_datapack_zip(target: Path, files: dict[str, bytes]) -> None:
    from tempfile import NamedTemporaryFile
    from zipfile import ZIP_DEFLATED, ZipFile

    file = NamedTemporaryFile(dir=target.parent, delete=False)
    temporary = Path(file.name)
    try:
        with file, ZipFile(file, "w", compression=ZIP_DEFLATED) as archive:
            for name, data in files.items():
                archive.writestr(Path(name).as_posix(), data)
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)


def _write_files(destination, files):
    for name, data in files.items():
        path = destination / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def _stats_table(ui):
    from gi.repository import Gtk

    panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, border_width=8)
    search = Gtk.SearchEntry()
    panel.pack_start(_entry_field(Gtk, search, Text("Найти предмет", "Find item"), ui), False, False, 0)
    grid = Gtk.Box()
    panel.pack_start(grid, True, True, 0)

    # Both views share the same sorted rows. Only the item columns scroll sideways.
    rooms = Gtk.TreeView(enable_grid_lines=Gtk.TreeViewGridLines.BOTH)
    items = Gtk.TreeView(enable_grid_lines=Gtk.TreeViewGridLines.BOTH)
    fixed = Gtk.ScrolledWindow()
    fixed.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.EXTERNAL)
    fixed.add(rooms)
    scroll = Gtk.ScrolledWindow(vadjustment=fixed.get_vadjustment())
    scroll.add(items)
    grid.pack_start(fixed, False, False, 0)
    grid.pack_start(scroll, True, True, 0)

    def sync_selection(selection, other):
        model, selected = selection.get_selected()
        if selected is not None and not other.iter_is_selected(selected):
            other.select_iter(selected)

    rooms.get_selection().connect("changed", sync_selection, items.get_selection())
    items.get_selection().connect("changed", sync_selection, rooms.get_selection())

    def filter_items(entry):
        query = entry.get_text().strip().casefold()
        for column in items.get_columns():
            column.set_visible(query in column.get_title().casefold())
        scroll.get_hadjustment().set_value(0)

    search.connect("changed", filter_items)

    def show_count(column, cell, model, row, index):
        value = model.get_value(row, index)
        cell.set_property("text", str(value) if value else "—")

    titles = (Text("Помещение", "Room"), Text("Шт.", "Qty."))

    def translate():
        for column, title in zip(rooms.get_columns(), titles):
            column.set_title(title.current())
        # Keep both names in a hidden column. Changing a name may re-sort the model.
        for row in list(rooms.get_model()):
            row[0] = tr(*row[-1])

    ui.callbacks.append(translate)

    def populate(data):
        names = sorted({item for _, _, counts in data for item in counts})
        search.set_text("")
        search.set_sensitive(bool(names))
        for view in (rooms, items):
            view.set_model(None)
            for column in view.get_columns():
                view.remove_column(column)
        model = Gtk.ListStore(str, int, *([int] * len(names)), object)
        for index, title in enumerate([*(title.current() for title in titles), *names]):
            cell = Gtk.CellRendererText(xpad=8, ypad=6, xalign=1 if index else 0)
            column = Gtk.TreeViewColumn(title, cell)
            if index < 2:
                column.add_attribute(cell, "text", index)
                rooms.append_column(column)
            else:
                # GTK interprets underscores in default headers as mnemonic keys.
                header = Gtk.Label(label=title)
                header.show()
                column.set_widget(header)
                column.set_cell_data_func(cell, show_count, index)
                items.append_column(column)
            column.set_sort_column_id(index)
        for room, count, contents in data:
            model.append([tr(*room), count, *(contents.get(name, 0) for name in names), room])
        rooms.set_model(model)
        items.set_model(model)
        scroll.get_hadjustment().set_value(0)

    populate([])
    return panel, populate


def _window_header(root, ui):
    from gi.repository import Gdk, GdkPixbuf, Gio, GLib, Gtk

    header = Gtk.HeaderBar(title="Minotaurus", subtitle=f"Minecraft Java {MC_VERSION}",
                           show_close_button=True)
    try:
        path = PROJECT_DIR / "assets/logo.svg"
        logo = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path), 112, 112, True)
    except GLib.Error:
        logo = None
        root.set_icon_name("applications-games")
    else:
        root.set_icon(logo)
        icon = logo.scale_simple(32, 32, GdkPixbuf.InterpType.HYPER)
        header.pack_start(Gtk.Image.new_from_pixbuf(icon))

    def show_help(action, parameter):
        dialog = Gtk.Dialog(title=tr("Справка Minotaurus", "Minotaurus help"), transient_for=root, modal=True)
        dialog.set_default_size(580, 510)
        scroll = Gtk.ScrolledWindow(vexpand=True, margin_top=12, margin_bottom=12)
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14, border_width=18)
        scroll.add(body)
        dialog.get_content_area().add(scroll)
        if logo is not None:
            body.add(Gtk.Image.new_from_pixbuf(logo))
        sections = [
            (tr("Язык интерфейса", "Interface language"), tr(
                "Выберите «Русский» или «English» в списке с флагами в заголовке окна. "
                "Язык изменится сразу и сохранится для следующих запусков.",
                "Choose Русский or English from the flag menu in the window header. "
                "The language changes immediately and the app remembers your choice.")),
            (tr("Генерация", "Generation"), tr(
                "Кнопки генерации, остановки, установки и экспорта в ZIP находятся над «Настройками». "
                "Наведите указатель на значок, чтобы увидеть название кнопки.\n\n"
                "Две кнопки справа от экспорта отменяют (Ctrl+Z) и повторяют (Ctrl+Shift+Z или Ctrl+Y) "
                "изменения на главной панели. Она помнит до 100 шагов отдельно от редактора плана. "
                "Сохранение, импорт или удаление плана очищают историю настроек.\n\n"
                "В режиме «План» выберите свой план или один из примеров со звездой (Example1, Example2, Example3). "
                "При сохранении примера создаётся личная копия. Удалить можно только личные планы. "
                "Под списком и на панели редактора можно импортировать и экспортировать один план в формате JSON. Импорт добавляет новый "
                "план, экспорт из редактора включает текущие правки. Нажмите «+», чтобы создать пустой план "
                "или план по текущим настройкам режима «Случайно». В пустом плане дверь спальни находится посередине "
                "прямого коридора между входом и выходом. Карандаш открывает редактор, "
                "корзина удаляет план. В режиме «Случайно» укажите число этажей и минимум комнат на весь лабиринт"
                " (от {0} до {1} в зависимости от числа этажей). Перетащите ползунок или введите "
                "число справа и нажмите Enter. На каждом этаже будет ровно одна спальня. Ширина"
                " и длина библиотеки выбираются независимо из 5, 7, 9 и 11 блоков. У нового плана сид копируется "
                "с панели. Изменения сида на панели действуют на одну генерацию, в редакторе — сохраняются вместе"
                " с планом. Для повторения планировки используйте тот же Seed и настройки. Оставьте Seed пустым "
                "для случайного варианта. Нажмите «Генерировать». Датапак сохранится в dist/minotaurus/. Чтобы "
                "прервать сборку, нажмите «Остановить».",
                "The toolbar above Settings contains Generate, Stop, Install and Export to ZIP. "
                "Hover over an icon to see its name.\n\n"
                "Use Undo (Ctrl+Z) and Redo (Ctrl+Shift+Z or Ctrl+Y) to the right of Export to ZIP to step through the last "
                "100 changes on the main panel. This history is separate from the plan editor and clears "
                "when you save, import or delete a plan.\n\n"
                "In Plan mode, choose your own layout or a starred demo (Example1, Example2, Example3). "
                "Saving a demo creates a personal copy. You can delete only personal plans. "
                "Import or export one plan per JSON file below the list or on the editor toolbar. Import adds a new plan. "
                "Export from the editor includes current edits. Click + to start with an empty plan or use the current "
                "Random mode settings. In an empty plan, a bedroom opens halfway along the straight corridor between the entrance and exit. "
                "Use the pencil to edit a plan or the trash icon "
                "to delete it. In Random mode choose the floor count and minimum number of rooms ({0}–{1}, "
                "depending on floor count). Drag the slider or type a number on the right and press Enter. "
                "Each floor has one bedroom. Library width and length are chosen "
                "independently from 5, 7, 9 and 11 blocks. New plans inherit the current seed. Change it in the "
                "editor to save it permanently or on the panel for one build. Reuse the same settings and seed to"
                " repeat a layout, or clear the seed for a random one. Click Generate to write the pack to "
                "dist/minotaurus/. Click Stop to cancel.").format(MAZE_MIN_ROOMS, gui_room_limit(GUI_MAX_FLOORS))),
            (tr("Конструктор этажа", "Floor editor"), tr(
                "На верхней панели задайте название, сид, тип и оформление плана. "
                "«Сохранить» записывает план. «Отмена» сбрасывает правки с момента открытия или последнего сохранения. "
                "Обе кнопки оставляют редактор открытым. При закрытии окна редактор предложит сохранить "
                "новый план или несохранённые изменения.\n\n"
                "На панели над деревом первые четыре кнопки добавляют этаж, комнату, лестницу и монстра. "
                "Наведите указатель на значок, чтобы увидеть название команды.\n\n"
                "Нажмите Ctrl+Z, чтобы отменить действие, или Ctrl+Shift+Z либо Ctrl+Y, чтобы его повторить. "
                "Эти команды есть и над деревом. Редактор помнит до 100 шагов, включая изменения названия, "
                "сида и оформления. «Сохранить» сохраняет историю до закрытия окна, «Отмена» очищает её.\n\n"
                "Выберите этаж в дереве. Нажмите «Добавить комнату» и выберите тип комнаты или двора. "
                "После добавления тип изменить нельзя. У комнат с фиксированным размером треугольник ▾ "
                "в списке неактивен. Для остальных комнат нажмите на размер "
                "и выберите ширину и длину или «Случайный». На рамке выбранной комнаты потяните мышью "
                "за верхнюю кнопку с диагональной стрелкой. Рамка меняется с допустимым шагом. "
                "У двора с арками и двора с проходами направление длинной стороны сохраняется. "
                "Отпустите кнопку мыши, чтобы применить размер и закрепить комнату. Щелчок открывает меню "
                "размеров. Если для комнаты или коридоров мало места, "
                "редактор оставит прежний размер и превью и покажет причину.\n\n"
                "Нажмите на перекрещённые стрелки внизу рамки, чтобы сменить сид комнаты или двора. "
                "Проходы и интерьер могут измениться. Размер меняется только в режиме «Случайный». "
                "Сид комнаты сохраняется в плане.\n\n"
                "Дважды щёлкните по комнате на модели или в дереве, чтобы перенести точку вращения "
                "в центр комнаты. Масштаб и ракурс сохранятся. "
                "Кнопка «Вид сверху» вписывает весь этаж в окно даже при выделенной комнате. "
                "При возврате на этаж редактор восстанавливает его последний ракурс, включая вид сверху. "
                "Остальные этажи видны в 3D на своей высоте. Бледно-голубым показаны полы и стены с дверными проёмами. "
                "Если места не хватает, редактор на секунду подсветит красным мешающее помещение "
                "или перекрытый проход. В режиме «План» можно накрыть двор верхним этажом, чтобы сделать лабиринт тёмным. "
                "Перетащите комнату, лестницу или подпись входа и выхода. "
                "Щёлкните по значку прохода на плане или поставьте либо снимите флажок под деревом. "
                "Серый ромб означает закрытый проход. Второй открытый проход становится выходом. В каждом дворе доступны четыре прохода, по одному с каждой стороны. "
                "Если открыто три или четыре прохода, все они отмечены голубыми ромбами. "
                "Последний проход закрыть нельзя. При повороте двери поворачиваются вместе с помещением. "
                "Чтобы соединить два обычных двора без коридора, совместите открытые проходы в общей стене. "
                "Если между стенами свободно от 3 до 7 блоков, редактор может соединить проёмы на одной оси прямым коридором. "
                "Оставьте хотя бы один выход из группы дворов к остальным помещениям этажа. "
                "Если между обычным двором и проходным лабиринтом свободны 3 блока, редактор может соединить смещённые проёмы коридором с боковыми дверями. "
                "При изменении проходов или обмене входа и выхода лабиринт внутри двора строится заново. "
                "Двор-лабиринт с двумя проходами нужно пройти по пути к лестнице или выходу. "
                "Нажмите «Поменять вход и выход», чтобы пройти его в обратном направлении. "
                "Если закрыть выход из лабиринта, двор станет тупиком, а путь к лестнице или выходу с этажа пройдёт в обход. "
                "Сокровищница перемещается вместе с выходом. На любом этаже, кроме последнего, нажмите "
                "«Добавить лестницу», чтобы добавить переход на следующий этаж. Удалять лестницы можно с обеих "
                "сторон, пока остаётся хотя бы одна. Стрелки в противоположных углах рамки поворачивают "
                "помещение на 90° и закрепляют его на месте. Так же можно повернуть вход и выход. "
                "Комнаты могут иметь общую стену. Если окно перекрыто, редактор переносит его на свободную "
                "стену или убирает, когда места нет. Редактор сравнивает длину путей между проёмами, "
                "затем число поворотов, занятую площадь и число секций. На этажах с закреплёнными "
                "помещениями в длинном коридоре может быть несколько боковых проходов с одной или обеих сторон. "
                "Короткий подход к двери и поворот могут занимать одну секцию с боковым проходом. "
                "Через «Добавить комнату» добавьте коридор или мост. Длина моста — от 5 до 15 блоков. "
                "Замок в углу рамки закрепляет или отпускает её. После снятия замка редактор может заменить секцию. "
                "Добавление, перемещение, поворот, изменение размера и переключение прохода закрепляют секцию. "
                "Вход и выход моста всегда открыты. В коридоре переключайте проходы значками или флажками. "
                "Оставьте хотя бы один проход открытым. "
                "Чтобы добавить проход, нажмите на боковую стену выделенного прямого коридора. "
                "Чтобы сдвинуть проём перекрёстка, нажмите на другое место той же стены хотя бы в двух блоках от угла. "
                "У Г-образного коридора в меню размера выберите ширину и длину каждого плеча от 4 до 12 блоков. "
                "Оба плеча должны быть длиннее ширины. Перетаскивание угла рамки сохраняет ширину. "
                "Кнопка «Оптимизировать коридоры» обрабатывает только этаж, видимый в превью. "
                "Для всего плана выберите «Оптимизировать все этажи» в меню рядом. "
                "Окно прогресса показывает текущий этаж и время поиска. На каждый этаж отводится до {1} с. "
                "Комнаты, лестницы, их проходы и закреплённые секции остаются на месте. "
                "Редактор сначала пробует соединить ближайшие проходы закреплённых коридоров. "
                "Он может убрать обход, если через эти коридоры или дворы уже есть путь. "
                "«Отмена» останавливает весь поиск без изменений. Ctrl+Z отменяет готовый результат целиком. "
                "Если поле сида пустое, при улучшении редактор впишет сид превью. Сохраните план, чтобы повторить маршрут при генерации. "
                "Подведите комнату по прямому "
                "коридору к перекрёстку. Дверь совместится с проходом, и лишний коридор исчезнет. "
                "Если расчёт при перемещении или повороте занимает больше {0} с, редактор отменяет "
                "изменение и показывает уведомление. Это правило действует и при добавлении комнаты или двора, "
                "притягивании к перекрёстку, смене размера, сида комнаты или проходов. "
                "Во время расчёта над деревом плана виден индикатор занятости. Любой щелчок в редакторе закрывает уведомление. "
                "В дереве нажмите на перекрещённые стрелки, чтобы выбрать случайную позицию, или на прицел, "
                "чтобы вернуть последнюю ручную позицию. Если её ещё нет, прицел закрепит текущее место. "
                "У выделенной комнаты зелёный "
                "треугольник указывает внутрь, оранжевый — наружу. Ромб означает проход в обе стороны. "
                "Единственный проход комнаты считается входом. Включите «Путь решения», чтобы увидеть, "
                "на какой этаж ведёт лестница. Во внутреннем виде доступны "
                "освещение и подсказки для монстров, ловушек, сундуков и стоек для брони. Монстры показаны для обычной сложности. "
                "Корзина удаляет в том числе автоматические дворы и сокровищницу. Без сокровищницы выход "
                "сохраняется, а маяк и шахта над ним не строятся. Чтобы вернуть зал, на последнем этаже "
                "выберите «Добавить комнату» → «Сокровищница».",
                "Set the plan name, seed, structure and appearance on the top toolbar. "
                "Save writes the plan to disk. Cancel discards changes since you opened or last saved the plan. "
                "Both buttons keep the editor open. When you close the window, the editor asks whether to save "
                "a new plan or unsaved changes.\n\n"
                "The first four buttons above the tree add a floor, room, staircase or mob. "
                "Hover over an icon to see its command name.\n\n"
                "Use Undo (Ctrl+Z) and Redo (Ctrl+Shift+Z or Ctrl+Y) above the tree to step through up to 100 edits, "
                "including changes to the name, seed and appearance. Save keeps the history until you close the editor. "
                "Cancel clears it.\n\n"
                "Select a floor in the tree. Click Add room and choose a room or courtyard type. "
                "The type is fixed once added. The ▾ in the tree is disabled for fixed-size rooms. "
                "For other rooms, click the size to choose "
                "dimensions or Random. Drag the diagonal arrow at the top of the room outline to snap to available "
                "sizes. Arched courtyards and courtyards with passages keep their long side in the same direction. "
                "Release to apply the size and pin the room. Click the arrow to open the size menu. "
                "If there is too little space for the room or its corridors, "
                "the editor keeps the previous size and preview and explains why.\n\n"
                "Click the shuffle arrows at the bottom of the outline to change the room or courtyard seed. "
                "Passages and interiors can change. Dimensions can change only when set to Random. "
                "The plan stores the new room seed.\n\n"
                "Double-click a room on the model or in the tree to rotate around its centre. "
                "The zoom and viewing angle stay the same. "
                "Click Top view to fit the whole floor in the window even when a room is selected. "
                "Returning to a floor restores its last viewing angle, including Top view. "
                "Other floors appear at their actual heights as pale blue 3D models showing only floors, walls "
                "and doorways. If there is too little space, "
                "the obstructing room or blocked passage flashes red for one second. "
                "In Plan mode, cover a courtyard with the floor above to create a dark maze. "
                "Drag a room, staircase, entrance label or exit label to pin it. "
                "Click a passage symbol on the plan or use the checkboxes under Passages. "
                "A grey diamond marks a closed passage. The second open passage becomes the exit. Every courtyard has four possible passages, one on each side. "
                "With three or four passages open, all open passages show blue diamonds. "
                "At least one must stay open. The doors rotate with the room. "
                "To connect two ordinary courtyards directly, align their openings in a shared wall. "
                "With 3 to 7 clear blocks between the walls, the editor can connect aligned openings with a straight corridor. "
                "Keep at least one opening from the group to the rest of the floor. "
                "With 3 clear blocks between a courtyard and a two-door maze, a corridor with side doors can connect offset openings. "
                "Changing the openings or swapping the entrance and exit regenerates the maze inside the courtyard. "
                "You must cross each two-door maze on the way to the stairs or the exit. "
                "Click Swap entrance and exit to reverse the route through it. "
                "Close the maze exit to make the courtyard a dead end and route the path to the stairs or floor exit around it. "
                "The treasury moves with the exit. On any floor except the last, click Add stairs to add another "
                "route to the next floor. Delete stairs from either floor as long as one staircase remains. "
                "Click an arrow at either corner of the outline to rotate "
                "the selected room, entrance or exit 90° and pin it in place. Rooms can share a wall. "
                "The editor moves a blocked window to a free wall or removes it if none is available. "
                "It compares total distance between openings, then turns, footprint and section count. On floors with pinned rooms, "
                "long corridors can have several side openings on one or both walls. "
                "A short approach to a doorway can share one section with a turn through a side opening. "
                "Use Add room to add a corridor or a bridge (5 to 15 blocks long), or select a section on the plan. "
                "Click the corner padlock to lock or release it. The editor may replace a released section. "
                "Adding, moving, rotating or resizing a section locks it, as does toggling an opening. "
                "Both ends of a bridge stay open. In corridors, toggle openings with markers or checkboxes. "
                "Keep at least one opening. "
                "Click the side wall of a selected straight corridor to add an opening. "
                "To move a junction opening, click the same wall at least two blocks from a corner. "
                "Use the size menu of an L-shaped corridor to set the width and each arm length from 4 to 12 blocks. "
                "Both arms must be longer than the width. Dragging the corner handle keeps the width. "
                "Optimize corridors searches only the floor shown in the preview. "
                "For the whole plan, choose Optimize all floors from the adjacent menu. "
                "The progress window shows the current floor and elapsed search time, up to {1} seconds per floor. "
                "Rooms, stairs, their openings and locked sections stay in place. "
                "The editor first tries to connect the nearest openings of locked corridors. "
                "It can remove a detour if a path already runs through those corridors or courtyards. "
                "Cancel discards the entire search. Ctrl+Z undoes the completed optimization in one step. "
                "If the seed field is blank, the editor fills in the preview seed when it finds an improvement. "
                "Save the plan to reproduce the route when building. "
                "Drag a room along a straight corridor towards a junction "
                "to snap its door to the opening and remove the connecting corridor. "
                "If a move or rotation takes more than {0} seconds to calculate, the editor cancels the change "
                "and shows a notification. This also applies to adding a room or courtyard, "
                "snapping to a junction and changing the room size, seed or passages. "
                "A spinner appears above the plan tree during calculations. Click anywhere in the editor to dismiss a notification. In the tree, click the shuffle "
                "arrows for random placement or the crosshair to restore the last manual position. If you have "
                "never set one, the crosshair pins the current position. "
                "Selected rooms show green triangles pointing in, orange triangles "
                "pointing out and diamonds for two-way passages. A room’s only doorway counts as an entrance. "
                "Turn on Solution path to see which floor each staircase leads to. "
                "Inside view supports lighting and tooltips for mobs, traps, "
                "chests and armor stands. Mobs are shown at normal difficulty. You can delete automatic courtyards and the "
                "treasury. Removing the treasury keeps the exit and omits the beacon and its shaft. "
                "Select the last floor and choose Add room → Treasury to bring it back.").format(
                    MOVE_TIMEOUT_SECONDS, OPTIMIZE_FLOOR_SECONDS)),
            (tr("Двор «Заросший»", "Overgrown courtyard"), tr(
                "Если включён интерьер, добавьте в план склад перед первым заросшим двором и между такими дворами. "
                "Подойдёт и склад на предыдущем этаже. Люк для возвращения ищите на складе за двором. "
                "Если такого склада нет, проверьте сундук в сокровищнице. В плане без сокровищницы "
                "предусмотрите склад и для обратного пути.",
                "With Interior enabled, add a warehouse before the first Overgrown courtyard and between such "
                "courtyards. A warehouse on an earlier floor also works. Look for the return trapdoor in a "
                "warehouse beyond the courtyard. If none is reachable, check the treasury chest. "
                "If you remove the treasury, include a warehouse for the return trip.")),
            (tr("Тип лабиринта", "Maze type"), tr(
                "Справа от сида выберите «Замок» (по умолчанию), «Дворец в пустыне», «Подземелье» или «Тёмная крепость». Тёмная крепость — подземелье из незерских кирпичей. Заборы сделаны из багровой древесины, в углах коридоров в пол встроены котлы с лавой, из фонтанов течёт лава. Вместо ловушек со стрелами в полу встречаются магмовые блоки. Во дворах на незераке встречаются пятна песка душ с адскими наростами разного размера. У дворца гладкие песчаниковые стены с рёбрами из песчаника. Пол комнат — из досок тропического дерева, арки и пол коридоров — из пиленого песчаника. На больших крышах — круглые купола из ступеней и плит. В подземелье"
                " этажи идут вниз от входа с шагом 7 блоков. Окон нет, во дворах-лабиринтах растут грибы и "
                "капельники. Над маяком до высоты Y=319 расчищается шахта шириной в один блок. Выберите место без"
                " построек над подземельем.",
                "Choose Castle (default), Desert Palace, Dungeon or Dark Fortress next to the seed. The Dark Fortress is a dungeon built of Nether bricks. It has crimson fences, lava fountains and occasional lava cauldrons set flush with the floor in corridor corners. Magma blocks replace arrow traps in corridor floors. Nether wart at different growth stages grows on patches of soul sand among the netherrack. The palace has smooth sandstone walls with sandstone edges, jungle plank room floors, cut sandstone arches and corridor floors, and round domes built with stairs and slabs on large roofs. Dungeon floors descend 7 "
                "blocks at a time from the entrance. They have no windows and feature mushrooms and dripstone in "
                "maze courtyards. The beacon clears a one-block shaft up to Y=319. Keep the area above it clear "
                "of buildings.")),
            (tr("Настройки", "Settings"), tr(
                "Отключите «Интерьер», чтобы убрать мебель, добычу, декор коридоров, мелкие растения и грибы во "
                "дворах. Дверные проёмы останутся открытыми, покрытие дворов и дорожки сохранятся. В замке "
                "ползунок «Заполнять» задаёт глубину заполнения пустот вниз от блока-якоря под ногами игрока. При"
                " 0 заполнение отключено, при 1 кладка доходит до основания первого этажа. После {0} блоков идёт режим"
                " «до земли». Он убирает траву и снег, в воде опоры доходят до дна.\nКладка вниз отступает от стен на блок. Над полностью перекрытым помещением кладка "
                "идёт вверх без отступа. По верхнему краю идут перевёрнутые ступени.\nПри закрытии окна программа "
                "запоминает настройки панели и выделение помещений. Редактор запоминает настройки превью "
                "для всех планов отдельно от общего превью, даже при отмене правок. При сохранении плана запоминаются сид и "
                "оформление.",
                "Turn off Interior to omit furniture, loot, corridor decorations, small plants and mushrooms. "
                "Doorways stay open and paths remain. In castles, Fill sets the depth below the anchor under your"
                " feet. Zero disables fill, 1 reaches the first floor base and after {0} blocks, "
                "“to ground” replaces grass and snow and extends supports to the seabed. "
                "Downward fill is inset one block from walls. Upward fill above fully covered rooms is flush with"
                " walls, with upside-down stairs along the top.\nPanel settings and highlights are saved on exit. "
                "The editor remembers its preview settings across plans, even if you cancel your edits. "
                "Plans store their own seed and materials.").format(MAX_FILL_DEPTH)),
            (tr("Монстры", "Mobs"), tr(
                "Включите «Добавить монстров», чтобы при постройке призвать монстров в комнатах, в тупиковых "
                "коридорах, во дворах и на крышах. Внутри спален генератор монстров не призывает. Естественное "
                "появление мобов сохраняется. Выберите один из трёх уровней в строке «Сложность»."
                "\nНа уровне «Легко» все монстры ленивые, а у Минотавра одна фаза. "
                "«Нормально» сохраняет настройки плана. На уровне «Сложно» у Минотавра 400 здоровья, "
                "монстры с экипировкой получают полную железную или алмазную броню и 2–3 зачарованных "
                "предмета. Разбойники сохраняют арбалеты, заклинатели — свои атаки.\nВ плане выберите этаж и помещение, нажмите «Добавить монстра» и выберите вид из меню. "
                "После добавления вид изменить нельзя. Раскройте строку монстра и настройте "
                "характер, экипировку и атаки. "
                "В строке «Броня» выберите комплект или раскройте её и настройте шлем, нагрудник, поножи и ботинки по отдельности. "
                "В режиме «Авто» характер зависит от помещения и типа монстра. "
                "Выберите «Обычный», чтобы оставить стандартные параметры. Если список пуст, генератор подберёт "
                "монстров по типу помещения. По умолчанию в кладовой появляется один зимогор с луком. В чаше "
                "фонтана появляются 1–5 утопленников. В Тёмной крепости вместо них вокруг фонтана прыгают магмовые кубы. Чем больше чаша, тем крупнее кубы. Зомби заменяют хоглины и зоглины, зомби-жителей — брутальные пиглины, скелетов — ифриты. На стрельбище при автоматическом подборе появляются 3–5 "
                "скелетов с луками, а в тренировочной — 2–5 скелетов с мечами. При автоматическом подборе в "
                "каждой лаборатории появляется одна ведьма, а в лабиринте Минотавра — разоритель. Остальных "
                "участников рейда добавляют вручную.\nУ ведьмы и вызывателя можно добавить несколько атак. Для "
                "каждого броска ведьма выбирает одно из отмеченных зелий. Удалите все атаки, чтобы вернуть "
                "обычное поведение монстра.",
                "Enable Add mobs to summon monsters when the maze is built. Natural spawning still follows "
                "Minecraft rules. Select one of the three levels under Difficulty. "
                "On Easy all mobs are lazy and the Minotaur has one phase. Normal follows "
                "the plan. On Hard the Minotaur has 400 HP and equipped mobs get full iron or diamond armor "
                "with 2–3 enchanted items. Pillagers keep crossbows and casters keep their attacks.\nSelect a room in the plan editor, click Add mob and choose a type. The type is fixed once added. Edit gear, attacks "
                "and traits. "
                "Use the Armor menu to equip a full set, or expand the Armor row to customize the helmet, chestplate, leggings and boots individually. "
                "Bedrooms have no summoned mobs. Select Automatic for room-specific behavior. In the Dark Fortress, hoglins and zoglins replace zombies, piglin brutes replace zombie villagers, blazes replace skeletons and magma cubes replace drowned around fountains. Larger basins have larger cubes. Witches"
                " can use several potion effects. Evokers can attack with fangs or summon vexes. Placement "
                "depends on free space.")),
            (tr("Добыча", "Loot"), tr(
                "Если включён интерьер, справа от блока-якоря стоит сундук «Дары Минотавра». В нём вы найдёте "
                "снаряжение и книгу «Песнь Минотавра» о вашем лабиринте.\nВход в лабиринт Минотавра открывается "
                "кнопкой над дверью. Победите разорителя во дворе и поставьте красный факел на медный "
                "блок над выходом, если он есть. Без Минотавра ищите факелы в стартовом сундуке.\n"
                "Если в плане есть сокровищница, поставьте красный факел на медный блок над её дверью. "
                "В одном из восьми двойных медных "
                "сундуков зала лежит звезда Незера.\nИщите рычаг для маяка в сундуках склада. Если складов нет, "
                "проверьте сундуки сокровищницы. Установите рычаг снизу на алмазный блок потолка над пирамидой.\nВ"
                " каждой спальне у кровати лежит один щит, в оружейной — по одному в каждом сундуке у стен. В "
                "библиотеке 5×5 лежит 1–3 бутылки опыта, в 11×11 — 10–12. Чем больше площадь, тем выше обе "
                "границы. Выпейте бутылку, чтобы получить один уровень. В центре каждой библиотеки стоит стол "
                "зачарования. Сила стола растёт с площадью. Уровень 30 доступен только в библиотеках 9×11, 11×9 и"
                " 11×11. Призванные монстры оставляют драгоценность и свою экипировку с чарами и остатком "
                "прочности 2–10%. Скелеты и зимогоры также оставляют 1–9 стрел. При удалении лабиринта через "
                "<tt>demaze</tt> добыча с монстров не выпадает.",
                "With Interior enabled, a supply chest appears to the right of the entrance anchor. Explore rooms"
                " for supplies and equipment. If the plan includes a treasury, look for it on the last floor. Use the Statistics tab to "
                "check item counts and the 3D preview to inspect individual chests and possible traps.")),
            (tr("3D-превью и статистика", "3D preview and statistics"), tr(
                "Наведите указатель на значок над превью, чтобы узнать назначение кнопки. "
                "Сдвигайте модель левой кнопкой мыши, вращайте правой. Сдвиг меняет точку вращения. Меняйте "
                "масштаб колёсиком. Двойной щелчок левой кнопкой сбрасывает вид. В меню «Выделить помещения» "
                "можно отметить несколько типов сразу. Зелёная стрелка показывает вход, оранжевая — выход, синяя "
                "— выход на крышу. В списке «Все этажи» выберите этаж, чтобы рассмотреть его и "
                "приглушить остальные этажи. «Путь решения» показывает метки входа и выхода и проверяет маршрут между ними. Полупрозрачная "
                "линия идёт правее середины прохода, чтобы был виден обратный путь. В помещении видно не больше "
                "одной стрелки пути. На повороте она показывает, куда идти дальше. На пересечении дугой отмечен "
                "более поздний участок пути. В помещении с дугой стрелка пути скрыта. "
                "Если для лаза нужен люк, фиолетовая стрелка укажет на сундук "
                "с ним на складе. Если до лаза нет доступного склада с люком, появится предупреждение. Между "
                "этажами стрелки указывают на проёмы лестниц. Подземелье открывается в режиме «Внутри». "
                "При взгляде строго сверху срез на высоте двух блоков над полом показывает окна и проходы. "
                "В режиме «Внутри» включите «Освещение», чтобы увидеть свет от факелов и фонарей. Включите «Монстры, "
                "ловушки и сундуки», чтобы найти ловушки и осмотреть добычу. Наведите указатель на сундук, стойку для брони или "
                "монстра для подробностей. В редакторе перетащите объект, чтобы переместить его. "
                "Щелчок по монстру из плана выделяет его в дереве, а выбор в дереве подсвечивает монстра на превью. "
                "Щёлкните по монстру и нажмите круглую стрелку, чтобы повернуть его на 90°. "
                "Повторный щелчок по монстру закрепляет подсказку, Esc закрывает её. "
                "На вкладке «Статистика» "
                "нажмите заголовок столбца для сортировки.",
                "Hover over an icon above the preview to see what it does. "
                "Drag with the left mouse button to pan or the right button to rotate. Scroll to zoom. Select a "
                "floor or highlight rooms to inspect the layout. Solution path labels the entrance and exit and checks the route between them. "
                "The translucent line runs just right of centre so you can see the return path. Each room has "
                "at most one route arrow. At a turn it points in the new direction. At crossings, the later "
                "stretch arcs over the earlier one and the room’s route arrow is hidden. "
                "If a tunnel requires a trapdoor, a purple arrow marks the warehouse "
                "chest. A warning appears if you cannot reach a trapdoor before the tunnel. Inside hides nearby "
                "walls. From directly above, the cutaway shows windows and doorways two blocks above the floor. "
                "Turn on Inside to enable Lighting and Mobs, traps and chests. Hover over a chest, armor stand "
                "or mob to see details. In the editor, drag an object to move it. "
                "Click a planned mob to select its tree row, or select the row to highlight the mob in the preview. "
                "Click a mob and use the curved "
                "arrow to rotate it 90°. Click the mob again to pin the tooltip and press Esc to close it. "
                "Click a column heading in Statistics to sort.")),
            (tr("Установка", "Installation"), tr(
                "Выберите папку мира кнопкой с иконкой папки. Если в ней нет файла <tt>level.dat</tt>, программа "
                "попросит подтвердить выбор. После генерации нажмите «Инсталлировать». В мир будет скопирован "
                "лабиринт с превью. Если изменили настройки, сначала повторите генерацию.",
                "Use the folder button to choose a world. Confirm your choice if level.dat is missing. After "
                "generation, click Install to copy the previewed maze into the world. Generate again after "
                "changing settings.")),
            (tr("Экспорт в ZIP", "ZIP export"), tr(
                "После генерации нажмите «Экспортировать в ZIP» и выберите, куда сохранить архив. "
                "Для установки поместите архив в папку <tt>datapacks</tt> мира без распаковки.",
                "After generation, click Export to ZIP and choose where to save the archive. "
                "To install it, place the ZIP file in the world's <tt>datapacks</tt> folder without extracting it.")),
            (tr("Команды в Minecraft", "Minecraft commands"), tr(
                "После установки выполните <tt>/reload</tt>. Выберите свободное место и повернитесь в сторону "
                "строительства.\n<tt>/function {0}:{1}</tt> — построить лабиринт.\n<tt>/function {2}:{3}</tt> — "
                "удалить лабиринт с той же точки и при том же направлении взгляда. Удаление не восстанавливает "
                "прежние блоки мира.",
                "Run <tt>/reload</tt> after installation. Stand in an open area facing the direction you want to "
                "build.\n<tt>/function {0}:{1}</tt> builds the maze.\n<tt>/function {2}:{3}</tt> removes it from "
                "the same position and direction. Removal does not restore overwritten blocks.").format(NAMESPACE, FUNCTION_NAME, NAMESPACE, DEMAZE_FUNCTION_NAME)),
            (tr("Траблшутинг", "Troubleshooting"),
             tr(
                 "<b>Не получается задать нужное число комнат</b>\nНа 1–2 этажах можно задать до {0} комнат на весь"
                 " лабиринт. С третьего этажа предел растёт на 15 комнат за этаж до {1}. Для 33, 34 и 35 этажей "
                 "предел составляет 103, 106 и 109 комнат соответственно. В режиме «Случайно» итог может быть "
                 "больше заданного минимума из-за обязательных комнат.\nВ режиме «План» на одном этаже допускается "
                 "до {2} комнат, из них не более {3} библиотек. Если превышен предел этажа, перенесите часть "
                 "комнат на другой этаж.\n\n<b>Не удалось разместить комнаты или совместить этажи</b>\nНажмите "
                 "«Продолжить», чтобы проверить новые варианты с тем же Seed и сохранить найденные планы. Если "
                 "поиск снова не удался, нажмите «Отмена», смените Seed или уменьшите число комнат на проблемных "
                 "этажах и запустите генерацию заново.\n\n<b>Предупреждение о превышении лимита операций</b>\n"
                 "Стандартный лимит на один вызов функции — {4} операций. При запуске и изменении настроек в "
                 "строке состояния появляется прогноз числа операций. После успешной сборки прогноз скрывается. "
                 "Проверьте оценки для <tt>maze</tt> и <tt>demaze</tt>. При превышении лимита строительство или "
                 "удаление может прерваться.\nЕсли Seed пуст, укажите число, чтобы генератор заранее выбрал декор. "
                 "Установите «Заполнять» на 0 и повторите генерацию. Если превышение осталось, уменьшите число "
                 "этажей или комнат.\n\n<b>Лабиринт не помещается по высоте</b>\nВ обычном мире при старте на Y=64 "
                 "можно выбрать до {5} этажей замка. Каждый следующий этаж добавляет {6} блоков высоты. Для "
                 "подземелья оставьте ещё 5 блоков под полом последнего этажа до нижней границы мира.",
                 "<b>Room limits</b>\nOne or two floors allow up to {0} rooms in total. Each additional floor adds "
                 "15 up to {1}. Floors 33–35 allow 103, 106 and 109 rooms respectively. Required rooms can "
                 "increase the total in Random mode. In Plan mode, each floor allows {2} rooms including up to {3}"
                 " libraries. Move extra rooms to another floor.\n\n<b>Rooms or floors do not fit</b>\nClick Continue"
                 " to keep working layouts and try more combinations with the same seed. If needed, cancel and "
                 "change the seed or use fewer rooms.\n\n<b>Operation limit</b>\nMinecraft may interrupt maze or "
                 "demaze above {4} operations per call. Check both estimates. Set a seed, set Fill to 0 and "
                 "regenerate. Reduce floors or rooms if necessary.\n\n<b>Height limit</b>\nAt Y=64 a standard world "
                 "fits up to {5} castle floors. Each extra floor adds {6} blocks. Allow five blocks below the "
                 "lowest dungeon floor.").format(gui_room_limit(2), GUI_BASE_ROOM_LIMIT, gui_room_limit(1), MAX_LIBRARIES_PER_FLOOR, COMMAND_LIMIT, GUI_MAX_FLOORS, FLOOR_HEIGHT)),
        ]
        for title, text in sections:
            label = Gtk.Label(xalign=0, wrap=True, selectable=True, max_width_chars=66)
            label.set_markup(f"<b>{title}</b>\n{text}")
            body.add(label)
        dialog.set_focus(scroll)  # Фокус на первом тексте прокручивает справку мимо логотипа.
        dialog.show_all()
        dialog.run()
        dialog.destroy()

    def show_about(action, parameter):
        dialog = Gtk.AboutDialog(
            transient_for=root, modal=True, program_name="Minotaurus", version=VERSION,
            comments=tr("Генератор лабиринтов для Minecraft Java {0}\nФормат датапака {1}", "Maze generator for Minecraft Java {0}\nDatapack format {1}").format(MC_VERSION, PACK_FORMAT),
        )
        dialog.set_title(tr("О программе Minotaurus", "About Minotaurus"))
        if logo is not None:
            dialog.set_logo(logo)
        else:
            dialog.set_logo_icon_name("applications-games")
        dialog.run()
        dialog.destroy()

    actions = Gio.SimpleActionGroup()
    root.insert_action_group("win", actions)
    menu = Gio.Menu()
    for name, callback in (("help", show_help), ("about", show_about)):
        action = Gio.SimpleAction.new(name, None)
        action.connect("activate", callback)
        actions.add_action(action)

    def translate_menu():
        menu.remove_all()
        entry = Gio.MenuItem.new(tr("Справка", "Help"), "win.help")
        entry.set_attribute_value("accel", GLib.Variant("s", "F1"))
        menu.append_item(entry)
        menu.append(tr("О программе", "About"), "win.about")

    translate_menu()
    ui.callbacks.append(translate_menu)
    button = Gtk.MenuButton(use_popover=True)
    ui.tooltip(button, Text("Главное меню", "Main menu"))
    button.set_image(Gtk.Image.new_from_icon_name("open-menu-symbolic", Gtk.IconSize.BUTTON))
    button.set_menu_model(menu)
    header.pack_end(button)

    def open_help(*_):
        button.set_active(False)
        actions.activate_action("help", None)
        return True

    accelerators = Gtk.AccelGroup()
    root.add_accel_group(accelerators)
    accelerators.connect(Gdk.KEY_F1, 0, Gtk.AccelFlags.VISIBLE, open_help)
    return header


def _confirm_more_passes(Gtk, root, missing, extra):
    if isinstance(missing, str):
        return _confirm_action(
            Gtk, root, tr("Продолжить поиск планировки для двора «Заросший»?", "Keep looking for an “Overgrown” courtyard layout?"),
            tr("{0}\n\nДополнительных проходов — {1}.", "{0}\n\nExtra passes: {1}.").format(missing, extra),
            tr("Продолжить", "Continue"), cancel=tr("Собрать как есть", "Build as is"),
        )
    if missing is None:
        return _confirm_action(
            Gtk, root, tr("Не удалось разместить выход на крышу. Продолжить поиск?", "No room for a roof exit. Keep searching?"),
            tr(
                "Дополнительных проходов — {0}. Сид и состав комнат сохранятся. Можно собрать уже найденный "
                "лабиринт без выхода на крышу.",
                "Extra passes: {0}. The seed and room list will stay the same.").format(extra),
            tr("Продолжить", "Continue"), cancel=tr("Собрать без выхода", "Build without exit"),
        )
    if missing:
        levels = ", ".join(map(str, missing))
        reason = tr("Не удалось разместить комнаты. Этажи без плана — {0}.", "Could not place rooms on floors {0}.").format(levels)
    else:
        reason = tr("Не удалось совместить этажи лабиринта.", "Could not align the maze floors.")
    return _confirm_action(
        Gtk, root, tr("Продолжить поиск планировки?", "Keep looking for a layout?"),
        tr("{0}\n\nДополнительных проходов — {1}. Настройки и уже найденные планы сохранятся.", "{0}\n\nExtra passes: {1}. Settings and completed layouts will be kept.").format(reason, extra),
        tr("Продолжить", "Continue"),
    )


def _confirm_generation(Gtk, root, estimate):
    if estimate <= COMMAND_LIMIT:
        return True
    return _confirm_action(
        Gtk, root, tr("Начать генерацию несмотря на риск превышения лимита?", "Generate despite the risk of exceeding the limit?"),
        tr(
            "Для строительства ожидается около {0} операций при лимите {1}. Minecraft может прервать "
            "строительство. После генерации команды будут проверены повторно.",
            "Building will take about {0} operations. The limit is {1}. Minecraft may stop construction. "
            "Commands will be checked again after generation.").format(estimate, COMMAND_LIMIT),
        tr("Генерировать", "Generate"),
    )


def _confirm_world_folder(Gtk, root, folder):
    if (folder / "level.dat").is_file():
        return True
    return _confirm_action(
        Gtk, root, tr("Папка не похожа на мир Minecraft", "This folder may not be a Minecraft world"),
        tr("В папке {0} нет файла level.dat.\n\nВсё равно использовать эту папку для установки датапака?", "No level.dat found in {0}.\n\nUse this folder anyway?").format(folder),
        tr("Использовать папку", "Use folder"),
    )


def _confirm_install(Gtk, root, operations, folder):
    summary, warning = operation_summary(operations)
    if not warning:
        return True
    return _confirm_action(
        Gtk, root, tr("Установить датапак несмотря на превышение лимита?", "Install the datapack despite exceeding the limit?"),
        tr("{0}\n{1}\n\nПапка мира\n{2}", "{0}\n{1}\n\nWorld folder\n{2}").format(summary, warning, folder), tr("Установить", "Install"),
    )


def _confirm_action(Gtk, root, title, message, action, *, cancel=None):
    dialog = Gtk.MessageDialog(
        transient_for=root, modal=True, destroy_with_parent=True,
        message_type=Gtk.MessageType.WARNING, buttons=Gtk.ButtonsType.NONE,
        text=title,
    )
    dialog.format_secondary_text(message)
    button_icon(dialog.add_button(cancel or tr("Отмена", "Cancel"), Gtk.ResponseType.CANCEL),
                "system-run" if cancel else "window-close")
    button_icon(dialog.add_button(action, Gtk.ResponseType.ACCEPT), "emblem-ok")
    dialog.set_default_response(Gtk.ResponseType.CANCEL)
    try:
        return dialog.run() == Gtk.ResponseType.ACCEPT
    finally:
        dialog.destroy()


def empty_room_plan():
    # The portal sections end at x = ±6. The bedroom opens onto the middle
    # of the connecting corridor at (0, -2), with its window facing north.
    return DesignedPlan(
        [[("bedroom", None, 1)]],
        [{"entrance": (-12, 0), "exit": (12, 0), "0": (0, -4)}],
        auto_yards=[], treasury=False, facings=[{"0": "north"}],
    )


def initial_room_plan(count, levels):
    plan = []
    for floor in _floor_rooms(count, levels, random.Random(0)):
        kinds = (*floor.branches, floor.entrance, floor.exit)
        plan.append([(kind, None, kinds.count(kind)) for kind in MAZE_ROOM_TYPES if kind in kinds])
    return plan


DEFAULT_GUI_SEED = 42


APPEARANCE_FIELDS = translated_table(lambda: {
    "structure": (Text("Тип", "Type"), {"castle": tr("Замок", "Castle"), "palace": tr("Дворец в пустыне", "Desert Palace"), "dungeon": tr("Подземелье", "Dungeon"),
                                         "dark_fortress": tr("Тёмная крепость", "Dark Fortress")}),
    "color": (Text("Цвет декора", "Decor color"), {"random": tr("Случайный", "Random"), **BANNER_COLOR_NAMES}),
    "wall": (Text("Стены", "Walls"), WALL_BLOCKS),
    "floor_block": (Text("Пол", "Floor"), FLOOR_BLOCKS),
    "wood": (Text("Дерево декора", "Decor wood"), WOOD_TYPES),
    "stairs": (Text("Ступени лестниц", "Stair material"), STAIR_MATERIALS),
})


def _labeled_field(Gtk, control, name, ui):
    ui.name(control, name)
    field = Gtk.Overlay(hexpand=True)
    field.add(control)
    caption = ui.label(name, halign=Gtk.Align.START, margin_start=10)
    field.add_overlay(caption)
    field.set_overlay_pass_through(caption, True)
    return field, caption


def _entry_field(Gtk, entry, name, ui=None):
    # GTK 3 hides its native placeholder on focus, even before typing.
    field, caption = _labeled_field(Gtk, entry, name, ui or Bindings())
    caption.get_style_context().add_class("dim-label")
    caption.set_no_show_all(True)

    def update(widget, preedit=""):
        caption.set_visible(not widget.get_text() and not preedit)

    entry.connect("changed", update)
    entry.connect("preedit-changed", update)
    entry.connect("map", lambda widget: caption.set_margin_start(widget.get_text_area().x + 1))
    update(entry)
    return field


SEED_HINT = Text("Оставьте поле пустым для случайного сида.", "Leave blank for a random seed.")


def _seed_field(Gtk, seed, name, ui=None):
    ui = ui or Bindings()
    seed.set_width_chars(8)
    seed.set_alignment(1.0)
    seed.set_input_purpose(Gtk.InputPurpose.NUMBER)
    ui.tooltip(seed, SEED_HINT)
    field, caption = _labeled_field(Gtk, seed, name, ui)

    # Keep scrolling digits and the selection inside the space after the label.
    style = Gtk.CssProvider()
    seed.get_style_context().add_provider(style, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    def reserve_caption(label):
        width = label.get_layout().get_pixel_size()[0] + label.get_margin_start() + 8
        style.load_from_data(f"entry {{ padding-left: {width}px; }}".encode())

    caption.connect("style-updated", reserve_caption)
    reserve_caption(caption)

    return field


def _integer_slider(Gtk, style, name, minimum, maximum, initial, *, upper_label=None, ui=None):
    ui = ui or Bindings()
    slider = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, minimum, maximum, 1)
    slider.set_draw_value(False)
    slider.set_round_digits(0)
    slider.set_value(initial)
    slider.get_style_context().add_provider(style, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
    field, caption = _labeled_field(Gtk, slider, name, ui)
    width = max(map(len, upper_label.translations)) if isinstance(upper_label, Text) else len(upper_label or "")
    entry = Gtk.Entry(width_chars=max(3, width), xalign=1.0,
                      input_purpose=Gtk.InputPurpose.DIGITS)
    ui.name(entry, name)

    def display_value(scale):
        value = int(scale.get_value())
        ui.set(entry, "text", upper_label if upper_label and value == maximum else str(value))

    def apply_value(widget, *_):
        try:
            value = int(widget.get_text())
        except ValueError:
            display_value(slider)
            return
        if minimum <= value <= slider.get_adjustment().get_upper():
            slider.set_value(value)
        display_value(slider)

    slider.connect("value-changed", display_value)
    entry.connect("activate", apply_value)
    entry.connect("focus-out-event", apply_value)
    display_value(slider)

    row = Gtk.Box()
    row.get_style_context().add_class("linked")
    row.add(field)
    row.add(entry)
    return row, slider, caption


def _labeled_combo(Gtk, name, ui=None, *, compact=False):
    from gi.repository import Pango

    combo = Gtk.ComboBoxText()
    field, caption = _labeled_field(Gtk, combo, name, ui or Bindings())
    combo.set_popup_fixed_width(False)
    for cell in combo.get_cells():
        cell.set_property("xalign", 0.0 if compact else 1.0)
        cell.set_property("ellipsize", Pango.EllipsizeMode.END)
    # Reserve space only in the closed view, leaving the popup full width.
    if compact:
        caption.set_valign(Gtk.Align.START)
        caption.set_margin_top(2)
        caption.set_margin_end(8)
        caption.set_ellipsize(Pango.EllipsizeMode.END)
        caption.get_style_context().add_class("dim-label")
        caption.set_markup(f"<small>{name}</small>")
        caption.connect("size-allocate", lambda _, rect: combo.get_child().set_margin_top(rect.height))
    else:
        caption.connect("size-allocate", lambda _, rect: combo.get_child().set_margin_start(rect.width + 10))
    return field, combo


def _segmented_choice(Gtk, name, choices, selected, ui):
    style = Gtk.CssProvider()
    style.load_from_data(b"""
        box {
            border-radius: 100px;
            background: alpha(currentColor, 0.09);
        }
        button {
            border: none;
            border-radius: 0;
            padding: 7px 10px;
            min-height: 1.6em;
            background: transparent;
            box-shadow: none;
            text-shadow: none;
        }
        button:first-child { border-radius: 100px 0 0 100px; }
        button:last-child { border-radius: 0 100px 100px 0; }
        button:hover { background: alpha(currentColor, 0.08); }
        button:checked {
            background: @theme_selected_bg_color;
            color: @theme_selected_fg_color;
        }
        button:checked:disabled {
            background: alpha(currentColor, 0.18);
            color: @insensitive_fg_color;
            box-shadow: none;
        }
    """)
    row = Gtk.Box(spacing=10)
    row.add(ui.label(name, xalign=0))
    group = Gtk.Box(hexpand=True)
    ui.name(group, name)
    group.get_style_context().add_provider(style, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
    row.add(group)
    buttons = {}
    previous = None
    for key, label in choices.items():
        button = Gtk.RadioButton.new_with_label_from_widget(previous, label)
        button.set_mode(False)
        button.get_style_context().add_provider(style, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        group.pack_start(button, True, True, 0)
        buttons[key] = button
        previous = button
    buttons[selected].set_active(True)

    def translate():
        for key, button in buttons.items():
            button.set_label(choices[key])

    ui.callbacks.append(translate)

    def read():
        return next(key for key, button in buttons.items() if button.get_active())

    return row, read, buttons


def _appearance_controls(Gtk, values, seed, seed_label, *, title=None, ui=None):
    ui = ui or Bindings()
    selectors = {}

    seed_field = _seed_field(Gtk, seed, seed_label, ui)
    if title is not None:
        materials = Gtk.Box(spacing=6)
        title.set_width_chars(14)
        materials.add(_entry_field(Gtk, title, tr("Название плана", "Plan name")))
        materials.add(seed_field)
    else:
        materials = Gtk.Grid(column_spacing=8, row_spacing=6)
        first = Gtk.Box(spacing=8)
        first.add(seed_field)
        materials.attach(first, 0, 0, 1, 1)
    for index, (option, (label, choices)) in enumerate(APPEARANCE_FIELDS.items()):
        field, combo = _labeled_combo(Gtk, label, ui, compact=title is not None)
        for key, caption in choices.items():
            combo.append(key, caption)
        combo.set_active_id(values[option] if values else next(iter(choices)))
        if title is not None:
            materials.add(field)
        elif option == "structure":
            first.pack_end(field, True, True, 0)
        else:
            materials.attach(field, 0, index, 1, 1)
        selectors[option] = combo

    def update_materials(combo):
        structure = combo.get_active_id()
        fixed = {}
        if structure == "palace":
            fixed = {"wall": tr("Гладкий песчаник", "Smooth sandstone"),
                     "floor_block": tr("Доски / песчаник", "Planks / sandstone")}
        elif structure == "dark_fortress":
            fixed = dict.fromkeys(("wall", "floor_block", "stairs"), STONE_BLOCKS["nether_bricks"])
        for key in ("wall", "floor_block", "stairs"):
            control = selectors[key]
            control.set_sensitive(key not in fixed)
            for row in control.get_model():
                row[0] = fixed.get(key, APPEARANCE_FIELDS[key][1][row[1]])

    selectors["structure"].connect("changed", update_materials)
    update_materials(selectors["structure"])
    ui.tooltip(selectors["wood"], Text("Порода дерева для дверей, мебели и других деталей декора", "Wood for doors, furniture and decorations"))
    ui.tooltip(selectors["stairs"], Text(
        "В Тёмной крепости ступени всегда из незерских кирпичей. В остальных постройках по умолчанию используется дуб. На крыше ступени всегда из материала стен.",
        "Indoor stairs always match the walls in the Dark Fortress and default to oak elsewhere. Roof stairs always match the wall material."))

    if title is not None:
        def show_choice(combo, hint):
            value = combo.get_active_text()
            combo.set_tooltip_text(f"{value}\n{hint}" if hint else value)

        for combo in selectors.values():
            hint = combo.get_tooltip_text()
            combo.connect("changed", show_choice, hint)
            show_choice(combo, hint)

    def translate():
        for option, combo in selectors.items():
            _, choices = APPEARANCE_FIELDS[option]
            for row in combo.get_model():
                row[0] = choices[row[1]]
        update_materials(selectors["structure"])

    ui.callbacks.append(translate)
    return materials, selectors


def _appearance_values(selectors):
    return {key: combo.get_active_id() for key, combo in selectors.items()}


@dataclass
class FloorExpansion:
    expanded: bool = True
    monsters: list[bool] = field(default_factory=list)


@dataclass
class SavedRoomPlan:
    floors: RoomPlan
    seed: int | None = DEFAULT_GUI_SEED
    color: str = "random"
    wall: str = "stone_bricks"
    floor_block: str = "oak_planks"
    wood: str = "default"
    stairs: str = "default"
    expansion: list[FloorExpansion] = field(default_factory=list)
    structure: str = "castle"

    def __post_init__(self):
        for key, (label, choices) in APPEARANCE_FIELDS.items():
            value = getattr(self, key)
            if not isinstance(value, str) or value not in choices:
                raise ValueError(tr("Недопустимое значение поля «{0}»", "Invalid value for “{0}”").format(label))

    @property
    def seed_text(self):
        return "" if self.seed is None else str(self.seed)


def _read_room_plans(path: Path) -> tuple[dict[str, SavedRoomPlan], str | None]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}, None
    if isinstance(data, list):  # Старый формат с одним планом.
        data = {"plans": {tr("План 1", "Plan 1"): data}, "selected": tr("План 1", "Plan 1")}
    if not isinstance(data, dict) or not isinstance(data.get("plans"), dict):
        raise ValueError(tr("Неверный формат списка планов", "Invalid plan list format"))
    plans = {}
    for name, plan in data["plans"].items():
        if not name.strip():
            raise ValueError(tr("Пустое название плана", "Empty plan name"))
        seed = DEFAULT_GUI_SEED
        appearance = {}
        expansion = []
        positions = None
        if isinstance(plan, dict):
            positions = plan.get("positions")
            preview_floor = plan.get("preview_floor", 0)
            cameras = plan.get("cameras")
            saved_positions = plan.get("saved_positions")
            facings = plan.get("facings")
            stair_keys = plan.get("stair_keys")
            passages = plan.get("passages")
            room_seeds = plan.get("room_seeds")
            yard_axes = plan.get("yard_axes")
            object_moves = plan.get("object_moves")
            corridors = plan.get("corridors")
            optimized_routes = plan.get("optimized_routes")
            auto_yards = plan.get("auto_yards")
            treasury = plan.get("treasury", True)
            states = plan.get("expansion")
            if isinstance(states, list):
                for state in states:
                    if not isinstance(state, dict):
                        state = {}
                    flags = state.get("monsters", [])
                    expansion.append(FloorExpansion(
                        state.get("expanded") is not False,
                        [flag is True for flag in flags] if isinstance(flags, list) else [],
                    ))
            appearance = {key: plan[key] for key in APPEARANCE_FIELDS if key in plan}
            # В старых планах «Доски» наследовали породу дерева декора.
            if appearance.get("floor_block") == "planks":
                wood = appearance.get("wood", "default")
                appearance["floor_block"] = "oak_planks" if wood == "default" else f"{wood}_planks"
            seed = plan.get("seed", DEFAULT_GUI_SEED)
            plan = plan.get("floors")
        if seed is not None and type(seed) is not int:
            raise ValueError(tr("Неверный сид плана «{0}»", "Invalid seed in plan “{0}”").format(name))
        # В старых сохранённых планах стороны 6, 8 и 10 уменьшаем на один блок.
        if isinstance(plan, list):
            for rows in plan:
                for kind, size, *_ in rows:
                    if kind == "library" and isinstance(size, list):
                        size[:] = [n - 1 if n in (6, 8, 10) else n for n in size]
        plan_count(plan)
        floors = [[_plan_row(row) for row in rows] for rows in plan]
        if positions is not None:
            floors = DesignedPlan(floors, positions, auto_yards, treasury, facings, stair_keys, passages,
                                  saved_positions, room_seeds, object_moves, corridors, yard_axes, optimized_routes)
            if type(preview_floor) is int and 0 <= preview_floor < len(floors):
                floors.preview_floor = preview_floor
            if isinstance(cameras, list) and len(cameras) == len(floors):
                for level, camera in enumerate(cameras):
                    if (isinstance(camera, list) and len(camera) in (2, 5)
                            and all(type(v) in (int, float) and abs(v) < 1e9 for v in camera)
                            and abs(camera[1]) <= math.pi/2 and (len(camera) == 2 or camera[4] >= 0.25)):
                        floors.cameras[level] = tuple(camera)
        plans[name] = SavedRoomPlan(floors, seed, expansion=expansion, **appearance)
    return plans, data.get("selected")


def load_room_plans(path: Path) -> tuple[dict[str, SavedRoomPlan], str | None]:
    plans, selected = _read_room_plans(path)
    return plans, selected if selected in plans else next(iter(plans), None)


def save_room_plans(path: Path, plans: dict[str, SavedRoomPlan], selected: str | None) -> None:
    for plan in plans.values():
        plan_count(plan.floors)
    data = {"plans": {}, "selected": selected}
    for name, plan in plans.items():
        fields = asdict(replace(plan, floors=list(plan.floors)))
        if isinstance(plan.floors, DesignedPlan):
            fields.update(_plan_payload(plan.floors))
            if any(plan.floors.cameras):
                fields["preview_floor"] = plan.floors.preview_floor
                fields["cameras"] = plan.floors.cameras
            if any(plan.floors.saved_positions):
                fields["saved_positions"] = plan.floors.saved_positions
        data["plans"][name] = fields
    _save_config(path, data)


def _free_plan_name(name, plans):
    candidate = name
    number = 2
    while candidate in plans:
        candidate = f"{name} ({number})"
        number += 1
    return candidate


def _single_plan(path):
    try:
        plans, _ = load_room_plans(path)
        if len(plans) != 1:
            raise ValueError(tr("В файле должен быть один план", "Expected one plan per file"))
        name, plan = next(iter(plans.items()))
        if "\0" in name:
            raise ValueError(tr("Неверное название плана", "Invalid plan name"))
        return name.strip(), plan
    except (TypeError, KeyError, IndexError, AttributeError, OverflowError, RecursionError) as error:
        raise ValueError(tr("Неверный формат плана", "Invalid plan format")) from error


def _load_plan_library(path, directory):
    plans, selected = _read_room_plans(path)
    demos = set()
    for source in sorted(directory.glob("*.json")):
        try:
            _, plan = _single_plan(source)
        except (OSError, ValueError) as error:
            print(f"{source}: {error}", file=sys.stderr)
            continue
        name = _free_plan_name(f"★ {source.stem}", plans)
        demos.add(name)
        plans[name] = plan
    return plans, selected if selected in plans else next(iter(plans), None), demos


def _save_plan_library(path, plans, selected, demos):
    save_room_plans(path, {k: v for k, v in plans.items() if k not in demos}, selected)


def _choose_plan_file(Gtk, parent, name=None):
    saving = name is not None
    dialog = Gtk.FileChooserNative.new(
        tr("Экспорт плана", "Export plan") if saving else tr("Импорт плана", "Import plan"), parent,
        Gtk.FileChooserAction.SAVE if saving else Gtk.FileChooserAction.OPEN,
        tr("Сохранить", "Save") if saving else tr("Открыть", "Open"), tr("Отмена", "Cancel"),
    )
    files = Gtk.FileFilter()
    files.set_name("JSON")
    files.add_pattern("*.[jJ][sS][oO][nN]")
    dialog.add_filter(files)
    if saving:
        dialog.set_current_name("".join("_" if c in '<>:"/\\|?*' else c for c in name) + ".json")
    try:
        if dialog.run() != Gtk.ResponseType.ACCEPT or not (filename := dialog.get_filename()):
            return None
    finally:
        dialog.destroy()
    if saving and not filename.lower().endswith(".json"):
        filename += ".json"
    path = Path(filename)
    if saving and path.exists() and not _confirm_action(
        Gtk, parent, tr("Заменить файл?", "Replace file?"), str(path), tr("Заменить", "Replace")
    ):
        return None
    return path


def _save_config(path: Path, data: dict) -> None:
    from tempfile import NamedTemporaryFile

    path.parent.mkdir(parents=True, exist_ok=True)
    file = NamedTemporaryFile(dir=path.parent, delete=False)
    temporary = Path(file.name)
    try:
        with file:
            file.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def _load_gui_settings(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        data = {}
    except (OSError, ValueError) as error:
        print(tr("Не удалось загрузить настройки — {0}", "Could not load settings — {0}").format(error), file=sys.stderr)
        data = {}
    if not isinstance(data, dict):
        data = {}

    def number(key, default, maximum):
        value = data.get(key)
        return value if type(value) is int and 1 <= value <= maximum else default

    def highlights(source):
        kinds = source.get("highlights")
        return [k for k in kinds if isinstance(k, str)] if isinstance(kinds, list) else []

    floors = number("floors", MAZE_DEFAULT_FLOORS, GUI_MAX_FLOORS)
    seed = data.get("seed")
    world = data.get("world")
    preview = data.get("plan_preview")
    if not isinstance(preview, dict):
        preview = {}
    structures = data.get("plan_structures")
    if not isinstance(structures, dict):
        structures = {}
    return {
        "plan_structures": {name: kind for name, kind in structures.items()
                            if isinstance(kind, str) and kind in APPEARANCE_FIELDS["structure"][1]},
        "floors": floors,
        "rooms": max(MAZE_MIN_ROOMS, number("rooms", MAZE_MIN_ROOMS, gui_room_limit(floors))),
        "seed": seed if isinstance(seed, str) and re.fullmatch(r"([+-]?\d+)?", seed)
                else str(DEFAULT_GUI_SEED),
        "world": world if isinstance(world, str) and "\0" not in world else "",
        "highlights": highlights(data),
        "plan_preview": {
            "highlights": highlights(preview),
            **{key: preview[key] for key in ("inside", "lighting", "monsters", "solution")
               if isinstance(preview.get(key), bool)},
        },
        "difficulty": data.get("difficulty") if data.get("difficulty") in tuple(DIFFICULTIES) else "normal",
        "interior": data.get("interior") is not False,
        "fill_under": number("fill_under", int(data.get("fill_under") is True), FILL_TO_GROUND),
        **{key: data.get(key) is True for key in ("manual", "roof_exit", "monsters")},
        **{key: data[key] if isinstance(data.get(key), str) and data[key] in choices
           else next(iter(choices)) for key, (_, choices) in APPEARANCE_FIELDS.items()},
    }


def _fit_window(window, width, height):
    """Ограничиваем начальный размер рабочей областью монитора."""
    display = window.get_display()
    parent = window.get_transient_for()
    monitor = (display.get_monitor_at_window(parent.get_window())
               if parent and parent.get_window() else display.get_primary_monitor())
    monitor = monitor or display.get_monitor(0)
    if monitor:
        area = monitor.get_workarea()
        width = min(width, area.width - 24)
        height = min(height, area.height - 24)
    window.set_default_size(width, height)


@dataclass
class _PlanMonster:
    kind: str
    weapon: str | list[str] = "random"
    armor: str | list[str] = "random"
    trait: str = "auto"

    def armor_parts(self):
        return self.armor.copy() if isinstance(self.armor, list) else [self.armor] * len(ARMOR_SLOTS)

    def set_field(self, slot, value):
        if slot in ARMOR_SLOTS:
            parts = self.armor_parts()
            parts[list(ARMOR_SLOTS).index(slot)] = value
            self.armor = parts[0] if len(set(parts)) == 1 else parts
        elif slot == "attacks":
            self.weapon = list(value) if value and value != "none" else "none"
        else:
            setattr(self, slot, value)

    def adapt(self, room):
        weapons, armors = _gear_options(self.kind, room in MAZE_COURTYARD_TYPES)
        if self.kind in CASTER_ATTACKS and isinstance(self.weapon, list):
            self.weapon = [key for key in self.weapon if key in weapons] or "none"
        elif not isinstance(self.weapon, str) or self.weapon not in weapons:
            self.weapon = next(iter(weapons), "random")
        if not _valid_armor(self.armor, armors):
            self.armor = "random"

    def entry(self):
        if self.trait != "auto":
            return self.kind, 1, self.weapon, self.armor, self.trait
        if (self.weapon, self.armor) == ("random", "random"):
            return self.kind, 1
        return self.kind, 1, self.weapon, self.armor


@dataclass
class _PlanRoom:
    kind: str
    size: RoomSize = None
    monsters: list[_PlanMonster] = field(default_factory=list)
    position: tuple[int, int] | None = None
    saved_position: tuple[tuple[int, int], str | None] | None = None
    facing: str | None = None
    passages: list[int] | None = None
    seed: int | None = None
    object_moves: dict = field(default_factory=dict)
    yard_axis: str | None = None

    def entry(self):
        row = self.kind, self.size, 1
        if not self.monsters or self.kind == "bedroom":
            return row
        return (*row, [monster.entry() for monster in self.monsters])


def _editable_floor(rows):
    rooms = []
    for kind, size, count, *extra in map(_plan_row, rows):
        room = _PlanRoom(kind, size)
        for mob, amount, *gear in extra[0] if extra else ():
            for _ in range(amount):
                monster = _PlanMonster(mob, *gear)
                monster.adapt(kind)
                room.monsters.append(monster)
        rooms.extend(copy.deepcopy(room) for _ in range(count))
    return rooms


def _mob_field_node(node, slot):
    return (*node[:3], "armor", slot) if slot in ARMOR_SLOTS else (*node[:3], slot)


def _mob_fields(room, mob):
    weapons, armor = _gear_options(mob.kind, room.kind in MAZE_COURTYARD_TYPES)
    fields = {}
    if mob.kind in CASTER_ATTACKS:
        attacks = _attack_choices(mob.kind, mob.weapon)
        fields["attacks"] = (tr("Атаки", "Attacks"), weapons, attacks)
    elif weapons:
        fields["weapon"] = (tr("Оружие", "Weapon"), weapons, mob.weapon)
    if armor:
        fields["armor"] = (tr("Броня", "Armor"), armor, mob.armor)
        for (slot, title), value in zip(ARMOR_SLOTS.items(), mob.armor_parts()):
            options = {"random": tr("Случайно", "Random")}
            if slot != "head" or "none" in armor:
                options["none"] = tr("Нет", "None")
            options.update((key, _armor_material_label(key, slot)) for key in ARMOR_LABELS)
            fields[slot] = (title, options, value)
    traits = dict(TRAITS, auto=tr("Авто · ", "Auto · ") + TRAITS[_default_trait(room.kind, mob.kind)])
    fields["trait"] = (tr("Характер", "Trait"), traits, mob.trait)
    return fields


def _yard_offsets(rooms, pinned):
    """Offsets that align opposite courtyard doors with a pinned neighbour."""
    doors = [(r["design_key"], d) for r in rooms if r["type"] in JOINABLE_YARDS
             for d in r["doors"] if d["used"]]
    offsets = defaultdict(list)
    for key, door in doors:
        x, z = door["cell"]
        for target, mate in doors:
            if (key != target and pinned(*target) is not None and door["cell"] != mate["cell"]
                    and door["dir"] == OPPOSITE_DIRECTIONS[mate["dir"]]):
                u, v = mate["cell"]
                offsets[key].append((u-x, v-z))
    return offsets


def _junction_offsets(rooms):
    """Find the far end of each straight run between a room and a junction."""
    onward = {}
    junctions = set()
    for room in rooms:
        if room.get("design_key"):
            continue
        if room["type"] == CORRIDOR_FUNCTION_NAME:
            a, b = room["doors"]
            onward[a["cell"], b["dir"]] = b["cell"]
            onward[b["cell"], a["dir"]] = a["cell"]
        elif room["type"] in (CORRIDOR2_FUNCTION_NAME, CORRIDOR3_FUNCTION_NAME):
            junctions.update((door["cell"], OPPOSITE_DIRECTIONS[door["dir"]])
                             for door in room["doors"] if door["used"])

    offsets = defaultdict(list)
    for room in rooms:
        key = room.get("design_key")
        if not key or room["type"] not in (*MAZE_ROOM_TYPES, *MAZE_COURTYARD_TYPES):
            continue
        for door in room["doors"]:
            if not door["used"] or door.get("extra_cells"):
                continue
            start = end = door["cell"]
            face = door["dir"]
            while (end, face) in onward:
                end = onward[end, face]
            if end != start and (end, face) in junctions:
                offsets[key].append((end[0]-start[0], end[1]-start[1]))
    return offsets


def _editor_trapdoor_route(plans, level, seed, dungeon):
    """A later floor may need a detour to a warehouse on an earlier one."""
    from preview.maze_preview import block_map, check_route, chest_contents

    first_store = next((i for i, rooms in enumerate(plans) if any(r["type"] == "warehouse" for r in rooms)), None)
    if first_store is None or not any(r["type"] == MAZE_YARD5_FUNCTION_NAME
                                      for rooms in plans[first_store+1:] for r in rooms):
        return None

    rise = -FLOOR_HEIGHT if dungeon else FLOOR_HEIGHT
    regions, markers, commands = [], {}, []
    # Use the same per-floor random sequence as the editor. Each staircase
    # appears in two previews but is built only once, from its lower end.
    for i in sorted(range(len(plans)), key=lambda n: -n*rise):
        rooms = [dict(r, y=i*rise, floor_y=i*rise, dungeon=dungeon) for r in plans[i] if r.get("y", 0) == 0]
        for room in rooms:
            regions.append((room["type"], *_vertical_bounds(room), room["footprint"]))
            for door in room["doors"]:
                if door["role"]:
                    x, z = door["cell"]
                    markers[door["role"]] = (x, i*rise + 0.5, z)
        commands.extend(_maze_room_commands(rooms, random.Random(seed)))
    chests = {}
    blocks = block_map(commands, chests=chests)
    info = {}
    path, stops, warning = check_route(blocks, regions, markers, chest_contents(chests), route_info=info)

    def local(points):
        return [(x, y-level*rise, z, *rest) for x, y, z, *rest in points if abs(y-level*rise) < FLOOR_HEIGHT/2]

    return dict(solution=local(path), solution_line=local(info.get("solution_line", ())),
                solution_chests=local(stops), solution_warning=warning)


class _EditorFloor(list):
    def __init__(self, rooms=()):
        super().__init__(rooms)
        self.object_moves = {}
        self.corridors = {}
        self.optimized_route = None

    def __eq__(self, other):
        return (super().__eq__(other) and self.object_moves == getattr(other, "object_moves", {})
                and self.corridors == getattr(other, "corridors", {})
                and self.optimized_route == getattr(other, "optimized_route", None))

    # Yaw and pitch, plus centre X/Z and zoom once the viewport has been sized.
    camera = None


def _editable_plan(plan):
    floors = [_EditorFloor(_editable_floor(rows)) for rows in plan]
    pins = copy.deepcopy(getattr(plan, "positions", [{} for _ in floors]))
    saved = copy.deepcopy(getattr(plan, "saved_positions", [{} for _ in floors]))
    facings = copy.deepcopy(getattr(plan, "facings", [{} for _ in floors]))
    passages = copy.deepcopy(getattr(plan, "passages", [{} for _ in floors]))
    yard_seeds = copy.deepcopy(getattr(plan, "room_seeds", [{} for _ in floors]))
    stair_keys = copy.deepcopy(getattr(plan, "stair_keys", [["stairs"] for _ in floors[1:]]))
    auto_yards = getattr(plan, "auto_yards", None)
    treasury = getattr(plan, "treasury", True)
    for level, rooms in enumerate(floors):
        if isinstance(plan, DesignedPlan):
            rooms.camera = plan.cameras[level]
            rooms.object_moves = copy.deepcopy(plan.object_moves[level])
            rooms.corridors = copy.deepcopy(plan.corridors[level])
            rooms.optimized_route = plan.optimized_routes[level]
        for index, room in enumerate(rooms):
            room.object_moves = rooms.object_moves.pop(str(index), {})
            room.position = pins[level].pop(str(index), None)
            room.saved_position = saved[level].pop(str(index), None)
            room.facing = facings[level].pop(str(index), None)
            room.passages = passages[level].pop(str(index), None)
            room.seed = yard_seeds[level].pop(str(index), None)
            if isinstance(plan, DesignedPlan):
                room.yard_axis = plan.yard_axes[level].get(str(index))
    return floors, pins, saved, facings, passages, yard_seeds, stair_keys, auto_yards, treasury


class _EditHistory:
    """One undo stack per window. Ignore secondary signals while applying a step."""

    def __init__(self, Gtk, window, bar, read, restore, ui=None):
        ui = ui or Bindings()
        self.read = read
        self.restore = restore
        self.back, self.forward = deque(maxlen=100), deque(maxlen=100)
        self.snapshot = self.group = None
        self.paused = False

        def button(icon, label, keys, source, destination):
            widget = button_icon(Gtk.Button(sensitive=False), icon)
            if widget.get_image() is None:
                ui.set(widget, "label", label)
            ui.name(widget, label)
            ui.tooltip(widget, Text(*(f"{name} ({keys})" for name in label.translations)))
            widget.connect("clicked", lambda _: self.step(source, destination))
            bar.add(widget)
            return widget

        self.undo = button("edit-undo", Text("Отменить действие", "Undo"), "Ctrl+Z", self.back, self.forward)
        self.redo = button("edit-redo", Text("Повторить действие", "Redo"), "Ctrl+Shift+Z / Ctrl+Y",
                           self.forward, self.back)
        window.connect("key-press-event", self.shortcut)

    @contextmanager
    def pause(self):
        previous = self.paused
        self.paused = True
        try:
            yield
        finally:
            self.paused = previous

    def reset(self):
        self.back.clear()
        self.forward.clear()
        self.group = self.snapshot = None
        self.record()

    def record(self, group=None, context=None):
        from gi.repository import GLib

        if self.paused:
            return
        state = self.read()
        if state == self.snapshot:
            return
        now = GLib.get_monotonic_time()
        if self.snapshot is not None:
            # Merge consecutive keystrokes or slider changes from one control.
            if self.group and self.group[0] is group and now < self.group[1]:
                if state == self.back[-1][0]:
                    self.back.pop()
                    group = None
            else:
                self.back.append((self.snapshot, context))
            self.forward.clear()
        self.group = (group, now + 750_000) if group is not None else None
        self.snapshot = copy.deepcopy(state)
        self.update_buttons()

    def update_buttons(self):
        self.undo.set_sensitive(bool(self.back))
        self.redo.set_sensitive(bool(self.forward))

    def step(self, source, destination):
        if not source:
            return
        state, context = source.pop()
        with self.pause():
            reverse_context = self.restore(state, context)
        destination.append((self.snapshot, reverse_context))
        self.snapshot = copy.deepcopy(self.read())
        self.group = None
        self.update_buttons()

    def shortcut(self, _, event):
        from gi.repository import Gdk, Gtk

        modifiers = event.state & Gtk.accelerator_get_default_mod_mask()
        ctrl = Gdk.ModifierType.CONTROL_MASK
        shift = Gdk.ModifierType.SHIFT_MASK
        key = Gdk.keyval_to_lower(event.keyval)
        if key in (Gdk.KEY_z, Gdk.KEY_Cyrillic_ya) and modifiers in (ctrl, ctrl | shift):
            button = self.redo if modifiers & shift else self.undo
        elif key in (Gdk.KEY_y, Gdk.KEY_Cyrillic_en) and modifiers == ctrl:
            button = self.redo
        else:
            return False
        if button.get_sensitive():
            button.clicked()
        return True


def _plan_notifications(Gtk, overlay):
    from gi.repository import GLib, Pango

    banner = Gtk.EventBox(halign=Gtk.Align.CENTER, valign=Gtk.Align.END, margin_bottom=16, no_show_all=True)
    content = Gtk.Box()
    banner.add(content)
    content.show()
    style = banner.get_style_context()
    style.add_class(Gtk.STYLE_CLASS_BACKGROUND)
    style.add_class(Gtk.STYLE_CLASS_FRAME)
    icon = Gtk.Image(margin_start=12, pixel_size=24)
    colors = Gtk.CssProvider()
    colors.load_from_data(b"image { color: #ed8500; } image.success { color: #20b358; }")
    icon_style = icon.get_style_context()
    icon_style.add_provider(colors, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
    content.add(icon)
    icon.show()
    label = Gtk.Label(wrap=True, wrap_mode=Pango.WrapMode.WORD_CHAR, max_width_chars=70, margin=12)
    content.add(label)
    label.show()
    overlay.add_overlay(banner)
    timer = None

    def hide():
        nonlocal timer
        timer = None
        banner.hide()
        return GLib.SOURCE_REMOVE

    def cancel(*_):
        nonlocal timer
        if timer is not None:
            GLib.source_remove(timer)
            timer = None

    def notify(message, *, success=False):
        nonlocal timer
        cancel()
        if message:
            if success:
                icon_style.add_class("success")
                icon.set_from_icon_name("emblem-ok-symbolic", Gtk.IconSize.LARGE_TOOLBAR)
            else:
                icon_style.remove_class("success")
                icon.set_from_icon_name("dialog-warning-symbolic", Gtk.IconSize.LARGE_TOOLBAR)
            label.set_text(message)
            banner.show()
            timer = GLib.timeout_add(min(12000, max(4000, len(message)*55)), hide)
        else:
            banner.hide()

    # Capture before the target handler runs so its own message stays visible.
    # Observe the press without claiming it from the clicked control.
    presses = Gtk.GestureMultiPress.new(overlay.get_toplevel())
    presses.set_button(0)
    presses.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
    presses.connect("pressed", lambda *_: notify(""))
    overlay.notification_presses = presses

    def dismiss(*_):
        notify("")
        return True

    banner.connect("button-press-event", dismiss)
    banner.connect("destroy", cancel)
    return notify


def _editor_geometry(result, value, settings, *, previous=None, changed=None):
    color = settings["color"]
    rng = random.Random(value)
    default = rng.choice(BANNER_COLORS)
    color = default if color == "random" else color
    dungeon = settings["structure"] in DUNGEON_STRUCTURES
    if previous is None:
        source = _design_layout(result, value, color, dungeon)
    else:
        source = _design_layout(result, value, color, dungeon, previous=previous, changed=changed)
    plans = source.for_preview()
    _check_move_time()
    _finish_maze_plan(plans, [], rng, color, value, result, _ignore_stage, dungeon=dungeon)
    # A shared shaft has different local heights in the two floor previews.
    for level, rooms in enumerate(plans):
        for i, room in enumerate(rooms):
            if room["type"] == STAIRCASE_FUNCTION_NAME and _design_stair_base(room, dungeon) != level:
                rooms[i] = dict(room, y=-FLOOR_HEIGHT)
            elif room["type"] in _CORRIDOR_NAMES and "design_key" not in room:
                room.update(editor_key=(level, f"auto_corridor:{i}"), anchor=_corridor_center(room))
            elif room["type"] == "living_room" and len(room["doors"]) == 1:
                room["layout_seed"] = value, color
    return plans


def _editor_report(level, plans, value, settings):
    from preview.maze_preview import prepare_preview, preview_data

    rooms = plans[level]
    dungeon = settings["structure"] in DUNGEON_STRUCTURES
    markers = {}
    route = {}
    marker_keys = {}
    for room in rooms:
        room["dungeon"] = dungeon
        if room["type"] == STAIRCASE_FUNCTION_NAME:
            for height, point, _, role in _stair_openings(room):
                if height != 0:
                    continue
                key = _stair_marker_key(room, role)
                markers[key] = point
                marker_keys[key] = room["design_key"]
                # The pathfinder needs a whole block, not the centre of a double door.
                if room.get("stair_number", 1) == 1:
                    x, z = room["doors"][0]["cell"]
                    route["exit" if role == "entrance" else "entrance"] = (x, 0.5, z)
            continue
        for door in room["doors"]:
            role = door["role"]
            if role:
                x, z = door["cell"]
                markers[role] = route[role] = (x, 0.5, z)
                marker_keys[role] = (level, role)
    targets = {}
    commands = _maze_room_commands(rooms, random.Random(value), targets=targets, palace=settings["structure"] == "palace", lava=settings["structure"] == "dark_fortress")
    commands += _monster_commands(rooms, commands, value, "east", interior=True, include_roof=False,
                                  targets=targets, dark_fortress=settings["structure"] == "dark_fortress")
    wall, floor = STRUCTURE_MATERIALS.get(settings["structure"], (settings["wall"], settings["floor_block"]))
    commands += _castle_moss_commands(rooms, value, wall)
    materials = _material_map(wall, floor, settings["wood"], settings["stairs"], structure=settings["structure"])
    lines = _function_text(commands, materials, dungeon=dungeon).splitlines()
    regions = [(r["type"], *_vertical_bounds(r), r["footprint"]) for r in rooms]
    overhead = set()
    if not dungeon and any(r["type"] in MAZE_COURTYARD_TYPES for r in rooms):
        overhead = {cell for floor in plans[level+1:] for r in floor for cell in r["footprint"]}
    _check_move_time()
    report = preview_data(lines, regions, [0] * len(rooms), route, wall, dungeon,
                          overhead=overhead, stage=_check_move_time)
    _check_move_time()
    if route_data := _editor_trapdoor_route(plans, level, value, dungeon):
        report.update(route_data)
    report["markers"] = markers
    report["passages"] = _preview_passages(rooms, level)
    prepare_preview(report, stage=_check_move_time)
    report["object_targets"] = targets
    return report, marker_keys


def _init_optimization(cancel):
    _optimization_cancel.set(cancel)


def _search_routes(plan, original, levels, level, value, settings, updates, seconds):
    def progress(index):
        updates.send((index, monotonic()))

    color = settings["color"]
    if color == "random":
        color = random.Random(value).choice(BANNER_COLORS)
    try:
        result = _optimized_plan(plan, original, levels, value, color,
                                 settings["structure"] in DUNGEON_STRUCTURES, progress, seconds)
        changed = {i for i in levels if result.optimized_routes[i] != plan.optimized_routes[i]}
        if not changed:
            return
        progress(None)
        plans = _editor_geometry(result, value, settings, previous=original, changed=changed)
        _check_move_time()
        prepared = _editor_report(level, plans, value, settings)
        return result.optimized_routes, plans, prepared
    except ValueError as error:
        # Placement errors take additional constructor arguments and cannot
        # be reconstructed from the message alone in the editor process.
        raise ValueError(str(error)) from None


def _plan_columns(Gtk, dialog, plan, title, seed, selectors, notify, preview_settings=None):
    from gi.repository import Gdk, GLib, Pango
    from preview.floor_view import FloorView
    from preview.maze_preview import PreviewPanel

    floors, pins, saved, facings, passages, yard_seeds, stair_keys, auto_yards, treasury = _editable_plan(plan)
    current = (getattr(plan, "preview_floor", 0),)
    layout = []
    shown = shown_floor = None
    floor_report = None
    clipboard = None
    blank_seed = random.getrandbits(64)
    kinds = {key: title.capitalize() for key, title in ROOM_LABELS.items()}
    kinds["treasury"] = tr("Сокровищница", "Treasury")

    def read():
        positions = [dict(p) for p in pins]
        inactive = [dict(p) for p in saved]
        directions = [dict(f) for f in facings]
        openings = [dict(p) for p in passages]
        seeds = [dict(p) for p in yard_seeds]
        axes = [{} for _ in floors]
        moves = [dict(rooms.object_moves) for rooms in floors]
        for level, rooms in enumerate(floors):
            for index, room in enumerate(rooms):
                if room.object_moves:
                    moves[level][str(index)] = room.object_moves.copy()
                if room.position is not None:
                    positions[level][str(index)] = room.position
                elif room.saved_position is not None:
                    inactive[level][str(index)] = room.saved_position
                if room.facing is not None:
                    directions[level][str(index)] = room.facing
                if room.seed is not None:
                    seeds[level][str(index)] = room.seed
                if room.yard_axis:
                    axes[level][str(index)] = room.yard_axis
                if room.passages is not None:
                    openings[level][str(index)] = room.passages.copy()
        return DesignedPlan([[r.entry() for r in rooms] for rooms in floors], positions, auto_yards,
                            treasury, directions, [keys.copy() for keys in stair_keys], openings, inactive, seeds, moves,
                            [copy.deepcopy(rooms.corridors) for rooms in floors], yard_axes=axes,
                            optimized_routes=[rooms.optimized_route for rooms in floors])

    def number():
        value = seed.get_text().strip()
        try:
            return int(value) if value else blank_seed
        except ValueError:
            raise ValueError(tr("Введите целое число или оставьте сид пустым.",
                                "Enter a whole number or leave the seed blank.")) from None

    def run_calculation(action, *args):
        # Only plain plan data goes to the worker. GTK keeps drawing the spinner
        # while the initiating handler waits for the result before committing.
        if not dialog.get_mapped():
            return action(*args)
        from concurrent.futures import ThreadPoolExecutor
        from contextvars import copy_context

        window = dialog.get_window()
        previous = window.get_cursor()
        loop = GLib.MainLoop()
        focus = dialog.get_focus()
        busy.start()
        window.set_cursor(Gdk.Cursor.new_from_name(window.get_display(), "wait"))
        dialog.set_sensitive(False)
        prevent_close = dialog.connect("delete-event", lambda *_: True)
        try:
            view.wait_for_move_frame()
            with ThreadPoolExecutor(max_workers=1) as worker:
                result = worker.submit(copy_context().run, action, *args)
                result.add_done_callback(lambda _: GLib.idle_add(loop.quit, priority=GLib.PRIORITY_DEFAULT))
                loop.run()
                return result.result()
        finally:
            dialog.disconnect(prevent_close)
            dialog.set_sensitive(True)
            window.set_cursor(previous)
            busy.stop()
            if focus is not None:
                focus.grab_focus()

    def geometry(result):
        return run_calculation(_editor_geometry, result, number(), _appearance_values(selectors))

    def anchor_key(node):
        level, key = node[:2]
        if key.startswith("back"):
            return level-1, key.replace("back", "stairs", 1)
        if key == "treasury":
            return level, "exit"
        if key.isdigit() and floors[level][int(key)].kind == "pantry":
            kitchens = [str(i) for i, r in enumerate(floors[level]) if r.kind == "kitchen"]
            index = sum(r.kind == "pantry" for r in floors[level][:int(key)])
            if index < len(kitchens):
                return level, kitchens[index]
        return level, key

    def position(level, key):
        return floors[level][int(key)].position if key.isdigit() else pins[level].get(key)

    def saved_position(level, key):
        return floors[level][int(key)].saved_position if key.isdigit() else saved[level].get(key)

    def remember(level, key, placement):
        if key.isdigit():
            floors[level][int(key)].saved_position = placement
        elif placement is None:
            saved[level].pop(key, None)
        else:
            saved[level][key] = placement

    def set_position(level, key, point):
        if key.isdigit():
            floors[level][int(key)].position = point
        elif point is None:
            pins[level].pop(key, None)
        else:
            pins[level][key] = point

    def facing(level, key):
        return floors[level][int(key)].facing if key.isdigit() else facings[level].get(key)

    def set_facing(level, key, face):
        if key.isdigit():
            floors[level][int(key)].facing = face
        elif face is None:
            facings[level].pop(key, None)
        else:
            facings[level][key] = face

    def floor_offset(index, level):
        direction = -1 if selectors["structure"].get_active_id() in DUNGEON_STRUCTURES else 1
        return (index-level)*direction*FLOOR_HEIGHT

    def shell_bounds(room, offset):
        bottom, top = _vertical_bounds(room)
        if room["type"] in MAZE_COURTYARD_TYPES:
            # The extra layer in the placement bounds is for arches, not the perimeter wall.
            top = room["y"] + 4
        return offset+bottom, offset+top

    def other_shells(plans, level):
        active_stairs = {r["design_key"] for r in plans[level] if r["type"] == STAIRCASE_FUNCTION_NAME}
        for index, rooms in enumerate(plans):
            if index == level:
                continue
            base = floor_offset(index, level)
            for room in rooms:
                # Only the lower copy owns the shaft. Never duplicate a detailed staircase.
                if room["type"] == STAIRCASE_FUNCTION_NAME and (
                        room["y"] < 0 or room["design_key"] in active_stairs):
                    continue
                yield room, base+room.get("y", 0), *shell_bounds(room, base)

    def show_conflict(error, edited):
        if not isinstance(error, _PlacementError) or not layout:
            return
        # Use the last valid model to show the obstacle even after rolling back the edit.
        cells = defaultdict(set)
        if error.cells:
            base = floor_offset(error.level, shown)
            cells[base-2, base+4].update(error.cells)
        for index, rooms in enumerate(layout):
            for room in rooms:
                key = room.get("design_key")
                if key is None:
                    continue
                anchor = (key[0], "exit") if key[1] == "treasury" else key
                if anchor != edited and (key in error.keys or anchor in error.keys):
                    base = floor_offset(index, shown)
                    cells[shell_bounds(room, base)].update(room["footprint"])
        if cells:
            view.flash_conflict(cells)

    def calculate_move(plan, *, level=None):
        return run_calculation(prepare_edit, plan, shown if level is None else level,
                               number(), _appearance_values(selectors))

    def prepare_edit(plan, level, value, settings):
        token = _move_deadline.set(monotonic() + MOVE_TIMEOUT_SECONDS)
        try:
            plans = _editor_geometry(plan, value, settings)
            _check_move_time()
            prepared = _editor_report(level, plans, value, settings)
            _check_move_time()
            return plans, prepared
        finally:
            _move_deadline.reset(token)

    def cancel_slow_edit(level=None):
        notify(tr("Пересчёт этажа {0} занял больше {1} с. Изменение отменено. План остался прежним. "
                  "Попробуйте другой размер или освободите место у проходов.",
                  "Recalculating floor {0} took more than {1} seconds. Change cancelled. The plan is unchanged. "
                  "Try another size or clear space near the openings.").format(
                      (shown if level is None else level)+1, MOVE_TIMEOUT_SECONDS))

    def cancel_slow_move(key, point):
        view.cancel_drag(key)
        title = tr("Этаж {0}", "Floor {0}").format(shown+1)
        if layout:
            room = next((r for r in layout[shown] if r.get("design_key") == key), None)
            if room:
                title += " — " + _placement_name(room)
        if point is not None:
            title += " (X={0}, Z={1})".format(*point)
        notify(tr("{0}. Редактор не успел пересчитать план за {1} с. "
                  "Изменение отменено. Прежнее положение и поворот сохранены. "
                  "Попробуйте меньший сдвиг или освободите место у дверей.",
                  "{0}. The editor could not recalculate the plan within {1} seconds. "
                  "Change cancelled. The previous position and orientation were kept. "
                  "Try a shorter move or clear space near the doors.").format(title, MOVE_TIMEOUT_SECONDS))

    def is_corridor(key):
        return key and len(key) == 2 and key[1].startswith(("corridor:", "auto_corridor:"))

    def corridor_spec(key):
        level, name = key
        if name in floors[level].corridors:
            return copy.deepcopy({"side": "right", "sides": [], **floors[level].corridors[name]})
        return _corridor_spec(next(r for r in layout[level] if r.get("editor_key") == key))

    def edit_corridor(key, spec, *, adding=False):
        nonlocal layout
        level, name = key
        old = floors[level].corridors
        if name not in old:
            number = 1
            while f"corridor:{number}" in old:
                number += 1
            name = f"corridor:{number}"
        updated = dict(old)
        if spec is None:
            updated.pop(name)
        else:
            updated[name] = spec
        try:
            plan = read()
            plan.corridors[level] = updated
            plans, prepared = calculate_move(plan)
        except _MoveTimeout:
            view.cancel_drag(key)
            section = spec or old[name]
            notify(tr("Этаж {0}. {1} (X={2}, Z={3}). Расчёт занял больше {4} с. "
                      "Изменение отменено. План, проходы и состояние замка сохранены. "
                      "Попробуйте освободить место у проходов или отпустить соседнюю секцию.",
                      "Floor {0}. {1} (X={2}, Z={3}). Routing took more than {4} seconds. "
                      "Change cancelled. The plan, openings and lock state are unchanged. "
                      "Try clearing space near the openings or unlocking an adjacent section.").format(
                          level+1, _CORRIDOR_NAMES[section["type"]], *section["position"], MOVE_TIMEOUT_SECONDS))
            return False
        except ValueError as error:
            if spec is None and not layout:
                # An invalid plan can require releasing more than one section.
                floors[level].corridors = updated
                rebuild((level,), calculate=False)
                notify(tr("Коридор отпущен. {0}", "Corridor released. {0}").format(error))
                return True
            show_conflict(error, key)
            notify(tr("Коридор не изменён. {0}", "Corridor unchanged. {0}").format(error))
            return False
        floors[level].corridors = updated
        layout = plans
        target = (level, name) if spec else (level,)
        rebuild(target, calculate=False, fit=adding, prepared=prepared)
        return True

    def toggle_corridor(key):
        if key[1].startswith("corridor:"):
            edit_corridor(key, None)
        else:
            edit_corridor(key, dict(corridor_spec(key), automatic=True))

    def change_corridor(key, **changes):
        spec = corridor_spec(key)
        spec.pop("automatic", None)
        spec.update(changes)
        return edit_corridor(key, spec)

    def add_corridor(kind):
        level = current[0]
        if not layout:
            notify(tr("Сначала исправьте ошибки плана.", "Fix the plan errors first."))
            return
        length = 3 if kind == CORRIDOR2_FUNCTION_NAME else 6 if kind in (
            CORRIDOR4_FUNCTION_NAME, CORRIDOR5_FUNCTION_NAME) else 7
        width = 5 if kind == CORRIDOR4_FUNCTION_NAME else 3
        shape = _room_geometry(kind, "east", (0, 0), length, width, "right", turn_side="right")
        for i, door in enumerate(shape["doors"]):
            door["used"] = i < 2 or kind in (CORRIDOR3_FUNCTION_NAME, CORRIDOR4_FUNCTION_NAME)
        spec = _corridor_spec(shape)
        # Start outside the current floor. Leave room for a bend at either end.
        x, z, u, v = _maze_bounds(layout[level])
        spec["position"] = [(x+u)//2, v+12]
        edit_corridor((level, "new"), spec, adding=True)

    def resize_corridor(key, size, cells=None):
        spec = corridor_spec(key)
        if cells is not None:
            spec["position"] = list(_corridor_center({"footprint": cells}))
        spec["size"] = list(size)
        if "positions" in spec:
            spec["positions"] = [min(n, size[i//2]-1) for i, n in enumerate(spec["positions"])]
        if spec["type"] == CORRIDOR3_FUNCTION_NAME:
            for entry in spec["sides"]:
                entry[1] = min(entry[1], size[1]-1)
        spec.pop("automatic", None)
        edit_corridor(key, spec)

    def move(key, point, *, face=None):
        nonlocal layout
        if is_corridor(key):
            change_corridor(key, position=list(point))
            return
        old = position(*key)
        old_face = facing(*key)
        previous = saved_position(*key)
        if point is None and old is not None:
            remember(*key, (old, old_face))
        set_position(*key, point)
        if face or (key[1] in ("entrance", "exit") and point is None):
            set_facing(*key, face)
        try:
            with view.preview_move(key, point if face is None else None):
                layout, prepared = calculate_move(read())
        except _MoveTimeout:
            set_position(*key, old)
            set_facing(*key, old_face)
            remember(*key, previous)
            cancel_slow_move(key, point)
            return
        except ValueError as error:
            if point is not None:
                set_position(*key, old)
                set_facing(*key, old_face)
                view.cancel_drag(key)
            else:
                layout = []
                rebuild(current, calculate=False)
            show_conflict(error, key)
            notify(str(error))
            return
        if point is not None:
            remember(*key, None)
        rebuild(current, calculate=False, fit=False, prepared=prepared)

    def choose_position(node, manual):
        key = anchor_key(node)
        if manual == (position(*key) is not None):
            return
        if not manual:
            move(key, None)
        elif previous := saved_position(*key):
            point, face = previous
            move(key, tuple(point), face=face)
        elif key in view.anchors:
            move(key, view.anchors[key])

    def rotate(steps):
        if is_corridor(view.active):
            key = view.active
            change_corridor(key, face=_rotate_direction(corridor_spec(key)["face"], steps))
            return
        key = anchor_key(current)
        room_key = (key[0], "treasury") if key[1] == "exit" and treasury else key
        room = next(r for r in layout[shown] if r.get("design_key") == room_key)
        x, z = view.anchors[key]
        if key[1] in ("entrance", "exit"):
            # Portal pins track the doorway, which turns around the centre of the structure.
            x0, z0, x1, z1 = _maze_bounds([room])
            cx, cz = (x0+x1)//2, (z0+z1)//2
            dx, dz = _rotate_cell((x-cx, z-cz), steps)
            x, z = cx+dx, cz+dz
        move(key, (x, z), face=_rotate_direction(room["face"], steps))

    def select_model(key):
        if key is None:
            if current == (shown,):
                selected(selection)
            else:
                reveal((shown,))
            return
        if len(key) == 3:
            if key in paths:
                reveal(key)
            return
        owner, item = key
        if item.startswith("auto_corridor:"):
            reveal((owner,))
            remove.set_sensitive(False)
            duplicate.set_sensitive(False)
            show_corridor(key)
            view.set_active(key, resizable=True)
            return
        if item.startswith("stairs") and current[0] != owner:
            display = current[0], item.replace("stairs", "back", 1)
        else:
            display = key
        if display in paths:
            reveal(display)

    def preview_join(key, point):
        # Keep the original anchors and camera for the entire drag. Only swap
        # the displayed geometry when entering or leaving a snap target.
        report = floor_report
        plans = layout
        if point is not None:
            plan = read()
            plan.positions[key[0]][key[1]] = point
            try:
                with view.preview_move(key, point):
                    plans, (report, _) = calculate_move(plan)
            except _MoveTimeout:
                cancel_slow_move(key, point)
                return False
            except ValueError:
                return False
        view.set_other_floors(other_shells(plans, shown))
        panel_3d.set_model(report, keep_camera=True)
        return True

    pane = Gtk.Paned(orientation=Gtk.Orientation.HORIZONTAL, vexpand=True, wide_handle=True)
    left = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6, margin_end=6)
    right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6, margin_start=6)
    pane.pack1(left, False, False)
    pane.pack2(right, True, False)
    pane.set_position(390)
    bar = Gtk.Box(spacing=4)
    left.add(bar)
    store = Gtk.TreeStore(str, object, str, str, bool, object, bool)
    tree = Gtk.TreeView(model=store, headers_visible=False, enable_tree_lines=True)
    tree.get_accessible().set_name(tr("Состав плана", "Plan contents"))
    column = Gtk.TreeViewColumn()

    def position_icon(_, cell, model, row, manual):
        state = model[row][5]
        cell.set_visible(state is not None)
        cell.set_sensitive(state == manual)

    position_cells = {}
    for manual, icon in ((False, "media-playlist-shuffle-symbolic"), (True, "find-location-symbolic")):
        cell = Gtk.CellRendererPixbuf(icon_name=icon, xpad=5)
        column.pack_start(cell, False)
        column.set_cell_data_func(cell, position_icon, manual)
        position_cells[manual] = cell

    name_cell = Gtk.CellRendererText(ypad=5, ellipsize=Pango.EllipsizeMode.END)
    column.pack_start(name_cell, True)
    column.add_attribute(name_cell, "text", 0)
    menu_arrow = Gtk.CellRendererText(text="▾", ypad=5, xpad=4)
    column.pack_end(menu_arrow, False)
    column.set_attributes(menu_arrow, visible=4, sensitive=6)
    value_cell = Gtk.CellRendererText(ypad=5, xpad=4, xalign=1)
    column.pack_end(value_cell, False)
    # Keep sizes and arrows aligned when the position icons are hidden.
    column.get_area().cell_set_property(value_cell, "align", True)
    column.set_attributes(value_cell, text=2, visible=4)
    tree.append_column(column)
    tree.set_tooltip_column(3)
    scroll = Gtk.ScrolledWindow(vexpand=True, min_content_width=320, shadow_type=Gtk.ShadowType.IN)
    scroll.add(tree)
    left.add(scroll)
    details = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
    left.add(details)
    area = Gtk.DrawingArea(hexpand=True, vexpand=True)
    view = FloorView(area, select_model, move, _monster_tooltip, preview_join)
    panel_3d = PreviewPanel(right, view, single_floor=True, **(preview_settings or {}))
    panel_3d.overlay.set_size_request(320, 220)
    busy = Gtk.Spinner(valign=Gtk.Align.CENTER)
    busy.set_size_request(24, 24)
    busy.get_accessible().set_name(tr("Пересчёт плана", "Recalculating plan"))
    bar.pack_end(busy, False, False, 0)

    def tool_button(title, icon, action=None, *, parent=bar):
        widget = button_icon(Gtk.MenuButton() if action is None else Gtk.Button(), icon)
        if widget.get_image() is None:
            widget.set_label(title)
        widget.set_tooltip_text(title)
        widget.get_accessible().set_name(title)
        if action is not None:
            widget.connect("clicked", lambda _: action())
        parent.add(widget)
        return widget

    view.toggle_corridor = toggle_corridor

    def edit(action):
        nonlocal clipboard, auto_yards, treasury
        if action == "remove" and is_corridor(current):
            edit_corridor(current, None)
            return
        level = current[0]
        portals = [(data, data[0].get("entrance"), data[-1].get("exit")) for data in (pins, facings, saved)]
        rooms = floors[level]
        room = rooms[int(current[1])] if len(current) > 1 and current[1].isdigit() else None
        if action == "remove" and len(current) == 2:
            siblings = [node for node in paths if len(node) == 2 and node[0] == level
                        and (node[1].isdigit() or node[1].startswith("yard:"))]
            if current in siblings:
                index = siblings.index(current)
                target = (siblings[index+1] if index+1 < len(siblings)
                          else siblings[index-1] if index else (level,))
        if action == "floor":
            stair_keys.append(["stairs"])
            floors.append(_EditorFloor())
            pins.append({})
            saved.append({})
            facings.append({})
            passages.append({})
            yard_seeds.append({})
            target = (len(floors)-1,)
        elif action == "stairs":
            keys = stair_keys[level]
            number = 2
            while f"stairs:{number}" in keys:
                number += 1
            keys.append(f"stairs:{number}")
            target = level, keys[-1]
        elif action == "paste" or len(current) >= 4:
            mob = room.monsters[current[2]]
            fields = _mob_fields(room, mob)
            if action == "copy":
                clipboard = (current[-1], fields[current[-1]][2])
                selected(selection)
                return
            slot, value = clipboard if action == "paste" else (current[-1], "none")
            mob.set_field(slot, value)
            target = _mob_field_node(current, slot)
        elif len(current) == 1:
            if action == "copy":
                duplicate = copy.deepcopy(rooms)
                duplicate.camera = None
                duplicate.corridors = {}
                duplicate.optimized_route = None
                for entry in duplicate:
                    entry.position = None
                    entry.saved_position = None
                floors.insert(level+1, duplicate)
                pins.insert(level+1, {})
                saved.insert(level+1, {})
                facings.insert(level+1, {})
                passages.insert(level+1, {})
                yard_seeds.insert(level+1, {})
                stair_keys.insert(level+1, ["stairs"])
                target = (level+1,)
            else:
                if level == len(floors)-1:
                    for key in stair_keys.pop():
                        pins[level-1].pop(key, None)
                        saved[level-1].pop(key, None)
                        facings[level-1].pop(key, None)
                else:
                    stair_keys.pop(level)
                floors.pop(level)
                pins.pop(level)
                saved.pop(level)
                facings.pop(level)
                passages.pop(level)
                yard_seeds.pop(level)
                target = (min(level, len(floors)-1),)
        elif current[1].startswith(("stairs", "back")):
            owner, key = anchor_key(current)
            keys = stair_keys[owner]
            index = keys.index(key)
            keys.remove(key)
            pins[owner].pop(key, None)
            saved[owner].pop(key, None)
            facings[owner].pop(key, None)
            remaining = keys[min(index, len(keys)-1)]
            target = level, remaining if level == owner else remaining.replace("stairs", "back", 1)
        elif current[1] == "treasury":
            treasury = False
            facings[-1].pop("exit", None)
            target = (level,)
        elif len(current) == 2 and current[1].startswith("yard:"):
            key = current[1]
            count = sum(r.kind not in MAZE_COURTYARD_TYPES for floor in floors for r in floor)
            remaining = _auto_yard_keys(count) if auto_yards is None else auto_yards
            auto_yards = [k for k in remaining if k != key]
            for floor_pins in pins + facings + passages + saved + yard_seeds:
                floor_pins.pop(key, None)
        elif len(current) == 2:
            index = int(current[1])
            if action == "copy":
                duplicate = copy.deepcopy(room)
                duplicate.position = None
                duplicate.saved_position = None
                rooms.insert(index+1, duplicate)
                target = level, str(index+1)
            else:
                rooms.pop(index)
                if index < len(rooms):
                    target = current  # The following room now owns this index.
        else:
            index = current[2]
            previous, room.object_moves = room.object_moves, {}
            for key, point in previous.items():
                if ":mob:" not in key:
                    room.object_moves[key] = point
                    continue
                kind, _, row, mob_kind, n = key.split(":")
                if int(row) == index and action != "copy":
                    continue
                if int(row) > index:
                    new_row = int(row) + (1 if action == "copy" else -1)
                    key = f"{kind}:mob:{new_row}:{mob_kind}:{n}"
                room.object_moves[key] = point
            if action == "copy":
                room.monsters.insert(index+1, copy.deepcopy(room.monsters[index]))
                target = *current[:2], index+1
            else:
                room.monsters.pop(index)
                target = current[:2]
        if action == "floor" or len(current) == 1:
            for data, entrance, exit_point in portals:
                for entries in data:
                    entries.pop("entrance", None)
                    entries.pop("exit", None)
                if entrance is not None:
                    data[0]["entrance"] = entrance
                if exit_point is not None:
                    data[-1]["exit"] = exit_point
        rebuild(target, fit=action == "floor" or len(current) < 3)

    def optimize_corridors(all_floors=False):
        from multiprocessing import get_context

        if busy.props.active or pending or not layout:
            return
        try:
            plan, value, settings = read(), number(), _appearance_values(selectors)
        except ValueError as error:
            notify(str(error))
            return

        # The main button always uses the visible floor, even after an all-floor run.
        level = shown
        levels = tuple(range(len(floors))) if all_floors else (level,)
        seconds = OPTIMIZE_FLOOR_SECONDS
        # A CPU-bound thread can starve Cairo while GTK repaints the plan.
        # Spawn a clean interpreter without inheriting GTK or its display.
        context = get_context("spawn")
        try:
            cancel = context.Event()
            updates, sender = context.Pipe(duplex=False)
            worker = ProcessPoolExecutor(max_workers=1, mp_context=context,
                                         initializer=_init_optimization, initargs=(cancel,))
            try:
                job = worker.submit(_search_routes, plan, layout.source, levels, level, value, settings,
                                    sender, seconds)
            finally:
                worker.shutdown(wait=False)
        except (OSError, RuntimeError) as error:
            notify(tr("Не удалось запустить оптимизацию. ", "Could not start optimization. ") + str(error))
            return
        status = level, None

        def stop(*_):
            cancel.set()
            stop_button.set_sensitive(False)
            return True

        def update():
            nonlocal status
            while updates.poll():
                status = updates.recv()
            index, started = status
            if cancel.is_set():
                meter.set_text(tr("Остановка…", "Stopping…"))
                meter.pulse()
            elif started is None:
                meter.set_text(tr("Подготовка плана…", "Preparing plan…"))
                meter.pulse()
            elif index is None:
                meter.set_text(tr("Обновление плана…", "Updating plan…"))
                meter.pulse()
            else:
                elapsed = min(monotonic()-started, seconds)
                position = levels.index(index)
                if all_floors:
                    label.set_text(tr("Все этажи · этаж {0} из {1}", "All floors · floor {0} of {1}")
                                   .format(index+1, len(levels)))
                meter.set_text(tr("Время поиска {0} из {1} с", "Search time {0} of {1} s")
                               .format(int(elapsed), seconds))
                meter.set_fraction((position + elapsed/seconds)/len(levels))

        progress_window = Gtk.Dialog(title=tr("Оптимизация коридоров", "Optimizing corridors"),
                                     transient_for=dialog, modal=True, destroy_with_parent=True,
                                     resizable=False)
        stop_button = progress_window.add_button(tr("Отмена", "Cancel"), Gtk.ResponseType.CANCEL)
        progress_window.connect("response", stop)
        progress_window.connect("delete-event", stop)
        content = progress_window.get_content_area()
        content.set_border_width(16)
        content.set_spacing(10)
        scope = (tr("Все этажи", "All floors") if all_floors else tr("Этаж {0}", "Floor {0}").format(level+1))
        label = Gtk.Label(label=scope, xalign=0)
        meter = Gtk.ProgressBar(width_request=380, show_text=True)
        content.add(label)
        content.add(meter)
        update()
        notify("")
        busy.start()
        focus = dialog.get_focus()
        dialog.set_sensitive(False)
        prevent_close = dialog.connect("delete-event", stop)
        if dialog.get_mapped():
            progress_window.show_all()
            progress_window.present()

        def dispose():
            updates.close()
            sender.close()
            dialog.disconnect(prevent_close)
            progress_window.destroy()
            dialog.set_sensitive(True)
            busy.stop()
            if focus is not None:
                focus.grab_focus()

        def on_destroy(_):
            cancel.set()
            GLib.source_remove(timer)
            dispose()

        def poll():
            if not job.done():
                update()
                return GLib.SOURCE_CONTINUE
            pane.disconnect(destroy_handler)
            dispose()
            try:
                outcome = job.result()
                if cancel.is_set():
                    raise _OptimizationCancelled
            except _OptimizationCancelled:
                notify(tr("Оптимизация отменена. План остался прежним.",
                          "Optimization cancelled. The plan is unchanged."))
            except (ValueError, OSError, RuntimeError) as error:
                notify(str(error))
            else:
                apply_optimization(outcome, levels, value)
            return GLib.SOURCE_REMOVE

        destroy_handler = pane.connect("destroy", on_destroy)
        timer = GLib.timeout_add(80, poll)

    def apply_optimization(outcome, levels, value):
        nonlocal layout
        if outcome is None:
            notify(tr("Поиск завершён. Среди проверенных вариантов нет улучшений. План остался прежним.",
                      "Search complete. No better routes found among the options checked. The plan is unchanged."), success=True)
            return

        def totals(plans):
            return _corridor_score([r for i in levels for r in plans[i] if r["type"] in _CORRIDOR_NAMES])

        before = totals(layout)
        routes, layout, prepared = outcome
        after = totals(layout)
        for i in levels:
            floors[i].optimized_route = routes[i]
        if not seed.get_text().strip():
            # Make this particular automatic layout reproducible on reopen and build.
            with history.pause():
                seed.set_text(str(value))
        rebuild(current, calculate=False, fit=False, prepared=prepared)
        change = f" ({(after[0]-before[0])/before[0]:+.0%})" if before[0] and before[0] != after[0] else ""
        notify(tr("Коридоры оптимизированы. Длина {0} → {1} бл.{2} · Повороты {3} → {4} · Секции {5} → {6}",
                  "Corridors optimized. Length {0} → {1} blocks{2} · Turns {3} → {4} · Sections {5} → {6}")
               .format(before[0], after[0], change, before[1], after[1], before[3], after[3]), success=True)

    def add_menu(title, icon, groups, add, *, parent=bar):
        widget = tool_button(title, icon, parent=parent)
        popup = Gtk.Popover.new(widget)
        widget.set_popover(popup)
        choices = Gtk.Box(spacing=8, border_width=8)
        popup.add(choices)
        items = {}

        def choose(_, kind):
            popup.popdown()
            add(kind)

        for index, (heading, options) in enumerate(groups):
            if index:
                choices.add(Gtk.Separator(orientation=Gtk.Orientation.VERTICAL))
            column = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
            choices.add(column)
            if heading:
                column.add(Gtk.Label(label=f"<b>{heading}</b>", use_markup=True, xalign=0,
                                     margin_start=10, margin_bottom=4))
            for kind, name in sorted(options.items(), key=lambda pair: pair[1].casefold()):
                choice = Gtk.Button(label=name, relief=Gtk.ReliefStyle.NONE)
                choice.get_child().set_xalign(0)
                choice.connect("clicked", choose, kind)
                column.add(choice)
                items[kind] = choice
        choices.show_all()
        return widget, items

    def add_room(kind):
        nonlocal layout, auto_yards
        if kind in _CORRIDOR_NAMES:
            add_corridor(kind)
            return
        level = current[0]
        if kind == "treasury":
            restore_treasury()
            return
        previous_yards = auto_yards
        floors[level].append(_PlanRoom(kind))
        if has_manual_yards():
            auto_yards = []
        display = len(floors)-1 if kind == MINOTAUR_YARD else level
        try:
            layout, prepared = calculate_move(read(), level=display)
        except _MoveTimeout:
            floors[level].pop()
            auto_yards = previous_yards
            cancel_slow_edit(display)
            return
        except ValueError as error:
            # Incomplete plans remain editable, just as in a regular rebuild.
            layout, prepared = [], None
            notify(str(error))
        rebuild((level, str(len(floors[level])-1)), calculate=False, prepared=prepared)

    def add_monster(kind):
        level, key = current[:2]
        room = floors[level][int(key)]
        mob = _PlanMonster(kind)
        mob.adapt(room.kind)
        room.monsters.append(mob)
        rebuild((level, key, len(room.monsters)-1), fit=False)

    def plan_icon(name, fallback):
        return name if Gtk.IconTheme.get_default().lookup_icon(name + "-symbolic", 16, 0) else fallback

    floor_icon = plan_icon("org.remmina.Remmina-duplicate", "list-add")
    room_icon = plan_icon("org.remmina.Remmina-fit-window", "window-new")
    stairs_icon = plan_icon("org.remmina.Remmina-dynres", "go-up")
    add_floor = tool_button(tr("Добавить этаж", "Add floor"), floor_icon, lambda: edit("floor"))
    _, room_choices = add_menu(tr("Добавить комнату", "Add room"), room_icon, (
        (tr("Комнаты", "Rooms"), {k: v for k, v in kinds.items() if k not in MAZE_COURTYARD_TYPES}),
        (tr("Дворы", "Courtyards"), {k: v for k, v in kinds.items() if k in MAZE_COURTYARD_TYPES}),
        (tr("Коридоры", "Corridors"), {k: v for k, v in _CORRIDOR_NAMES.items() if k not in MAZE_BRIDGE_TYPES}),
        (tr("Мосты", "Bridges"), {k: _CORRIDOR_NAMES[k] for k in MAZE_BRIDGE_TYPES}),
    ), add_room)
    add_stairs = tool_button(tr("Добавить лестницу", "Add stairs"), stairs_icon, lambda: edit("stairs"))
    add_mob, _ = add_menu(tr("Добавить монстра", "Add mob"), "face-devilish", [(None, MONSTER_LABELS)], add_monster)
    bar.add(Gtk.Separator(orientation=Gtk.Orientation.VERTICAL))
    duplicate = tool_button(tr("Скопировать", "Copy"), "edit-copy", lambda: edit("copy"))
    paste = tool_button(tr("Вставить", "Paste"), "edit-paste", lambda: edit("paste"))
    remove = tool_button(tr("Удалить", "Delete"), "edit-delete", lambda: edit("remove"))
    bar.add(Gtk.Separator(orientation=Gtk.Orientation.VERTICAL))

    def size_label(size):
        return " × ".join(map(str, size)) if size else tr("Случайный", "Random")

    def resize_axis(room, placed):
        if room.kind not in (COURTYARD_FUNCTION_NAME, COURTYARD2_FUNCTION_NAME):
            return None
        if placed is None or placed["width"] == placed["length"]:
            return room.yard_axis
        return "width" if placed["width"] > placed["length"] else "length"

    def resize_shapes():
        level, key = view.active
        if is_corridor(view.active):
            spec = corridor_spec(view.active)
            for size in _corridor_sizes(spec["type"]):
                # The outline of a bend depends on both arms. Keep its width
                # when dragging since all widths would have the same handles.
                if spec["type"] == CORRIDOR5_FUNCTION_NAME and size[0] != spec["size"][0]:
                    continue
                shape = _room_geometry(spec["type"], spec["face"], (0, 0), size[1], size[0],
                                       spec["side"], turn_side=spec["side"],
                                       second_length=size[2] if len(size) == 3 else None)
                yield size, shape["footprint"]
            return
        placed = next(r for r in layout[shown] if r.get("design_key") == view.active)
        kind = placed["type"]
        actual = placed["width"], placed["length"]
        if kind in MAZE_COURTYARD_TYPES:
            actual = tuple(sorted(actual))
        yield actual, placed["footprint"]
        try:
            value = number()
        except ValueError as error:
            notify(str(error))
            return
        room = floors[level][int(key)]
        axis = resize_axis(room, placed)
        for size in ROOM_SIZES[kind]:
            if size == actual:
                continue
            # Reproduce the seeded orientation and handedness of asymmetric courtyards.
            rng = random.Random(f"{value}:{level}:{key}:{kind}")
            _, length, width, side = _design_dimensions(kind, size, rng, room.seed, axis)
            shape = _room_geometry(kind, placed["face"], (0, 0), length, width, side)
            yield size, shape["footprint"]

    def change_size(node, size, cells=None, *, fit=False):
        nonlocal layout
        room = floors[node[0]][int(node[1])]
        if room.size == size:
            return
        previous = room.size, room.position, room.yard_axis
        placed = next((r for r in layout[shown] if r.get("design_key") == node), None) if layout else None
        room.yard_axis = resize_axis(room, placed) if size else None
        room.size = size
        if cells is not None:
            x0, z0, x1, z1 = _maze_bounds([{"footprint": cells}])
            room.position = (x0+x1)//2, (z0+z1)//2
        try:
            layout, prepared = calculate_move(read())
        except _MoveTimeout:
            room.size, room.position, room.yard_axis = previous
            cancel_slow_edit()
            return
        except ValueError as error:
            room.size, room.position, room.yard_axis = previous
            show_conflict(error, node)
            notify(tr("Размер не изменён. {0}", "Size unchanged. {0}").format(error))
            return
        if cells is not None:
            room.saved_position = None
        rebuild(node, calculate=False, fit=fit, prepared=prepared)

    def open_choices(tree, path, column, button=None):
        if path is not None and not store[path][6]:
            return False
        node = store[path][1] if path is not None else view.active
        room = None if is_corridor(node) else floors[node[0]][int(node[1])]
        if is_corridor(node):
            spec = corridor_spec(node)
            options = {size: size_label(size) for size in _corridor_sizes(spec["type"])}
            value = tuple(spec["size"])

            def choose(_, size):
                if size != value:
                    resize_corridor(node, size)
        elif len(node) >= 4:
            mob = room.monsters[node[2]]
            slot = node[-1]
            _, options, value = _mob_fields(room, mob)[slot]

            def choose(_, key):
                if key != value:
                    mob.set_field(slot, key)
                    rebuild(node, fit=False)
        else:
            options = {size: size_label(size) for size in [None, *ROOM_SIZES[room.kind]]}
            value = room.size

            def choose(_, size):
                change_size(node, size, fit=button is None)

        if button is None:
            tree.set_cursor(path)
        menu = Gtk.Menu()
        menu.attach_to_widget(button or tree)
        menu.connect("selection-done", lambda widget: widget.destroy())
        bend = is_corridor(node) and spec["type"] == CORRIDOR5_FUNCTION_NAME
        groups = {}
        for key, label in options.items():
            parent = menu
            if bend:
                width, first = key[:2]
                second = key[2] if len(key) == 3 else first
                for group, title in ((width, tr("Ширина", "Width") + f" · {width}"),
                                     ((width, first), tr("До поворота", "Before turn") + f" · {first}")):
                    if group not in groups:
                        item = Gtk.MenuItem(label=title)
                        groups[group] = Gtk.Menu()
                        item.set_submenu(groups[group])
                        parent.append(item)
                    parent = groups[group]
                label = tr("После поворота", "After turn") + f" · {second}"
            item = Gtk.CheckMenuItem(label=label, draw_as_radio=True, active=key == value)
            item.connect("activate", choose, key)
            parent.append(item)
        menu.show_all()
        if button is None:
            menu.popup_at_rect(tree.get_bin_window(), tree.get_cell_area(path, column),
                               Gdk.Gravity.SOUTH_EAST, Gdk.Gravity.NORTH_EAST, Gtk.get_current_event())
        else:
            menu.popup_at_widget(button, Gdk.Gravity.SOUTH, Gdk.Gravity.NORTH, Gtk.get_current_event())
        return True

    def resize_room(button):
        open_choices(tree, paths.get(view.active) if is_corridor(view.active) else paths[current[:2]], column, button)

    def apply_resize(size, cells):
        if is_corridor(view.active):
            resize_corridor(view.active, size, cells)
        else:
            change_size(view.active, size, cells)

    def randomize_room(_):
        nonlocal layout
        level, key = current[:2]
        result = read()
        value = random.getrandbits(64)
        result.room_seeds[level][key] = value
        try:
            layout, prepared = calculate_move(result)
        except _MoveTimeout:
            cancel_slow_edit()
            return
        except ValueError as error:
            show_conflict(error, anchor_key(current))
            notify(tr("Сид комнаты не изменён. {0}", "Room seed unchanged. {0}").format(error))
            return
        if key.isdigit():
            floors[level][int(key)].seed = value
        else:
            yard_seeds[level][key] = value
        rebuild(current, calculate=False, fit=False, prepared=prepared)

    view.add_room_controls(panel_3d.overlay, rotate, resize_room, resize_shapes, apply_resize, randomize_room)

    def click_item(tree, event):
        if event.button != 1 or event.type not in (Gdk.EventType.BUTTON_PRESS, Gdk.EventType.DOUBLE_BUTTON_PRESS):
            return False
        hit = tree.get_path_at_pos(int(event.x), int(event.y))
        if not hit:
            return False
        path, column, _, _ = hit
        room_row = store[path][5] is not None
        if not room_row and not store[path][6]:
            return False
        if room_row and event.type == Gdk.EventType.DOUBLE_BUTTON_PRESS:
            view.center_room(anchor_key(store[path][1]))
            return True
        column.cell_set_cell_data(store, store.get_iter(path), False, False)
        area = tree.get_cell_area(path, column)
        if room_row:
            x = area.x
            for manual, cell in position_cells.items():
                width = cell.get_preferred_width(tree).natural_size
                if x <= event.x < x + width:
                    tree.set_cursor(path)
                    choose_position(store[path][1], manual)
                    return True
                x += width
        if not store[path][6]:
            return False
        width = sum(cell.get_preferred_width(tree).natural_size for cell in (value_cell, menu_arrow))
        return event.x >= area.x + area.width - width and open_choices(tree, path, column)

    tree.connect("button-press-event", click_item)
    tree.connect("row-activated", open_choices)

    def restore_yards():
        nonlocal auto_yards
        auto_yards = None
        rebuild(current)

    def restore_treasury():
        nonlocal treasury
        if treasury or current[0] != len(floors)-1:
            return
        treasury = True
        rebuild((len(floors)-1, "treasury"))

    def show_corridor(key):
        spec = corridor_spec(key)
        kind = spec["type"]
        room = _fixed_corridor(spec, *key)
        view.passage_controls = {}
        view.wall_openings = {}
        for child in details.get_children():
            child.destroy()
        header = Gtk.Box(spacing=6)
        header.add(Gtk.Label(label=_CORRIDOR_NAMES[kind], xalign=0))
        locked = key[1].startswith("corridor:")
        title = tr("Отпустить", "Unlock") if locked else tr("Закрепить", "Lock")
        lock = Gtk.Button(label=title)
        lock.connect("clicked", lambda _: toggle_corridor(key))
        header.pack_end(lock, False, False, 0)
        details.add(header)
        if kind in MAZE_BRIDGE_TYPES:
            details.add(Gtk.Label(label=tr("Вход и выход моста всегда открыты.",
                                           "Both ends of the bridge are always open."), xalign=0))
            details.show_all()
            return
        directions = dict(zip(DIR_ORDER, (tr("Восток", "East"), tr("Юг", "South"),
                                          tr("Запад", "West"), tr("Север", "North"))))
        grid = Gtk.Grid(column_spacing=8, row_spacing=2)
        details.add(grid)

        def toggle(check, index):
            enabled = set(spec["enabled"])
            if check.get_active() == (index in enabled):
                return
            enabled.symmetric_difference_update({index})
            if not change_corridor(key, enabled=sorted(enabled)):
                check.set_active(index in spec["enabled"])

        for i, door in enumerate(room["doors"]):
            name = directions[door["dir"]]
            if kind == CORRIDOR3_FUNCTION_NAME and i >= 2:
                name += " · " + str(spec["sides"][i-2][1])
            if door.get("extra_cells"):
                name += tr(" · Дверь", " · Door")
            check = Gtk.CheckButton(label=name, active=i in spec["enabled"])
            check.connect("toggled", toggle, i)
            grid.attach(check, i%2, i//2, 1, 1)
            role = None if i in spec["enabled"] else "closed"
            view.passage_controls[_door_point(door)] = (*DIR_VECTORS[door["dir"]], role), check
        if kind in (CORRIDOR_FUNCTION_NAME, CORRIDOR3_FUNCTION_NAME):
            def add_opening(side, pos):
                change_corridor(key, type=CORRIDOR3_FUNCTION_NAME, sides=spec["sides"] + [[side, pos]],
                                enabled=spec["enabled"] + [len(room["doors"])])

            row = Gtk.Box(spacing=6)
            choices = Gtk.ComboBoxText()
            for side, direction in (("left", LEFT_DIRECTIONS), ("right", RIGHT_DIRECTIONS)):
                face = direction[spec["face"]]
                edge = _advance(room["doors"][0]["cell"], face, 2)
                for pos in range(2, spec["size"][1]):
                    if [side, pos] in spec["sides"]:
                        continue
                    cell = _advance(edge, spec["face"], pos)
                    view.wall_openings[cell] = lambda s=side, p=pos: add_opening(s, p)
                    choices.append(f"{side}:{pos}", f'{directions[face]} · {pos}')
            choices.set_active(0)
            choices.set_tooltip_text(tr("Сторона и расстояние от начала секции в блоках",
                                        "Side and distance from the start of the section in blocks"))
            row.add(choices)
            button = Gtk.Button(label=tr("Добавить проход", "Add opening"))
            row.add(button)

            def add_selected(_):
                side, pos = choices.get_active_id().split(":")
                add_opening(side, int(pos))

            button.connect("clicked", add_selected)
            if view.wall_openings:
                details.add(row)
        elif kind == CORRIDOR2_FUNCTION_NAME and room["length"] > 3:
            positions = list(room.get("door_positions", _junction_positions(room["length"], room["width"])))
            for i, door in enumerate(room["doors"]):
                along = RIGHT_DIRECTIONS[room["face"]] if i < 2 else room["face"]
                for pos in range(2, spec["size"][i//2]):
                    if pos != positions[i]:
                        cell = _advance(door["cell"], along, pos-positions[i])
                        shifted = positions.copy()
                        shifted[i] = pos
                        view.wall_openings[cell] = lambda p=shifted: change_corridor(key, positions=p)
            details.add(Gtk.Label(label=tr("Щёлкните стену, чтобы сдвинуть проём.",
                                           "Click a wall to move its opening."), xalign=0))
        elif kind in (CORRIDOR4_FUNCTION_NAME, CORRIDOR5_FUNCTION_NAME):
            title = (tr("Перенести дверь на другую стену", "Move door to opposite wall")
                     if kind == CORRIDOR4_FUNCTION_NAME else tr("Изменить сторону поворота", "Reverse bend"))
            button = Gtk.Button(label=title)
            button.connect("clicked", lambda _: change_corridor(
                key, side="right" if spec["side"] == "left" else "left"))
            details.add(button)
        details.show_all()

    def show_passages(room):
        level, key = current
        if not layout or (room is None and not key.startswith("yard:")):
            return
        display = len(floors)-1 if room and room.kind == MINOTAUR_YARD else level
        placed = next((r for r in layout[display] if r.get("design_key") == anchor_key(current)
                       and (room is None or r["type"] == room.kind)), None)
        if placed is None:
            return
        directions = {
            "north": tr("Север (−Z)", "North (−Z)"), "east": tr("Восток (+X)", "East (+X)"),
            "south": tr("Юг (+Z)", "South (+Z)"), "west": tr("Запад (−X)", "West (−X)"),
        }
        # A pantry has its own internal door. Only external connections are editable.
        count = _passage_count(placed["type"])
        doors = placed["doors"][:count]
        if len(doors) < count and placed["type"] == "living_room":
            # Locate the optional double door without changing the current interior.
            value, color = placed["layout_seed"]
            rng = random.Random(f"{value}:{level}:{key}:living_room")
            candidate = _design_group(room, rng, color, None, False, False, [0, 1])
            rotated, = _transform_placements(candidate, candidate[0]["face"], placed["face"], placed["origin"])
            doors.append(rotated["doors"][1])
        order = room.passages if room else passages[level].get(key)
        enabled = [i for i, door in enumerate(doors) if door["used"]]
        if order and set(order) == set(enabled):
            enabled = order

        def change_passages(updated):
            nonlocal layout
            # Try routing on a copy. A blocked door must not invalidate the current plan.
            result = read()
            result.passages[level][key] = updated
            try:
                new_layout, prepared = calculate_move(result)
            except _MoveTimeout:
                cancel_slow_edit()
                show_details(room)
                return
            except ValueError as error:
                show_conflict(error, anchor_key(current))
                notify(str(error))
                show_details(room)
                return
            if room is None:
                passages[level][key] = updated
            else:
                room.passages = updated
            layout = new_layout
            rebuild(current, calculate=False, fit=False, prepared=prepared)

        def toggle(check, index):
            if check.get_active() == (index in enabled):
                return
            updated = [i for i in enabled if i != index] if index in enabled else [*enabled, index]
            if updated:
                change_passages(updated)
            else:
                check.set_active(True)

        through = placed["type"] in ROUTE_MAZES and len(enabled) == 2
        entry = placed.get("maze_entry", 0)
        grid = Gtk.Grid(column_spacing=12, row_spacing=3)
        grid.attach(Gtk.Label(label=tr("Проходы", "Passages"), xalign=0), 0, 0, 1, 1)
        for i in range(count):
            name = directions[doors[i]["dir"]] if i < len(doors) else tr("Вторая дверь", "Second door")
            if through and i in enabled:
                role = tr("Вход", "Entrance") if i == entry else tr("Выход", "Exit")
                name = f"{role} · {name}"
            check = Gtk.CheckButton(label=name, active=i in enabled)
            if enabled == [i]:
                check.set_sensitive(False)
                check.set_tooltip_text(tr("Нужен хотя бы один открытый проход.", "Keep at least one passage open."))
            if i < len(doors):
                door = doors[i]
                role = "closed"
                if i in enabled:
                    role = None if len(enabled) > 2 else ("entrance" if i == enabled[0] else "exit")
                view.passage_controls[_door_point(door)] = (*DIR_VECTORS[door["dir"]], role), check
            check.connect("toggled", toggle, i)
            grid.attach(check, 1+i%2, i//2, 1, 1)
        if through:
            swap = button_icon(Gtk.Button(label=tr("Поменять вход и выход", "Swap entrance and exit")),
                               "object-flip-horizontal")
            swap.connect("clicked", lambda _: change_passages([placed["maze_exit"], entry]))
            grid.attach(swap, 1, 2, 2, 1)
        details.add(grid)

    def restore_button(title, action):
        widget = button_icon(Gtk.Button(label=title), "edit-undo")
        widget.connect("clicked", lambda _: action())
        details.add(widget)

    def show_details(room):
        view.passage_controls = {}
        view.wall_openings = {}
        for child in details.get_children():
            child.destroy()
        paste.set_sensitive(False)
        if is_corridor(current):
            show_corridor(current)
            return
        if len(current) == 2:
            show_passages(room)
        if room is None:
            if len(current) == 1 and auto_yards is not None and not has_manual_yards():
                restore_button(tr("Вернуть автоматические дворы", "Restore automatic courtyards"), restore_yards)
            if current == (len(floors)-1,) and not treasury:
                restore_button(tr("Вернуть сокровищницу", "Restore treasury"), restore_treasury)
            details.show_all()
            return
        if len(current) >= 4:
            mob = room.monsters[current[2]]
            fields = _mob_fields(room, mob)
            if clipboard:
                key, value = clipboard
                values = value if key == "attacks" else (value,)
                if key == "armor":
                    paste.set_sensitive(key in fields and _valid_armor(value, fields[key][1]))
                else:
                    paste.set_sensitive(key in fields and all(k in fields[key][1] for k in values))

            slot = current[-1]
            _, options, value = fields[slot]
            remove.set_sensitive(slot == "attacks" or "none" in options)

            def toggle_attack(widget, key):
                attacks = set(value)
                attacks.symmetric_difference_update([key])
                mob.weapon = [k for k in options if k in attacks] or "none"
                rebuild(current, fit=False)

            if slot == "attacks":
                for key, name in options.items():
                    if key != "none":
                        check = Gtk.CheckButton(label=name, active=key in value)
                        check.connect("toggled", toggle_attack, key)
                        details.add(check)
        details.show_all()

    def remember_camera():
        if floor_report is not None:
            camera = view.yaw, view.pitch
            if not view.pending_fit:
                camera += (view.pivot[0], view.pivot[2], view.zoom)
            shown_floor.camera = camera

    def render(level, fit, prepared=None):
        nonlocal shown, shown_floor, floor_report
        remember_camera()
        if not layout:
            floor_report = None
            view.set_rooms([])
            view.set_blocks([])
            panel_3d.update_types({})
            shown = level
            return
        rooms = layout[level]
        try:
            value = number()
        except ValueError as error:
            notify(str(error))
            return
        floor_report, marker_keys = prepared or run_calculation(_editor_report, level, layout, value, _appearance_values(selectors))
        view.object_targets = floor_report["object_targets"]
        view.floor_number = level + 1
        view.set_rooms(rooms, marker_keys, _junction_offsets(rooms), _yard_offsets(rooms, position))
        view.set_other_floors(other_shells(layout, level))
        floor = floors[level]
        camera = floor.camera
        angles = camera[:2] if camera else (view.yaw, view.pitch) if shown_floor is not None else None
        panel_3d.set_model(floor_report, keep_camera=not fit and shown == level, floor_angles=angles)
        if floor is not shown_floor and camera and len(camera) == 5:
            view.yaw, view.pitch, x, z, view.zoom = camera
            view.pivot = x, 0, z
            view.pending_fit = None
            view.max_zoom = max(view.zoom, view.max_zoom)
            view.redraw()
        shown, shown_floor = level, floor

    def place_object(room, key, local):
        level, name = room["design_key"]
        floor = floors[level]
        moves = floor[int(name)].object_moves if name.isdigit() else floor.object_moves.setdefault(name, {})
        moves[key] = local
        rebuild(current, fit=False)

    def rotate_mob(target):
        room, key, point = target
        previous = room["object_moves"].get(key, ())
        # A mob without a custom yaw initially faces south in the preview.
        turns = previous[2] if len(previous) == 3 else -DIR_INDEX[room["face"]]
        place_object(room, key, (*_object_point(room, point, local=True), (turns+1) % 4))
        view.selected_mob = next((item for item in view.object_targets.values()
                                  if item[0]["design_key"] == room["design_key"] and item[1] == key), None)
        view.redraw()

    view.rotate_mob = rotate_mob

    def move_object(target, dx, dz):
        room, key, (x, z) = target
        destination = {(u+dx, h, v+dz) for u, h, v in view.object_cells(target)}
        warning = tr("Выберите свободное место в том же помещении.", "Choose a free spot in the same room.")
        if not destination.isdisjoint(view.object_cells(target, others=True)):
            notify(warning)
            return
        point = x+dx, z+dz
        local = (*_object_point(room, point, local=True), *room["object_moves"].get(key, ())[2:])
        trial = dict(room, object_moves={**room["object_moves"], key: local})
        rooms = [trial if r is room else r for r in layout[shown]]
        targets = {}
        try:
            value = number()
        except ValueError as error:
            notify(str(error))
            return
        dark_fortress = selectors["structure"].get_active_id() == "dark_fortress"
        commands = _maze_room_commands(rooms, random.Random(value), targets=targets, lava=dark_fortress)
        _monster_commands(rooms, commands, value, "east", interior=True, include_roof=False, targets=targets,
                          dark_fortress=dark_fortress)
        if not any(r is trial and k == key and pos == point for r, k, pos in targets.values()):
            notify(warning)
            return
        place_object(room, key, local)

    view.move_object = move_object

    def selected(selection, *, refresh=False, fit=True, prepared=None):
        nonlocal current
        model, row = selection.get_selected()
        if row is None:
            return
        current = model[row][1]
        level = current[0]
        key = anchor_key(current) if len(current) > 1 else None
        room = floors[level][int(current[1])] if key and current[1].isdigit() else None
        space = len(floors) < GUI_MAX_FLOORS
        add_floor.set_sensitive(space)
        add_treasury = room_choices["treasury"]
        add_treasury.set_sensitive(not treasury and level == len(floors)-1)
        if treasury:
            hint = tr("Сокровищница уже есть на последнем этаже", "The last floor already has a treasury")
        elif level != len(floors)-1:
            hint = tr("Выберите последний этаж", "Select the last floor")
        else:
            hint = tr("Добавить сокровищницу у выхода", "Add a treasury at the exit")
        add_treasury.set_tooltip_text(hint)
        add_stairs.set_sensitive(level < len(stair_keys))
        add_mob.set_sensitive(room is not None and room.kind != "bedroom")
        duplicate.set_sensitive(space if not key else room is not None)
        removable = room is not None or (key is not None and (
            current[1] == "treasury" or key[1].startswith(("yard:", "corridor:"))))
        if key and key[1].startswith("stairs"):
            removable = len(stair_keys[key[0]]) > 1
        remove.set_sensitive(len(floors) > 1 if not key else removable)
        show_details(room)
        display = len(floors)-1 if room and room.kind == MINOTAUR_YARD else level
        optimize_floor.set_tooltip_text(tr("Оптимизировать коридоры · этаж {0}", "Optimize corridors · floor {0}")
                                        .format(display+1))
        if refresh or shown != display:
            render(display, fit, prepared)
        target = None
        if len(current) >= 3 and floor_report:
            index = current[2]
            mob_key = f"{room.kind}:mob:{index}:{room.monsters[index].kind}:0"
            target = next((item for item in view.object_targets.values()
                           if item[0]["design_key"] == current[:2] and item[1] == mob_key), None)
            if target and len(current) == 3:
                panel_3d.inside.set_active(True)
                panel_3d.monsters_button.set_active(True)
        view.set_active(key if len(current) == 2 else None,
                        resizable=len(current) == 2 and model[row][6], mob=target)

    selection = tree.get_selection()
    handler = selection.connect("changed", selected)
    paths = {}

    def reveal(target):
        path = paths[target]
        tree.expand_to_path(path)
        tree.set_cursor(path)
        tree.scroll_to_cell(path)

    def has_manual_yards():
        return any(r.kind in MAZE_COURTYARD_TYPES for floor in floors for r in floor)

    def rebuild(target, *, calculate=True, fit=True, prepared=None):
        nonlocal layout, auto_yards
        if calculate:
            if has_manual_yards():
                auto_yards = []
            try:
                layout = geometry(read())
            except ValueError as error:
                layout = []
                notify(str(error))
            else:
                notify("")
        elif layout:
            notify("")

        optimize.set_sensitive(bool(layout))
        history.record(context=(current, fit))

        def append(node, name, value="", editable=False):
            parent = store.get_iter(paths[node[:-1]]) if len(node) > 1 else None
            tooltip = f"{name}  ·  {value}" if value else name
            manual = None
            if is_corridor(node):
                x, z = floors[node[0]].corridors[node[1]]["position"]
                tooltip += tr("\nЗакреплено", "\nLocked") + f"  ·  X {x}  Z {z}"
            elif len(node) == 2:
                key = anchor_key(node)
                pin = position(*key)
                manual = pin is not None
                previous = saved_position(*key)
                if manual:
                    tooltip += tr("\nЗакреплено", "\nPinned")
                else:
                    tooltip += tr("\nСлучайная позиция", "\nRandom position")
                    if previous:
                        tooltip += tr("\nВернуть позицию", "\nRestore position")
                        pin = previous[0]
                    else:
                        tooltip += tr("\nПрицел закрепит текущее место", "\nClick the crosshair to pin this position")
                if pin is not None:
                    tooltip += f"  ·  X {pin[0]}  Z {pin[1]}"
            row = store.append(parent, [name, node, value, tooltip, bool(value), manual, editable])
            paths[node] = store.get_path(row)

        def item(level, key, label, room=None):
            node = level, key
            if room is None:
                append(node, label)
                return
            sizes = ROOM_SIZES[room.kind]
            size = size_label(sizes[0] if len(sizes) == 1 else room.size)
            append(node, label, size, editable=len(sizes) > 1)

        def stairs(level, owner):
            keys = stair_keys[owner]
            back = level != owner
            label = (tr("Лестница с этажа {0}", "Stairs from floor {0}").format(owner+1) if back else
                     tr("Лестница на этаж {0}", "Stairs to floor {0}").format(owner+2))
            for number, key in enumerate(keys, 1):
                title = ("↩ " if back else "↪ ") + label
                if len(keys) > 1:
                    title += f"  №{number}"
                item(level, key.replace("stairs", "back", 1) if back else key, title)

        with selection.handler_block(handler):
            expanded = [node for node, path in paths.items() if tree.row_expanded(path)]
            store.clear()
            paths.clear()
            for level, entries in enumerate(floors):
                append((level,), tr("Этаж {0}", "Floor {0}").format(level+1))
                if level:
                    stairs(level, level-1)
                for i, room in enumerate(entries):
                    item(level, str(i), kinds[room.kind], room)
                    for j, mob in enumerate(room.monsters if room.kind != "bedroom" else []):
                        node = level, str(i), j
                        append(node, MONSTER_LABELS[mob.kind])
                        for slot, (title, choices, value) in _mob_fields(room, mob).items():
                            if slot == "attacks":
                                name = ", ".join(choices[k] for k in value) or choices["none"]
                                append((*node, slot), f"{title}  ·  {name}")
                            else:
                                name = tr("По частям", "Custom") if isinstance(value, list) else choices[value]
                                append(_mob_field_node(node, slot), title, name, editable=True)
                if layout:
                    for room in layout[level]:
                        _, key = room.get("design_key", (None, ""))
                        if key.startswith("yard:"):
                            item(level, key, kinds[room["type"]] + tr("  ·  Авто", "  ·  Auto"))
                else:
                    for key in pins[level]:
                        if key.startswith("yard:"):
                            item(level, key, kinds.get(key[5:], tr("Двор", "Courtyard")))
                for key, spec in entries.corridors.items():
                    append((level, key), _CORRIDOR_NAMES[spec["type"]] + " №" + key.split(":")[1],
                           size_label(spec["size"]), editable=True)
                if level == 0:
                    item(level, "entrance", tr("Вход", "Entrance"))
                if level+1 < len(floors):
                    stairs(level, level)
                else:
                    item(level, "exit", tr("Выход", "Exit"))
                    if treasury:
                        item(level, "treasury", kinds["treasury"])
            for node in expanded:
                if node in paths:
                    tree.expand_row(paths[node], False)
            while target not in paths:
                target = target[:-1]
            reveal(target)
            tree.expand_row(paths[target], False)
        selected(selection, refresh=True, fit=fit, prepared=prepared)

    pending = None

    def refresh():
        nonlocal pending
        if busy.props.active:
            return GLib.SOURCE_CONTINUE
        pending = None
        rebuild(current)

    def cancel_refresh():
        nonlocal pending
        if pending:
            GLib.source_remove(pending)
            pending = None

    # Keep editable data, including incomplete plans that cannot yet pass read().
    # The generated geometry and preview are rebuilt, never stored in history.
    def editor_state():
        data = floors, pins, saved, facings, passages, yard_seeds, stair_keys, auto_yards, treasury
        return data, title.get_text(), seed.get_text(), _appearance_values(selectors)

    def changed(widget):
        nonlocal pending
        if history.paused:
            return
        history.record(widget if isinstance(widget, Gtk.Entry) else None, (current, widget is not title))
        if widget is title:
            notify("")
            return
        cancel_refresh()
        optimize.set_sensitive(False)
        pending = GLib.timeout_add(200, refresh)

    def restore(state, context):
        nonlocal floors, pins, saved, facings, passages, yard_seeds, stair_keys, auto_yards, treasury
        cancel_refresh()
        target, fit = context
        previous = current
        data, name, seed_text, appearance = state
        floors, pins, saved, facings, passages, yard_seeds, stair_keys, auto_yards, treasury = data
        for entry, text in ((title, name), (seed, seed_text)):
            if entry.get_text() != text:
                entry.set_text(text)
                entry.set_position(-1)
        for key, combo in selectors.items():
            combo.set_active_id(appearance[key])
        rebuild(target if target[0] < len(floors) else (len(floors)-1,), fit=fit)
        return previous, fit

    def reset_plan(plan, name, seed_text, appearance):
        with history.pause():
            target = (getattr(plan, "preview_floor", 0),)
            restore((_editable_plan(plan), name, seed_text, appearance), (target, True))
        history.reset()

    def validate():
        nonlocal layout
        history.group = None
        result = read()
        checked = geometry(result)
        if pending:
            cancel_refresh()
            layout = checked
            rebuild(current, calculate=False)
        remember_camera()
        result.preview_floor = shown
        result.cameras = [floor.camera for floor in floors]
        return result

    def close_editor(_):
        cancel_refresh()
        view.clear_conflict()
        if preview_settings is not None:
            preview_settings.update(panel_3d.get_settings())

    history = _EditHistory(Gtk, dialog, bar, editor_state, restore)
    bar.add(Gtk.Separator(orientation=Gtk.Orientation.VERTICAL))
    optimize = Gtk.Box()
    optimize.get_style_context().add_class(Gtk.STYLE_CLASS_LINKED)
    bar.add(optimize)
    optimize_floor = tool_button(tr("Оптимизировать коридоры", "Optimize corridors"), "system-run",
                                 lambda: optimize_corridors(False), parent=optimize)
    add_menu(tr("Варианты оптимизации", "Optimization options"), "pan-down", [
        (None, {False: tr("Оптимизировать текущий этаж", "Optimize current floor"),
                True: tr("Оптимизировать все этажи", "Optimize all floors")})
    ], optimize_corridors, parent=optimize)

    title.connect("changed", changed)
    seed.connect("changed", changed)
    for combo in selectors.values():
        combo.connect("changed", changed)
    pane.connect("destroy", close_editor)
    rebuild(current)
    return pane, validate, reset_plan, editor_state


def _plan_toolbar(Gtk, dialog, title, seed, appearance):
    from gi.repository import GLib

    def square_button(widget, rect):
        # GTK can ignore resize requests during the current layout pass.
        if rect.width != rect.height:
            GLib.idle_add(widget.set_size_request, rect.height, -1)

    toolbar = Gtk.Box(spacing=6)
    toolbar.get_style_context().add_class(Gtk.STYLE_CLASS_TOOLBAR)
    for label, icon, response in (
        (tr("Сохранить", "Save"), "document-save-symbolic", Gtk.ResponseType.ACCEPT),
        (tr("Отмена", "Cancel"), "object-rotate-left-symbolic", Gtk.ResponseType.CANCEL),
        (tr("Импорт плана", "Import plan"), "document-open-symbolic", Gtk.ResponseType.APPLY),
        (tr("Экспорт плана", "Export plan"), "document-save-as-symbolic", Gtk.ResponseType.YES),
    ):
        button = Gtk.Button.new_from_icon_name(icon, Gtk.IconSize.BUTTON)
        button.connect("size-allocate", square_button)
        if response == Gtk.ResponseType.ACCEPT:
            button.get_style_context().add_class(Gtk.STYLE_CLASS_SUGGESTED_ACTION)
        button.set_tooltip_text(label)
        button.get_accessible().set_name(label)
        button.connect("clicked", lambda _, code: dialog.response(code), response)
        toolbar.add(button)
    toolbar.add(Gtk.Separator(orientation=Gtk.Orientation.VERTICAL))
    controls, selectors = _appearance_controls(Gtk, appearance, seed, tr("Сид", "Seed"), title=title)
    toolbar.add(controls)
    return toolbar, selectors


def _confirm_plan_close(Gtk, parent):
    dialog = Gtk.MessageDialog(
        transient_for=parent, modal=True, destroy_with_parent=True,
        message_type=Gtk.MessageType.QUESTION,
        text=tr("Сохранить план перед закрытием?", "Save the plan before closing?"),
    )
    dialog.add_button(tr("Закрыть без сохранения", "Close without saving"), Gtk.ResponseType.NO)
    dialog.add_button(tr("Продолжить редактирование", "Keep editing"), Gtk.ResponseType.CANCEL)
    dialog.add_button(tr("Сохранить", "Save"), Gtk.ResponseType.ACCEPT)
    dialog.set_default_response(Gtk.ResponseType.ACCEPT)
    try:
        return dialog.run()
    finally:
        dialog.destroy()


def edit_room_plan(Gtk, root, plan, name, seed_text, appearance, save, preview_settings=None,
                   *, import_plan, export_plan, new_plan=False):
    from gi.repository import Gdk

    dialog = Gtk.Dialog(title=tr("План комнат и дворов", "Room and courtyard plan"), transient_for=root, modal=True,
                        destroy_with_parent=True)
    # Оконный менеджер может запрещать разворачивание окон типа DIALOG.
    dialog.set_type_hint(Gdk.WindowTypeHint.NORMAL)
    header = Gtk.HeaderBar(title=dialog.get_title(), show_close_button=True)
    toggle = Gtk.Button()

    def update_toggle(*_):
        if dialog.is_maximized():
            icon, label = "window-restore-symbolic", tr("Восстановить размер", "Restore size")
        else:
            icon, label = "window-maximize-symbolic", tr("Развернуть", "Maximize")
        toggle.set_image(Gtk.Image.new_from_icon_name(icon, Gtk.IconSize.BUTTON))
        toggle.set_tooltip_text(label)
        toggle.get_accessible().set_name(label)

    def toggle_size(_):
        if dialog.is_maximized():
            dialog.unmaximize()
        else:
            dialog.maximize()

    toggle.connect("clicked", toggle_size)
    dialog.connect("notify::is-maximized", update_toggle)
    update_toggle()
    header.pack_end(toggle)
    dialog.set_titlebar(header)
    body = dialog.get_content_area()
    body.set_border_width(12)
    body.set_spacing(6)
    title = Gtk.Entry(text=name)
    plan_seed = Gtk.Entry(text=seed_text)
    toolbar, selectors = _plan_toolbar(Gtk, dialog, title, plan_seed, appearance)
    body.add(toolbar)
    dialog.set_focus(title)
    body.add(Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL))
    overlay = Gtk.Overlay()
    body.pack_start(overlay, True, True, 0)
    notify = _plan_notifications(Gtk, overlay)
    columns, read_plan, restore_plan, editor_state = _plan_columns(
        Gtk, dialog, plan, title, plan_seed, selectors, notify, preview_settings)
    overlay.add(columns)
    _fit_window(dialog, 1180, 720)
    dialog.show_all()
    try:
        appearance = _appearance_values(selectors)
        saved_state = None if new_plan else copy.deepcopy(editor_state())
        while True:
            response = dialog.run()
            closing = response == Gtk.ResponseType.DELETE_EVENT
            if closing:
                if editor_state() == saved_state:
                    break
                response = _confirm_plan_close(Gtk, dialog)
                if response == Gtk.ResponseType.NO:
                    break
                if response != Gtk.ResponseType.ACCEPT:
                    continue
            if response == Gtk.ResponseType.CANCEL:
                restore_plan(plan, name, seed_text, appearance)
                if saved_state is not None:
                    saved_state = copy.deepcopy(editor_state())
                continue
            if response == Gtk.ResponseType.APPLY:
                try:
                    imported = import_plan(dialog)
                except (ValueError, OSError) as error:
                    notify(str(error))
                    continue
                if imported:
                    name, saved = imported
                    plan, seed_text = saved.floors, saved.seed_text
                    appearance = {key: getattr(saved, key) for key in APPEARANCE_FIELDS}
                    restore_plan(plan, name, seed_text, appearance)
                    saved_state = copy.deepcopy(editor_state())
                    notify(tr("План импортирован", "Plan imported"), success=True)
                continue
            if response not in (Gtk.ResponseType.ACCEPT, Gtk.ResponseType.YES):
                break
            try:
                result = read_plan()
                value = plan_seed.get_text().strip()
                number = int(value) if value else None
                values = _appearance_values(selectors)
                saved = SavedRoomPlan(result, number, **values)
                new_name = title.get_text().strip()
                if response == Gtk.ResponseType.YES:
                    if export_plan(dialog, new_name, saved):
                        notify(tr("План экспортирован", "Plan exported"), success=True)
                    continue
                save(new_name, saved)
            except (ValueError, OSError) as error:
                notify(str(error))
            else:
                if closing:
                    break
                name, plan, seed_text, appearance = new_name, result, saved.seed_text, values
                saved_state = copy.deepcopy(editor_state())
                notify(tr("План сохранён", "Plan saved"), success=True)
    finally:
        dialog.destroy()


def _configure_wine_fonts() -> bool:
    # Wine can clip glyphs in Pango's Win32 backend. Select FreeType before GTK loads.
    if sys.platform != "win32":
        return False
    import ctypes
    config = PROJECT_DIR / "runtime/etc/fonts/wine-fonts.conf"
    if not config.is_file() or not hasattr(ctypes.windll.ntdll, "wine_get_version"):
        return False
    os.environ["PANGOCAIRO_BACKEND"] = "fontconfig"
    os.environ["FONTCONFIG_FILE"] = str(config)
    return True


def _language_flag(code):
    """Render the flag independently of the platform's emoji fonts."""
    import cairo
    from gi.repository import Gdk

    width, height = 27, 18
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    cr = cairo.Context(surface)
    cr.set_source_rgb(1, 1, 1)
    cr.paint()
    if code == "ru":
        cr.set_source_rgb(0, 0.22, 0.65)
        cr.rectangle(0, 6, width, 6)
        cr.fill()
        cr.set_source_rgb(0.84, 0.16, 0.11)
        cr.rectangle(0, 12, width, 6)
        cr.fill()
    else:
        cr.set_source_rgb(0.7, 0.13, 0.2)
        for i in range(0, 13, 2):
            cr.rectangle(0, i * height / 13, width, height / 13)
        cr.fill()
        cr.set_source_rgb(0.18, 0.21, 0.41)
        cr.rectangle(0, 0, 13, 10)
        cr.fill()
        cr.set_source_rgb(1, 1, 1)
        for row in range(9):
            for col in range(6 - row % 2):
                cr.rectangle(1 + 2 * col + row % 2, row + 0.5, 1, 0.8)
        cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.18)
    cr.set_line_width(1)
    cr.rectangle(0.5, 0.5, width - 1, height - 1)
    cr.stroke()
    return Gdk.pixbuf_get_from_surface(surface, 0, 0, width, height)


def _language_picker(Gtk, ui):
    from gi.repository import GdkPixbuf

    model = Gtk.ListStore(str, GdkPixbuf.Pixbuf, str)
    for code, name in (("ru", "Русский"), ("en", "English")):
        model.append((code, _language_flag(code), name))
    picker = Gtk.ComboBox(model=model, id_column=0)
    flag = Gtk.CellRendererPixbuf(xpad=3)
    picker.pack_start(flag, False)
    picker.add_attribute(flag, "pixbuf", 1)
    name = Gtk.CellRendererText()
    picker.pack_start(name, True)
    picker.add_attribute(name, "text", 2)
    picker.set_active_id(tr("ru", "en"))
    title = Text("Язык интерфейса", "Interface language")
    ui.tooltip(picker, title)
    ui.name(picker, title)
    return picker


def run_gui() -> None:
    import subprocess
    from queue import SimpleQueue
    from concurrent.futures import ThreadPoolExecutor

    wine_fonts = _configure_wine_fonts()
    try:
        import gi
        gi.require_version("Gtk", "3.0")
        gi.require_foreign("cairo")
        from gi.repository import GLib, GObject, Gtk, Pango
    except (ImportError, ValueError):
        sys.exit(tr("Для окна нужны python3-gi, python3-gi-cairo и gir1.2-gtk-3.0. Для сборки без окна используйте --cli.", "The GUI requires python3-gi, python3-gi-cairo and gir1.2-gtk-3.0. Use --cli to build without a window."))

    if not Gtk.init_check()[0]:
        sys.exit(tr("Не удалось открыть окно. Для сборки без окна используйте --cli.", "Could not open a window. Use --cli to build without a window."))

    if wine_fonts:
        Gtk.Settings.get_default().set_property("gtk-font-name", "DejaVu Sans 10")
    root = Gtk.Window(title=f"Minotaurus {VERSION} · Minecraft Java {MC_VERSION}")
    _fit_window(root, 1120, 820)
    config_dir = Path(GLib.get_user_config_dir()) / "minotaurus"
    settings_path = config_dir / "settings.json"
    settings = _load_gui_settings(settings_path)
    panel = Gtk.Grid(column_spacing=12, row_spacing=5, border_width=4)
    layout = Gtk.Grid(column_spacing=16, row_spacing=10, border_width=12)
    ui = Bindings()
    header = _window_header(root, ui)
    language = _language_picker(Gtk, ui)
    header.pack_end(language)
    root.set_titlebar(header)
    root.add(layout)
    toolbar = Gtk.Box(spacing=6)
    toolbar.get_style_context().add_class(Gtk.STYLE_CLASS_TOOLBAR)
    layout.attach(toolbar, 0, 0, 1, 1)
    panel.set_size_request(330, -1)
    panel.set_hexpand(False)
    sidebar = Gtk.ScrolledWindow(vexpand=True)
    sidebar.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
    sidebar.add(panel)
    layout.attach(sidebar, 0, 1, 1, 1)
    tabs = Gtk.Notebook(hexpand=True, vexpand=True)
    layout.attach(tabs, 1, 0, 1, 2)

    from preview.maze_preview import MazeView, PreviewPanel, prepare_preview
    preview = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, border_width=10)
    tabs.append_page(preview, ui.label(Text("3D-превью", "3D preview")))
    view = MazeView(Gtk.DrawingArea(hexpand=True, vexpand=True), _monster_tooltip)
    panel_3d = PreviewPanel(preview, view, settings["highlights"], ui=ui)
    hint = ui.label(Text("Нажмите «Генерировать», чтобы увидеть лабиринт", "Click Generate to see the maze"))
    hint.get_style_context().add_class("dim-label")
    panel_3d.overlay.add_overlay(hint)
    panel.attach(ui.label(Text("<b>Настройки</b>", "<b>Settings</b>"), use_markup=True, xalign=0), 0, 0, 2, 1)

    world = Gtk.Entry()
    world.set_alignment(1.0)
    world.set_text(settings["world"])
    world.set_position(-1)

    slider_style = Gtk.CssProvider()
    slider_style.load_from_data(b"""
        scale { padding: 0; }
        scale trough {
            min-height: 2.4em;
            border: 1px solid alpha(currentColor, 0.26);
            border-radius: 5px 0 0 5px;
            background: alpha(currentColor, 0.03);
            box-shadow: inset 0 -3px alpha(currentColor, 0.12);
        }
        scale highlight {
            min-width: 6px;
            background: alpha(@theme_selected_bg_color, 0.20);
            border: none;
            box-shadow: inset 0 -3px @theme_selected_bg_color;
        }
        scale:focus trough { border-color: @theme_selected_bg_color; }
        scale:hover trough { background: alpha(currentColor, 0.08); }
        scale slider {
            min-width: 2px;
            min-height: 2.4em;
            margin: 0;
            border: none;
            border-radius: 2px;
            background: linear-gradient(to top, @theme_selected_bg_color 6px, transparent 6px);
            box-shadow: none;
        }
        scale:disabled highlight {
            background: alpha(currentColor, 0.12);
            box-shadow: inset 0 -3px alpha(currentColor, 0.3);
        }
        scale:disabled slider { background: transparent; }
    """)

    floor_row, floors, _ = _integer_slider(
        Gtk, slider_style, Text("Этажей", "Floors"), 1, GUI_MAX_FLOORS, settings["floors"], ui=ui)
    ui.tooltip(floors, Text(
        "До {0} этажей при старте на Y=64. Выше выбирайте меньше этажей.",
        "Up to {0} floors at Y=64. Choose fewer floors at higher elevations.").format(GUI_MAX_FLOORS))
    rooms_row, rooms, rooms_label = _integer_slider(
        Gtk, slider_style, Text("Минимум комнат", "Minimum rooms"),
        MAZE_MIN_ROOMS, gui_room_limit(settings["floors"]), settings["rooms"], ui=ui
    )
    auto_seed = settings["seed"]
    seed = Gtk.Entry(text=auto_seed)

    confirmed_folder = None

    def choose_world(button):
        nonlocal confirmed_folder
        dialog = Gtk.FileChooserNative.new(
            tr("Папка мира", "World folder"), root, Gtk.FileChooserAction.SELECT_FOLDER, tr("Выбрать", "Select"), tr("Отмена", "Cancel")
        )
        saves = _minecraft_saves_dir()
        if saves.is_dir():
            dialog.set_current_folder(str(saves))
        filename = dialog.get_filename() if dialog.run() == Gtk.ResponseType.ACCEPT else None
        dialog.destroy()
        if filename and _confirm_world_folder(Gtk, root, Path(filename)):
            world.set_text(filename)
            world.set_position(-1)
            confirmed_folder = filename

    browse = Gtk.Button.new_from_icon_name("folder-open-symbolic", Gtk.IconSize.BUTTON)
    browse.set_halign(Gtk.Align.END)
    browse_label = Text("Выбрать папку мира", "Select world folder")
    ui.tooltip(browse, browse_label)
    ui.name(browse, browse_label)
    browse.connect("clicked", choose_world)
    world_picker = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
    world_picker.add(_entry_field(Gtk, world, Text("Папка мира", "World folder"), ui))
    world_picker.add(browse)

    mode = Gtk.Box(homogeneous=True)
    mode.get_style_context().add_class("linked")
    auto = Gtk.RadioButton.new_from_widget(None)
    ui.set(auto, "label", Text("Случайно", "Random"))
    manual = Gtk.RadioButton.new_from_widget(auto)
    ui.set(manual, "label", Text("План", "Plan"))
    for option, icon in ((auto, "media-playlist-shuffle"), (manual, "view-list")):
        option.set_mode(False)
        button_icon(option, icon)
        mode.add(option)
    panel.attach(mode, 0, 3, 2, 1)
    dimensions = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
    dimensions.add(floor_row)
    dimensions.add(rooms_row)
    panel.attach(dimensions, 0, 4, 2, 1)
    plan_bar = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
    plan_field, selector = _labeled_combo(Gtk, Text("План", "Plan"), ui)
    ui.name(selector, Text("Выбор плана", "Select plan"))
    plan_bar.add(plan_field)
    plan_buttons = Gtk.Box(homogeneous=True, spacing=4)
    plan_bar.add(plan_buttons)

    def icon_button(bar, icon, label, *, sensitive=True):
        button = Gtk.Button.new_from_icon_name(icon, Gtk.IconSize.BUTTON)
        button.set_sensitive(sensitive)
        ui.tooltip(button, label)
        ui.name(button, label)
        bar.add(button)
        return button

    edit = icon_button(plan_buttons, "document-edit-symbolic", Text("Редактировать план", "Edit plan"))
    create = icon_button(plan_buttons, "list-add-symbolic", Text("Создать план", "Create plan"))
    delete = icon_button(plan_buttons, "user-trash-symbolic", Text("Удалить план", "Delete plan"))
    import_button = icon_button(plan_buttons, "document-open-symbolic", Text("Импорт плана", "Import plan"))
    export_button = icon_button(plan_buttons, "document-save-as-symbolic", Text("Экспорт плана", "Export plan"))
    plan_summary = Gtk.Label(xalign=0)
    panel.attach(plan_bar, 0, 4, 2, 1)
    panel.attach(plan_summary, 0, 5, 2, 1)
    plan_path = config_dir / "room-plan.json"
    room_plan = None
    panel.attach(world_picker, 0, 1, 2, 1)

    stats_panel, populate_stats = _stats_table(ui)
    tabs.append_page(stats_panel, ui.label(Text("Статистика", "Statistics")))
    summary = Gtk.Label(xalign=0, selectable=True, ellipsize=Pango.EllipsizeMode.MIDDLE)
    fill_row, fill_under, _ = _integer_slider(
        Gtk, slider_style, Text("Заполнять", "Fill"), 0, FILL_TO_GROUND, settings["fill_under"],
        upper_label=Text("до земли", "to ground"), ui=ui,
    )
    ui.tooltip(
        fill_under, Text(
            "Глубина заполнения пустот в блоках вниз от якоря. 0 — не заполнять. В режиме «до земли» опоры проходят "
            "сквозь траву и снег, в воде доходят до дна. Подпорки строятся и без заполнения.",
            "Fill depth in blocks below the anchor. Set to 0 to disable. “To ground” replaces grass and snow "
            "and extends supports to the seabed. Supports are built even without fill.")
    )
    materials, selectors = _appearance_controls(Gtk, settings, seed, "Seed", ui=ui)
    auto_appearance = _appearance_values(selectors)
    plan_structures = settings["plan_structures"]
    panel.attach(materials, 0, 8, 2, 1)
    options = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
    options.add(fill_row)

    def switch_row(key, title, description):
        row = Gtk.Box(spacing=12)
        switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=settings[key])
        ui.name(switch, title)
        ui.tooltip(switch, description)
        row.pack_start(ui.label(title, xalign=0), True, True, 0)
        row.pack_end(switch, False, False, 0)
        options.add(row)
        return row, switch

    roof_row, roof_exit = switch_row(
        "roof_exit", Text("Выход на крышу", "Roof exit"),
        Text("Добавить спуск по лестнице типа 3, если рядом с коридором есть подходящая крыша",
             "Add a type 3 staircase if there is space next to a corridor."))
    _, interior = switch_row(
        "interior", Text("Интерьер", "Interior"),
        Text("Добавить обстановку комнат и декор коридоров в лабиринте", "Furnish rooms and decorate maze corridors"))
    _, monsters = switch_row(
        "monsters", Text("Добавить монстров", "Add mobs"),
        Text("Призвать монстров при постройке лабиринта. Естественное появление мобов сохраняется",
             "Summon mobs during construction. Natural spawning is unaffected."))

    def update_structure(combo):
        castle = combo.get_active_id() not in DUNGEON_STRUCTURES
        fill_row.set_sensitive(castle)
        roof_row.set_sensitive(castle)

    selectors["structure"].connect("changed", update_structure)
    update_structure(selectors["structure"])
    difficulty_row, read_difficulty, difficulty_buttons = _segmented_choice(
        Gtk, Text("Сложность", "Difficulty"), DIFFICULTIES, settings["difficulty"], ui
    )
    monsters.bind_property("active", difficulty_row, "sensitive", GObject.BindingFlags.SYNC_CREATE)
    options.add(difficulty_row)
    panel.attach(options, 0, 9, 2, 1)
    operations_label = Gtk.Label(xalign=0, valign=Gtk.Align.END, vexpand=True, selectable=True)
    panel.attach(operations_label, 0, 10, 2, 1)
    forecast = Gtk.Label(xalign=0)
    ui.tooltip(forecast, Text(
        "Примерное число операций maze. Для режима «до земли» учтён запуск опор. "
        "Дальнейшая кладка выполняется отдельно по тактам.",
        "Estimated maze operations. To ground includes starting the supports. "
        "Construction below the anchor runs separately over subsequent ticks."))

    def update_forecast(*_, reveal=True):
        levels = int(floors.get_value())
        count = int(rooms.get_value())
        rooms_label.set_text(
            tr("Минимум комнат · всего {0}", "Minimum rooms · total {0}").format(_total_rooms(count, levels))
        )
        rooms_hint = tr("Максимум зависит от числа этажей. Обязательные комнаты могут увеличить итоговое число.",
                        "The maximum depends on the number of floors. Required rooms can increase the total.")
        rooms.set_tooltip_text(f"{MAZE_MIN_ROOMS}–{gui_room_limit(levels)}. {rooms_hint}")
        if manual.get_active():
            levels, count = len(room_plan), plan_count(room_plan)
            plan_summary.set_text(tr("Этажей — {0} · Комнат — {1}", "Floors: {0} · Rooms: {1}").format(levels, count))
        estimate = estimate_operations(
            levels, count, seeded=bool(seed.get_text().strip()),
            fill_under=fill_row.get_sensitive() and int(fill_under.get_value()), interior=interior.get_active(),
            monsters=monsters.get_active(),
        )
        if manual.get_active() and monsters.get_active():
            estimate += sum(n * (sum(group[1] for group in extra[0]) - 1)
                            for level in room_plan for kind, _, n, *extra in level if extra and kind != "bedroom")
        icon = "⚠ " if estimate > COMMAND_LIMIT else ""
        forecast.set_text(tr("{0}Прогноз maze ≈ {1} / {2}", "{0}Estimated maze operations ≈ {1} / {2}").format(icon, estimate, COMMAND_LIMIT))
        if reveal:
            forecast.show()
        return estimate

    def apply_plan():
        nonlocal room_plan
        plan = plans[selected]
        room_plan = plan.floors
        seed.set_text(plan.seed_text)
        for key, combo in selectors.items():
            value = plan_structures.get(selected, plan.structure) if key == "structure" else getattr(plan, key)
            combo.set_active_id(value)
        update_forecast()

    def remember_structure(combo):
        if manual.get_active():
            name = selected or ""
            value = combo.get_active_id()
            if selected and value == plans[selected].structure:
                plan_structures.pop(name, None)
            else:
                plan_structures[name] = value

    def change_mode(button=None):
        nonlocal room_plan, auto_seed, auto_appearance
        enabled = manual.get_active()
        if button is not None:
            if enabled:
                auto_seed = seed.get_text()
                auto_appearance = _appearance_values(selectors)
            else:
                seed.set_text(auto_seed)
                for key, combo in selectors.items():
                    combo.set_active_id(auto_appearance[key])
        ui.tooltip(seed, Text(
            "Изменения действуют только на одну генерацию. Постоянный сид задаётся в редакторе плана.",
            "Changes apply to one build. Set the permanent seed in the plan editor."
        ) if enabled and selected is not None else SEED_HINT)
        dimensions.set_visible(not enabled)
        plan_bar.set_visible(enabled)
        plan_summary.set_visible(enabled)
        if enabled and selected is not None:
            apply_plan()
            return
        if enabled:
            if room_plan is None:
                room_plan = initial_room_plan(int(rooms.get_value()), int(floors.get_value()))
            if "" in plan_structures:
                selectors["structure"].set_active_id(plan_structures[""])
        update_forecast()

    def refresh_plans():
        nonlocal room_plan
        with selector.handler_block(selection_handler):
            selector.remove_all()
            for name in plans:
                selector.append(name, name)
            if selected is None:
                selector.append_text(tr("Без названия", "Untitled"))
                selector.set_active(0)
            else:
                selector.set_active_id(selected)
        plan_field.set_sensitive(bool(plans))
        delete.set_sensitive(selected is not None and selected not in demos)
        export_button.set_sensitive(selected is not None)
        room_plan = None
        change_mode()

    def import_plan(parent):
        nonlocal selected
        path = _choose_plan_file(Gtk, parent)
        if not path:
            return None
        name, saved = _single_plan(path)
        if parent is not root and not _confirm_action(
            Gtk, parent, tr("Открыть импортированный план?", "Open imported plan?"),
            tr("Несохранённые изменения текущего плана будут потеряны.",
               "Unsaved changes to the current plan will be lost."), tr("Открыть", "Open")
        ):
            return None
        name = _free_plan_name(name, plans)
        _save_plan_library(plan_path, {**plans, name: saved}, name, demos)
        plans[name] = saved
        selected = name
        refresh_plans()
        history.reset()
        return name, saved

    def export_plan(parent, name, saved):
        if not name:
            raise ValueError(tr("Введите название плана", "Enter a plan name"))
        path = _choose_plan_file(Gtk, parent, name)
        if not path:
            return False
        if path.resolve() in (plan_path.resolve(), settings_path.resolve()):
            raise ValueError(tr("Выберите другой файл", "Choose another file"))
        save_room_plans(path, {name: saved}, name)
        return True

    def transfer_plan(button):
        try:
            if button is import_button:
                if import_plan(root):
                    show(Text("План импортирован", "Plan imported"))
            elif export_plan(root, selected.removeprefix("★ ") if selected in demos else selected, plans[selected]):
                show(Text("План экспортирован", "Plan exported"))
        except (OSError, ValueError) as error:
            show(Text("Ошибка — {0}", "Error — {0}").format(error))

    def select_plan(combo):
        nonlocal selected
        selected = combo.get_active_id()
        apply_plan()
        try:
            _save_plan_library(plan_path, plans, selected, demos)
        except OSError as error:
            show(Text("Не удалось запомнить выбор — {0}", "Could not save selection — {0}").format(error))

    def open_editor(button):
        original = selected if button is edit else None
        plan = room_plan
        if button is create:
            count, levels = int(rooms.get_value()), int(floors.get_value())
            dialog = Gtk.MessageDialog(
                transient_for=root, modal=True, destroy_with_parent=True,
                message_type=Gtk.MessageType.QUESTION,
                text=tr("Какой план создать?", "Which plan would you like to create?"),
            )
            dialog.format_secondary_text(tr(
                "Пустой план — вход, выход и спальня посередине прямого коридора.\n"
                "Текущие настройки — этажей {0}, комнат {1}.",
                "An empty plan has a bedroom halfway along a straight corridor between the entrance and exit.\n"
                "Current settings — floors {0}, rooms {1}.",
            ).format(levels, count))
            dialog.add_button(tr("Отмена", "Cancel"), Gtk.ResponseType.CANCEL)
            dialog.add_button(tr("Пустой", "Empty"), Gtk.ResponseType.OK)
            dialog.add_button(tr("По текущим настройкам", "Use current settings"), Gtk.ResponseType.ACCEPT)
            dialog.set_default_response(Gtk.ResponseType.ACCEPT)
            response = dialog.run()
            dialog.destroy()
            if response == Gtk.ResponseType.OK:
                plan = empty_room_plan()
            elif response == Gtk.ResponseType.ACCEPT:
                plan = initial_room_plan(count, levels)
            else:
                return
        number = 1
        while tr("План {0}", "Plan {0}").format(number) in plans:
            number += 1

        def save(name, result):
            nonlocal selected, plans, original
            if not name:
                raise ValueError(tr("Введите название плана", "Enter a plan name"))
            if name != original and name in plans:
                raise ValueError(tr("План с таким названием уже есть", "A plan with this name already exists"))
            updated = plans.copy()
            if original is not None and original != name:
                del updated[original]
            updated[name] = result
            _save_plan_library(plan_path, updated, name, demos)
            plan_structures.pop(original, None)
            plan_structures.pop(name, None)
            plans, selected = updated, name
            if name == original:
                apply_plan()
            else:
                original = name
                refresh_plans()
            history.reset()
            show(Text("План сохранён", "Plan saved"))

        seed_text = plans[original].seed_text if original is not None else seed.get_text()
        name = original or tr("План {0}", "Plan {0}").format(number)
        if original in demos:
            name = _free_plan_name(original.removeprefix("★ "), plans)
            original = None

        def import_into_editor(parent):
            nonlocal original
            imported = import_plan(parent)
            if imported:
                original = imported[0]
            return imported

        edit_room_plan(Gtk, root, plan, name, seed_text, _appearance_values(selectors), save,
                       settings["plan_preview"], import_plan=import_into_editor, export_plan=export_plan,
                       new_plan=button is create or selected is None)

    def delete_plan(_):
        nonlocal plans, selected
        if selected is None or selected in demos:
            return
        dialog = Gtk.MessageDialog(
            transient_for=root, modal=True, destroy_with_parent=True,
            message_type=Gtk.MessageType.QUESTION, text=tr("Удалить план «{0}»?", "Delete plan “{0}”?").format(selected),
        )
        button_icon(dialog.add_button(tr("Отмена", "Cancel"), Gtk.ResponseType.CANCEL), "window-close")
        button_icon(dialog.add_button(tr("Удалить", "Delete"), Gtk.ResponseType.ACCEPT), "user-trash")
        dialog.set_default_response(Gtk.ResponseType.CANCEL)
        response = dialog.run()
        dialog.destroy()
        if response != Gtk.ResponseType.ACCEPT:
            return
        updated = plans.copy()
        del updated[selected]
        next_name = next((key for key in updated if key not in demos), next(iter(updated), None))
        try:
            _save_plan_library(plan_path, updated, next_name, demos)
        except OSError as error:
            show(Text("Не удалось удалить план — {0}", "Could not delete plan — {0}").format(error))
            return
        plan_structures.pop(selected, None)
        plans, selected = updated, next_name
        refresh_plans()
        history.reset()
        show(Text("План удалён", "Plan deleted"))

    def read_settings():
        return dict(world=world.get_text(), manual=manual.get_active(), selected=selected,
                    floors=int(floors.get_value()), rooms=int(rooms.get_value()), fill=int(fill_under.get_value()),
                    seed=seed.get_text(), appearance=_appearance_values(selectors),
                    auto_seed=auto_seed, auto_appearance=auto_appearance, plan_structures=plan_structures,
                    roof_exit=roof_exit.get_active(), interior=interior.get_active(),
                    monsters=monsters.get_active(), difficulty=read_difficulty())

    def restore_settings(state, _):
        nonlocal auto_seed, auto_appearance
        floors.set_value(state["floors"])
        rooms.set_value(state["rooms"])
        fill_under.set_value(state["fill"])
        if state["selected"] != selected:
            selector.set_active_id(state["selected"])
        (manual if state["manual"] else auto).set_active(True)
        for entry, key in ((world, "world"), (seed, "seed")):
            if entry.get_text() != state[key]:
                entry.set_text(state[key])
                entry.set_position(-1)
        for key, combo in selectors.items():
            combo.set_active_id(state["appearance"][key])
        roof_exit.set_active(state["roof_exit"])
        interior.set_active(state["interior"])
        monsters.set_active(state["monsters"])
        difficulty_buttons[state["difficulty"]].set_active(True)
        # Mode and plan changes also update the inactive mode and per-plan overrides.
        auto_seed, auto_appearance = state["auto_seed"], state["auto_appearance"]
        plan_structures.clear()
        plan_structures.update(state["plan_structures"])

    def change_settings(widget, action):
        # Record all dependent changes (such as clamping the room count) as one step.
        with history.pause():
            action(widget)
        history.record(widget if isinstance(widget, Gtk.Scale) else None)

    selection_handler = selector.connect("changed", change_settings, select_plan)
    manual.connect("toggled", change_settings, change_mode)
    selectors["structure"].connect("changed", remember_structure)
    edit.connect("clicked", open_editor)
    create.connect("clicked", open_editor)
    delete.connect("clicked", delete_plan)
    import_button.connect("clicked", transfer_plan)
    export_button.connect("clicked", transfer_plan)

    def update_room_limit(slider):
        maximum = gui_room_limit(int(slider.get_value()))
        if maximum != rooms.get_adjustment().get_upper():
            rooms.set_range(MAZE_MIN_ROOMS, maximum)
        update_forecast()

    floors.connect("value-changed", change_settings, update_room_limit)
    rooms.connect("value-changed", update_forecast)
    seed.connect("changed", update_forecast)
    fill_under.connect("value-changed", update_forecast)
    interior.connect("notify::active", update_forecast)
    monsters.connect("notify::active", update_forecast)
    roof_exit.connect("notify::active", update_forecast)
    for combo in selectors.values():
        combo.connect("changed", update_forecast)
    update_forecast()

    def record_settings(widget, *_):
        if isinstance(widget, Gtk.RadioButton) and not widget.get_active():
            return
        history.record(widget if isinstance(widget, (Gtk.Entry, Gtk.Scale)) else None)

    for slider in (rooms, fill_under):
        slider.connect("value-changed", record_settings)
    for widget in (world, seed, *selectors.values()):
        widget.connect("changed", record_settings)
    for switch in (interior, monsters, roof_exit):
        switch.connect("notify::active", record_settings)
    for button in difficulty_buttons.values():
        button.connect("toggled", record_settings)

    footer = Gtk.Box(spacing=12)
    status = Gtk.Label(xalign=0)
    progress = Gtk.ProgressBar(valign=Gtk.Align.CENTER, width_request=220)
    percent = Gtk.Label(label="0%", xalign=1, width_chars=5)
    footer.pack_start(forecast, False, False, 0)
    footer.pack_start(summary, True, True, 0)
    footer.pack_start(status, False, False, 0)
    footer.pack_start(progress, False, False, 0)
    footer.pack_start(percent, False, False, 0)
    layout.attach(footer, 0, 2, 2, 1)

    pulsing = False

    def set_progress(value, description):
        nonlocal pulsing
        pulsing = value is None
        if pulsing:
            progress.pulse()
            percent.set_text("…")
        else:
            progress.set_fraction(value / 100)
            percent.set_text(f"{value}%")
        ui.set(status, "label", description)

    def show(text):
        ui.set(summary, "label", text)
        ui.tooltip(summary, text)

    files = {}
    operations = {}
    ground = False

    def update_operations():
        summary_text, warning = operation_summary(operations)
        title = tr("⚠ Команд выше {0}", "⚠ Commands above {0}").format(COMMAND_LIMIT) if warning else tr("Операции · лимит {0}", "Operations · limit {0}").format(COMMAND_LIMIT)
        if ground:
            title += tr(" · фундамент по тактам", " · foundation built over ticks")
        operations_label.set_text(title + "\n" + summary_text)
        operations_label.set_tooltip_text(warning or tr("Верхняя оценка по четырём направлениям", "Upper estimate across four directions"))
        return warning

    def export_zip(button):
        dialog = Gtk.FileChooserNative.new(
            tr("Экспортировать в ZIP", "Export to ZIP"), root, Gtk.FileChooserAction.SAVE,
            tr("Сохранить", "Save"), tr("Отмена", "Cancel"),
        )
        dialog.set_current_name(f"{NAMESPACE}.zip")
        filename = dialog.get_filename() if dialog.run() == Gtk.ResponseType.ACCEPT else None
        dialog.destroy()
        if not filename:
            return
        target = Path(filename if filename.lower().endswith(".zip") else filename + ".zip")
        try:
            if target.exists() and not _confirm_action(
                Gtk, root, tr("Заменить файл?", "Replace file?"), str(target), tr("Заменить", "Replace")
            ):
                return
            _export_datapack_zip(target, files)
        except (OSError, RuntimeError, ValueError) as error:
            show(Text("Ошибка экспорта: {0}", "Export error: {0}").format(error))
        else:
            show(Text("Датапак сохранён в {0}", "Datapack saved to {0}").format(target))

    def install_world(button):
        if not world.get_text().strip():
            choose_world(button)
        folder = world.get_text().strip()
        if not folder:
            return
        try:
            path = Path(folder).expanduser()
            if folder != confirmed_folder and not _confirm_world_folder(Gtk, root, path):
                return
            if not _confirm_install(Gtk, root, operations, folder):
                return
            target = _install_datapack(path, files)
        except (OSError, RuntimeError) as error:
            show(Text("Ошибка установки: {0}", "Installation error: {0}").format(error))
        else:
            show(Text("Датапак установлен в {0}", "Datapack installed in {0}").format(target))
            dialog = Gtk.MessageDialog(
                transient_for=root, modal=True, destroy_with_parent=True,
                message_type=Gtk.MessageType.INFO, buttons=Gtk.ButtonsType.OK,
                text=tr("Датапак успешно установлен", "Datapack installed successfully"),
            )
            button_icon(dialog.get_widget_for_response(Gtk.ResponseType.OK), "emblem-ok")
            dialog.format_secondary_text(
                tr("Папка датапака\n{0}\n\nВ Minecraft выполните команду /reload.", "Datapack folder\n{0}\n\nRun /reload in Minecraft.").format(target)
            )
            dialog.connect("response", lambda window, response: window.destroy())
            dialog.show_all()

    active_process = None
    stopping = False

    def stop_generation(button):
        nonlocal stopping
        if active_process is None or stopping:
            return
        try:
            _stop_gui_build(active_process)
        except (OSError, subprocess.CalledProcessError) as error:
            show(Text("Не удалось остановить генерацию: {0}", "Could not stop generation: {0}").format(error))
            return
        stopping = True
        stop.set_sensitive(False)
        ui.set(status, "label", Text("Остановка…", "Stopping…"))
        show("")

    def check_result(job, updates):
        nonlocal active_process, ground
        finished = job.done()
        latest = None
        while not updates.empty():
            latest = updates.get()
        if isinstance(latest, dict) and not stopping and not finished:
            ui.set(status, "label", Text("Ожидание решения", "Waiting for a decision"))
            show("")
            more = _confirm_more_passes(Gtk, root, **latest)
            if not more and isinstance(latest["missing"], list):
                stop_generation(stop)
            else:
                try:
                    active_process.stdin.write("continue\n" if more else "finish\n")
                    active_process.stdin.flush()
                    ui.set(status, "label", Text("Продолжаем поиск…", "Resuming search…") if more else Text("Сборка найденного варианта…", "Building selected layout…"))
                    show(Text("Идёт сборка датапака…", "Building datapack…"))
                except OSError as error:
                    show(Text("Ошибка продолжения генерации: {0}", "Could not resume generation: {0}").format(error))
                    stop_generation(stop)
        elif isinstance(latest, BuildStage) and not stopping:
            set_progress(latest.percent, latest.description)
            show(Text("Подготовка предпросмотра…", "Preparing preview…") if latest.percent and latest.percent >= 93
                 else Text("Идёт сборка датапака…", "Building datapack…"))
        elif isinstance(latest, tuple) and not stopping:
            done, total, floor, levels = latest
            set_progress(70 * done // total,
                         Text("Этаж {0}/{1} · Проходы {2}/{3}", "Floor {0}/{1} · Passes {2}/{3}").format(floor, levels, done, total))
        elif pulsing and not stopping:
            progress.pulse()
        if not finished:
            return GLib.SOURCE_CONTINUE
        active_process = None
        stop.set_sensitive(False)
        build.set_sensitive(True)
        if stopping:
            set_progress(0, Text("Остановлено", "Stopped"))
            ui.set(hint, "label", Text("Генерация остановлена", "Generation stopped"))
            return GLib.SOURCE_REMOVE
        try:
            report, total = job.result()
            _remove_obsolete_functions(DEFAULT_DATAPACK_DIR / "data" / NAMESPACE / "function")
            _write_files(DEFAULT_DATAPACK_DIR, report["files"])
        except (OSError, RuntimeError, ValueError) as error:
            ui.set(status, "label", Text("Ошибка сборки", "Build error"))
            ui.set(hint, "label", Text("Не удалось создать лабиринт", "Could not create maze"))
            show(str(error).splitlines()[-1])
        else:
            forecast.hide()
            panel_3d.inside.set_active(report["dungeon"])
            panel_3d.set_model(report)
            hint.hide()
            populate_stats(report["rows"])
            operations.update(report["operations"])
            ground = report.get("ground")
            warning = update_operations()
            files.update(report["files"])
            install.set_sensitive(True)
            export.set_sensitive(True)
            set_progress(100, Text("Готово · Нет места для выхода на крышу", "Done · No space for a roof exit")
                         if report.get("no_roof_exit") else Text("Готово · Проходов {0}", "Done · Passes: {0}").format(total))
            show(warning or Text("Датапак готов · Функций: {0} · {1}", "Datapack ready · Functions: {0} · {1}").format(report['functions'], DEFAULT_DATAPACK_DIR))
        return GLib.SOURCE_REMOVE

    def collect_result(process, staging, updates):
        with staging:
            report, total = _read_gui_build(process, updates)
            updates.put(BuildStage(97, Text("Предпросмотр · подготовка модели", "Preview · preparing model")))
            if report["solution_warning"]:
                report["solution_warning"] = Text(*report["solution_warning"])
            prepare_preview(report, stage=lambda value, text: updates.put(BuildStage(value, text)))
            return report, total

    def start(button):
        nonlocal active_process, stopping
        estimate = update_forecast(reveal=False)
        if not _confirm_generation(Gtk, root, estimate):
            return
        command = [sys.executable, str(Path(__file__).resolve()), "--gui-progress"]
        if manual.get_active():
            command.extend(["--room-plan", json.dumps(_plan_payload(room_plan))])
        else:
            command.extend(["--floors", str(int(floors.get_value())),
                            "--rooms", str(int(rooms.get_value()))])
        if fill_row.get_sensitive() and int(fill_under.get_value()):
            depth = int(fill_under.get_value())
            command.extend(["--fill-under", "ground" if depth == FILL_TO_GROUND else str(depth)])
        if monsters.get_active():
            command.extend(["--monsters", "--difficulty", read_difficulty()])
        if not interior.get_active():
            command.append("--no-interior")
        if roof_row.get_sensitive() and roof_exit.get_active():
            command.append("--roof-exit")
        if seed.get_text().strip():
            command.extend(["--seed", seed.get_text().strip()])
        for key, value in _appearance_values(selectors).items():
            if key != "color" or value != "random":
                command.extend(["--" + key.replace("_", "-"), value])
        try:
            active_process, staging = _start_gui_build(command)
        except OSError as error:
            show(Text("Ошибка запуска: {0}", "Launch error: {0}").format(error))
            return
        if manual.get_active() and selected is not None:
            seed.set_text(plans[selected].seed_text)
        stopping = False
        stop.set_sensitive(True)
        build.set_sensitive(False)
        install.set_sensitive(False)
        export.set_sensitive(False)
        files.clear()
        operations.clear()
        operations_label.set_text("")
        operations_label.set_tooltip_text(None)
        view.set_blocks([])
        panel_3d.update_types({})
        ui.set(hint, "label", Text("Идёт генерация…", "Generating…"))
        hint.show()
        populate_stats([])
        show(Text("Идёт сборка датапака…", "Building datapack…"))
        set_progress(0, Text("Подготовка", "Preparing"))
        updates = SimpleQueue()
        job = executor.submit(collect_result, active_process, staging, updates)
        GLib.timeout_add(50, check_result, job, updates)

    build = icon_button(toolbar, "media-playback-start-symbolic", Text("Генерировать", "Generate"))
    build.get_style_context().add_class(Gtk.STYLE_CLASS_SUGGESTED_ACTION)
    build.connect("clicked", start)
    stop = icon_button(toolbar, "media-playback-stop-symbolic", Text("Остановить", "Stop"), sensitive=False)
    stop.connect("clicked", stop_generation)
    toolbar.add(Gtk.Separator(orientation=Gtk.Orientation.VERTICAL))
    install = icon_button(toolbar, "folder-download-symbolic", Text("Инсталлировать", "Install"), sensitive=False)
    install.connect("clicked", install_world)
    export_icon = "org.gnome.ArchiveManager-symbolic"
    if not Gtk.IconTheme.get_default().has_icon(export_icon):
        export_icon = "package-x-generic-symbolic"
    export = icon_button(toolbar, export_icon, Text("Экспортировать в ZIP", "Export to ZIP"), sensitive=False)
    export.connect("clicked", export_zip)
    toolbar.add(Gtk.Separator(orientation=Gtk.Orientation.VERTICAL))
    history = _EditHistory(Gtk, root, toolbar, read_settings, restore_settings, ui)
    try:
        plans, selected, demos = _load_plan_library(plan_path, PROJECT_DIR / "assets/plans")
    except (OSError, ValueError, TypeError) as error:
        plans, selected, demos = {}, None, set()
        plan_bar.set_sensitive(False)
        show(Text("Не удалось загрузить планы — {0}", "Could not load plans — {0}").format(error))

    def change_language(picker):
        code = picker.get_active_id()
        if not code or code == tr("ru", "en"):
            return
        localization.set_language(code)
        ui.refresh()
        if selected is None:
            selector.get_model()[0][0] = tr("Без названия", "Untitled")
        update_forecast(reveal=False)
        if operations:
            update_operations()

    language.connect("changed", change_language)

    def close_window(*_):
        planned = manual.get_active()
        try:
            _save_config(settings_path, {
                "language": language.get_active_id(),
                "world": world.get_text(),
                "manual": planned,
                "plan_structures": plan_structures,
                "plan_preview": settings["plan_preview"],
                "floors": int(floors.get_value()),
                "rooms": int(rooms.get_value()),
                "seed": (auto_seed if planned else seed.get_text()).strip(),
                **(auto_appearance if planned else _appearance_values(selectors)),
                "fill_under": int(fill_under.get_value()),
                "interior": interior.get_active(),
                "monsters": monsters.get_active(),
                "difficulty": read_difficulty(),
                "roof_exit": roof_exit.get_active(),
                "highlights": panel_3d.get_highlights(),
            })
        except OSError as error:
            print(tr("Не удалось сохранить настройки — {0}", "Could not save settings — {0}").format(error), file=sys.stderr)
        finally:
            Gtk.main_quit()

    root.connect("destroy", close_window)
    root.show_all()
    with history.pause():
        refresh_plans()
        if settings["manual"] and plan_bar.get_sensitive():
            manual.set_active(True)
    history.reset()
    with ThreadPoolExecutor(max_workers=1) as executor:
        Gtk.main()
        if active_process is not None and not stopping:
            _stop_gui_build(active_process)


def _fill_depth_arg(value):
    if value == "ground":
        return FILL_TO_GROUND
    if value.isdecimal() and 0 <= int(value) <= MAX_FILL_DEPTH:
        return int(value)
    raise argparse.ArgumentTypeError(f"укажите от 0 до {MAX_FILL_DEPTH} или ground")


def main() -> None:
    if len(sys.argv) == 1:
        run_gui()
        return

    parser = argparse.ArgumentParser(
        description=f"Генератор датапака Minotaurus {VERSION} для Minecraft Java {MC_VERSION}. "
        "Все постройки ориентируются по взгляду игрока."
    )
    parser.add_argument("--gui-progress", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--cli", action="store_true", help="собрать с настройками по умолчанию без окна")
    parser.add_argument(
        "--world",
        type=Path,
        default=None,
        metavar="DIR",
        help=(
            "путь к папке мира (saves/<мир>): датапак устанавливается в "
            "<мир>/datapacks/minotaurus/ (без параметра собирается в "
            "dist/minotaurus/ рядом со скриптом)"
        ),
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
    parser.add_argument("--wall", choices=WALL_BLOCKS, default="stone_bricks", help="материал стен")
    parser.add_argument("--floor-block", choices=(*FLOOR_BLOCKS, "planks"), default="oak_planks", help="материал пола")
    parser.add_argument("--stairs", choices=STAIR_MATERIALS, default="default", help="материал ступеней внутренних лестниц (в Тёмной крепости всегда из незерских кирпичей)")
    parser.add_argument("--wood", choices=WOOD_TYPES, default="default", help="порода дерева для декора")
    parser.add_argument(
        "--color",
        choices=BANNER_COLORS,
        default=None,
        help=(
            "общий цвет флагов, подушек и кроватей ("
            "по умолчанию случайный)"
        ),
    )
    parser.add_argument("--difficulty", choices=DIFFICULTIES, default="normal",
                        help="сложность для --monsters (по умолчанию normal)")
    parser.add_argument(
        "--monsters", action="store_true",
        help="при строительстве призвать монстров в комнатах (кроме спален), тупиковых коридорах, дворах и на крышах. По умолчанию выключено",
    )
    parser.add_argument(
        "--no-interior", dest="interior", action="store_false",
        help="построить лабиринт с открытыми дверными проёмами, без мебели, добычи, декора коридоров, мелких растений и грибов во дворах",
    )
    parser.add_argument("--structure", choices=("castle", "palace", *DUNGEON_STRUCTURES), default="castle",
                        help="тип лабиринта — замок (по умолчанию), дворец в пустыне с полом из тропического дерева в комнатах и пиленого песчаника в коридорах, подземелье или Тёмная крепость (подземелье из незерских кирпичей). "
                             "В подземелье шахта над маяком расчищается до Y=319. "
                             "Параметры --roof-exit и --fill-under действуют в замке и дворце")
    parser.add_argument(
        "--roof-exit", action="store_true",
        help="добавить спуск из коридора на подходящую нижнюю крышу по лестнице типа 3",
    )
    parser.add_argument(
        "--fill-under", nargs="?", type=_fill_depth_arg,
        default=0, const=1, metavar="N|ground",
        help=f"глубина заполнения пустот вниз от якоря (0–{MAX_FILL_DEPTH} блоков, ground — до земли или дна водоёма, "
             "по умолчанию 0 — не заполнять, без числа — 1)",
    )
    parser.add_argument(
        "--floors", "--floor", type=int, default=MAZE_DEFAULT_FLOORS, metavar="N",
        help=f"число этажей (по умолчанию {MAZE_DEFAULT_FLOORS}, на одном этаже лестниц нет)",
    )
    parser.add_argument(
        "--rooms",
        type=int,
        default=None,
        metavar="N",
        help=(
            "минимальное число комнат на всех этажах, не считая коридоров (по умолчанию "
            f"минимально необходимое — {MAZE_MIN_ROOMS}: по одной каждого "
            f"типа — {MAZE_ROOM_TYPES_TEXT}); каждый тип комнаты встречается "
            "хотя бы раз. На каждом этаже ровно одна спальня. Для спален и заполнения торцов число комнат может превышать --rooms. "
            "Каждые 4 комнаты сверх минимума добавляют двор и, при нескольких этажах, мост"
        ),
    )
    parser.add_argument("--room-plan", type=json.loads, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.room_plan is not None:
        try:
            if isinstance(args.room_plan, dict):
                args.room_plan = DesignedPlan(**args.room_plan)
            args.rooms = plan_count(args.room_plan)
            args.floors = len(args.room_plan)
        except (ValueError, TypeError) as error:
            parser.error(str(error))
    if args.structure in DUNGEON_STRUCTURES:
        args.fill_under = 0
        args.roof_exit = False
    if args.floors < 1:
        parser.error("--floors должно быть не меньше 1")
    if args.room_plan is None and args.rooms is not None and args.rooms < MAZE_MIN_ROOMS:
        parser.error(
            f"--rooms должно быть не меньше {MAZE_MIN_ROOMS} "
            f"(по одной комнате каждого типа: {MAZE_ROOM_TYPES_TEXT}); "
            "коридоры не считаются"
        )
    if args.world is not None:
        if not args.world.is_dir():
            parser.error(f"--world: папка мира не найдена: {args.world}")
        datapack_dir = args.world / "datapacks" / NAMESPACE
    else:
        datapack_dir = DEFAULT_DATAPACK_DIR

    print(
        f"Minotaurus v{VERSION} | Minecraft Java {MC_VERSION} "
        f"| формат датапака {PACK_FORMAT}"
    )
    if args.seed is not None:
        print(f"Seed: {args.seed}")
    if args.color is not None:
        print(f"Цвет декора: {args.color}")
    rooms_count = args.rooms if args.rooms is not None else MAZE_MIN_ROOMS
    total = rooms_count if args.room_plan is not None else _total_rooms(rooms_count, args.floors)
    print(f"Этажей: {args.floors}, всего комнат без коридоров и лестниц: {total}")
    if total > rooms_count:
        print(f"Дополнительных комнат сверх --rooms: {total - rooms_count}")
    stats: dict = {}
    progress = ProgressBar(
        f"Генерация лабиринта ({args.floors} эт., {total} комнат всего)"
    )
    all_levels = range(1, args.floors + 1)
    levels = all_levels
    per_floor = _passes_per_floor(args.floors)

    def report_pass(done, attempts):
        # Отсчитываем от конца текущей серии: в ней могут быть пропуски этажей.
        remaining = (attempts - done) // per_floor
        floor = levels[len(levels) - remaining - 1]
        print(f"MINOTAURUS_PROGRESS {done} {attempts} {floor} {args.floors}", flush=True)

    def report_stage(value, description):
        print("MINOTAURUS_STAGE", json.dumps([value, description.translations]), flush=True)

    def ask_retry(missing, extra):
        nonlocal levels
        if not args.gui_progress:
            if not isinstance(missing, str):
                return False
            progress.close()
            print(missing, file=sys.stderr)
            if not sys.stdin.isatty():
                return False
            print(f"Продолжить поиск ещё на {extra} проходов? [д/Н] ", end="", file=sys.stderr, flush=True)
            return sys.stdin.readline().strip().lower() in ("д", "да", "y", "yes")
        levels = missing if isinstance(missing, list) and missing else all_levels
        print("MINOTAURUS_RETRY", json.dumps(dict(missing=missing, extra=extra)), flush=True)
        return sys.stdin.readline().strip() == "continue"

    try:
        paths = write_datapack(
            datapack_dir,
            args.seed,
            rooms_count,
            stats,
            args.color,
            progress=report_pass if args.gui_progress else progress.update,
            retry=ask_retry,
            stage=report_stage if args.gui_progress else _ignore_stage,
            floors=args.floors, room_plan=args.room_plan,
            interior=args.interior,
            monsters=args.monsters, structure=args.structure, difficulty=args.difficulty,
            roof_exit=args.roof_exit, fill_under=args.fill_under, wall=args.wall, floor=args.floor_block,
            wood=args.wood, stairs=args.stairs,
        )
    finally:
        progress.close()
    functions_count = sum(1 for p in paths if p.suffix == ".mcfunction")
    if args.gui_progress:
        rows = [(name.translations, count, items) for name, count, items in _chest_rows(stats)]
        report = {"rows": rows, "functions": functions_count, "path": str(datapack_dir)}
        report["files"] = [str(path.relative_to(datapack_dir)) for path in paths]
        report["operations"] = stats["maze"]["operations"]
        report["ground"] = args.fill_under == FILL_TO_GROUND
        report["stair_markers"] = stats["maze"]["stair_markers"]
        report["passages"] = stats["maze"]["passages"]
        report["markers"] = stats["maze"]["markers"]
        report["no_roof_exit"] = args.roof_exit and not stats["maze"]["roof_exit"]
        regions = stats["maze"]["regions"]
        from preview.maze_preview import preview_data
        east = datapack_dir / "data" / NAMESPACE / "function" / f"{FUNCTION_NAME}_east.mcfunction"
        report_stage(93, Text("Предпросмотр · расстановка блоков", "Preview · placing blocks"))
        with east.open(encoding="utf-8") as commands:
            report.update(preview_data(commands, regions, stats["maze"]["floor_ys"], report["markers"],
                                       STRUCTURE_MATERIALS.get(args.structure, (args.wall, args.floor_block))[0],
                                       args.structure in DUNGEON_STRUCTURES, stage=report_stage))
        if report["solution_warning"]:
            report["solution_warning"] = report["solution_warning"].translations
        print("MINOTAURUS_RESULT", json.dumps(report))
        return
    if args.roof_exit and not stats["maze"]["roof_exit"]:
        print("Нет подходящего места для выхода на крышу.")
    if operations := stats.get("maze", {}).get("operations"):
        summary, warning = operation_summary(operations)
        print(f"Операции · {summary} · лимит {COMMAND_LIMIT}")
        if args.fill_under == FILL_TO_GROUND:
            print("Ниже якоря фундамент строится и удаляется постепенно в следующие игровые такты.")
        if warning:
            print(f"Предупреждение! {warning}", file=sys.stderr)
    print("Готово:")
    for path in paths:
        print(f"       {path}")
    print(f"Добавлено функций: {functions_count}")
    for line in _format_chest_stats(stats):
        print(line)
    if args.world is not None:
        print(f"Датапак установлен в мир: {datapack_dir}")
    else:
        print(f"Скопируйте папку {datapack_dir} в saves/<мир>/datapacks.")
    print(
        f"В игре: /reload, затем /function {NAMESPACE}:{FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{DEMAZE_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{BEDROOM_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{CORRIDOR_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{CORRIDOR2_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{CORRIDOR3_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{CORRIDOR4_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{CORRIDOR5_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{COURTYARD_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{COURTYARD2_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{COURTYARD3_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{COURTYARD4_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{MAZE_YARD_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{MAZE_YARD2_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{MAZE_YARD3_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{MAZE_YARD4_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{MAZE_YARD5_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{MINOTAUR_YARD}, "
        f"/function {NAMESPACE}:{COURTYARD5_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{SHOOTING_RANGE}, "
        f"/function {NAMESPACE}:{TRAINING_HALL}, "
        f"/function {NAMESPACE}:{STAIRCASE_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{STAIRCASE2_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{BRIDGE_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{BRIDGE2_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{BRIDGE3_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{STAIRCASE3_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{LIBRARY_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{LIVING_ROOM_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{WAREHOUSE_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{KITCHEN_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:forge, "
        f"/function {NAMESPACE}:{LABORATORY_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{ARMORY_FUNCTION_NAME} "
        f"или /function {NAMESPACE}:{BARRACKS_FUNCTION_NAME}"
    )


if __name__ == "__main__":
    main()
