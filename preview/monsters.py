"""Фигурки в точках призыва из команд лабиринта."""

from itertools import groupby
import math
import re

from .interior import box, item_color, oriented, DIRECTIONS, WOOD, METAL

# Отдельный слой за пределами шести битов среза стен.
MONSTER_LAYER = 64
TRAP_LAYER = 256
BLACK = (27, 24, 30)
BONE = (202, 200, 190)
RED = (245, 35, 18)
ORANGE = (255, 136, 0)
SKINS = {
    "piglin_brute": ((222, 149, 119), (54, 43, 41), (66, 50, 40)),
    "zombie": ((88, 139, 66), (27, 159, 159), (66, 62, 145)),
    "zombie_villager": ((93, 134, 64), (103, 70, 53), (62, 47, 42)),
    "drowned": ((67, 138, 133), (57, 91, 91), (52, 76, 85)),
    "husk": ((166, 149, 111), (118, 101, 74), (83, 73, 62)),
    "skeleton": (BONE, BONE, BONE),
    "stray": ((163, 184, 192), (83, 104, 114), (118, 139, 150)),
    "pillager": ((151, 158, 151), (102, 47, 54), (54, 72, 76)),
    "vindicator": ((151, 158, 151), (61, 58, 54), (38, 74, 81)),
    "evoker": ((151, 158, 151), BLACK, (57, 55, 53)),
    "witch": ((173, 130, 102), (87, 47, 117), (59, 38, 84)),
}


def target_rows(background=None):
    """Объединяем соседние пиксели одного цвета в полосы."""
    for v in range(-7, 8):
        pixels = (math.hypot(u, v) for u in range(-7, 8))
        colors = (background if r > 7.5 else (255, 255, 255) if 2.5 < r <= 5.5 else RED for r in pixels)
        start = -7
        for color, run in groupby(colors):
            width = len(list(run))
            if color:
                yield start + (width-1)/2, v, width, color
            start += width


TARGET_ROWS = tuple(target_rows())
PLATE_TARGET_ROWS = tuple(target_rows(ORANGE))


def trap_model(plate, target, *, magma=False):
    x, y, z = plate
    parts = []

    # Все элементы в одной плоскости, без перекрытия при повороте камеры.
    def tile(u, v, width, depth, color):
        parts.append(box(u, 6, v, width, 1, depth, color, emissive=True))

    data = "possible_magma" if magma else "possible"
    if target is None:
        tile(0, 0, 14, 14, ORANGE)
    else:
        dx, dz = target[0] - x, target[2] - z
        if dx or dz:
            data = "adjacent"
            # Полоса начинается в центре плиты и доходит до края мишени.
            def strip(u, v, width, depth, color):
                if dz:
                    width, depth = depth, width
                tile(u*dx-v*dz, u*dz+v*dx, width, depth, color)

            strip(0, -4, 15, 6, ORANGE)
            strip(0, 4, 15, 6, ORANGE)
            strip(-4, 0, 7, 2, ORANGE)
            strip(4, 0, 9, 2, RED)
            rows = TARGET_ROWS
        else:
            data = "below"
            rows = PLATE_TARGET_ROWS
        for u, v, width, color in rows:
            tile(16*dx+u, 16*dz+v, width, 1, color)
    return (x, z), (x, y, z, parts, "trap", data, False)


def monster_model(command, height):
    match = re.search(r'summon minecraft:(\w+) ~([-\d.]+) ~(-?\d+) ~([-\d.]+) (.*)', command)
    if not match:
        return None
    kind, sx, sy, sz, data = match.groups()
    x, y, z = float(sx), int(sy) + height, float(sz)
    # Центр крупного монстра лежит на пересечении четырёх клеток.
    return (math.floor(x), math.floor(z)), (x-.5, y, z-.5, list(parts(kind, data)), kind, data,
                                            command.startswith("execute if block "))


def parts(kind, data):
    rotation = re.search(r"Rotation:\[(-?\d+)f", data)
    yaw = int(rotation[1]) if rotation else 0
    box = oriented(tuple(DIRECTIONS)[yaw//90 % 4])
    if kind == "blaze":
        yield box(0, 24, 0, 8, 8, 8, (255, 191, 44), emissive=True)
        for side in (-1, 1):
            yield box(2*side, 24, 4, 2, 1, 1, BLACK)
        for layer, radius in enumerate((4, 6, 8)):
            for i in range(4):
                angle = i*math.pi/2 + layer*0.6
                yield box(radius*math.cos(angle), 5+7*layer, radius*math.sin(angle),
                          2, 8, 2, ORANGE, emissive=True)
        return
    if kind in ("hoglin", "zoglin"):
        hide = (193, 117, 94) if kind == "hoglin" else (133, 148, 88)
        yield box(0, 13, -3, 14, 12, 17, hide)
        yield box(0, 12, 8, 12, 10, 10, hide)
        yield box(0, 10, 14, 7, 4, 3, (120, 69, 58))
        yield box(0, 20, -3, 3, 2, 15, BLACK)
        for side in (-1, 1):
            for z in (-8, 3):
                yield box(5*side, 4, z, 4, 8, 4, hide)
            yield box(6*side, 12, 13, 2, 8, 2, BONE)
            yield box(3*side, 14, 13, 2, 1, 1, RED if kind == "zoglin" else BLACK)
        return
    if kind == "magma_cube":
        size = re.search(r"\bSize:(\d+)", data)
        scale = 1 + int(size[1]) if size else 1
        for i in range(4):
            yield box(0, (1+2*i)*scale, 0, 8*scale, 2*scale, 8*scale, (61+10*i, 18, 15))
        for side in (-1, 1):
            yield box(2*side*scale, 5*scale, 4*scale, 2*scale, 2*scale, 1, ORANGE, emissive=True)
        return
    if kind in ("spider", "cave_spider"):
        small = kind == "cave_spider"
        body = (25, 68, 74) if small else (54, 43, 41)
        s = 0.6 if small else 1
        yield box(0, 6*s, -5*s, 6 if small else 10, 5 if small else 8, 6 if small else 10, body)
        yield box(0, 5*s, 4*s, 5 if small else 8, 5 if small else 8, 6 if small else 10, body)
        joint = (34, 84, 89) if small else (73, 58, 53)
        thickness = 1 if small else 2
        for side in (-1, 1):
            for front in (-1, 1):
                # Разводим лапы от тела к коленям и ещё шире к земле.
                for outer in (False, True):
                    knee = 7 if outer else 12
                    spread = 8 if outer else 3
                    start = 4 if outer else 1
                    for step in range(4):
                        t = step/3
                        x = 4 + (knee-4)*t
                        z = start + (spread-start)*t
                        yield box(side*x*s, (5+2*t)*s, front*z*s,
                                  2 if small else 3, thickness, thickness, joint)
                    for step in range(4):
                        t = step/3
                        x = knee + (1 if outer else 2)*t
                        z = spread + (3 if outer else 1)*t
                        yield box(side*x*s, (7-6*t)*s, front*z*s,
                                  thickness, 2, thickness, body)
            for i, y in ((1, 4), (3, 6)):
                yield box(side*i*s, y*s, 9*s, 1, 1, 1, RED, emissive=True)
        return
    if kind == "ravager":
        hide = (93, 88, 82)
        yield box(0, 21, -3, 18, 19, 24, hide)
        yield box(0, 30, -3, 19, 4, 12, WOOD)
        yield box(0, 24, 11, 16, 16, 14, METAL)
        yield box(0, 21, 19, 6, 9, 4, hide)
        for side in (-1, 1):
            for z in (-11, 5):
                yield box(side*6, 7, z, 6, 14, 6, hide)
                yield box(side*6, 3, z, 7, 4, 7, METAL)
            yield box(side*8, 32, 11, 4, 10, 4, BONE)
            yield box(side*5, 26, 18, 4, 2, 1, (113, 199, 157))
        return

    skin, shirt, pants = SKINS[kind]
    gear = dict(re.findall(r'(feet|legs|chest|head|mainhand):\{id:"minecraft:(\w+)"', data))
    thin = kind in ("skeleton", "stray")
    long_face = not thin and kind not in ("zombie", "husk", "drowned", "piglin_brute")
    width = 2 if thin else 4
    yield box(0, 18, 0, 8, 12, 4, shirt)
    yield box(0, 28, 0, 8, 10 if long_face else 8, 8, skin)
    if kind == "piglin_brute":
        yield box(0, 26, 5, 4, 3, 2, (178, 98, 85))
        for side in (-1, 1):
            yield box(5*side, 29, 0, 2, 4, 2, skin)
            yield box(2.5*side, 26, 5, 1, 2, 1, BONE)
    if long_face:
        yield box(0, 25, 5, 2, 4, 2, skin)
        yield box(0, 29, 4, 7, 1, 1, BLACK)
        yield box(0, 13, 0, 9, 9, 5, shirt)
    if thin:
        yield box(0, 25, 4, 4, 1, 1, BLACK)
        for y in (16, 19, 22):
            yield box(0, y, 2, 7, 1, 1, METAL)
    if kind == "witch":
        yield box(0, 32, 0, 12, 2, 12, BLACK)
        yield box(0, 35, 0, 8, 4, 8, (48, 36, 68))
        yield box(1, 39, 0, 4, 4, 4, BLACK)
        yield box(0, 34, 4, 2, 2, 1, (106, 190, 62))
    if "head" in gear:
        color = item_color(gear["head"])
        yield box(0, 32, 0, 10, 3, 10, color)
        yield box(0, 28, -4, 10, 6, 2, color)
        for side in (-1, 1):
            yield box(4.5*side, 28, 0, 1, 6, 9, color)
    if "chest" in gear:
        yield box(0, 18, 0, 10, 12, 6, item_color(gear["chest"]))
    for side in (-1, 1):
        yield box(side*2, 28, 4, 2, 2 if thin else 1, 1, BLACK)
        yield box(side*2, 6, 0, width, 12, width, pants)
        if "legs" in gear:
            yield box(side*2, 9, 0, 4, 8, 5, item_color(gear["legs"]))
        if "feet" in gear:
            yield box(side*2, 2, .5, 4, 4, 6, item_color(gear["feet"]))
        yield box(side*6, 22, 1, width, width, 6, shirt)
        yield box(side*6, 22, 7, width, width, 6, skin)
        if "chest" in gear:
            yield box(side*6, 22, 1, 5, 5, 6, item_color(gear["chest"]))
    weapon = gear.get("mainhand")
    if weapon in ("bow", "crossbow"):
        cross = weapon == "crossbow"
        yield box(-6, 22, 11, 14 if cross else 2, 2 if cross else 14, 2, WOOD)
        yield box(-6, 22, 10, 2, 2, 9, WOOD)
    elif weapon:
        axe = weapon.endswith("_axe")
        yield box(-6, 23, 10, 1, 10, 1, WOOD)
        yield box(-6, 29, 11, 2, 5 if axe else 10, 5 if axe else 2, item_color(weapon))
        if not axe:
            yield box(-6, 24, 11, 2, 1, 6, METAL)


def silhouette(cr, blocks, pivot, angles, scale, width, height):
    """Проекция каждого параллелепипеда — сумма трёх отрезков на экране."""
    c, s, cp, sp = angles
    cx, cy, cz = pivot
    axes = [(c, s*sp, 6), (0, -cp, 11), (-s, c*sp, 16)]
    # Все шестиугольники обходим в одном направлении для заливки объединения.
    axes = [(-u, -v, shift) if v < 0 or (v == 0 and u < 0) else (u, v, shift)
            for u, v, shift in axes]
    axes.sort(key=lambda axis: math.atan2(axis[1], axis[0]))
    depth = -math.inf
    cr.new_path()
    for x, y, z, mask, *_ in blocks:
        x, y, z = x-cx, y-cy, z-cz
        d = x*s + z*c
        u = width/2 + scale*(x*c - z*s)
        v = height/2 + scale*(d*sp - y*cp)
        if not (-2*scale-6 <= u <= width+2*scale+6 and -2*scale-6 <= v <= height+2*scale+6):
            continue
        depth = max(depth, d*cp + y*sp)
        edges = []
        for a, b, shift in axes:
            size = scale * (1 + ((mask >> shift) & 31)) / 16
            edges.append((a*size, b*size))
            u -= a*size/2
            v -= b*size/2
        cr.move_to(u, v)
        for a, b in edges:
            cr.rel_line_to(a, b)
        for a, b in edges:
            cr.rel_line_to(-a, -b)
        cr.close_path()
    return depth


def outline(cr, silhouettes, *, selected=False, dim=False):
    """Оставляем только внешнюю часть штрихов вокруг общего силуэта."""
    import cairo

    # Сначала объединяем детали в растровую маску. Повторная обводка
    # сотен пересекающихся рёбер особенно дорога для лап пауков.
    cr.save()
    cr.new_path()
    # Не обрабатываем пустое пространство между объектами на каждом проходе.
    # Оставляем запас под самую широкую обводку и сглаживание.
    for (left, top, right, bottom), _ in silhouettes:
        x, y = math.floor(left)-6, math.floor(top)-6
        cr.rectangle(x, y, math.ceil(right)+6-x, math.ceil(bottom)+6-y)
    cr.clip()
    cr.push_group_with_content(cairo.CONTENT_ALPHA)
    for _, path in silhouettes:
        cr.append_path(path)
    cr.set_source_rgba(1, 1, 1, 1)
    cr.fill()
    mask = cr.pop_group()
    base = mask.get_matrix()
    cr.push_group()
    # Целые смещения по осям и диагоналям позволяют Cairo копировать
    # пиксели маски без интерполяции на каждом проходе.
    strokes = (((5, 4, (0, 0, 0, .32)), (4, 2, (1, 1, 1, 1))) if selected else
               ((4, 3, (0, 0, 0, .13)), (2, 1, (1, .97, .80, .96))))
    for radius, d, color in strokes:
        cr.set_source_rgba(*color)
        for dx, dy in ((radius, 0), (0, radius), (-radius, 0), (0, -radius),
                       (d, d), (-d, d), (-d, -d), (d, -d)):
            offset = cairo.Matrix(*base)
            offset.translate(dx, dy)
            mask.set_matrix(offset)
            cr.mask(mask)
    mask.set_matrix(base)
    cr.set_operator(cairo.OPERATOR_DEST_OUT)
    cr.set_source_rgba(1, 1, 1, 1)
    cr.mask(mask)
    cr.pop_group_to_source()
    cr.paint_with_alpha(.45 if dim else 1)
    cr.restore()
