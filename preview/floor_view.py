"""Interactive cutaway of one floor in the plan editor."""

import math
from collections import defaultdict
from contextlib import contextmanager

from localization import tr

from .maze_preview import MazeView, PLAIN, visible_faces
from .monsters import outline


def _outlines(cells):
    """Trace outer walls and holes once in plan coordinates, before camera projection."""
    edges = defaultdict(list)
    for x, z in cells:
        for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            if (x+a, z+b) not in cells:
                edges[x+(a+b)/2, z+(b-a)/2].append((x+(a-b)/2, z+(b+a)/2))
    while edges:
        point = start = next(iter(edges))
        path = [start]
        while True:
            end = edges[point].pop()
            if not edges[point]:
                del edges[point]
            if end == start:
                break
            if len(path) > 1 and (path[-2][0] == point[0] == end[0] or path[-2][1] == point[1] == end[1]):
                path.pop()
            path.append(end)
            point = end
        yield path


class FloorView(MazeView):
    other_floors = conflict = ()
    conflict_timer = None
    background_press = None
    passage_controls = None
    wall_openings = pending_opening = None
    moving_key = moving_layers = None
    object_drag = None
    object_offset = (0, 0)
    object_targets = None
    selected_mob = mob_button = None

    def __init__(self, area, select, move, monster_tooltip, preview_join):
        self.room_buttons = {}
        self.corners = ()
        self.resize_start = self.resize_options = self.resize_preview = None
        super().__init__(area, monster_tooltip)
        self.select = select
        self.move = move
        self.preview_join = preview_join
        self.dragging = None
        self.offset = (0, 0)
        self.joined = None
        self.junctions = {}
        self.yard_offsets = {}
        self.footprints = {}
        self.active = None
        self.marker_keys = {}
        self.marker_hits = {}

    def entrance_angles(self):
        return math.radians(-18), math.radians(64)

    def recenter(self):
        super().recenter()
        x, _, z = self.pivot
        self.pivot = x, 0, z

    def floor_delta(self, u, v):
        c, s = math.cos(self.yaw), math.sin(self.yaw)
        depth = v / math.sin(self.pitch) if abs(self.pitch) >= math.radians(1) else 0
        return u*c + depth*s, -u*s + depth*c

    def pan(self, start, u, v):
        # Keep the point under the cursor on the floor, even when viewed from below.
        cx, _, cz = start
        dx, dz = self.floor_delta(u, v)
        self.pivot = cx-dx, 0, cz-dz

    def top_view(self):
        self.fit_floor(0, math.pi/2)

    def fit_floor(self, yaw, pitch):
        self.yaw, self.pitch = yaw, pitch
        self.origin = self.pending_fit = None
        self.zoom = 1
        # Keep highlights visible, but frame the full floor even after a room close-up.
        x, _, z = self.center
        self.pivot = x, 0, z
        self.redraw()
        self.fit_blocks(self.blocks)

    def center_room(self, key):
        if not self.footprints.get(key):
            return
        xs, zs = zip(*self.footprints[key])
        self.pivot = (min(xs)+max(xs))/2, 0, (min(zs)+max(zs))/2
        self.redraw()

    def add_room_controls(self, overlay, rotate, size_menu, resize_shapes, apply_resize, randomize):
        from gi.repository import Gdk, Gtk

        self.resize_shapes = resize_shapes
        self.apply_resize = apply_resize
        title_size = tr("Изменить размер комнаты", "Resize room")

        self.overlay = overlay
        style = Gtk.CssProvider()
        style.load_from_data(b"""
            button { min-width: 24px; min-height: 24px; padding: 1px; border-radius: 50%;
                     background: white; color: black; border: 2px solid black;
                     box-shadow: none; -gtk-icon-shadow: none; }
            button:hover, button:focus { background: white; border-color: #008ca0; }
        """)
        for action, icon, title, callback in (
            ("left", "object-rotate-left-symbolic", tr("Повернуть влево на 90°", "Rotate left 90°"),
             lambda _: rotate(-1)),
            ("right", "object-rotate-right-symbolic", tr("Повернуть вправо на 90°", "Rotate right 90°"),
             lambda _: rotate(1)),
            ("mob", "object-rotate-right-symbolic", tr("Повернуть монстра на 90°", "Rotate mob 90°"),
             lambda _: self.rotate_mob(self.selected_mob)),
            ("top", "view-fullscreen-symbolic", title_size, size_menu),
            ("bottom", "media-playlist-shuffle-symbolic",
             tr("Случайный сид комнаты", "Randomize room seed"), randomize),
            ("lock", "channel-insecure-symbolic", tr("Закрепить коридор", "Lock corridor"),
             lambda _: self.toggle_corridor(self.active)),
        ):
            button = Gtk.Button.new_from_icon_name(icon, Gtk.IconSize.BUTTON)
            button.set_no_show_all(True)
            button.set_tooltip_text(title)
            button.get_accessible().set_name(title)
            button.get_style_context().add_provider(style, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
            button.connect("clicked", callback)
            if action == "top":
                button.add_events(Gdk.EventMask.POINTER_MOTION_MASK)
                button.connect("button-press-event", self.resize_press)
                button.connect("motion-notify-event", self.resize_drag)
                button.connect("button-release-event", self.resize_release)
                button.connect("grab-broken-event", self.cancel_resize)
            if action == "mob":
                self.mob_button = button
            else:
                self.room_buttons[button] = action
            overlay.add_overlay(button)
        overlay.connect("get-child-position", self.position_room_button)

    @staticmethod
    def outer_corners(cells):
        # Use real outer corners even for L-shaped yards and kitchens with pantries.
        return [(x+a/2, z+b/2) for x, z in cells for a in (-1, 1) for b in (-1, 1)
                if (x+a, z) not in cells and (x, z+b) not in cells]

    def control_corners(self, corners):
        project = self.plane_projection(0, 0, 1)

        def screen(point):
            # At quarter turns, tiny rounding errors can swap handles after translation.
            u, v = project(*point)
            return round(u, 9), round(v, 9)

        ordered = sorted(corners, key=screen)
        free = sorted(ordered[1:-1], key=lambda point: screen(point)[1])
        return dict(left=ordered[0], right=ordered[-1], top=free[0], bottom=free[-1])

    def set_active(self, key, *, resizable=False, mob=None):
        self.selected_mob = mob
        self.active = key
        self.resize_start = self.resize_options = self.resize_preview = None
        self.corners = self.outer_corners(self.footprints[key]) if key in self.anchors else ()
        for button, action in self.room_buttons.items():
            visible = action in ("left", "right") or (action == "top" and resizable)
            if action == "lock" and key and key[1].startswith(("corridor:", "auto_corridor:")):
                from gi.repository import Gtk
                locked = key[1].startswith("corridor:")
                title = tr("Отпустить коридор", "Unlock corridor") if locked else tr(
                    "Закрепить коридор", "Lock corridor")
                icon = "channel-secure-symbolic" if locked else "channel-insecure-symbolic"
                button.get_image().set_from_icon_name(icon, Gtk.IconSize.BUTTON)
                button.set_tooltip_text(title)
                button.get_accessible().set_name(title)
                visible = True
            if action == "bottom" and key:
                visible = key[1].isdigit() or key[1].startswith("yard:")
            button.set_visible(bool(self.corners) and visible)
        self.redraw()

    def resize_press(self, button, event):
        if event.button != 1:
            return False
        # The button moves with the outline, so measure the drag in screen coordinates.
        self.resize_start = event.x_root, event.y_root
        self.resize_options = None
        return True

    def resize_targets(self):
        current = self.control_corners(self.corners)
        x, z = current["top"]
        fx, fz = current["bottom"]
        targets = {}
        for size, cells in self.resize_shapes():
            corners = self.control_corners(self.outer_corners(cells))
            # Translate each permitted shape so the opposite handle stays put.
            dx, dz = int(fx-corners["bottom"][0]), int(fz-corners["bottom"][1])
            a, b = corners["top"]
            shifted = {(u+dx, v+dz) for u, v in cells}
            targets[a+dx-x, b+dz-z] = size, shifted
        return targets

    def resize_drag(self, button, event):
        if self.resize_start is None:
            return False
        x, y = self.resize_start
        du, dv = event.x_root-x, event.y_root-y
        scale = self.scale(self.overlay.get_allocated_width(), self.overlay.get_allocated_height())
        if self.resize_options is None:
            # One legal step can be smaller than GTK's usual drag threshold.
            if max(abs(du), abs(dv)) < min(4, max(2, scale/2)):
                return True
            self.resize_options = self.resize_targets()
        if self.resize_options and scale and abs(self.pitch) >= math.radians(1):
            delta = self.floor_delta(du/scale, dv/scale)
            nearest = min(self.resize_options, key=lambda point: math.dist(point, delta))
            preview = self.resize_options[nearest]
            if preview is not self.resize_preview:
                self.resize_preview = preview
                self.corners = self.outer_corners(preview[1])
                self.redraw()
        return True

    def cancel_resize(self, *_):
        if self.resize_start is None:
            return
        self.resize_start = self.resize_options = self.resize_preview = None
        self.corners = self.outer_corners(self.footprints[self.active])
        self.redraw()

    def resize_release(self, button, event):
        if event.button != 1 or self.resize_start is None:
            return False
        self.resize_drag(button, event)
        click = self.resize_options is None
        preview = self.resize_preview
        self.cancel_resize()
        if click:
            button.clicked()
        elif preview and preview[1] != self.footprints[self.active]:
            self.apply_resize(*preview)
        return True

    def redraw(self, area=None):
        super().redraw(area)
        if self.mob_button is not None:
            if not self.inside or not self.monsters or (self.selected and self.selected_mob
                    and self.selected_mob[0]["type"] not in self.highlighted):
                self.selected_mob = None
            self.mob_button.set_visible(self.selected_mob is not None)
        if (self.room_buttons and self.corners) or self.selected_mob:
            self.overlay.queue_allocate()

    def position_room_button(self, overlay, button, rect):
        if button is self.mob_button and self.selected_mob:
            width, height = overlay.get_allocated_width(), overlay.get_allocated_height()
            scale = self.scale(width, height)
            x, z = self.selected_mob[2]
            # Anchor the arrow at the lower right of the projected footprint.
            u, v = self.plane_projection(width, height, scale)(x, z, -.5)
            radius = (1 if x % 1 else .5)*scale
            extent = radius*(abs(math.cos(self.yaw)) + abs(math.sin(self.yaw)))
            size = button.get_preferred_size()[1]
            rect.width, rect.height = size.width, size.height
            rect.x = round(min(u+extent+2, width-size.width))
            rect.y = round(min(v+extent*abs(math.sin(self.pitch))+2, height-size.height))
            return True
        if button not in self.room_buttons or not self.corners:
            return False
        width, height = overlay.get_allocated_width(), overlay.get_allocated_height()
        project = self.plane_projection(width, height, self.scale(width, height))
        dx, dz = self.offset
        corners = self.control_corners(self.corners)
        size = button.get_preferred_size()[1]
        action = self.room_buttons[button]
        if action == "lock":
            action = "bottom"
        a, b = corners[action]
        u, v = project(a+dx, b+dz)
        if action in ("top", "bottom"):
            # Keep the rotation arrows clickable when zoomed out.
            for side in ("left", "right"):
                a, b = corners[side]
                x, y = project(a+dx, b+dz)
                if abs(u-x) < size.width and abs(v-y) < size.height:
                    v = y + (size.height+2) * (-1 if action == "top" else 1)
        rect.width, rect.height = size.width, size.height
        rect.x = round(u-size.width/2)
        rect.y = round(v-size.height/2)
        return True

    def set_other_floors(self, shells):
        # A plain open shell keeps the room shapes readable from above and below.
        floor, wall = (0.50, 0.72, 0.88), (0.12, 0.38, 0.59)
        blocks = {}
        openings = set()
        for room, base, bottom, top in shells:
            # The plan's Y origin is the first air block above the walking surface.
            for x, z in room["footprint"]:
                for y in range(bottom, base):
                    blocks[x, y, z] = floor
                if (x, z) not in room["interior"]:
                    for y in range(base, top+1):
                        blocks[x, y, z] = wall
            for door in room["doors"]:
                if door["used"] or door["role"]:
                    openings.add((base, door["cell"]))
                    openings.update((base, cell) for cell in door.get("extra_cells", ()))
        # Both adjoining sections can contribute the same wall.
        for base, (x, z) in openings:
            for height in (0, 1):
                blocks.pop((x, base+height, z), None)
        self.other_floors = [(x, y, z, mask, blocks[x, y, z], PLAIN)
                             for x, y, z, mask in visible_faces(blocks)]
        self.background_radius = max((math.hypot(*pos) for pos in blocks), default=0) + 1

    def render_layers(self):
        if self.other_floors:
            yield 4, self.other_floors, 0.23
        if self.moving_layers is not None:
            yield from self.moving_layers
        else:
            yield from super().render_layers()

    @contextmanager
    def preview_move(self, key, point):
        # A snapped room is already part of the temporary junction model.
        if point is None or key not in self.anchors or tuple(point) == self.anchors[key] or self.joined:
            yield
            return
        x, z = self.anchors[key]
        dx, dz = point[0]-x, point[1]-z
        cells = self.footprints[key]
        previous = self.offset
        self.moving_key = key
        self.offset = dx, dz
        try:
            self.moving_layers = [
                (index, [(b[0]+dx, b[1], b[2]+dz, *b[3:])
                         if (round(b[0]), round(b[2])) in cells else b for b in blocks], opacity)
                for index, blocks, opacity in super().render_layers()]
            self.redraw()
            yield
        finally:
            self.moving_key = self.moving_layers = None
            self.offset = previous
            self.redraw()

    def wait_for_move_frame(self):
        from gi.repository import GLib
        area = self.gl_area or self.area
        if self.moving_key is None or not area.get_mapped():
            return
        clock = area.get_frame_clock()
        loop = GLib.MainLoop()
        handler = clock.connect("after-paint", lambda *_: loop.quit())
        # A minimized window may stop receiving frames.
        timeout = GLib.timeout_source_new(150)
        timeout.set_callback(lambda *_: loop.quit())
        timeout.attach()
        try:
            loop.run()
        finally:
            timeout.destroy()
            clock.disconnect(handler)

    def clear_conflict(self):
        if self.conflict_timer is not None:
            from gi.repository import GLib
            GLib.source_remove(self.conflict_timer)
            self.conflict_timer = None
        self.conflict = ()

    def flash_conflict(self, floors):
        from gi.repository import GLib

        def finish():
            self.conflict_timer = None
            self.conflict = ()
            self.redraw()
            return False

        self.clear_conflict()
        self.conflict = tuple((base, top, path) for (base, top), cells in floors.items()
                              for path in _outlines(cells))
        self.conflict_timer = GLib.timeout_add(1000, finish)
        self.redraw()

    def set_rooms(self, rooms, marker_keys=None, junctions=None, yard_offsets=None):
        self.selected_mob = None
        self.clear_conflict()
        self.other_floors = ()
        self.background_radius = 0
        self.dragging = None
        self.offset = (0, 0)
        self.joined = None
        self.junctions = junctions or {}
        self.yard_offsets = yard_offsets or {}
        self.marker_keys = marker_keys or {}
        self.marker_hits.clear()
        self.footprints = defaultdict(set)
        self.anchors = {}
        for room in rooms:
            key = room.get("design_key", room.get("editor_key"))
            if key is not None:
                self.footprints[key].update(room["footprint"])
                if "anchor" in room:
                    self.anchors[key] = room["anchor"]
                if key[1] == "treasury":
                    portal = key[0], "exit"
                    self.footprints[portal] = self.footprints[key]
                    self.anchors[portal] = room["doors"][0]["cell"]

    def marker_geometry(self, role, x, y, width, height, margin, half_text, angle, labels, rooms):
        key = self.marker_keys.get(role.removesuffix(":1"))
        if key is not None and (self.moving_key == key or self.dragging and self.dragging[0] == key):
            dx, dz = self.offset
            c, s = math.cos(self.yaw), math.sin(self.yaw)
            scale = self.scale(width, height)
            x += scale*(dx*c - dz*s)
            y += scale*(dx*s + dz*c)*math.sin(self.pitch)
        geometry = super().marker_geometry(role, x, y, width, height, margin, half_text, angle, labels, rooms)
        if key is not None:
            self.marker_hits[key] = (*geometry, margin)
        return geometry

    def marker_at(self, x, y):
        for key, (u, v, cx, cy, joint, margin) in self.marker_hits.items():
            if abs(x-cx) <= margin and abs(y-cy) <= 14:
                return key
            # Include the arrow from the label to the actual doorway.
            dx, dy = joint-u, cy-v
            t = ((x-u)*dx + (y-v)*dy) / max(1, dx*dx + dy*dy)
            if 0 <= t <= 1 and math.hypot(x-u-t*dx, y-v-t*dy) <= 7:
                return key

    def plane(self, area, u, v):
        """Invert the orthographic projection at floor height, even after pan and rotation."""
        width, height = area.get_allocated_width(), area.get_allocated_height()
        scale = self.scale(width, height)
        # Near edge-on, a single pixel can span most of the floor.
        if not scale or abs(self.pitch) < math.radians(1):
            return None
        cx, _, cz = self.pivot
        dx, dz = self.floor_delta((u-width/2)/scale, (v-height/2)/scale)
        return cx+dx, cz+dz

    def passage_at(self, area, x, y):
        if not self.passage_controls:
            return None
        width, height = area.get_allocated_width(), area.get_allocated_height()
        scale = self.scale(width, height)
        project = self.plane_projection(width, height, scale)
        distance = min(11, max(6, scale * 0.7)) * 1.3 + 2
        hit = None
        for (a, h, b), ((dx, dz, _), check) in self.passage_controls.items():
            u, v = project(a+dx/2, b+dz/2, h-0.5)
            delta = math.hypot(x-u, y-v)
            if delta <= distance:
                distance, hit = delta, check
        return hit

    def press(self, area, event):
        self.background_press = None
        self.pending_opening = None
        if event.button == 1 and self.blocks:
            self.object_drag = None
            self.object_offset = (0, 0)
            double = event.type == self.double_click
            if double:
                # GTK already sent the second press as a possible drag.
                self.dragging = self.origin = self.pressed_monster = None
            check = self.passage_at(area, event.x, event.y)
            if check is not None:
                if not double and check.get_sensitive():
                    check.clicked()
                return True
            key = self.marker_at(event.x, event.y)
            if not double and key is None and (hit := self.object_at(event.x, event.y)):
                point = self.plane(area, event.x, event.y)
                if point and self.object_targets and hit[2] in self.object_targets:
                    self.object_drag = self.object_targets[hit[2]], point
                return super().press(area, event)
            if self.selected_mob:
                self.selected_mob = None
                self.redraw()
            point = self.plane(area, event.x, event.y)
            if point is None:
                return super().press(area, event)
            x, z = point
            if not double and key is None and self.wall_openings:
                self.pending_opening = self.wall_openings.get((round(x), round(z)))
                if self.pending_opening:
                    key = self.active
            if key is None:
                key = next((k for k, cells in self.footprints.items() if (round(x), round(z)) in cells), None)
            if key is not None:
                if double:
                    self.center_room(key)
                    return
                if not self.pending_opening:
                    self.select(key)
                if key[1] == "treasury":
                    key = key[0], "exit"
                if key in self.anchors:
                    self.dragging = key, x, z
                self.offset = (0, 0)
                return
            if not double:
                self.background_press = event.x, event.y
        super().press(area, event)

    def cancel_drag(self, key):
        self.dragging = None
        self.offset = (0, 0)
        if self.joined:
            self.joined = None
            self.preview_join(key, None)
        self.redraw()

    def snap(self, key, dx, dz):
        for u, v in self.junctions.get(key, ()):
            # A gap under four blocks cannot hold even the shortest straight.
            # Allow one block of sideways error or overshoot while dragging.
            along, across = (dx, dz) if u else (dz, dx)
            distance = u or v
            gap = (distance-along) * (1 if distance > 0 else -1)
            if abs(across) <= 1 and -1 <= gap <= 3:
                if self.joined != (u, v):
                    x, z = self.anchors[key]
                    if not self.preview_join(key, (x+u, z+v)):
                        if self.dragging is None:
                            return 0, 0
                        continue
                    self.joined = u, v
                return self.joined
        if self.joined:
            self.preview_join(key, None)
            self.joined = None
        # The two walls share one block. Align the outlines while dragging,
        # then validate the remaining corridor connections once on release.
        for u, v in self.yard_offsets.get(key, ()):
            if abs(dx-u) <= 1 and abs(dz-v) <= 1:
                return u, v
        return dx, dz

    def object_cells(self, target, *, others=False):
        """Include both halves of a chest and all four blocks under a wide mob."""
        for (x, y, z), item in self.object_targets.items():
            same = item[0] is target[0] and item[1] == target[1]
            if same != others:
                steps = (-.5, .5) if x % 1 else (0,)
                for i in steps:
                    for j in steps:
                        yield x+i, y, z+j

    def check_background_drag(self, area, event):
        if self.background_press:
            x, y = self.background_press
            if area.drag_check_threshold(int(x), int(y), int(event.x), int(event.y)):
                self.background_press = None

    def drag(self, area, event):
        self.check_background_drag(area, event)
        if self.object_drag:
            _, (x, z) = self.object_drag
            point = self.plane(area, event.x, event.y)
            if point:
                self.object_offset = round(point[0]-x), round(point[1]-z)
                if any(self.object_offset):
                    self.pressed_monster = None
                self.redraw()
        elif self.dragging:
            key, x, z = self.dragging
            point = self.plane(area, event.x, event.y)
            if point is None:
                return
            a, b = point
            self.offset = self.snap(key, round(a-x), round(b-z))
            self.redraw()
        else:
            super().drag(area, event)

    def release(self, area, event):
        if self.object_drag and event.button == 1:
            target, _ = self.object_drag
            self.object_drag = None
            delta = self.object_offset
            self.object_offset = (0, 0)
            previous = self.selected_mob
            if self.pressed_monster and not any(delta) and target is not previous:
                self.selected_mob = target if ":mob:" in target[1] else None
                if self.selected_mob:
                    self.pressed_monster = None
                    room, key, _ = target
                    self.select((*room["design_key"], int(key.split(":")[2])))
            super().release(area, event)
            if any(delta):
                self.move_object(target, *delta)
            if any(delta) or self.selected_mob is not previous:
                self.redraw()
        elif self.dragging and event.button == 1:
            key, _, _ = self.dragging
            self.dragging = None
            dx, dz = self.offset
            if not self.joined:
                self.offset = (0, 0)
            if dx or dz:
                x, z = self.anchors[key]
                self.move(key, (x+dx, z+dz))
            elif self.pending_opening:
                self.pending_opening()
            self.pending_opening = None
            self.redraw()
        else:
            super().release(area, event)
            self.check_background_drag(area, event)
            if event.button == 1 and self.background_press:
                self.background_press = None
                self.select(None)

    def visible_passages(self):
        visible = self.selected_passages()
        if self.passage_controls and not self.joined:
            ox, oz = self.offset
            for (x, y, z), (direction, _) in self.passage_controls.items():
                if direction[-1] == "closed":
                    visible[x+ox, y, z+oz] = direction
        return visible

    def selected_passages(self):
        selected = super().selected_passages()
        # A joined preview already includes the doorway at its new position.
        ox, oz = (0, 0) if self.joined else self.offset
        for _, point, (dx, dz), role in self.passages.get(self.active, ()):
            x, y, z = point
            selected.pop(point, None)
            direction = dx, dz, role
            if self.passage_controls and not self.joined and point in self.passage_controls:
                direction = self.passage_controls[point][0]
            selected[x+ox, y, z+oz] = direction
        return selected

    def draw_monsters(self, cr, angles, scale, width, height):
        super().draw_monsters(cr, angles, scale, width, height)
        if self.selected_mob:
            for _, bounds, path, _, _, point in self.monster_hits:
                if self.object_targets.get(point) is self.selected_mob:
                    outline(cr, [(bounds, path)], selected=True)
                    break

    def draw_labels(self, area, cr):
        self.marker_hits.clear()
        cells = self.resize_preview[1] if self.resize_preview else self.footprints.get(self.active)
        if cells or self.conflict or self.object_drag:
            width, height = area.get_allocated_width(), area.get_allocated_height()
            project = self.plane_projection(width, height, self.scale(width, height))
        if self.object_drag and any(self.object_offset):
            target, _ = self.object_drag
            dx, dz = self.object_offset
            cr.save()
            cr.new_path()
            for x, y, z in self.object_cells(target):
                cr.new_sub_path()
                for a, b in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)):
                    cr.line_to(*project(x+dx+a, z+dz+b, y-.5))
                cr.close_path()
            cr.set_source_rgba(.1, .85, 1, .55)
            cr.fill_preserve()
            cr.set_source_rgb(.7, 1, 1)
            cr.set_line_width(2)
            cr.stroke()
            cr.restore()
        if self.conflict:
            cr.save()
            cr.new_path()
            for base, top, path in self.conflict:
                y = top+0.5 if self.pitch >= 0 else base-0.5
                cr.move_to(*project(*path[0], y))
                for point in path[1:]:
                    cr.line_to(*project(*point, y))
                cr.close_path()
            cr.set_source_rgba(1, 0.08, 0.05, 0.35)
            cr.fill_preserve()
            cr.set_source_rgb(1, 0.08, 0.05)
            cr.set_line_width(3)
            cr.stroke()
            # Keep the obstruction visible even with the camera level with the floor.
            s, c = math.sin(self.yaw), math.cos(self.yaw)
            for base, top, path in self.conflict:
                for a, b in zip(path, path[1:] + path[:1]):
                    if (b[1]-a[1])*s - (b[0]-a[0])*c <= 0:
                        continue
                    cr.move_to(*project(*a, base-0.5))
                    cr.line_to(*project(*b, base-0.5))
                    cr.line_to(*project(*b, top+0.5))
                    cr.line_to(*project(*a, top+0.5))
                    cr.close_path()
            cr.set_source_rgba(0.85, 0, 0, 0.53)
            cr.fill()
            cr.restore()
        if cells:
            dx, dz = self.offset
            cr.save()
            for x, z in cells:
                for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                    if (x+a, z+b) not in cells:
                        cr.move_to(*project(x+dx+(a+b)/2, z+dz+(b-a)/2))
                        cr.line_to(*project(x+dx+(a-b)/2, z+dz+(b+a)/2))
            cr.set_line_width(4)
            cr.set_source_rgba(0, 0.1, 0.2, 0.8)
            cr.stroke_preserve()
            cr.set_line_width(2)
            cr.set_source_rgb(0.1, 0.95, 1)
            cr.stroke()
            cr.restore()
        super().draw_labels(area, cr)
        if self.resize_preview:
            w, h = self.resize_preview[0]
            text = f"{w} × {h}"
            u, v = project(*self.anchors[self.active])
            cr.save()
            cr.select_font_face("Sans", 0, 1)
            cr.set_font_size(15)
            cr.move_to(u-cr.text_extents(text)[2]/2, v+5)
            cr.text_path(text)
            cr.set_source_rgb(0.06, 0.2, 0.25)
            cr.set_line_width(4)
            cr.stroke_preserve()
            cr.set_source_rgb(1, 1, 1)
            cr.fill()
            cr.restore()
