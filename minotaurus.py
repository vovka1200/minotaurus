#!/usr/bin/env python3
"""
Генератор датапака minotaurus (Minecraft Java 26.4.1, формат датапака 129).

Скрипт собирает готовый датапак в папке dist/minotaurus/:
    dist/minotaurus/pack.mcmeta
    dist/minotaurus/data/minotaurus/function/maze.mcfunction
    dist/minotaurus/data/minotaurus/function/bedroom.mcfunction
    dist/minotaurus/data/minotaurus/function/corridor_type1.mcfunction
    dist/minotaurus/data/minotaurus/function/corridor_type2.mcfunction

Папку dist/minotaurus/ можно скопировать в saves/<мир>/datapacks.
В игре: /reload, затем /function minotaurus:maze, /function minotaurus:bedroom
или /function minotaurus:corridor_type1.

Функция minotaurus:maze — заглушка, которая выводит версию генератора.
Функция minotaurus:bedroom строит спальню в заданной стороне от игрока
(по умолчанию восточнее, --face east|south|west|north).
Функция minotaurus:corridor_type1 строит коридор типа 1 в той же стороне.
Функция minotaurus:corridor_type2 строит коридор типа 2 (3x3x4, пол и потолок).

Использование:
    python3 minotaurus.py                  # собрать датапак в папку dist/minotaurus/
    python3 minotaurus.py --datapack DIR   # собрать датапак в указанную папку
    python3 minotaurus.py --face north     # спальня севернее игрока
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
CORRIDOR_MIN_LENGTH = 3
CORRIDOR_MAX_LENGTH = 15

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


def rel(face: str, forward: int, up: int, right: int) -> str:
    """Относительные координаты (~ ~ ~) с учётом стороны света face."""
    fx, fz, rx, rz = FACE_VECTORS[face]
    return f"~{forward * fx + right * rx} ~{up} ~{forward * fz + right * rz}"


def rel_block_center(
    face: str, forward: int, up: int, right: int, offset: tuple[float, float, float]
) -> str:
    """Центр блока со смещением внутри него относительно выровненной позиции.

    Используется после align xyz: отсчёт идёт от угла блока игрока, затем
    добавляются целые смещения блока и offset внутри блока.
    """
    fx, fz, rx, rz = FACE_VECTORS[face]
    x = forward * fx + right * rx + offset[0]
    y = up + offset[1]
    z = forward * fz + right * rz + offset[2]
    return f"~{x:g} ~{y:g} ~{z:g}"


def rel_centered(face: str, forward: int, up: int, right: int) -> str:
    """Центр блока (смещение +0.5 по X и Z) относительно игрока."""
    fx, fz, rx, rz = FACE_VECTORS[face]
    x = forward * fx + right * rx + 0.5
    z = forward * fz + right * rz + 0.5
    return f"~{x:g} ~{up} ~{z:g}"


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


def bedroom_structure_commands(face: str = "east") -> list[str]:
    """Строит саму спальню: оболочку, дверь, окно и мебель.

    Координаты относительны игрока и повёрнуты по стороне света face:
    вперёд — направление от игрока, вправо — по часовой стрелке от него.
    Внутри комнаты forward=2..4, right=-1..1, высота y=0..3 (4 блока).
    """
    door_facing = rotate_facing(face, "east")
    exit_facing = rotate_facing(face, "west")
    p = lambda f, u, r: rel(face, f, u, r)  # noqa: E731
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
        "# Справа от кровати — сундук лицом к выходу",
        f"setblock {p(4, 0, 1)} minecraft:chest[facing={exit_facing},type=single,waterlogged=false]",
    ]


def bedroom_cobweb_commands(
    rng: random.Random | None = None, face: str = "east"
) -> list[str]:
    """Вешает 1–3 паутины в случайных верхних углах комнаты (высота y=3)."""
    def mask_commands(mask: int) -> list[str]:
        return [
            f"setblock {rel(face, fwd, 3, right)} minecraft:cobweb"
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
                    f"run setblock {rel(face, fwd, 3, right)} minecraft:cobweb"
                )
    return commands


def bedroom_clock_commands(
    rng: random.Random | None = None, face: str = "east"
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
        face, 3, 2, -1, FRAME_CENTER_OFFSETS[facing]
    )
    summon = (
        f"execute align xyz positioned {center} run "
        "summon minecraft:item_frame ~ ~ ~ "
        "{block_pos:[I;0,0,0],"
        f"Facing:{facing_byte}b,"
        'Item:{id:"minecraft:clock",count:1}}'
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
    rng: random.Random | None = None, face: str = "east"
) -> list[str]:
    """Ставит кровать у дальней стены случайного цвета, изголовьем к окну.

    Если передан rng (--seed), цвет выбирается при сборке датапака,
    иначе — в игре командой random value.
    """
    bed_facing = rotate_facing(face, "east")
    foot = rel(face, 3, 0, 0)
    head = rel(face, 4, 0, 0)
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
    rng: random.Random | None = None, face: str = "east"
) -> list[str]:
    """Ставит на берёзовый блок случайные свечи (цвет и количество 1–4)."""
    pos = rel(face, 4, 1, -1)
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


def armor_stand_nbt(armor: tuple[str, ...], bits: int, yaw: int = 90) -> str:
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
    return (
        f"{{PersistenceRequired:1b,Rotation:[{yaw}f,0f],"
        f"equipment:{{{items}}}}}"
    )


def bedroom_armor_commands(
    rng: random.Random | None = None, face: str = "east"
) -> list[str]:
    """Ставит стойку для брони в углу справа от входа со случайной бронёй."""
    # align xyz выравнивает позицию по сетке блоков, positioned — по центру
    # блока: иначе summon использует дробную позицию игрока и стойка съезжает.
    pos = rel_centered(face, 2, 0, 1)
    summon = f"execute align xyz positioned {pos} run summon minecraft:armor_stand ~ ~ ~"
    yaw = ARMOR_STAND_YAWS[face]
    if rng is not None:
        armor = rng.choice(ARMOR_SETS)
        bits = rng.randint(1, 15)
        return [
            "# Стойка со случайной бронёй в углу справа от входа",
            f"{summon} {armor_stand_nbt(armor, bits, yaw)}",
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
            nbt = armor_stand_nbt(armor, bits, yaw)
            commands.append(
                f"execute align xyz positioned {pos} "
                f"if data storage {storage} "
                f"{{armor_set:{set_index},armor_bits:{bits}}} "
                f"run summon minecraft:armor_stand ~ ~ ~ {nbt}"
            )
    return commands


def corridor_cobweb_commands(
    face: str, length: int, rng: random.Random | None = None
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
    storage = f"{NAMESPACE}:{CORRIDOR_FUNCTION_NAME}"

    def mask_commands(mask: int) -> list[str]:
        return [
            f"setblock {rel(face, fwd, 3, right)} minecraft:cobweb"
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
        f"run random value 0..3 {NAMESPACE}:corridor_cobweb_count",
    ]
    for count in range(1, 4):
        masks = masks_by_count[count]
        commands.append(
            f"execute if data storage {storage} {{cobweb_count:{count}}} "
            f"run execute store result storage {storage} cobweb_pick int 1 "
            f"run random value 1..{len(masks)} {NAMESPACE}:corridor_cobweb_pick"
        )
        for pick_index, mask in enumerate(masks, start=1):
            for bit, (fwd, right) in enumerate(corners):
                if mask & (1 << bit):
                    commands.append(
                        f"execute if data storage {storage} "
                        f"{{cobweb_count:{count},cobweb_pick:{pick_index}}} "
                        f"run setblock {rel(face, fwd, 3, right)} minecraft:cobweb"
                    )
    return commands


def corridor_structure_commands(face: str, length: int) -> list[str]:
    """Строит коридор типа 1: ширина внутри 3, длина внутри length блоков.

    Координаты относительны игрока и повёрнуты по стороне света face:
    вперёд — направление от игрока, вправо — по часовой стрелке от него.
    Внутри коридора forward=2..length+1, right=-1..1, высота y=0..3.
    Пол, стены, потолок, основание и подпол — как у спальни.
    Вход и выход — проёмы по центру узких стен (1 блок шириной, 2 высотой).
    """
    end = length + 1
    outer_far = length + 2
    enter_torch_facing = rotate_facing(face, "east")
    exit_torch_facing = rotate_facing(face, "west")
    p = lambda f, u, r: rel(face, f, u, r)  # noqa: E731
    return [
        f"fill {p(1, -2, -2)} {p(outer_far, -2, 2)} minecraft:stone_bricks",
        f"fill {p(1, -1, -2)} {p(outer_far, -1, 2)} minecraft:stone_bricks",
        f"fill {p(2, -1, -1)} {p(end, -1, 1)} minecraft:oak_planks",
        f"fill {p(1, 0, -2)} {p(outer_far, 3, 2)} minecraft:stone_bricks",
        f"fill {p(2, 0, -1)} {p(end, 3, 1)} minecraft:air",
        f"fill {p(1, 4, -2)} {p(outer_far, 4, 2)} minecraft:stone_bricks",
        f"setblock {p(1, 0, 0)} minecraft:air",
        f"setblock {p(1, 1, 0)} minecraft:air",
        f"setblock {p(outer_far, 0, 0)} minecraft:air",
        f"setblock {p(outer_far, 1, 0)} minecraft:air",
        "# Факелы внутри над проёмами (на стенах над проёмами)",
        f"setblock {p(2, 2, 0)} minecraft:wall_torch[facing={enter_torch_facing}]",
        f"setblock {p(end, 2, 0)} minecraft:wall_torch[facing={exit_torch_facing}]",
    ]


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


def corridor_type2_structure_commands(face: str = "east") -> list[str]:
    """Строит коридор типа 2: 3x3x4 со стенами и проёмами 1x2 в каждой стене.

    Внутренний объём forward=2..4, right=-1..1, высота y=0..3 (4 блока).
    Подпол (y=-2) и основание под стенами (y=-1) — каменный кирпич,
    пол внутри (y=-1) — дубовые доски, стены (forward=1/5, right=±2,
    y=0..3) и потолок (y=4) — каменный кирпич.
    В середине каждой из четырёх стен — проём 1 блок шириной и 2 высотой.
    """
    p = lambda f, u, r: rel(face, f, u, r)  # noqa: E731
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
    rng: random.Random | None = None, face: str = "east"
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
            f"setblock {rel(face, fwd, 3, right)} minecraft:cobweb"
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
    rng: random.Random | None = None, face: str = "east"
) -> list[str]:
    """Вешает фонарь по середине потолка с вероятностью 0.5."""
    storage = f"{NAMESPACE}:{CORRIDOR2_FUNCTION_NAME}"
    pos = rel(face, 3, 3, 0)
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


def generate_bedroom_commands(
    seed: int | None = None, face: str = "east"
) -> list[str]:
    """Возвращает строки функции minotaurus:bedroom.

    seed — если задан, случайные элементы (кровать, свечи, броня)
    выбираются детерминированно при сборке датапака.
    face — сторона света, в которой от игрока строится спальня.
    """
    rng = random.Random(seed) if seed is not None else None
    commands = [
        f"# Спальня {NAMESPACE}:{BEDROOM_FUNCTION_NAME}, "
        f"версия генератора {VERSION}",
        f"# Face: {face}",
    ]
    if seed is not None:
        commands.append(f"# Seed: {seed}")
    commands += bedroom_structure_commands(face)
    commands += bedroom_cobweb_commands(rng, face)
    commands += bedroom_clock_commands(rng, face)
    commands += bedroom_bed_commands(rng, face)
    commands += bedroom_candles_commands(rng, face)
    commands += bedroom_armor_commands(rng, face)
    return commands


def write_datapack(
    datapack_dir: Path, seed: int | None = None, face: str = "east"
) -> list[Path]:
    """Создаёт готовый к установке датапак и возвращает пути к его файлам."""
    meta_path = datapack_dir / "pack.mcmeta"
    function_dir = datapack_dir / "data" / NAMESPACE / "function"
    maze_path = function_dir / f"{FUNCTION_NAME}.mcfunction"
    bedroom_path = function_dir / f"{BEDROOM_FUNCTION_NAME}.mcfunction"
    corridor_path = function_dir / f"{CORRIDOR_FUNCTION_NAME}.mcfunction"
    corridor2_path = function_dir / f"{CORRIDOR2_FUNCTION_NAME}.mcfunction"
    function_dir.mkdir(parents=True, exist_ok=True)
    # Устаревшая вспомогательная макро-функция: удаляем, если осталась.
    (function_dir / f"{BEDROOM_FUNCTION_NAME}_clock.mcfunction").unlink(
        missing_ok=True
    )
    meta_path.write_text(
        pack_mcmeta(f"Minotaurus v{VERSION}"), encoding="utf-8"
    )
    maze_path.write_text(
        "\n".join(generate_commands()) + "\n", encoding="utf-8"
    )
    bedroom_path.write_text(
        "\n".join(generate_bedroom_commands(seed, face)) + "\n", encoding="utf-8"
    )
    corridor_path.write_text(
        "\n".join(generate_corridor_commands(seed, face)) + "\n",
        encoding="utf-8",
    )
    corridor2_path.write_text(
        "\n".join(generate_corridor_type2_commands(seed, face)) + "\n",
        encoding="utf-8",
    )
    return [
        meta_path,
        maze_path,
        bedroom_path,
        corridor_path,
        corridor2_path,
    ]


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
            "зерно случайности: кровать, свечи, паутина, часы, броня, длина "
            "коридора, паутина и фонарь выбираются "
            "детерминированно при сборке (без него — случайно в игре)"
        ),
    )
    parser.add_argument(
        "--face",
        choices=FACE_NAMES,
        default="east",
        help=(
            "сторона света, в которой от игрока строятся спальня и коридоры "
            "(по умолчанию east)"
        ),
    )
    args = parser.parse_args()
    datapack_dir = args.datapack or DEFAULT_DATAPACK_DIR

    print(
        f"Minotaurus v{VERSION} | Minecraft Java {MC_VERSION} "
        f"| формат датапака {PACK_FORMAT}"
    )
    if args.seed is not None:
        print(f"Seed: {args.seed}")
    print(f"Face: {args.face}")
    paths = write_datapack(datapack_dir, args.seed, args.face)
    functions_count = sum(1 for p in paths if p.suffix == ".mcfunction")
    print("Готово:")
    for path in paths:
        print(f"       {path}")
    print(f"Добавлено функций: {functions_count}")
    if args.datapack is None:
        print(f"Скопируйте папку {datapack_dir} в saves/<мир>/datapacks.")
    print(
        f"В игре: /reload, затем /function {NAMESPACE}:{FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{BEDROOM_FUNCTION_NAME}, "
        f"/function {NAMESPACE}:{CORRIDOR_FUNCTION_NAME} "
        f"или /function {NAMESPACE}:{CORRIDOR2_FUNCTION_NAME}"
    )


if __name__ == "__main__":
    main()
