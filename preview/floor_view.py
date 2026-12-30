"""Interactive cutaway of one floor in the plan editor."""

import math
from collections import defaultdict

from localization import tr

from .maze_preview import MazeView


class FloorView(MazeView):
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
        self.yaw, self.pitch = 0, math.pi/2
        self.redraw()

    def center_room(self, key):
        if not self.footprints.get(key):
            return
        xs, zs = zip(*self.footprints[key])
        self.pivot = (min(xs)+max(xs))/2, 0, (min(zs)+max(zs))/2
        self.redraw()

    def add_room_controls(self, overlay, rotate, size_menu, resize_shapes, apply_resize):
        from gi.repository import Gdk, Gtk

        self.resize_shapes = resize_shapes
        self.apply_resize = apply_resize
        title_size = tr("Изменить размер комнаты", "Resize room")

        self.overlay = overlay
        style = Gtk.CssProvider()
        style.load_from_data(b"""
            button { min-width: 24px; min-height: 24px; padding: 1px; border-radius: 50%;
                     background: #103341; color: white; border: 2px solid #21e5ef; }
            button:hover, button:focus { background: #006d79; border-color: white; }
        """)
        for action, icon, title, callback in (
            ("left", "object-rotate-left-symbolic", tr("Повернуть влево на 90°", "Rotate left 90°"),
             lambda _: rotate(-1)),
            ("right", "object-rotate-right-symbolic", tr("Повернуть вправо на 90°", "Rotate right 90°"),
             lambda _: rotate(1)),
            ("top", "view-fullscreen-symbolic", title_size, size_menu),
            ("bottom", "view-fullscreen-symbolic", title_size, size_menu),
        ):
            button = Gtk.Button.new_from_icon_name(icon, Gtk.IconSize.BUTTON)
            button.set_no_show_all(True)
            button.set_tooltip_text(title)
            button.get_accessible().set_name(title)
            button.get_style_context().add_provider(style, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
            button.connect("clicked", callback)
            if action in ("top", "bottom"):
                button.add_events(Gdk.EventMask.POINTER_MOTION_MASK)
                button.connect("button-press-event", self.resize_press)
                button.connect("motion-notify-event", self.resize_drag)
                button.connect("button-release-event", self.resize_release)
                button.connect("grab-broken-event", self.cancel_resize)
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

    def set_active(self, key, *, resizable=False):
        self.active = key
        self.resize_start = self.resize_options = self.resize_preview = None
        self.corners = self.outer_corners(self.footprints[key]) if key in self.anchors else ()
        for button, action in self.room_buttons.items():
            button.set_visible(bool(self.corners) and (action in ("left", "right") or resizable))
        self.redraw()

    def resize_press(self, button, event):
        if event.button != 1:
            return False
        # The button moves with the outline, so measure the drag in screen coordinates.
        self.resize_start = event.x_root, event.y_root
        self.resize_options = None
        return True

    def resize_targets(self, action):
        fixed = "bottom" if action == "top" else "top"
        current = self.control_corners(self.corners)
        x, z = current[action]
        fx, fz = current[fixed]
        targets = {}
        for size, cells in self.resize_shapes():
            corners = self.control_corners(self.outer_corners(cells))
            # Translate each permitted shape so the opposite handle stays put.
            dx, dz = int(fx-corners[fixed][0]), int(fz-corners[fixed][1])
            a, b = corners[action]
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
            self.resize_options = self.resize_targets(self.room_buttons[button])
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
        if self.room_buttons and self.corners:
            self.overlay.queue_allocate()

    def position_room_button(self, overlay, button, rect):
        if button not in self.room_buttons or not self.corners:
            return False
        width, height = overlay.get_allocated_width(), overlay.get_allocated_height()
        project = self.plane_projection(width, height, self.scale(width, height))
        dx, dz = self.offset
        corners = self.control_corners(self.corners)
        size = button.get_preferred_size()[1]
        action = self.room_buttons[button]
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

    def set_rooms(self, rooms, marker_keys=None, junctions=None):
        self.dragging = None
        self.offset = (0, 0)
        self.joined = None
        self.junctions = junctions or {}
        self.marker_keys = marker_keys or {}
        self.marker_hits.clear()
        self.footprints = defaultdict(set)
        self.anchors = {}
        for room in rooms:
            key = room.get("design_key")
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
        if self.dragging and self.dragging[0] == key:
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

    def press(self, area, event):
        if event.button == 1 and self.blocks:
            double = event.type == self.double_click
            if double:
                # GTK already sent the second press as a possible drag.
                self.dragging = self.origin = self.pressed_monster = None
            key = self.marker_at(event.x, event.y)
            if not double and key is None and self.monster_at(event.x, event.y):
                return super().press(area, event)
            point = self.plane(area, event.x, event.y)
            if point is None:
                return super().press(area, event)
            x, z = point
            if key is None:
                key = next((k for k, cells in self.footprints.items() if (round(x), round(z)) in cells), None)
            if key is not None:
                if double:
                    self.center_room(key)
                    return
                self.select(key)
                if key[1] == "treasury":
                    key = key[0], "exit"
                if key in self.anchors:
                    self.dragging = key, x, z
                self.offset = (0, 0)
                return
        super().press(area, event)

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
                        continue
                    self.joined = u, v
                return self.joined
        if self.joined:
            self.preview_join(key, None)
            self.joined = None
        return dx, dz

    def drag(self, area, event):
        if self.dragging:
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
        if self.dragging and event.button == 1:
            key, _, _ = self.dragging
            self.dragging = None
            dx, dz = self.offset
            self.offset = (0, 0)
            if dx or dz:
                x, z = self.anchors[key]
                self.move(key, (x+dx, z+dz))
            self.redraw()
        else:
            super().release(area, event)

    def selected_passages(self):
        selected = super().selected_passages()
        # A joined preview already includes the doorway at its new position.
        ox, oz = (0, 0) if self.joined else self.offset
        for _, point, (dx, dz), role in self.passages.get(self.active, ()):
            x, y, z = point
            selected.pop(point, None)
            selected[x+ox, y, z+oz] = dx, dz, role
        return selected

    def draw_labels(self, area, cr):
        self.marker_hits.clear()
        cells = self.resize_preview[1] if self.resize_preview else self.footprints.get(self.active)
        if cells:
            width, height = area.get_allocated_width(), area.get_allocated_height()
            project = self.plane_projection(width, height, self.scale(width, height))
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
