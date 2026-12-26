"""Small models for furnishings in the generated maze commands."""

import math
from itertools import groupby
import re

from . import resources

# The prepared face mask travels through a float vertex attribute. Bits 6..20
# hold three lengths in sixteenths of a block, distinct from stair octants.
BOX = 1 << 21
EMISSIVE = 1 << 22
# Tilted boxes show all sides, so their two low bits can store the facing.
TILTED = 1 << 23
TILT_SIN, TILT_COS = math.sin(math.pi/8), math.cos(math.pi/8)
DIRECTIONS = {"south": (0, 1), "west": (-1, 0), "north": (0, -1), "east": (1, 0)}
# Direction of the supporting wall, opposite the front of the object.
WALL = {"west": 1, "east": 2, "north": 4, "south": 8}
FRAME_FACING = {1: "up", 2: "north", 3: "south", 4: "west", 5: "east"}
WOOD = (145, 94, 48)
DARK = (80, 52, 33)
METAL = (90, 91, 94)
GLOW = (255, 195, 64)


DYE_COLORS = {
    "white": (249, 255, 254), "orange": (249, 128, 29),
    "magenta": (199, 78, 189), "light_blue": (58, 179, 218),
    "yellow": (254, 216, 61), "lime": (128, 199, 31),
    "pink": (243, 139, 170), "gray": (71, 79, 82),
    "light_gray": (157, 157, 151), "cyan": (22, 156, 156),
    "purple": (137, 50, 184), "blue": (60, 68, 170),
    "brown": (131, 84, 50), "green": (94, 124, 22),
    "red": (176, 46, 38), "black": (29, 29, 33),
}


def box(x, y, z, width, height, depth, color=None, *, emissive=False):
    """Centre relative to the bottom centre of the anchor cell, in pixels."""
    mask = BOX | 63 | ((width-1) << 6) | ((height-1) << 11) | ((depth-1) << 16)
    if emissive:
        mask |= EMISSIVE
    return x/16, y/16-0.5, z/16, mask, color


def oriented(facing):
    dx, dz = DIRECTIONS[facing]

    def part(u, y, v, w, h, d, color=None, *, emissive=False):
        if dx:
            w, d = d, w
        return box(u*dz+v*dx, y, v*dz-u*dx, w, h, d, color, emissive=emissive)

    return part


def item_color(item):
    for name, color in (
        ("diamond", (66, 228, 219)), ("gold", GLOW), ("clock", GLOW),
        ("emerald", (37, 202, 97)), ("lapis", (49, 80, 180)),
        ("amethyst", (165, 116, 214)), ("copper", (192, 106, 73)),
        ("iron", (201, 208, 212)), ("chainmail", METAL), ("quartz", (244, 238, 224)),
        ("netherite", (62, 55, 59)), ("leather", WOOD), ("redstone", (180, 28, 20)),
        ("bread", (223, 157, 59)), ("carrot", (250, 121, 21)), ("apple", (204, 39, 29)),
    ):
        if name in item:
            return color
    return (165, 79, 45)


def entity_model(command, height):
    match = re.match(
        r"execute align xyz positioned ~(\S*) ~(\S*) ~(\S*) run summon minecraft:"
        r"(painting|item_frame|armor_stand|cushion|block_display) ~ ~ ~ (.*)", command)
    if not match:
        return None
    x, y, z = (float(v or 0) for v in match.group(1, 2, 3))
    pos = math.floor(x), math.floor(y)+height, math.floor(z)
    kind, data = match.group(4, 5)
    facing = None
    if kind == "painting":
        facing = tuple(DIRECTIONS)[int(re.search(r"facing:(\d)b", data)[1])]
    elif kind == "item_frame":
        facing = FRAME_FACING[int(re.search(r"Facing:(\d)b", data)[1])]
    return pos, list(entity_parts(kind, data, facing)), kind, WALL.get(facing, 0)


def entity_parts(kind, data, facing):
    if kind == "armor_stand":
        yaw = int(re.search(r"Rotation:\[(-?\d+)f", data)[1])
        part = oriented(tuple(DIRECTIONS)[yaw//90 % 4])
        gear = dict(re.findall(r'(feet|legs|chest|head):\{id:"minecraft:(\w+)"', data))
        yield part(0, 1, 0, 12, 2, 12, METAL)
        for u in (-2.5, 2.5):
            yield part(u, 8, 0, 3, 12, 3, WOOD)
            if "feet" in gear:
                yield part(u, 4, 1, 5, 4, 7, item_color(gear["feet"]))
            if "legs" in gear:
                yield part(u, 10, 0, 5, 8, 5, item_color(gear["legs"]))
        yield part(0, 18, 0, 3, 12, 3, WOOD)
        yield part(0, 23, 0, 14, 3, 3, WOOD)
        if "chest" in gear:
            yield part(0, 19, 0, 11, 11, 6, item_color(gear["chest"]))
        if "head" in gear:
            yield part(0, 28, 0, 9, 8, 9, item_color(gear["head"]))
        else:
            yield part(0, 28, 0, 3, 8, 3, WOOD)
    elif kind == "cushion":
        color = DYE_COLORS.get(re.search(r'color:"(\w+)"', data)[1], WOOD)
        yield box(0, 9, 0, 13, 2, 13, color)
    elif kind == "block_display":
        if '"minotaurus_trap_cover"' in data:
            floor = re.search(r'block_state:{id:"minecraft:(\w+)"', data)[1]
            yield box(0, -0.45, 0, 16, 1, 16, floor)
            return
        # The treasury's copper pressure plate overlays a stone plate.
        yield box(0, 0.6, 0, 14, 1, 14, "waxed_copper_block")
    elif kind == "item_frame":
        item = re.search(r'Item:\{id:"minecraft:(\w+)"', data)[1]
        yield from frame_parts(facing, item)
    elif kind == "painting":
        variant = re.search(r'variant:"minecraft:(\w+)"', data)[1]
        part = oriented(facing)
        w, h = PAINTING_SIZES.get(variant, (1, 1))
        # Downsample the whole canvas so the picture continues across block edges.
        strips = resources.runs("painting/"+variant, 4*w, 4*h, source_size=(16*w, 16*h))
        left = -8 - 16*((w-1)//2)
        bottom = -16*((h-1)//2)
        if strips:
            for x, y, length, color in strips:
                # A box dimension occupies five bits, at most 32 model units.
                for start in range(x, x+length, 8):
                    width = 4*min(8, x+length-start)
                    yield part(left+4*start+width/2, bottom+4*y+2, -7.5, width, 4, 1, color)
        else:
            for i in range(w):
                for j in range(h):
                    yield part(left+16*i+8, bottom+16*j+8, -7.5, 16, 16, 1, (220, 220, 220))


def frame_parts(facing, item):
    # Work in the same local plane for table and wall frames.
    wall = oriented(facing) if facing != "up" else None

    def panel(x, y, depth, width, height, color):
        if wall:
            return wall(x, 8+y, depth-8, width, height, 1, color)
        return box(x, depth, -y, width, 1, height, color)

    yield panel(0, 0, 0.5, 10, 10, (120, 66, 42))
    for sign in (-1, 1):
        wood = (218, 179, 110) if sign > 0 else (181, 133, 71)
        yield panel(0, sign*5.5, 0.5, 12, 1, wood)
        yield panel(sign*5.5, 0, 0.5, 1, 10, wood)

    icon = resources.runs("item/" + ("clock_00" if item == "clock" else item), 10, 10)
    if icon:
        for x, y, width, tint in icon:
            yield panel(x+width/2-5, y-4.5, 1.5, width, 1, tint)
        return

    color = item_color(item)
    shadow = tuple(c*2//3 for c in color)
    light = tuple((c+255)//2 for c in color)
    if item == "clock":
        palette = ((157, 83, 13), (250, 211, 71), (28, 44, 80), (82, 155, 221), (255, 242, 174))
        rows = ("..1111..", ".122221.", "12344321", "12333321",
                "12222221", "01222210", ".011110.", "..0000..")
    elif item in ("amethyst_shard", "quartz", "carrot", "golden_carrot"):
        palette = (shadow, color, light)
        rows = (".....00.", "....0210", "...02210", "..02210.", "..02110.", ".02110..", ".010....", ".0......")
    elif item in ("apple", "golden_apple", "beetroot"):
        palette = (shadow, color, light, (84, 150, 51))
        rows = ("....33..", "...3....", ".001100.", "02111110", "02111110", "01111110", ".011110.", "..0..0..")
    else:
        palette = ((21, 100, 91), (50, 215, 197), (167, 255, 244)) if item == "diamond" else (shadow, color, light)
        rows = ("..0000..", ".022110.", "02111110", "02111110", "01111110", ".011110.", "..0110..", "...00...")
    for row, pixels in enumerate(rows):
        for run in re.finditer(r"([0-9])\1*", pixels):
            yield panel((run.start()+run.end())/2-4, 3.5-row, 1.5,
                        len(run[0]), 1, palette[int(run[1])])


PAINTING_SIZES = {
    **dict.fromkeys(("wanderer", "graham", "prairie_ride"), (1, 2)),
    "match": (2, 2),
    **dict.fromkeys(("backyard", "pond"), (3, 4)),
    **dict.fromkeys(("bouquet", "cavebird", "cotan", "dennis", "endboss", "fern",
                     "owlemons", "sunflowers", "tides"), (3, 3)),
    **dict.fromkeys(("donkey_kong", "skeleton"), (4, 3)),
    **dict.fromkeys(("burning_skull", "orb", "pigscene", "pointer", "unpacked"), (4, 4)),
}


def wall_mount(material, state):
    if material == "glow_lichen":
        return next((offset for side, offset in DIRECTIONS.items() if side + "=true" in state), None)
    if (material in ("wall_torch", "ladder") or material.endswith(("_wall_banner", "_shelf"))
            or material.endswith("_button") and "face=wall" in state
            or material.endswith("_trapdoor") and "open=true" in state):
        facing = re.search(r"facing=(north|south|west|east)", state)
        return WALL.get(facing[1]) if facing else None


def railing(pos, blocks, partial):
    """Build the post and connected arms after all block replacements."""
    x, y, z = pos
    wooden = blocks[pos].endswith("_fence")

    def solid(cell):
        material = blocks.get(cell)
        return (material is not None and cell not in partial
                and material not in ("water", "lava")
                and not material.endswith(("_wall", "_fence")))

    arms = []
    for side, (dx, dz) in DIRECTIONS.items():
        cell = x+dx, y, z+dz
        other = blocks.get(cell, "")
        if solid(cell) or other.endswith("_fence" if wooden else "_wall"):
            arms.append(side)

    if wooden:
        yield box(0, 8, 0, 4, 16, 4)
        for side in arms:
            part = oriented(side)
            for level in (7.5, 13.5):
                yield part(0, level, 5, 2, 3, 6)
        return

    above = x, y+1, z
    straight = set(arms) in ({"north", "south"}, {"west", "east"})
    covered = solid(above)
    if straight and not covered and not blocks.get(above, "").endswith(("_wall", "_fence")):
        yield oriented(arms[0])(0, 7, 0, 6, 14, 16)
        return

    yield box(0, 8, 0, 8, 16, 8)
    for side in arms:
        dx, dz = DIRECTIONS[side]
        stacked = (blocks.get(above, "").endswith("_wall")
                   and blocks.get((x+dx, y+1, z+dz), "").endswith("_wall"))
        height = 16 if covered or stacked else 14
        yield oriented(side)(0, height/2, 6, 6, height, 4)


def bars(pos, blocks):
    x, y, z = pos
    # Window bars run along the wall. Adjacent grilles take precedence
    # over solid furnishings touching the window on the inside.
    def score(dx, dz):
        neighbours = [blocks.get((x+sign*dx, y, z+sign*dz)) for sign in (-1, 1)]
        return neighbours.count("iron_bars"), sum(bool(m) for m in neighbours)

    part = oriented("south" if score(1, 0) >= score(0, 1) else "east")
    for u in (-6, 0, 6):
        yield part(u-0.5, 8, 0, 1, 16, 2, (114, 118, 111))
        yield part(u+0.5, 8, 0, 1, 16, 2, (165, 168, 161))
    for y in (3, 8, 13):
        for u in (-3, 3):
            yield part(u, y, 0, 4, 1, 2, (133, 138, 131))


def door_parts(part, material, state):
    iron = "iron_door" in state
    upper = "half=upper" in state
    hinge = -1 if "hinge=right" in state else 1
    texture = material + ("_top" if upper else "_bottom")
    pixels = resources.pixels("block/" + texture)
    if pixels:
        # Keep openings in the geometry as well, including on room highlights.
        rows = ("".join("1" if p else "0" for p in pixels[i:i+16]) for i in range(0, 256, 16))
        y = 0
        for row, band in groupby(rows):
            height = len(list(band))
            for run in re.finditer("1+", row):
                yield part((run.start()+run.end())/2-8, y+height/2, -6.5, len(run[0]), height, 3, texture)
            y += height
        yield part(hinge*7, 12 if upper else 4, -6.5, 2, 3, 4, METAL)
        return
    trim = (206, 204, 204) if iron else (153, 119, 68)
    inset = (178, 178, 178) if iron else (121, 94, 51)
    for sign in (-1, 1):
        yield part(sign*6.5, 8, -6.5, 3, 16, 3, trim)
    if upper:
        # Four open panes with a crossbar and a central mullion.
        yield part(0, 14.5, -6.5, 10, 3, 3, trim)
        yield part(0, 2.5, -6.5, 10, 5, 3, trim)
        yield part(0, 9, -6.5, 10, 2, 3, trim)
        for y in (6.5, 11.5):
            yield part(0, y, -6.5, 2, 3, 3, trim)
    else:
        for y in (1, 8, 15):
            yield part(0, y, -6.5, 10, 2, 3, trim)
        for y in (4.5, 11.5):
            yield part(0, y, -6.5, 10, 5, 2, inset)
        if not iron:
            for v in (-8.5, -4.5):
                yield part(-hinge*5, 14, v, 2, 2, 1, METAL)
    yield part(hinge*7, 12 if upper else 4, -6.5, 2, 3, 4, METAL)


def beacon_parts():
    glass = (181, 226, 231)
    yield box(0, 1.5, 0, 12, 3, 12, (36, 27, 55))
    yield box(0, 8.5, 0, 10, 11, 10, (46, 195, 185))
    yield box(0, 14, 0, 8, 1, 8, (222, 255, 252))
    for side in DIRECTIONS:
        face = oriented(side)
        yield face(0, 8.5, 4.6, 8, 9, 1, (95, 220, 210))
        yield face(0, 8.5, 4.7, 6, 7, 1, (172, 246, 239))
    for sign in (-1, 1):
        for other in (-1, 1):
            yield box(7.5*sign, 8, 7.5*other, 1, 16, 1, glass)
        for y in (0.5, 15.5):
            yield box(7.5*sign, y, 0, 1, 1, 14, glass)
            yield box(0, y, 7.5*sign, 14, 1, 1, glass)


def torch_axes(index):
    """Local right, up and forward axes for a wall torch."""
    dx, dz = tuple(DIRECTIONS.values())[index]
    return ((dz, 0, -dx), (dx*TILT_SIN, TILT_COS, dz*TILT_SIN),
            (dx*TILT_COS, -TILT_SIN, dz*TILT_COS))


def torch_parts(facing):
    if facing:
        index = tuple(DIRECTIONS).index(facing)
        dx, dz = DIRECTIONS[facing]
        _, axis, _ = torch_axes(index)
        base = (-8*dx, 3.5, -8*dz)
    else:
        axis, base = (0, 1, 0), (0, 0, 0)

    def segment(distance, height, color, lit=False):
        center = tuple(p + distance*d for p, d in zip(base, axis))
        x, y, z, mask, tint = box(*center, 2, height, 2, color, emissive=lit)
        if facing:
            mask = (mask & ~3) | TILTED | index
        return x, y, z, mask, tint

    # Short wooden bands, charred end, hot tip and a small upright flame.
    for i, color in enumerate(((110, 82, 45), (156, 121, 71), (128, 95, 55), (73, 52, 33))):
        yield segment(1+2*i, 2, color)
    yield segment(8.5, 1, (255, 142, 18), True)
    yield segment(9.5, 1, (255, 230, 69), True)
    x, y, z = (p + 10*d for p, d in zip(base, axis))
    yield box(x, y+0.75, z, 1, 2, 1, (255, 255, 190), emissive=True)


IRON = (67, 74, 94)


def chain_link(y, height, across):
    part = oriented("south" if across else "east")
    for sign in (-1, 1):
        yield part(sign, y, 0, 1, height-2, 1, IRON)
        yield part(0, y+sign*(height-1)/2, 0, 3, 1, 1, IRON)


def lantern_parts(soul, hanging):
    bottom = 1 if hanging else 0
    edge, glass, core = (((5, 160, 170), (41, 211, 221), (183, 255, 255)) if soul else
                         ((191, 86, 35), (249, 167, 65), (255, 250, 169)))
    yield box(0, bottom+0.5, 0, 6, 1, 6, (46, 52, 69))
    for x in (-2.5, 2.5):
        for z in (-2.5, 2.5):
            yield box(x, bottom+3.5, z, 1, 5, 1, IRON)
    for side in DIRECTIONS:
        part = oriented(side)
        for y in (1.5, 5.5):
            yield part(0, bottom+y, 2.5, 4, 1, 1, edge, emissive=True)
        for u in (-1.5, 1.5):
            yield part(u, bottom+3.5, 2.5, 1, 3, 1, glass, emissive=True)
        yield part(0, bottom+3.5, 2.5, 2, 3, 1, core, emissive=True)
    yield box(0, bottom+6.5, 0, 6, 1, 6, (78, 86, 108))
    yield box(0, bottom+8, 0, 4, 2, 4, IRON)
    if hanging:
        yield from chain_link(11.5, 5, True)
        yield from chain_link(14, 4, False)
    else:
        yield from chain_link(10, 4, True)


TULIPS = {"red_tulip": (236, 45, 37), "orange_tulip": (245, 142, 32),
          "pink_tulip": (239, 177, 245), "white_tulip": (242, 245, 236)}


def pot_parts(flower):
    clay, rim = (137, 74, 54), (164, 92, 69)
    yield box(0, 0.5, 0, 6, 1, 6, clay)
    for sign in (-1, 1):
        for y, h, color in ((3, 4, clay), (5.5, 1, rim)):
            yield box(2.5*sign, y, 0, 1, h, 6, color)
            yield box(0, y, 2.5*sign, 4, h, 1, color)
    if not flower:
        return
    yield box(0, 2.5, 0, 4, 3, 4, (86, 54, 35))
    petals = resources.runs("block/"+flower, 12, 12)
    if petals:
        for x, y, width, tint in petals:
            yield box(x+width/2-6, y+4.5, 0, width, 1, 1, tint)
            yield box(0, y+4.5, x+width/2-6, 1, 1, width, tint)
        return
    stem, leaf = (48, 113, 35), (86, 161, 52)
    white, yellow = (247, 247, 238), (255, 213, 48)
    height = 10 if flower in ("dandelion", "azure_bluet") else 12
    yield box(0, (height+4)/2, 0, 1, height-4, 1, stem)
    for sign in (-1, 1):
        yield box(sign, 7+sign/2, sign/2, 2, 1, 2, stem)
        yield box(2*sign, 8+sign/2, sign, 2, 1, 1, leaf)
        if flower in TULIPS or flower == "lily_of_the_valley":
            yield box(2.5*sign, 9.5+sign/2, sign, 1, 2, 1, leaf)

    if flower in TULIPS:
        color = TULIPS[flower]
        yield box(0, 12, 0, 3, 2, 3, tuple(c*3//4 for c in color))
        for side in DIRECTIONS:
            yield oriented(side)(0, 13.5, 1, 2, 3, 1, color)
    elif flower == "lily_of_the_valley":
        for sign, y in ((-1, 13), (1, 11)):
            yield box(1.5*sign, y, 0, 3, 1, 1, stem)
            yield box(2.5*sign, y-1.5, 0, 2, 2, 2, white)
        yield box(0, 13, 0, 1, 2, 1, stem)
    elif flower in ("blue_orchid", "azure_bluet"):
        color = (36, 178, 246) if flower == "blue_orchid" else white
        for sign in (-1, 0, 1):
            y = height+1-abs(sign)
            x, z = 2*sign, -sign
            if sign:
                yield box(sign, y-2, z, 2, 1, 1, stem)
                yield box(x, y-1, z, 1, 2, 1, leaf)
            yield box(x, y, z, 3, 1, 1, color)
            yield box(x, y, z, 1, 1, 3, color)
            yield box(x, y+1, z, 1, 1, 1, yellow if color == white else (129, 224, 255))
    elif flower == "allium":
        yield box(0, 13, 0, 4, 3, 4, (185, 113, 232))
        yield box(0, 15, 0, 2, 1, 2, (222, 177, 247))
        for side in DIRECTIONS:
            yield oriented(side)(0, 13, 2, 2, 2, 1, (205, 154, 242))
    elif flower == "torchflower":
        yield box(0, 12, 0, 3, 2, 3, (105, 45, 113))
        for side in DIRECTIONS:
            part = oriented(side)
            yield part(0, 13, 2, 2, 2, 2, (226, 85, 32))
            yield part(0, 14.5, 3, 1, 3, 1, (252, 161, 42))
        yield box(0, 14, 0, 2, 2, 2, yellow)
    else:
        petals, center = {
            "oxeye_daisy": (white, yellow),
            "dandelion": ((255, 231, 65), (253, 165, 29)),
            "poppy": ((236, 46, 42), (108, 29, 26)),
            "cornflower": ((75, 120, 241), (43, 62, 165)),
        }.get(flower, (white, yellow))
        raised = flower in ("poppy", "cornflower")
        for side in DIRECTIONS:
            part = oriented(side)
            yield part(0, height, 1.5, 3, 1, 2, petals)
            if raised:
                yield part(0, height+1, 2, 1 if flower == "cornflower" else 3, 2, 1, petals)
        yield box(0, height+0.5, 0, 2, 2, 2, center)


def double_chest(part, material, left):
    # Local +u points left from the chest's perspective. The two 15-pixel
    # halves meet flush, with trim only on the outside and a shared clasp.
    joint = -1 if left else 1
    center = joint*0.5
    trim = DARK
    for name, color in (("oxidized", (43, 99, 82)), ("weathered", (66, 92, 63)),
                        ("exposed", (108, 79, 63)), ("copper", (128, 59, 38))):
        if name in material:
            trim = color
            break
    yield part(center, 0.5, 0, 15, 1, 14, trim)
    yield part(center, 5, 0, 15, 8, 14)
    yield part(center, 9.5, 0, 15, 1, 14, tuple(c//2 for c in trim))
    yield part(center, 12, 0, 15, 4, 14)
    for v in (-7, 7):
        yield part(-joint*6.5, 5, v, 1, 8, 1, trim)
        yield part(-joint*6.5, 12, v, 1, 4, 1, trim)
    yield part(joint*7.5, 9, 7.5, 1, 4, 1, (209, 211, 205) if left else (162, 167, 162))


def block_parts(material, state):
    facing = re.search(r"facing=(north|south|west|east)", state)
    part = oriented(facing[1] if facing else "south")
    top = "piston_top_sticky" if material == "sticky_piston" else material+"_top"
    if material == "carved_pumpkin":
        top = "pumpkin_top"
    if (material in ("crafting_table", "cartography_table", "jukebox", "furnace", "blast_furnace", "smoker",
                     "smithing_table", "barrel", "mycelium", "dirt_path", "sticky_piston",
                     "hay_block", "target", "carved_pumpkin")
            and resources.pixels("block/" + top)):
        bottom = top if material in ("hay_block", "target") else material
        if material in ("mycelium", "dirt_path"):
            bottom = "dirt"
        elif material in ("crafting_table", "cartography_table"):
            bottom = "oak_planks" if material == "crafting_table" else "dark_oak_planks"
        elif material in ("barrel", "smithing_table"):
            bottom = material + "_bottom"
        elif material == "sticky_piston":
            front, back = {"east": (1, 2), "west": (2, 1), "south": (4, 8),
                           "north": (8, 4), "down": (32, 16)}[facing[1] if facing else "down"]
            yield 0, 0, 0, front, "piston_top_sticky"
            yield 0, 0, 0, back, "piston_bottom"
            yield 0, 0, 0, 63 ^ front ^ back, material
            return
        elif material in ("furnace", "blast_furnace", "smoker", "carved_pumpkin"):
            front = {"east": 1, "west": 2, "south": 4, "north": 8}[facing[1] if facing else "south"]
            yield 0, 0, 0, front, material
            yield 0, 0, 0, 15 ^ front, material+"_side"
            yield 0, 0, 0, 48, top
            return
        yield 0, 0, 0, 15, material
        yield 0, 0, 0, 16, top
        yield 0, 0, 0, 32, bottom
    elif material == "piston_head":
        if "facing=down" in state:
            yield box(0, 2, 0, 16, 4, 16)
            yield box(0, 10, 0, 4, 12, 4, WOOD)
        else:
            yield part(0, 8, 6, 16, 16, 4)
            yield part(0, 8, -2, 4, 4, 12, WOOD)
    elif material.endswith("chest") and ("type=left" in state or "type=right" in state):
        yield from double_chest(part, material, "type=left" in state)
    elif material.endswith("chest"):
        color = (173, 108, 38) if material == "chest" else None
        yield part(0, 8, 0, 14, 12, 14, color)
        yield part(0, 1, 0, 14, 2, 14, DARK)
        yield part(0, 10, 0, 15, 1, 15, DARK)
        yield part(0, 10, 7.5, 2, 4, 1, (210, 210, 206))
    elif material == "barrel":
        yield box(0, 8, 0, 15, 16, 15, WOOD)
        for y in (3, 13):
            yield box(0, y, 0, 16, 2, 16, METAL)
    elif material == "bookshelf" and resources.pixels("block/bookshelf"):
        yield 0, 0, 0, 15, material
        yield 0, 0, 0, 48, "oak_planks"
    elif material in ("bookshelf", "chiseled_bookshelf"):
        yield box(0, 8, 0, 14, 16, 14, WOOD)
        colors = ((147, 47, 42), (54, 100, 54), (61, 82, 133), (179, 133, 63))
        for side in (DIRECTIONS if material == "bookshelf" else [facing[1] if facing else "south"]):
            shelf = oriented(side)
            for i in range(6):
                if material == "bookshelf" or f"slot_{i}_occupied=true" in state:
                    yield shelf((i%3-1)*4, 12 if i < 3 else 4, 7, 4, 6, 2, colors[i%4])
    elif material.endswith("cauldron"):
        yield box(0, 3, 0, 16, 4, 16)
        for sign in (-1, 1):
            yield box(7*sign, 10, 0, 2, 12, 16)
            yield box(0, 10, 7*sign, 12, 12, 2)
        if material != "cauldron":
            yield box(0, 12, 0, 12, 1, 12, (48, 113, 205))
    elif material.endswith("_bed"):
        yield part(0, 5, 0, 16, 5, 16)
        end = 1 if "part=head" in state else -1
        for u in (-6, 6):
            yield part(u, 1.5, end*6, 3, 3, 3, WOOD)
        if end == 1:
            yield part(0, 8, 4, 13, 1, 6, (243, 241, 231))
    elif material.endswith("_wall_banner"):
        yield part(0, 1, -6.5, 14, 28, 1)
        yield part(0, 15, -6, 16, 2, 2, WOOD)
    elif material.endswith("_shelf"):
        yield part(0, 8, -7, 16, 16, 2)
        for y in (1, 15):
            yield part(0, y, -5, 16, 2, 6)
        for item, slot in re.findall(r'id:"minecraft:(\w+)",count:\d+,Slot:(\d)b', state):
            u = (int(slot)-1)*5
            icon = resources.runs("item/"+item, 5, 10)
            if icon:
                for x, y, width, tint in icon:
                    yield part(u+x+width/2-2.5, 3.5+y, -4, width, 1, 1, tint)
                if item == "potion":
                    yield part(u, 5, -3, 3, 3, 1, (194, 43, 82))
                continue
            color = item_color(item)
            yield part(u, 7, -4, 1, 10, 2, DARK)
            if item.endswith("_sword"):
                yield part(u, 6, -4, 4, 1, 2, color)
                yield part(u, 10, -4, 2, 7, 2, color)
            elif item.endswith("_spear"):
                yield part(u, 12, -4, 2, 3, 2, color)
            elif item.endswith("bow"):
                yield part(u, 7, -3, 4, 1, 2, WOOD)
                for y in (4, 10):
                    yield part(u+1, y, -3, 2, 4, 2, WOOD)
            else:
                yield part(u, 10, -4, 4, 5, 2, color)
    elif material.endswith("candle"):
        count = re.search(r"candles=(\d)", state)
        color = (254, 235, 169)
        for x, z, h in ((0, 0, 6), (-3, 2, 5), (3, 1, 4), (0, -3, 5))[:int(count[1]) if count else 1]:
            yield box(x, h/2, z, 2, h, 2, color)
            if "lit=true" in state:
                yield box(x, h+1, z, 1, 2, 1, (255, 202, 74), emissive=True)
    elif material in ("torch", "wall_torch"):
        yield from torch_parts(facing[1] if facing else None)
    elif material in ("lantern", "soul_lantern"):
        yield from lantern_parts(material == "soul_lantern", "hanging=true" in state)
    elif material == "iron_chain":
        for i in range(5):
            yield from chain_link(2+3*i, 4, i % 2 == 0)
    elif material == "flower_pot" or material.startswith("potted_"):
        yield from pot_parts(None if material == "flower_pot" else material.removeprefix("potted_"))
    elif material == "decorated_pot":
        yield box(0, 6.5, 0, 14, 13, 14, (161, 82, 57))
        yield box(0, 14.5, 0, 8, 3, 8, (111, 58, 42))
    elif material == "lectern":
        yield part(0, 1, 0, 16, 2, 16, WOOD)
        yield part(0, 8, 0, 8, 12, 8, WOOD)
        for i in range(4):
            yield part(0, 16-i, 4*i-6, 16, 3, 4, WOOD)
    elif material == "enchanting_table":
        yield box(0, 5, 0, 16, 10, 16, (38, 28, 55))
        yield box(0, 11, 0, 16, 2, 16, (164, 34, 32))
        for x in (-5, 5):
            for z in (-5, 5):
                yield box(x, 10, z, 5, 5, 5, item_color("diamond"))
        for x in (-3, 3):
            yield box(x, 16, 0, 5, 1, 8, (240, 218, 172))
    elif material == "grindstone":
        for u in (-5, 5):
            yield part(u, 6, 0, 3, 12, 4, WOOD)
        yield part(0, 10, 0, 8, 12, 12, (166, 162, 155))
        yield part(0, 10, 0, 14, 3, 3, DARK)
    elif material in ("furnace", "blast_furnace", "smoker"):
        yield part(0, 8, 0, 16, 16, 16, METAL)
        if material == "blast_furnace":
            for u in (-4, -2, 0, 2, 4):
                yield part(u, 8, 8, 1, 10, 1, (38, 36, 34))
            return
        for y in (5, 12):
            yield part(0, y, 8, 11, 4, 1, (38, 36, 34))
    elif material == "jukebox":
        yield box(0, 8, 0, 16, 16, 16, (126, 68, 43))
        yield box(0, 16, 0, 10, 1, 2, DARK)
    elif material == "brewing_stand":
        yield box(0, 1, 0, 12, 2, 12, METAL)
        yield box(0, 8, 0, 2, 14, 2, GLOW)
        yield box(0, 9, 0, 12, 2, 2, METAL)
    elif material == "anvil":
        yield part(0, 2, 0, 12, 4, 12)
        yield part(0, 7, 0, 6, 6, 8)
        yield part(0, 13, 0, 10, 6, 16)
    elif material.endswith("pressure_plate") or material.endswith("_carpet"):
        size = 16 if material.endswith("_carpet") else 14
        yield box(0, 0.5, 0, size, 1, size)
    elif material.endswith("_button"):
        if "face=floor" in state or "face=ceiling" in state:
            yield part(0, 1 if "floor" in state else 15, 0, 6, 2, 4)
        else:
            yield part(0, 8, -7, 6, 4, 2)
    elif material.endswith("_trapdoor"):
        if "open=true" in state:
            yield part(0, 8, -6.5, 16, 16, 3)
        else:
            yield part(0, 14.5 if "half=top" in state else 1.5, 0, 16, 3, 16)
    elif material.endswith("_door"):
        yield from door_parts(part, material, state)
    elif material == "beacon":
        yield from beacon_parts()
    elif material == "glow_lichen":
        for side in DIRECTIONS:
            if side + "=true" in state:
                patch = oriented(side)
                if resources.pixels("block/glow_lichen"):
                    # Только лицевая плоскость, на 0,1 пикселя перед кладкой.
                    x, y, z, mask, tint = patch(0, 8, 8.4, 16, 16, 1, material, emissive=True)
                    front = {"east": 2, "west": 1, "south": 8, "north": 4}[side]
                    yield x, y, z, (mask & ~63) | front, tint
                    continue
                # Ветви соседних пятен сходятся на границах блоков.
                for u, y, w, h in ((-4, 9, 8, 4), (3, 7, 10, 3), (-1, 13, 3, 6),
                                   (0, 3, 3, 6), (4, 11, 3, 2), (-5, 4, 2, 2)):
                    yield patch(u, y, 7.5, w, h, 1, (116, 164, 146), emissive=True)
    elif material == "ladder":
        for u in (-6, 6):
            yield part(u, 8, -7, 2, 16, 2, WOOD)
        for y in (2, 6, 10, 14):
            yield part(0, y, -6, 12, 1, 2, WOOD)
