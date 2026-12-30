"""Read optional vanilla textures locally. No game files are bundled or extracted."""

from functools import lru_cache
from io import BytesIO
import json
import os
from pathlib import Path
import sys
from zipfile import BadZipFile, ZipFile
from zlib import error as ZlibError


VERSION = "26.4.1"


@lru_cache(None)
def game_root():
    root = Path(os.environ.get("APPDATA", Path.home())) / ".minecraft"
    if sys.platform == "darwin":
        root = Path.home() / "Library/Application Support/minecraft"
    return root


@lru_cache(None)
def russian_names():
    root = game_root()
    try:
        version = root / "versions" / VERSION / (VERSION + ".json")
        index = json.loads(version.read_text(encoding="utf-8"))["assets"]
        assets = root / "assets"
        files = json.loads((assets / "indexes" / (index + ".json")).read_text(encoding="utf-8"))
        digest = files["objects"]["minecraft/lang/ru_ru.json"]["hash"]
        names = json.loads((assets / "objects" / digest[:2] / digest).read_text(encoding="utf-8"))
        return names if isinstance(names, dict) else {}
    except (OSError, KeyError, ValueError, TypeError):
        return {}


@lru_cache(None)
def archive():
    try:
        return ZipFile(game_root() / "versions" / VERSION / (VERSION + ".jar"))
    except (OSError, BadZipFile):
        return None


@lru_cache(None)
def english_names():
    jar = archive()
    if jar is None:
        return {}
    try:
        names = json.loads(jar.read("assets/minecraft/lang/en_us.json"))
        return names if isinstance(names, dict) else {}
    except (OSError, KeyError, ValueError, BadZipFile, ZlibError):
        return {}


# Forked preview workers must not share the archive's file position.
if hasattr(os, "register_at_fork"):
    os.register_at_fork(after_in_child=archive.cache_clear)


@lru_cache(None)
def pixels(name, source_width=16, source_height=16):
    """First frame, bottom row first. Transparent pixels are None."""
    jar = archive()
    if jar is None:
        return ()
    try:
        import cairo
        data = jar.read("assets/minecraft/textures/" + name + ".png")
    except (ImportError, KeyError, OSError, BadZipFile, ZlibError):
        return ()
    try:
        image = cairo.ImageSurface.create_from_png(BytesIO(data))
    except (cairo.Error, OSError):
        return ()
    if image.get_width() != source_width or image.get_height() < source_height:
        return ()
    values = image.get_data().cast("I")
    opaque = image.get_format() == cairo.FORMAT_RGB24
    return tuple(((v >> 16) & 255, (v >> 8) & 255, v & 255) if opaque or v >> 24 >= 128 else None
                 for y in reversed(range(source_height))
                 for v in values[y*source_width:(y+1)*source_width])


@lru_cache(None)
def runs(name, width=16, height=16, *, source_size=(16, 16)):
    """Downsample visible pixels and merge adjacent pixels into horizontal strips."""
    sw, sh = source_size
    data = pixels(name, sw, sh)
    if not data:
        return ()
    result = []
    for y in range(height):
        for x in range(width):
            samples = [data[j*sw+i] for j in range(y*sh//height, (y+1)*sh//height)
                       for i in range(x*sw//width, (x+1)*sw//width)]
            colors = list(filter(None, samples))
            if len(colors)*3 < len(samples):
                continue
            color = tuple(sum(c)//len(c) for c in zip(*colors))
            if result:
                u, v, w, prev = result[-1]
                if v == y and u+w == x and prev == color:
                    result[-1] = u, v, w+1, color
                    continue
            result.append((x, y, 1, color))
    return tuple(result)


def material_textures(woods):
    """Map generated blocks to the base texture sampled by their faces."""
    result = {name: name for name in (
        "mossy_stone_bricks", "mossy_cobblestone",
        "cracked_stone_bricks", "cracked_deepslate_bricks", "cracked_nether_bricks", "chiseled_nether_bricks",
        "stone", "smooth_stone", "chiseled_stone_bricks", "gravel", "sand", "moss_block", "glass",
        "nether_wart_block", "warped_wart_block", "dripstone_block", "brown_mushroom_block", "red_mushroom_block", "mushroom_stem",
        "glow_lichen", "shroomlight", "sea_lantern", "soul_sand", "netherrack", "packed_ice", "gold_block", "iron_block",
        "diamond_block", "redstone_block", "crafting_table_top", "cartography_table_top",
        "smoker_top", "smoker_side", "smithing_table_top", "smithing_table_bottom",
        "furnace_top", "blast_furnace_top", "furnace_side", "blast_furnace_side",
        "piston_top_sticky", "piston_bottom", "jukebox_top", "barrel_top", "barrel_bottom",
        "hay_block_top", "target_top", "carved_pumpkin", "pumpkin_top",
        "bookshelf", "mycelium_top", "dirt_path_top", "dirt", "sandstone_top", "cut_sandstone", "chiseled_sandstone", "obsidian")}
    result.update(waxed_copper_block="copper_block", block_display="copper_block",
                  waxed_copper_bulb="copper_bulb_lit", waxed_cut_copper_stairs="cut_copper",
                  crafting_table="crafting_table_front", cartography_table="cartography_table_side1",
                  smoker="smoker_front", smithing_table="smithing_table_front",
                  furnace="furnace_front", blast_furnace="blast_furnace_front", water="water_still",
                  carved_pumpkin_side="pumpkin_side",
                  hay_block="hay_block_side", target="target_side",
                  barrel="barrel_side", jukebox="jukebox_side", mycelium="mycelium_side",
                  dirt_path="dirt_path_side", sticky_piston="piston_side", piston_head="piston_top_sticky",
                  stone_pressure_plate="stone", magma_block="magma", lava="lava_still", snow_block="snow")
    for base in ("stone", "cobblestone", "stone_brick", "brick", "deepslate_brick",
                 "nether_brick", "sandstone", "smooth_sandstone"):
        name = base+"s" if base.endswith("brick") else base
        path = "sandstone_top" if name == "smooth_sandstone" else name
        result[name] = path
        for suffix in ("stairs", "slab", "wall"):
            result[base+"_"+suffix] = path
    result.update(iron_door_top="iron_door_top", iron_door_bottom="iron_door_bottom")
    for wood in woods:
        for suffix in ("button", "pressure_plate", "planks", "stairs", "slab", "fence", "shelf"):
            result[wood+"_"+suffix] = wood+"_planks"
        for suffix in ("log", "trapdoor", "door_top", "door_bottom"):
            result[wood+"_"+suffix] = wood+"_"+suffix
    return result


def normalized(data):
    """Separate the mean colour from the texture for distance fading and lighting."""
    colors = list(filter(None, data))
    base = tuple(max(1, round(sum(channel)/len(colors))) for channel in zip(*colors))
    texels = tuple(tuple(max(1, min(255, round(c*128/b))) for c, b in zip(color, base))
                   if color else (0, 0, 0) for color in data)
    return base, texels
