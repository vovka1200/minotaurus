"""Orthographic preview of the static blocks in a generated maze."""

import math
from collections import defaultdict


MARKER_STYLES = {
    "entrance": ("Вход", (0.02, 0.47, 0.26), -1, 1),
    "exit": ("Выход", (0.78, 0.28, 0.04), 1, -1),
    "roof_exit": ("Выход на крышу", (0.12, 0.32, 0.75), -1, -1),
}


ROOM_STYLES = {
    "bedroom": ("Спальня", "#e95283"),
    "library": ("Библиотека", "#4988ee"),
    "warehouse": ("Склад", "#e4a126"),
    "kitchen": ("Кухня", "#12b59f"),
    "forge": ("Кузница", "#bf5722"),
    "pantry": ("Кладовая", "#84d9fa"),
    "balcony_type1": ("Балкон 1", "#d582ce"),
    "living_room": ("Гостиная", "#a46bef"),
    "laboratory": ("Лаборатория", "#b94fbc"),
    "armory": ("Оружейная", "#e54737"),
    "treasury": ("Сокровищница", "#f7ba19"),
    "barracks": ("Казарма", "#599e3e"),
    "courtyard_type1": ("Двор 1", "#85c43e"),
    "courtyard_type3": ("Двор 3", "#589d27"),
    "courtyard_type4": ("Двор 4", "#b2cb42"),
    "courtyard_maze_type5": ("Лабиринт 5 «Заросший»", "#53732a"),
    "courtyard_maze_type4": ("Двор-лабиринт 4", "#39775e"),
    "courtyard_maze_type3": ("Двор-лабиринт 3", "#154c32"),
    "courtyard_maze_type2": ("Двор-лабиринт 2", "#246939"),
    "courtyard_maze_type1": ("Двор-лабиринт 1", "#459744"),
    "courtyard_type5": ("Двор 5 · Фонтан", "#37c3ed"),
    "courtyard_type2": ("Двор 2", "#2a936b"),
    "corridor_type1": ("Коридор 1", "#199dcc"),
    "corridor_type2": ("Коридор 2", "#5071ac"),
    "corridor_type3": ("Коридор 3", "#20c8dc"),
    "corridor_type4": ("Коридор 4", "#6260ef"),
    "corridor_type5": ("Коридор 5", "#af49b6"),
    "bridge_type1": ("Мост 1", "#c68b58"),
    "bridge_type2": ("Мост 2", "#99a6b5"),
    "bridge_type3": ("Мост 3", "#718ba6"),
    "staircase_type1": ("Лестница 1", "#f47725"),
    "staircase_type2": ("Лестница 2", "#b46536"),
    "staircase_type3": ("Лестница 3", "#e9c834"),
}


def add_highlight_controls(preview, view, selected=()):
    from gi.repository import Gtk

    bar = Gtk.Box(spacing=10)
    preview.pack_start(bar, False, False, 0)
    menu = Gtk.MenuButton(label="Выделить помещения ▾")
    bar.pack_start(menu, False, False, 0)
    legend = Gtk.Label(xalign=0, wrap=True)
    bar.pack_start(legend, True, True, 0)
    clear = Gtk.Button(label="Снять выделение")
    bar.pack_end(clear, False, False, 0)
    popup = Gtk.Popover.new(menu)
    menu.set_popover(popup)
    grid = Gtk.Grid(column_spacing=16, row_spacing=4, border_width=12)
    popup.add(grid)
    checks = {}

    def label(kind):
        name, color = ROOM_STYLES[kind]
        return f'<span foreground="{color}">●</span> {name}'

    def get_highlights():
        return [k for k, check in checks.items() if check.get_active()]

    def refresh(*_):
        active = get_highlights()
        legend.set_markup("   ".join(map(label, active)))
        clear.set_sensitive(bool(active))
        view.highlight(active)

    for index, kind in enumerate(ROOM_STYLES):
        check = Gtk.CheckButton()
        check.add(Gtk.Label(use_markup=True, label=label(kind)))
        check.set_active(kind in selected)
        check.connect("toggled", refresh)
        grid.attach(check, index // 9, index % 9, 1, 1)
        checks[kind] = check
    grid.show_all()

    def deselect(*_):
        for check in checks.values():
            check.set_active(False)

    def update(counts):
        menu.set_sensitive(bool(counts))
        for kind, check in checks.items():
            check.set_sensitive(bool(counts.get(kind, 0)))
            check.get_child().set_markup(f"{label(kind)}  ({counts.get(kind, 0)})")
        refresh()

    clear.connect("clicked", deselect)
    update({})
    return update, get_highlights


def block_map(commands, prefix=""):
    blocks = {}
    for line in commands:
        if not line.startswith(prefix):
            continue
        command = line[len(prefix):]
        height = 0
        if command.startswith("execute positioned ~ ~"):
            position, _, command = command.partition(" run ")
            height = int(position.split()[3][1:] or 0)
        if not command.startswith(("fill ", "setblock ")):
            continue
        parts = command.split()
        end = 7 if parts[0] == "fill" else 4
        coords = [int(token[1:] or 0) for token in parts[1:end]]
        x, y, z = coords[:3]
        keep = parts[-1] == "keep"
        u, v, w = coords[-3:]
        material = parts[end].split("[")[0].split("{")[0].removeprefix("minecraft:")
        for i in range(min(x, u), max(x, u) + 1):
            for j in range(min(y, v) + height, max(y, v) + height + 1):
                for k in range(min(z, w), max(z, w) + 1):
                    key = (i, j, k)
                    if keep and key in blocks:
                        continue
                    if material == "air":
                        blocks.pop(key, None)
                    else:
                        blocks[key] = material

    return blocks


def surface_blocks(commands, prefix, regions=(), groups=None, *, stage=None):
    blocks = block_map(commands, prefix)
    if groups is not None:
        if stage:
            stage(94, "Предпросмотр · группировка помещений")
        # A wall hidden by the neighbouring room becomes visible when highlighted.
        for kind, bottom, top, cells in regions:
            occupied = {
                (x, y, z) for x, z in cells for y in range(bottom, top + 1)
                if (x, y, z) in blocks
            }
            groups.setdefault(kind, []).extend(visible_faces(occupied))
    if stage:
        stage(95, "Предпросмотр · видимые грани")
    return [(*face, blocks[face[:3]]) for face in visible_faces(blocks)]


def visible_faces(blocks):
    # Store only faces that can be seen from above or from the sides.
    for x, y, z in blocks:
        mask = ((x + 1, y, z) not in blocks) | (((x - 1, y, z) not in blocks) << 1)
        mask |= (((x, y, z + 1) not in blocks) << 2) | (((x, y, z - 1) not in blocks) << 3)
        mask |= ((x, y + 1, z) not in blocks) << 4
        if mask:
            yield x, y, z, mask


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


def block_color(material):
    for suffix in ("_bed", "_wall_banner"):
        if material.endswith(suffix) and material[:-len(suffix)] in DYE_COLORS:
            return DYE_COLORS[material[:-len(suffix)]]
    for name, rgb in (
        ("lava", (255, 94, 12)), ("anvil", (66, 66, 68)), ("blast_furnace", (92, 91, 89)),
        ("packed_ice", (142, 181, 249)), ("snow_block", (246, 252, 255)),
        ("soul_lantern", (90, 234, 239)), ("cauldron", (69, 71, 74)),
        ("water", (49, 139, 224)), ("sea_lantern", (178, 232, 223)),
        ("crimson_fungus", (177, 52, 75)), ("warped_fungus", (35, 166, 157)),
        ("crimson_roots", (136, 34, 68)), ("warped_roots", (25, 117, 125)),
        ("nether_sprouts", (33, 146, 136)), ("firefly_bush", (149, 179, 68)),
        ("shroomlight", (246, 147, 75)), ("cave_vines", (168, 155, 51)),
        ("red_mushroom", (192, 55, 48)), ("brown_mushroom", (157, 118, 91)),
        ("mushroom_stem", (210, 199, 182)), ("dripstone", (142, 106, 88)),
        ("mycelium", (111, 95, 116)), ("gravel", (143, 137, 134)),
        ("leaves", (67, 133, 54)), ("grass", (111, 158, 76)), ("glass", (143, 206, 219)),
        ("smooth_sandstone", (230, 217, 168)),
        ("sandstone", (218, 204, 158)), ("cobblestone", (122, 122, 122)),
        ("deepslate", (75, 75, 82)), ("nether_brick", (69, 34, 39)),
        ("stone_brick", (133, 133, 134)), ("smooth_stone", (176, 176, 176)),
        ("oxidized_copper_chest", (82, 162, 132)), ("weathered_copper_chest", (108, 150, 110)),
        ("exposed_copper_chest", (165, 126, 101)), ("copper_chest", (193, 108, 78)),
        ("diamond_block", (98, 237, 228)),
        ("beacon", (106, 240, 225)), ("waxed_copper_bulb", (255, 195, 106)),
        ("gold_block", (250, 209, 49)), ("copper_block", (193, 108, 78)),
        ("iron", (173, 184, 187)), ("stone", (153, 154, 158)),
        ("dark_oak", (73, 47, 24)), ("pale_oak", (224, 218, 209)),
        ("birch", (217, 202, 143)), ("cherry", (225, 175, 172)),
        ("acacia", (169, 91, 51)), ("jungle", (160, 115, 80)),
        ("mangrove", (118, 54, 48)),
        ("torch", (255, 190, 65)), ("lantern", (255, 174, 60)),
        ("oak", (186, 142, 83)), ("spruce", (126, 87, 53)),
        ("brick", (162, 100, 79)), ("dirt", (143, 107, 69)),
    ):
        if name in material:
            return rgb
    return (164, 129, 90)


class MazeView:
    gl_area = None
    default_angles = (-math.pi / 2, math.radians(15))
    renderer = None
    labels = None

    def __init__(self, area):
        self.area = area
        self.groups = defaultdict(list)
        self.selected = []
        self.blocks = []
        self.reset()
        area.connect("draw", self.draw)
        self.bind_events(area)

    def bind_events(self, area):
        from gi.repository import Gdk
        area.add_events(Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.BUTTON_RELEASE_MASK |
                        Gdk.EventMask.BUTTON1_MOTION_MASK |
                        Gdk.EventMask.SCROLL_MASK | Gdk.EventMask.SMOOTH_SCROLL_MASK)
        area.connect("button-press-event", self.press)
        area.connect("button-release-event", self.release)
        area.connect("motion-notify-event", self.drag)
        area.connect("scroll-event", self.scroll)

    def attach(self, overlay):
        from gi.repository import Gtk
        import os
        if os.getenv("MINOTAURUS_SOFTWARE") == "1" or not hasattr(Gtk, "GLArea"):
            overlay.add(self.area)
            return
        stack = Gtk.Stack()
        overlay.add(stack)
        gl_area = self.gl_area = Gtk.GLArea()
        gl_area.set_required_version(3, 3)
        gl_area.set_has_alpha(True)
        gl_area.set_has_depth_buffer(True)
        self.bind_events(gl_area)
        gl_area.connect("realize", self.init_gl)
        gl_area.connect("render", self.render_gl)
        gl_area.connect("unrealize", self.release_gl)
        stack.add(gl_area)
        stack.add(self.area)
        self.labels = Gtk.DrawingArea()
        self.labels.set_has_window(False)
        self.labels.connect("draw", self.draw_labels)
        overlay.add_overlay(self.labels)
        overlay.set_overlay_pass_through(self.labels, True)

    def fallback(self, error):
        import sys
        from gi.repository import GLib
        print(f"3D-превью переключено на Cairo ({error})", file=sys.stderr)
        self.gl_area = None
        def switch():
            stack = self.area.get_parent()
            if stack:
                stack.set_visible_child(self.area)
                self.labels.hide()
            return False
        GLib.idle_add(switch)

    def init_gl(self, area):
        if not self.gl_area:
            return
        area.make_current()
        if area.get_error():
            self.fallback(area.get_error())
            return
        try:
            from .maze_gl import Renderer
            self.renderer = Renderer()
        except Exception as error:
            self.fallback(error)

    def render_gl(self, area, context):
        if self.renderer and self.gl_area:
            try:
                self.renderer.render(area, self)
            except Exception as error:
                self.fallback(error)
        return True

    def release_gl(self, area):
        if self.renderer:
            area.make_current()
            if not area.get_error():
                self.renderer.close()
            self.renderer = None

    def redraw(self, area=None):
        if self.gl_area:
            self.gl_area.queue_render()
            self.labels.queue_draw()
        else:
            (area if area is not None else self.area).queue_draw()

    def scale(self, width, height):
        return self.zoom * 0.92 * min(width, height) / self.diameter

    def reset(self, *_):
        self.yaw, self.pitch = self.default_angles
        self.zoom = 1
        self.origin = None
        self.redraw()

    def highlight(self, kinds):
        self.selected = [block for kind in kinds for block in self.groups[kind]]
        self.redraw()

    @staticmethod
    def prepare_blocks(blocks, groups=None, *, stage=None):
        """Подготовка модели без обращения к GTK из фонового потока."""
        def shaded(x, y, z, mask, rgb):
            light = (0.94 + ((x * 37 ^ y * 17 ^ z * 73) % 13) / 100) / 255
            return x, y, z, mask, tuple(c * light for c in rgb)

        highlights = defaultdict(list)
        center, diameter = (0, 0, 0), 1
        model = [shaded(x, y, z, mask, block_color(material))
                 for x, y, z, mask, material in blocks]
        if stage:
            stage(98, "Предпросмотр · размеры модели")
        if model:
            # Fit the rotation sphere once, independently of the camera angles.
            def midpoint(axis):
                values = [block[axis] for block in model]
                return (min(values) + max(values)) / 2

            center = tuple(midpoint(axis) for axis in range(3))
            radius = max(math.dist(block[:3], center) for block in model)
            diameter = 2 * radius + math.sqrt(3)
        if stage:
            stage(99, "Предпросмотр · подсветка помещений")
        for kind, faces in (groups or {}).items():
            color = ROOM_STYLES[kind][1]
            rgb = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
            highlights[kind] = [shaded(*face, rgb) for face in faces]
        return model, highlights, center, diameter

    def entrance_angles(self):
        # The GUI renders the east variant, whose entrance opens west (-X).
        if "entrance" not in self.markers:
            return MazeView.default_angles
        ex, ey, ez = self.markers["entrance"]
        # Keep the view low. If the doorway is blocked, try looking
        # slightly left or right from the same side of the maze.
        yaw, pitch = MazeView.default_angles
        # Positive projected depth puts the doorway in front of the centre.
        cx, _, cz = self.center

        def rank(offset):
            angle = yaw + offset
            depth = (ex - cx) * math.sin(angle) + (ez - cz) * math.cos(angle)
            degrees = abs(math.degrees(offset))
            return depth < 0, max(20 - degrees, degrees - 40, 0), -depth, abs(degrees - 25)

        min_rise = math.tan(pitch)
        candidates = {}
        for degrees in range(5, 76, 5):
            for angle in (degrees, -degrees):
                offset = math.radians(angle)
                candidates[offset] = math.tan(offset), min_rise / math.cos(offset)
        fallback = min(candidates, key=rank)
        for x, y, z, *_ in self.blocks:
            distance = ex - x
            if distance < 1 or y + 0.5 < ey + (distance - 0.5) * min_rise:
                continue
            for offset, (slope, rise) in list(candidates.items()):
                if abs(z - ez - slope * distance) > 0.5 * (1 + abs(slope)):
                    continue
                if y + 0.5 >= ey + (distance - 0.5) * rise:
                    del candidates[offset]
            if not candidates:
                return yaw + fallback, pitch
        return yaw + min(candidates, key=rank), pitch

    def set_prepared(self, prepared, markers=None):
        self.blocks, self.groups, self.center, self.diameter = prepared
        self.selected = []
        self.markers = markers or {}
        self.default_angles = self.entrance_angles()
        self.reset()

    def set_blocks(self, blocks, markers=None, groups=None):
        self.set_prepared(self.prepare_blocks(blocks, groups), markers)

    def press(self, area, event):
        if event.button == 1:
            # Keep the grabbed edge moving with the pointer throughout this drag.
            direction = 1 if event.y < area.get_allocated_height() / 2 else -1
            self.origin = event.x, event.y, self.yaw, self.pitch, direction

    def release(self, area, event):
        if event.button == 1:
            self.origin = None

    def drag(self, area, event):
        if self.origin:
            x, y, yaw, pitch, direction = self.origin
            self.yaw = yaw + direction * (event.x - x) * 0.009
            self.pitch = min(1.54, max(0.04, pitch + (event.y - y) * 0.008))
            self.redraw(area)

    def scroll(self, area, event):
        from gi.repository import Gdk
        delta = event.delta_y if event.direction == Gdk.ScrollDirection.SMOOTH else (
            -1 if event.direction == Gdk.ScrollDirection.UP else 1)
        self.zoom = min(6, max(0.25, self.zoom * 1.15 ** -delta))
        self.redraw(area)
        return True

    def draw(self, area, cr):
        if not self.blocks:
            return
        width, height = area.get_allocated_width(), area.get_allocated_height()
        c, s = math.cos(self.yaw), math.sin(self.yaw)
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        sx, sz = (1 if s >= 0 else -1), (1 if c >= 0 else -1)
        # Project unit edges and sort voxel centres from back to front.
        dx, dz = (sx*c, sx*s*sp), (-sz*s, sz*c*sp)
        dy = (0, -cp)
        faces = []
        for bit, normal, a, b, shade in (
            (1 if sx > 0 else 2, dx, dy, dz, 0.64),
            (4 if sz > 0 else 8, dz, dx, dy, 0.81),
            (16, dy, dx, dz, 1.0),
        ):
            left = (normal[0] - a[0] - b[0]) / 2
            top = (normal[1] - a[1] - b[1]) / 2
            faces.append((bit, left, top, a, b, shade))
        def project(blocks):
            for x, y, z, mask, color in blocks:
                depth = x*s + z*c
                yield depth*cp + y*sp, x*c - z*s, depth*sp - y*cp, mask, color

        projected = sorted(project(self.blocks))
        scale = self.scale(width, height)
        x, y, z = self.center
        cr.save()
        cr.translate(width/2, height/2)
        cr.scale(scale, scale)
        cr.translate(z*s - x*c, y*cp - (x*s + z*c)*sp)
        cr.set_line_width(0.55 / scale)
        def paint(layer):
            for _, u, v, mask, (r, g, b) in layer:
                for bit, left, top, edge, side, shade in faces:
                    if mask & bit:
                        cr.move_to(u + left, v + top)
                        cr.rel_line_to(*edge)
                        cr.rel_line_to(*side)
                        cr.rel_line_to(-edge[0], -edge[1])
                        cr.close_path()
                        cr.set_source_rgb(r*shade, g*shade, b*shade)
                        cr.fill_preserve()
                        cr.stroke()

        if self.selected:
            cr.push_group()
            paint(projected)
            cr.pop_group_to_source()
            cr.paint_with_alpha(0.32)
            paint(sorted(project(self.selected)))
        else:
            paint(projected)

        cr.restore()
        self.draw_labels(area, cr)

    def draw_labels(self, area, cr):
        if not self.blocks or not self.markers:
            return
        width, height = area.get_allocated_width(), area.get_allocated_height()
        scale = self.scale(width, height)
        c, s = math.cos(self.yaw), math.sin(self.yaw)
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        cx, cy, cz = self.center
        labels = []
        for role, (x, y, z) in self.markers.items():
            x, y, z = x - cx, y - cy, z - cz
            u = width/2 + scale * (x*c - z*s)
            v = height/2 + scale * ((x*s + z*c)*sp - y*cp)
            if 0 <= u <= width and 0 <= v <= height:
                labels.append(self.draw_marker(cr, role, u, v, width, height, labels))

    @staticmethod
    def draw_marker(cr, role, x, y, width, height, labels=()):
        text, color, dx, dy = MARKER_STYLES[role]
        cr.save()
        cr.select_font_face("Sans", 0, 1)
        cr.set_font_size(13)
        left, top, w, h, _, _ = cr.text_extents(text)
        margin = w / 2 + 16
        cx = min(width - margin, max(margin, x + dx * (margin + 10)))
        # Оставляем видимыми наконечник стрелки и уже нарисованные подписи.
        for shift in (57, -57, 91, -91, 125, -125):
            cy = min(height - 18, max(18, y + dy * shift))
            if abs(cy - y) >= 32 and all(
                abs(cx - lx) >= margin + radius or abs(cy - ly) >= 32
                for lx, ly, radius in labels
            ):
                break
        cr.save()
        cr.translate(x, y)
        cr.rotate(math.atan2(cy - y, cx - x))
        length = math.hypot(cx - x, cy - y)
        cr.move_to(0, 0)
        for point in [(14, -7), (14, -2.5), (length, -2.5),
                      (length, 2.5), (14, 2.5), (14, 7)]:
            cr.line_to(*point)
        cr.close_path()
        cr.set_line_width(3)
        cr.set_source_rgb(1, 1, 1)
        cr.stroke_preserve()
        cr.set_source_rgb(*color)
        cr.fill()
        cr.restore()

        cr.arc(cx + w/2, cy, 13, -math.pi/2, math.pi/2)
        cr.arc(cx - w/2, cy, 13, math.pi/2, 1.5*math.pi)
        cr.close_path()
        cr.set_source_rgb(*color)
        cr.fill_preserve()
        cr.set_line_width(1.5)
        cr.set_source_rgb(1, 1, 1)
        cr.stroke()
        cr.move_to(cx - w/2 - left, cy - h/2 - top)
        cr.show_text(text)
        cr.restore()
        return cx, cy, margin
