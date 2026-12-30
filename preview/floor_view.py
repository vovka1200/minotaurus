"""Interactive cutaway of one floor in the plan editor."""

import math
from collections import defaultdict

from localization import tr

from .maze_preview import MazeView


class FloorView(MazeView):
    def __init__(self, area, select, move, monster_tooltip, preview_join):
        self.turn_buttons = {}
        self.corners = ()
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

    def add_rotation_controls(self, overlay, rotate):
        from gi.repository import Gtk

        self.overlay = overlay
        style = Gtk.CssProvider()
        style.load_from_data(b"""
            button { min-width: 24px; min-height: 24px; padding: 1px; border-radius: 50%;
                     background: #103341; color: white; border: 2px solid #21e5ef; }
            button:hover, button:focus { background: #006d79; border-color: white; }
        """)
        for step, icon, title in (
            (-1, "object-rotate-left-symbolic", tr("Повернуть влево на 90°", "Rotate left 90°")),
            (1, "object-rotate-right-symbolic", tr("Повернуть вправо на 90°", "Rotate right 90°")),
        ):
            button = Gtk.Button.new_from_icon_name(icon, Gtk.IconSize.BUTTON)
            button.set_no_show_all(True)
            button.set_tooltip_text(title)
            button.get_accessible().set_name(title)
            button.get_style_context().add_provider(style, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
            button.connect("clicked", lambda _, turn=step: rotate(turn))
            self.turn_buttons[button] = step
            overlay.add_overlay(button)
        overlay.connect("get-child-position", self.position_turn_button)

    def set_active(self, key):
        self.active = key
        self.corners = ()
        if key in self.anchors:
            # Use real outer corners even for L-shaped yards and kitchens with pantries.
            cells = self.footprints[key]
            self.corners = [(x+a/2, z+b/2) for x, z in cells for a in (-1, 1) for b in (-1, 1)
                            if (x+a, z) not in cells and (x, z+b) not in cells]
        for button in self.turn_buttons:
            button.set_visible(bool(self.corners))
        self.redraw()

    def redraw(self, area=None):
        super().redraw(area)
        if self.turn_buttons and self.corners:
            self.overlay.queue_allocate()

    def position_turn_button(self, overlay, button, rect):
        if button not in self.turn_buttons or not self.corners:
            return False
        width, height = overlay.get_allocated_width(), overlay.get_allocated_height()
        project = self.plane_projection(width, height, self.scale(width, height))
        dx, dz = self.offset
        corners = [project(x+dx, z+dz) for x, z in self.corners]
        u, v = min(corners) if self.turn_buttons[button] < 0 else max(corners)
        size = button.get_preferred_size()[1]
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
        if event.button == 1 and self.blocks and event.type != self.double_click:
            key = self.marker_at(event.x, event.y)
            if key is None and self.monster_at(event.x, event.y):
                return super().press(area, event)
            point = self.plane(area, event.x, event.y)
            if point is None:
                return super().press(area, event)
            x, z = point
            if key is None:
                key = next((k for k, cells in self.footprints.items() if (round(x), round(z)) in cells), None)
            if key is not None:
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
        cells = self.footprints.get(self.active)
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
