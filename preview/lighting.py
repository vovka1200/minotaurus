"""Approximate indoor light in the intact maze, before the camera cut."""

from collections import deque
from functools import lru_cache


# One four-bit intensity per channel, packed for transport to the GTK process.
WARM, COOL, DAY = 0, 4, 8
OUTDOORS = 15 << DAY
SOURCES = {
    "torch": 14, "wall_torch": 14, "lantern": 15, "lava": 15, "lava_cauldron": 15, "shroomlight": 15,
    "soul_lantern": 10 << COOL, "sea_lantern": 15 << COOL, "beacon": 15 << COOL,
    "magma_block": 3, "firefly_bush": 3, "glow_lichen": 7 << COOL, "iron_bars": 12 << DAY,
}


def emission(material, state):
    if material.endswith("candle") and "lit=true" in state:
        count = int(state.split("candles=")[1][0]) if "candles=" in state else 1
        return 5 + 2 * count
    if material.endswith("copper_bulb") and "lit=true" in state:
        return 15
    if material == "cave_vines" and "berries=true" in state:
        return 14
    return SOURCES.get(material, 0)


def room_light(blocks, occupied, sources, cells, bottom, top, *, daylight=()):
    """Flood air and transparent cells. Solid surfaces receive but stop light."""
    footprint = set(map(tuple, cells))
    levels = {p: sources[p] for p in occupied if p in sources}
    # Open parts of a courtyard admit daylight sideways under a partial overhang.
    for x, z in daylight:
        for y in range(bottom+1, top+1):
            levels[x, y, z] = OUTDOORS
    if not levels:
        return levels
    queue = deque(levels)
    # Chests and pots leave gaps exposing the floor and wall behind them.
    opaque = {p for p in occupied if p not in levels and blocks[p] not in
              ("glass", "water", "cobweb", "ladder", "iron_chain", "brewing_stand", "nether_sprouts", "nether_wart")
              and not blocks[p].endswith(("_button", "_pressure_plate", "_wall_banner",
                                          "_shelf", "_fence", "candle", "_pot", "chest",
                                          "_roots", "_fungus", "_mushroom"))
              and not blocks[p].startswith(("potted_", "nether_wart_stage"))}
    while queue:
        x, y, z = queue.popleft()
        light = levels[x, y, z]
        for neighbour in ((x+1, y, z), (x-1, y, z), (x, y+1, z), (x, y-1, z),
                          (x, y, z+1), (x, y, z-1)):
            u, v, w = neighbour
            if not bottom <= v <= top or (u, w) not in footprint:
                continue
            old = levels.get(neighbour, 0)
            new = spread(light, old)
            if new != old:
                levels[neighbour] = new
                if neighbour not in opaque:
                    queue.append(neighbour)
    return levels


@lru_cache(maxsize=4096)
def spread(light, old):
    result = 0
    for shift in (WARM, COOL, DAY):
        result |= max((old >> shift) & 15, ((light >> shift) & 15)-1) << shift
    return result


@lru_cache(maxsize=4096)
def brightness(level):
    if level == OUTDOORS:
        return (1, 1, 1)
    warm = ((level & 15) / 15)**1.5
    cool = (((level >> COOL) & 15) / 11)**1.4
    day = (((level >> DAY) & 15) / 15)**1.5
    return (
        min(1.45, 0.37 + 1.16*warm + 0.49*cool + 0.75*day),
        min(1.38, 0.37 + 0.79*warm + 0.72*cool + 0.83*day),
        min(1.40, 0.43 + 0.35*warm + 0.96*cool + 0.91*day),
    )
