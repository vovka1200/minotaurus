"""Orthographic preview of the static blocks in a generated maze."""

import heapq
import math
import re
from array import array
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import cached_property, lru_cache
from itertools import groupby
from random import Random

from localization import Bindings, Text, tr, translated_table

from . import button_icon, lighting, resources
from .monsters import MONSTER_LAYER, TRAP_LAYER, monster_model, outline, silhouette, trap_model
from .interior import (BOX, EMISSIVE, TILTED, DYE_COLORS, bars, block_parts, entity_model,
                       railing, torch_axes, wall_mount)


STAIR_LABEL = ("Выход на {0}-й этаж", "Exit to floor {0}")

MARKER_STYLES = translated_table(lambda: {
    "entrance": (tr("Вход", "Entrance"), (0.02, 0.47, 0.26), -1),
    "exit": (tr("Выход", "Exit"), (0.78, 0.28, 0.04), 1),
    "stair_entrance": (tr(*STAIR_LABEL), (0.02, 0.47, 0.26), -1),
    "stair_exit": (tr(*STAIR_LABEL), (0.78, 0.28, 0.04), 1),
    "trapdoor": (tr("Сундук с люком", "Trapdoor chest"), (0.50, 0.19, 0.68), 1),
    "roof_exit": (tr("Выход на крышу", "Roof exit"), (0.12, 0.32, 0.75), -1),
})


ROOM_NAMES = translated_table(lambda: {
    "bedroom": tr("Спальня", "Bedroom"),
    "library": tr("Библиотека", "Library"),
    "warehouse": tr("Склад", "Warehouse"),
    "kitchen": tr("Кухня", "Kitchen"),
    "forge": tr("Кузница", "Forge"),
    "pantry": tr("Кладовая", "Pantry"),
    "balcony_type1": tr("Балкон 1", "Balcony 1"),
    "living_room": tr("Гостиная", "Living room"),
    "laboratory": tr("Лаборатория", "Laboratory"),
    "armory": tr("Оружейная", "Armory"),
    "treasury": tr("Сокровищница", "Treasury"),
    "barracks": tr("Казарма", "Barracks"),
    "courtyard_shooting_range": tr("Стрельбище", "Shooting range"),
    "courtyard_training_hall": tr("Тренировочная", "Training room"),
    "courtyard_minotaur": tr("Лабиринт Минотавра", "Minotaur’s maze"),
    "courtyard_type1": tr("Двор 1", "Courtyard 1"),
    "courtyard_type3": tr("Двор 3", "Courtyard 3"),
    "courtyard_type4": tr("Двор 4", "Courtyard 4"),
    "courtyard_maze_type5": tr("Лабиринт 5 «Заросший»", "Maze 5 “Overgrown”"),
    "courtyard_maze_type4": tr("Двор-лабиринт 4", "Courtyard maze 4"),
    "courtyard_maze_type3": tr("Двор-лабиринт 3", "Courtyard maze 3"),
    "courtyard_maze_type2": tr("Двор-лабиринт 2", "Courtyard maze 2"),
    "courtyard_maze_type1": tr("Двор-лабиринт 1", "Courtyard maze 1"),
    "courtyard_type5": tr("Двор 5 · Фонтан", "Courtyard 5 · Fountain"),
    "courtyard_type2": tr("Двор 2", "Courtyard 2"),
    "corridor_type1": tr("Коридор 1", "Corridor 1"),
    "corridor_type2": tr("Коридор 2", "Corridor 2"),
    "corridor_type3": tr("Коридор 3", "Corridor 3"),
    "corridor_type4": tr("Коридор 4", "Corridor 4"),
    "corridor_type5": tr("Коридор 5", "Corridor 5"),
    "bridge_type1": tr("Мост 1", "Bridge 1"),
    "bridge_type2": tr("Мост 2", "Bridge 2"),
    "bridge_type3": tr("Мост 3", "Bridge 3"),
    "staircase_type1": tr("Лестница 1", "Staircase 1"),
    "staircase_type2": tr("Лестница 2", "Staircase 2"),
    "staircase_type3": tr("Лестница 3", "Staircase 3"),
})


def _preview_toggle(ui, icon, title, description):
    from gi.repository import Gtk

    button = Gtk.ToggleButton()
    button.set_image(Gtk.Image.new_from_icon_name(icon, Gtk.IconSize.BUTTON))
    ru, en = title.translations
    ru_hint, en_hint = description.translations
    ui.tooltip(button, Text(f"{ru}\n{ru_hint}", f"{en}\n{en_hint}"))
    ui.name(button, title)
    return button


def add_highlight_controls(bar, warning, view, selected=(), *, single_floor=False, show_solution=False, ui=None):
    from gi.repository import Gtk, Pango

    ui = ui or Bindings()
    floor = Gtk.ComboBoxText()
    ui.tooltip(floor, Text("Выделить этаж. Остальные этажи останутся едва видны", "Highlight a floor and dim the others"))
    if not single_floor:
        bar.pack_start(floor, False, False, 0)
    menu = Gtk.MenuButton()
    ui.set(menu, "label", Text("Выделить помещения ▾", "Highlight rooms ▾"))
    button_icon(menu, "edit-select-all")
    bar.pack_start(menu, False, False, 0)
    title = Text("Снять выделение", "Clear highlights")
    clear = Gtk.Button.new_from_icon_name("edit-clear-symbolic", Gtk.IconSize.BUTTON)
    ui.tooltip(clear, title)
    ui.name(clear, title)
    bar.pack_start(clear, False, False, 0)
    legend = Gtk.Label(xalign=0, ellipsize=Pango.EllipsizeMode.END)
    bar.pack_start(legend, True, True, 0)
    solution = _preview_toggle(
        ui, "emoji-flags-symbolic", Text("Путь решения", "Solution path"),
        Text("Проверить проходимость и показать путь от входа до выхода",
           "Check whether the maze can be completed and show the route"))
    bar.pack_start(solution, False, False, 0)

    def update_warning():
        message = view.solution_warning if view.show_solution else ""
        if isinstance(message, Text):
            message = message.current()
        warning.set_text("⚠ " + message if message else "")
        warning.set_visible(bool(message))

    def toggle_solution(check):
        view.show_solution = check.get_active()
        update_warning()
        view.redraw()

    solution.connect("toggled", toggle_solution)
    solution.set_active(show_solution)
    popup = Gtk.Popover.new(menu)
    menu.set_popover(popup)
    grid = Gtk.Grid(column_spacing=16, row_spacing=4, border_width=12)
    popup.add(grid)
    checks = {}

    def get_highlights():
        return [k for k, check in checks.items() if check.get_active()]

    def update_legend():
        active = [k for k in get_highlights() if not single_floor or checks[k].get_sensitive()]
        legend.set_text(", ".join(ROOM_NAMES[kind] for kind in active))
        legend.set_tooltip_text(legend.get_text() or None)
        return active

    def refresh(*_):
        clear.set_sensitive(bool(get_highlights()) or floor.get_active() > 0)
        view.highlight(update_legend())

    for index, kind in enumerate(sorted(ROOM_NAMES, key=lambda k: ROOM_NAMES[k].casefold())):
        check = Gtk.CheckButton(label=ROOM_NAMES[kind])
        check.set_active(kind in selected)
        check.connect("toggled", refresh)
        grid.attach(check, index // 9, index % 9, 1, 1)
        checks[kind] = check
    grid.show_all()

    def select_floor(combo):
        key = combo.get_active_id()
        if key is not None:
            view.set_floor(None if key == "all" else int(key))
            refresh()

    floor.connect("changed", select_floor)

    def deselect(*_):
        floor.set_active(0)
        for check in checks.values():
            check.set_active(False)

    room_counts = {}

    def translate():
        for number, row in enumerate(floor.get_model()):
            row[0] = tr("Этаж {0}", "Floor {0}").format(number) if number else tr("Все этажи", "All floors")
        for index, kind in enumerate(sorted(checks, key=lambda k: ROOM_NAMES[k].casefold())):
            check = checks[kind]
            grid.child_set_property(check, "left-attach", index // 9)
            grid.child_set_property(check, "top-attach", index % 9)
            check.set_label(f"{ROOM_NAMES[kind]}  ({room_counts.get(kind, 0)})")
        update_legend()
        update_warning()
        view.redraw()

    ui.callbacks.append(translate)

    def update(counts):
        nonlocal room_counts
        room_counts = counts
        floor.remove_all()
        floor.append("all", tr("Все этажи", "All floors"))
        heights = sorted(view.floors, key=abs)
        for number, y in enumerate(heights, 1):
            floor.append(str(y), tr("Этаж {0}", "Floor {0}").format(number))
        floor.set_active(0)
        floor.set_sensitive(len(heights) > 1)
        solution.set_sensitive(bool(counts))
        if not counts and not single_floor:
            solution.set_active(False)
        update_warning()
        menu.set_sensitive(bool(counts))
        for kind, check in checks.items():
            check.set_sensitive(bool(counts.get(kind, 0)))
            check.set_label(f"{ROOM_NAMES[kind]}  ({counts.get(kind, 0)})")
        refresh()

    clear.connect("clicked", deselect)
    update({})
    return update, get_highlights


class PreviewPanel:
    """Shared 3D viewport, display controls and room filters for both windows."""

    def __init__(self, preview, view, highlights=(), *, single_floor=False, inside=True,
                 lighting=True, monsters=True, solution=False, ui=None):
        from gi.repository import GObject, Gtk

        ui = ui or Bindings()
        self.view = view
        self.single_floor = single_floor
        controls = Gtk.Box(spacing=5)
        preview.pack_start(controls, False, False, 0)
        warning = Gtk.Label(xalign=0, wrap=True, no_show_all=True)
        preview.pack_start(warning, False, False, 0)
        self.update_types, self.get_highlights = add_highlight_controls(
            controls, warning, view, highlights, single_floor=single_floor, show_solution=solution, ui=ui)
        self.overlay = Gtk.Overlay()
        view.attach(self.overlay)
        preview.pack_start(self.overlay, True, True, 0)
        hint = ui.label(Text("ЛКМ — перенос · ПКМ — поворот · Колесо — масштаб",
                             "Left drag to pan · Right drag to rotate · Scroll to zoom"),
                        xalign=0, wrap=True)
        hint.get_style_context().add_class("dim-label")
        preview.pack_end(hint, False, False, 0)
        reset = Gtk.Button()
        ui.set(reset, "label", Text("Сбросить вид", "Reset view"))
        button_icon(reset, "view-refresh")
        reset.connect("clicked", self.reset)
        controls.pack_end(reset, False, False, 0)
        if single_floor:
            title = tr("Вид сверху", "Top view")
            top = button_icon(Gtk.Button(label=title, tooltip_text=title), "view-grid")
            top.connect("clicked", lambda _: view.top_view())
            controls.pack_end(top, False, False, 0)
        self.inside = _preview_toggle(
            ui, "view-reveal-symbolic", Text("Внутри", "Inside"),
            Text("Скрывать ближние стены, потолок при взгляде сверху и пол при взгляде снизу",
               "Hide nearby walls, the ceiling when looking down and the floor when looking up"))
        lighting_button = _preview_toggle(
            ui, "display-brightness-symbolic", Text("Освещение", "Lighting"),
            Text("Показать свет от окон, фонарей, факелов и других источников внутри помещений",
               "Show light from windows, lanterns, torches and other sources"))
        self.monsters_button = monsters_button = _preview_toggle(
            ui, "face-devilish-symbolic", Text("Монстры, ловушки и сундуки", "Mobs, traps and chests"),
            Text("Выделить монстров, ловушки, сундуки и стойки для брони. Без сида показаны возможные места плит",
               "Highlight mobs, traps, chests and armor stands. Without a seed, trap locations are approximate."))
        self.inside.connect("toggled", lambda button: view.set_inside(button.get_active()))
        lighting_button.connect("toggled", lambda button: view.set_lighting(button.get_active()))
        monsters_button.connect("toggled", lambda button: view.set_monsters(button.get_active()))
        controls.pack_start(self.inside, False, False, 0)
        for button in (lighting_button, monsters_button):
            self.inside.bind_property("active", button, "sensitive", GObject.BindingFlags.SYNC_CREATE)
            controls.pack_start(button, False, False, 0)
        if single_floor:
            self.inside.set_active(inside)
            lighting_button.set_active(lighting)
            monsters_button.set_active(monsters)

    def get_settings(self):
        return dict(inside=self.view.inside, lighting=self.view.lighting, monsters=self.view.monsters,
                    solution=self.view.show_solution, highlights=self.get_highlights())

    def reset(self, *_):
        self.view.reset()
        if self.view.highlighted:
            self.view.fit_highlight()
        elif self.single_floor:
            self.view.fit_blocks(self.view.blocks)

    def set_model(self, report, *, keep_camera=False, floor_angles=None):
        view = self.view
        if keep_camera and view.blocks:
            camera = view.pivot, view.yaw, view.pitch, view.zoom / view.diameter
        else:
            camera = None
        view.set_prepared(report["preview"], report["markers"], report["room_diameter"],
                          floors=report["sections"], stair_markers=report.get("stair_markers"),
                          solution=report["solution"], solution_line=report.get("solution_line", ()),
                          passages=report.get("passages"), room_boxes=report.get("room_boxes", ()),
                          solution_chests=report["solution_chests"], solution_warning=report["solution_warning"])
        self.update_types(report["counts"])
        if camera:
            view.pivot, view.yaw, view.pitch, scale = camera
            view.zoom = scale * view.diameter
            view.pending_fit = None
            view.redraw()
        elif floor_angles is not None:
            view.fit_floor(*floor_angles)
        else:
            self.reset()


def preview_data(commands, regions, floor_ys, markers, wall, dungeon, *, stage=None, overhead=()):
    """Collect the same blocks, lighting, inventories and path locally or in a worker."""
    report = dict(groups={}, inside={}, inventories=[], solution=[], markers=markers, dungeon=dungeon,
                  counts=Counter(region[0] for region in regions), room_diameter=largest_room_diameter(regions))
    report["room_boxes"] = list(room_boxes(regions, floor_ys))
    report["blocks"] = surface_blocks(commands, "", regions, report["groups"],
                                      wall=wall, inside=report["inside"], floor_ys=floor_ys,
                                      dungeon=dungeon, stage=stage, overhead=overhead, inventories=report["inventories"],
                                      markers=markers, solution=report["solution"], route_info=report)
    return report


def prepare_preview(report, *, stage=None):
    inventories = {tuple(pos): data for pos, data in report.pop("inventories")}
    report["sections"] = {int(y): MazeView.prepare_sections(layers, inventories)
                          for y, layers in report.pop("inside").items()}
    report["preview"] = MazeView.prepare_blocks(report.pop("blocks"), report.pop("groups"), stage=stage)


# The low six bits describe visible faces. Above them, surface_blocks stores
# occupied octants for partial blocks. The prepared model stores one octant ID.
FACE_BITS = 6
OCTANTS = tuple((i & 1, (i >> 1) & 1, (i >> 2) & 1) for i in range(8))


@lru_cache(maxsize=256)
def block_shape(state):
    material, _, properties = state.removesuffix("]").partition("[")
    options = dict(field.split("=", 1) for field in properties.split(",") if "=" in field)
    slab = material.endswith("_slab")
    if slab and options.get("type") == "double":
        return 0
    top = options.get("type" if slab else "half") == "top"
    facing = options.get("facing", "north")
    fx, fz = {"north": (0, -1), "east": (1, 0), "south": (0, 1), "west": (-1, 0)}[facing]
    shape = options.get("shape", "straight")
    occupied = 0
    for i, (x, y, z) in enumerate(OCTANTS):
        # The full layer and the raised step swap places for upside-down stairs.
        forward = (2*x-1)*fx + (2*z-1)*fz > 0
        left = (2*x-1)*fz - (2*z-1)*fx > 0
        side = left if shape.endswith("_left") else not left
        if shape.startswith("outer_"):
            forward = forward and side
        elif shape.startswith("inner_"):
            forward = forward or side
        if y == top or (not slab and forward):
            occupied |= 1 << i
    return occupied


ANCHOR_Y = -1
FOUNDATION_FADE = 5


def block_map(commands, prefix="", *, shapes=None, models=None, entities=None, monsters=None,
              mounts=None, sources=None, chests=None, wall="stone_bricks", foundation=None):
    blocks = {}
    trap_target = None
    for line in commands:
        if not line.startswith(prefix):
            continue
        command = line[len(prefix):]
        height = 0
        # Terrain is only known in-game. Show the open columns below the
        # entrance anchor for a few more blocks, including the stair trim.
        ground = False
        if command.startswith("summon minecraft:marker ") and '"minotaurus_foundation"' in command:
            x, y, z = (int(token[1:] or 0) for token in command.split()[2:5])
            bottom = ANCHOR_Y - FOUNDATION_FADE
            if y < bottom:
                continue
            command = f"fill ~{x} ~{y} ~{z} ~{x} ~{bottom} ~{z} minecraft:{wall}"
            ground = True
        elif " #minotaurus:foundation_replaceable run setblock " in command:
            command = command.partition(" run ")[2]
            ground = True
        if command.startswith("execute positioned ~ ~"):
            position, _, command = command.partition(" run ")
            height = int(position.split()[3][1:] or 0)
        if (monsters is not None and command.startswith(("execute if block ", "execute unless block "))
                and command.rstrip().endswith(("_pressure_plate", " minecraft:magma_block"))):
            # Без сида игра выбирает места ловушек при постройке.
            magma = command.rstrip().endswith(" minecraft:magma_block")
            coords = command.rsplit(" run setblock ", 1)[1].split()[:3]
            x, y, z = (int(token[1:] or 0) for token in coords)
            cell, entry = trap_model((x, y + height + int(magma), z), None, magma=magma)
            monsters[cell].append(entry)
        if monsters is not None and '"minotaurus_monster"' in command:
            if model := monster_model(command, height):
                cell, entry = model
                monsters[cell].append(entry)
        if entities is not None and " run summon " in command:
            entity = entity_model(command, height)
            if entity:
                entities.append(entity)
        if not command.startswith(("fill ", "setblock ")):
            continue
        parts = command.split()
        end = 7 if parts[0] == "fill" else 4
        coords = [int(token[1:] or 0) for token in parts[1:end]]
        x, y, z = coords[:3]
        keep = parts[-1] == "keep"
        replace = (parts[end+2].removeprefix("minecraft:")
                   if parts[0] == "fill" and parts[end+1:end+2] == ["replace"] and len(parts) > end+2 else None)
        u, v, w = coords[-3:]
        state = parts[end].split("{", 1)[0].removeprefix("minecraft:")
        material = state.split("[", 1)[0]
        if monsters is not None:
            # Генератор ставит раздатчик, затем накладку и плиту одной ловушки.
            if material == "dispenser" and "minotaurus_trap:1b" in command:
                trap_target = (x, y + height + 1, z)
            elif trap_target is not None and material.endswith("_pressure_plate"):
                cell, entry = trap_model((x, y + height, z), trap_target)
                monsters[cell].append(entry)
                trap_target = None
        if models is not None and material == "nether_wart":
            age = int(state.partition("age=")[2][:1] or 0)
            material = f"nether_wart_stage{(0, 1, 1, 2)[age]}"
        if models is not None and material == "pointed_dripstone":
            direction = "down" if "vertical_direction=down" in state else "up"
            if "thickness=base" in state or "thickness=frustum" in state:
                thickness = "base" if "thickness=base" in state else "frustum"
                material = f"pointed_dripstone_{direction}_{thickness}"
            elif direction == "down":
                material = "pointed_dripstone_down"
        light = lighting.emission(material, state) if sources is not None else 0
        mount = wall_mount(material, state) if mounts is not None else None
        model = list(block_parts(material, parts[end])) if models is not None else None
        shape = block_shape(state) if shapes is not None and material.endswith(("_slab", "_stairs")) else 0
        for i in range(min(x, u), max(x, u) + 1):
            for j in range(min(y, v) + height, max(y, v) + height + 1):
                for k in range(min(z, w), max(z, w) + 1):
                    key = (i, j, k)
                    if keep and key in blocks:
                        continue
                    if replace is not None and blocks.get(key, "air") != replace:
                        continue
                    if chests is not None:
                        if material.endswith("chest"):
                            chests[key] = state, command.partition("Items:[")[2]
                        else:
                            chests.pop(key, None)
                    if sources is not None:
                        if light:
                            sources[key] = light
                        else:
                            sources.pop(key, None)
                    if mounts is not None:
                        if mount:
                            mounts[key] = mount
                        else:
                            mounts.pop(key, None)
                    if models is not None:
                        if model:
                            models[key] = model
                        else:
                            models.pop(key, None)
                    if shapes is not None:
                        if shape:
                            shapes[key] = shape
                        else:
                            shapes.pop(key, None)
                    if foundation is not None and ANCHOR_Y - FOUNDATION_FADE <= j < ANCHOR_Y:
                        if ground:
                            foundation.add(key)
                        else:
                            foundation.discard(key)
                    if material == "air":
                        blocks.pop(key, None)
                    else:
                        blocks[key] = material

    return blocks


# Minecraft 26.4.1, with the plains tint applied to the grass and foliage.
SHORT_GRASS = ((61, 80, 38), (67, 88, 41), (74, 96, 46),
               (82, 107, 51), (91, 119, 56), (105, 136, 64))
TALL_GRASS = ((59, 78, 36), (65, 87, 40), (74, 96, 46), (84, 107, 52), (98, 126, 60))
FLOWERS = {
    "poppy": (237, 48, 44),
    "dandelion": (255, 236, 79),
    "cornflower": (70, 106, 235),
    "oxeye_daisy": (247, 247, 247),
}
DUNGEON_SPRITES = {
    "red_mushroom", "brown_mushroom", "warped_fungus", "crimson_fungus",
    "warped_roots", "crimson_roots", "nether_sprouts", "nether_wart", "firefly_bush", "cave_vines",
    "nether_wart_stage0", "nether_wart_stage1", "nether_wart_stage2",
    "pointed_dripstone", "pointed_dripstone_down",
    "pointed_dripstone_down_base", "pointed_dripstone_down_frustum", "pointed_dripstone_up_frustum",
}
SPRITE_MATERIALS = {*DUNGEON_SPRITES, "short_grass", "tall_grass", "cobweb", *FLOWERS}


def plant_pixels(name):
    """Original pixel art, row zero at ground level for both renderers."""
    pixels = [(0, 0, 0, 0)] * 256

    def dot(x, y, color):
        pixels[y*16+x] = (*color, 255)

    path = {"nether_wart": "nether_wart_stage2", "pointed_dripstone": "pointed_dripstone_up_tip",
            "pointed_dripstone_down": "pointed_dripstone_down_tip",
            "cave_vines": "cave_vines_lit", "tall_grass": "tall_grass_bottom"}.get(name, name)
    image = resources.pixels("block/" + path)
    if image:
        for i, color in enumerate(image):
            if color:
                if "grass" in name:
                    color = tuple(c*t//255 for c, t in zip(color, (145, 189, 89)))
                dot(i%16, i//16, color)
    elif name in DUNGEON_SPRITES:
        hanging = name.startswith("pointed_dripstone_down") or name == "cave_vines"
        cap = name.endswith(("mushroom", "fungus"))
        stem = name.endswith(("_base", "_frustum"))
        height = 16 if stem else 8 if cap else 14
        if name.startswith("nether_wart_stage"):
            height = (5, 9, 14)[int(name[-1])]
        for y in range(height):
            width = (4 if y >= 4 else 1) if cap else max(1, (15-y)//4)
            if stem:
                width = 6 if name.endswith("_base") else 5-y//8
            for x in range(8-width, 8+width):
                if not cap and "dripstone" not in name and (x+y)%3 == 0:
                    continue
                color = (222, 203, 172) if cap and y < 4 else block_color(name)
                dot(x, 15-y if hanging else y, color)
    elif name == "cobweb":
        # Uneven strands run to the edges of the block. The two crossed
        # planes overlap, so leave large clear gaps between knots.
        web = (
            "+....:......+..#",
            ".#...+.....:..+.",
            "..++..#...+..#..",
            "..:.+#.++#..+.:.",
            ".+...+...:+#...+",
            "#:...:...+#.....",
            "..++..+.#..:..:+",
            "....#++#..++#+..",
            "...:..#++#...:..",
            "..+..+...+:...+.",
            ".#++#..:+..+...#",
            "+..+.++#...:++..",
            "...:...+..+...+#",
            "..+....:.#.....:",
            ".+......+.+.....",
            "#......+...:....",
        )
        silk = {":": (171, 177, 181), "+": (220, 223, 224), "#": (249, 249, 246)}
        for y, row in enumerate(reversed(web)):
            for x, thread in enumerate(row):
                if thread != ".":
                    dot(x, y, silk[thread])
    elif name in FLOWERS:
        stem, leaf, shade = {
            "poppy": ((32, 70, 38), (38, 90, 37), (191, 37, 41)),
            "dandelion": ((23, 124, 4), (85, 171, 45), (254, 214, 57)),
            "cornflower": ((46, 105, 36), (87, 140, 77), (42, 76, 199)),
            "oxeye_daisy": ((23, 124, 4), (82, 154, 46), (214, 232, 232)),
        }[name]
        for y in range(10):
            dot(7 + (y // 4) % 2, y, stem)
        for x, y in ((4, 5), (5, 5), (5, 4), (6, 4), (6, 3), (7, 3),
                     (9, 6), (9, 7), (10, 7), (10, 8), (11, 8)):
            dot(x, y, leaf if (x+y) % 2 else stem)
        petals = {
            "poppy": ("##..##", "######", ".####.", "..oo.."),
            "dandelion": ("..##..", ".####.", "######", ".####."),
            "cornflower": ("#.#.#", "#####", ".###.", "..#.."),
            "oxeye_daisy": ("..###..", ".#####.", "##ooo##", ".#ooo#.", "..###.."),
        }[name]
        for j, row in enumerate(reversed(petals)):
            for i, char in enumerate(row):
                if char == ".":
                    continue
                color = FLOWERS[name]
                if char == "o":
                    color = (254, 214, 57) if name == "oxeye_daisy" else (155, 34, 26)
                elif j == 0 or (i+j*3) % 5 == 0:
                    color = shade
                dot(7 - len(row)//2 + i, 9+j, color)
    else:
        tall = name.startswith("tall_grass")
        base = 16 if name == "tall_grass_top" else 0
        palette = TALL_GRASS if tall else SHORT_GRASS
        for x, lean, height, tone in (
            (4, -4, 7, 0), (5, -2, 11, 1), (6, 2, 8, -1),
            (7, -1, 13, 0), (8, 4, 10, 1), (9, 1, 12, -1),
            (10, 5, 7, 1), (11, 2, 9, 0), (7, -5, 6, -2),
        ):
            height = height*2 + 4 if tall else height
            for y in range(base, min(base+16, height)):
                index = 1 + tone + round(3*y/height)
                color = palette[max(0, min(index, len(palette)-1))]
                u = x + round(lean * (y/height)**1.5)
                dot(u, y-base, color)
                if y < height*0.55:
                    dot(u+1, y-base, color)
    return bytes(channel for pixel in pixels for channel in pixel)



@lru_cache(maxsize=256)
def cairo_plant(tile, tint):
    import cairo

    pixels = array("I")
    data = SPRITES[tile]
    for i in range(0, len(data), 4):
        r, g, b, a = data[i:i+4]
        if tint != (1, 1, 1):
            r, g, b = (round(c*light) for c, light in zip((r, g, b), tint))
        pixels.append((a << 24 | r << 16 | g << 8 | b) if a else 0)
    surface = cairo.ImageSurface.create_for_data(pixels, cairo.FORMAT_ARGB32, 16, 16)
    pattern = cairo.SurfacePattern(surface)
    pattern.set_filter(cairo.FILTER_NEAREST)
    return pattern


def room_boxes(regions, floor_ys):
    """Keep the centre of the entire room when splitting an L-shaped footprint."""
    for (kind, bottom, top, cells), floor in zip(regions, floor_ys):
        if not cells:
            continue
        xs, zs = zip(*cells)
        centre = (min(xs)+max(xs))/2, (min(zs)+max(zs))/2
        rows = []
        for x, row in groupby(sorted(cells), key=lambda p: p[0]):
            zs = [z for _, z in row]
            rows.append((x, zs[0], zs[-1]))
        for (z0, z1), strip in groupby(rows, key=lambda row: row[1:]):
            xs = [x for x, _, _ in strip]
            yield kind, centre, floor, xs[0]-.5, xs[-1]+.5, z0-.5, z1+.5, bottom-.5, top+.5


def marker_anchor(role, x, y, z, boxes):
    """Choose a fixed top-face corner in the maze, independent of the camera."""
    # At shared thresholds point out of the corridor on this floor.
    role = role.partition(":")[0]
    owner = {"trapdoor": "warehouse", "roof_exit": "staircase_type3"}.get(role, "corridor_")
    matches = [(kind.startswith(owner), centre) for kind, centre, _, x0, x1, z0, z1, bottom, top in boxes
               if x0 <= x <= x1 and z0 <= z <= z1 and bottom <= y <= top]
    if not matches:
        return (x, y, z), None
    _, (cx, cz) = max(matches, key=lambda item: item[0])
    # A double doorway is centred on the seam between two blocks.
    rx = 0.5 if x == int(x) else 1
    rz = 0.5 if z == int(z) else 1
    # Prefer the north or east edge when two corners are equally far.
    return (x-rx if x < cx else x+rx, y, z+rz if z > cz else z-rz), (cx, cz)


def project_marker(role, x, y, z, boxes, project):
    """Project the fixed corner and pick a preferred diagonal for ties."""
    (ax, ay, az), centre = marker_anchor(role, x, y, z, boxes)
    px, py = project(ax, az, ay)
    if centre is None:
        return px, py, None
    mid, _ = project(*centre, y)
    return px, py, math.atan2(-1, -1 if px < mid else 1)


def label_span(x, y, dx, dy, axes, margin, height):
    """Interval along a ray where the label overlaps a projected room."""
    start, end = 0, math.inf
    for nx, ny, low, high in axes:
        pad = abs(nx)*margin + abs(ny)*height
        origin = x*nx + y*ny
        speed = dx*nx + dy*ny
        if abs(speed) < 1e-8:
            if not low-pad <= origin <= high+pad:
                return None
            continue
        a, b = (low-pad-origin)/speed, (high+pad-origin)/speed
        start, end = max(start, min(a, b)), min(end, max(a, b))
        if end < start:
            return None
    return start, end


def label_position(x, y, width, height, margin, half_text, angle, labels, rooms):
    """Find the nearest outer edge along the four screen diagonals."""
    window = ((1, 0, margin, width-margin), (0, 1, 18, height-18))
    occupied = [((1, 0, u-r, u+r), (0, 1, v-16, v+16)) for u, v, r in labels]
    # Leave enough shaft visible between the arrowhead and the text.
    tip = ((1, 0, x-13, x+13), (0, 1, y-12, y+12))
    occupied.append(tip)

    def placement(dx, dy, obstacles, minimum):
        best = None
        for offset in (0, half_text, -half_text):
            visible = label_span(x+offset, y, dx, dy, window, 0, 0)
            if not visible:
                continue
            start, end = visible
            start = max(start, minimum)
            if start > end:
                continue
            spans = (label_span(x+offset, y, dx, dy, axes, margin, 16) for axes in obstacles)
            for low, high in sorted(span for span in spans if span):
                if low > start:
                    break
                start = max(start, high+1)
            if start <= end:
                joint = x + dx*start
                score = start + abs(offset)
                if best is None or score < best[0]:
                    best = score, joint+offset, y+dy*start, joint
        return best

    # A gap between rooms is still inside the maze. Follow each shaft
    # to its last intersection with any projected room on the visible floors.
    rays = []
    for turn in range(4):
        direction = angle + turn*math.pi/2
        dx, dy = math.cos(direction), math.sin(direction)
        spans = (label_span(x, y, dx, dy, axes, 0, 0) for axes in rooms)
        edge = max((span[1] for span in spans if span), default=0)
        rays.append((round(edge, 6), dx, dy))
    rays.sort(key=lambda ray: ray[0])

    obstacles = [*occupied, *rooms]
    # If the outer edges are off screen, try gaps before covering a room.
    for outside, avoid in ((True, obstacles), (False, obstacles), (False, occupied), (False, [tip])):
        best = None
        for edge, dx, dy in rays:
            if best and edge > best[0]:
                break
            candidate = placement(dx, dy, avoid, edge if outside else 0)
            if candidate and (not best or candidate[0] < best[1] - 1e-6):
                best = edge, *candidate
        if best:
            return best[2:]
    cx = min(width-margin, max(margin, x))
    return cx, min(height-18, max(18, y+40)), cx


def largest_room_diameter(regions):
    diameter = 0
    for _, bottom, top, cells in regions:
        if cells:
            xs, zs = zip(*cells)
            diameter = max(diameter, math.hypot(max(xs)-min(xs)+1, top-bottom+1, max(zs)-min(zs)+1))
    return diameter


# Separate the upper walls before culling faces so the floor-level slice
# has solid tops. The low bits still control cuts from oblique views.
PLAN_HEIGHT = 2
ABOVE_PLAN = 128


def plan_thresholds(passages):
    # Markers are 1.5 blocks above the threshold centre, on the seam for double doors.
    return {(i, y-1.5, j)
            for entries in passages.values() for _, (x, y, z), _, _ in entries
            for i in range(math.floor(x), math.ceil(x)+1)
            for j in range(math.floor(z), math.ceil(z)+1)}


def plan_block(block, wall, thresholds, shelf=False):
    # Pale thresholds stay distinct from walls of the same material.
    x, y, z, faces, color, tile = block
    if shelf and faces & 16:
        color = tuple(c*0.55 for c in color)
    elif (x, y, z) in thresholds:
        color = tuple(c*0.72 + 0.28 for c in color)
    elif wall:
        color = tuple(c*0.90 for c in color)
    else:
        return block
    return x, y, z, faces, color, tile


def hidden_section(mask, cut):
    if cut is None:
        return False
    if cut == 16 and mask & ABOVE_PLAN:
        return True
    direction = mask & ~ABOVE_PLAN
    return direction != 0 and direction & cut == direction


def room_sections(kind, bottom, top, cells, occupied, mounts, blocks, floor_y=None):
    # Group blocks by the directions from which they obstruct the interior.
    # Include the ice lining and snow ceiling in the pantry cut, and the
    # iron lining and shutter mechanism in the treasury cut.
    thickness = 2 if kind in ("treasury", "pantry") else 1
    ceiling = top - {"treasury": 3, "pantry": 1}.get(kind, 0)
    footprint = set(map(tuple, cells))
    sections = defaultdict(set)
    for x, z in footprint:
        wall = 0
        for bit, (dx, dz) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
            if (x + dx*thickness, z + dz*thickness) not in footprint:
                wall |= 1 << bit
        floor = bottom + 1
        roof = ceiling
        if kind == "barracks" and blocks.get((x, top-1, z), "").endswith("_stairs"):
            # Hide the cornice with the ceiling, keeping the lantern chains visible.
            roof -= 1
        if kind == "staircase_type3":
            # The ceiling follows the two steps of the short flight.
            roof = max((y for y in range(top-2, top+1) if (x, y, z) in occupied), default=top)
            floor = roof - 5
        limit = floor + PLAN_HEIGHT
        if kind in ("staircase_type1", "staircase_type2") and floor_y is not None:
            # The editor can show the same shaft from either landing.
            limit = floor_y + PLAN_HEIGHT - 1
        elif kind == "treasury":
            limit = bottom + 2 + PLAN_HEIGHT  # The entrance is one step above the hall.
        for y in range(bottom, top+1):
            pos = x, y, z
            if pos in occupied:
                direction = 32 if y <= floor else 16 if y >= roof else mounts.get(pos, wall)
                if isinstance(direction, tuple):
                    # Only lichen attached to the perimeter disappears with the near wall.
                    dx, dz = direction
                    direction = 0
                    if (x + 2*dx, z + 2*dz) not in footprint:
                        direction = {(1, 0): 1, (-1, 0): 2, (0, 1): 4, (0, -1): 8}[dx, dz]
                if limit < y < roof:
                    direction |= ABOVE_PLAN
                sections[direction].add(pos)
    return sections


def chest_contents(chests):
    """Both halves open the same inventory."""
    contents = {pos: data for pos, (_, data) in chests.items()}
    right = {"north": (1, 0), "east": (0, 1), "south": (-1, 0), "west": (0, -1)}
    for pos, (state, data) in chests.items():
        if "type=left" not in state:
            continue
        facing = state.partition("facing=")[2].split(",")[0].rstrip("]")
        if facing in right:
            x, y, z = pos
            dx, dz = right[facing]
            other = x + dx, y, z + dz
            if other in chests and chests[other][0] == state.replace("type=left", "type=right"):
                contents[pos] = contents[other] = data + "," + chests[other][1]
    return contents


def solution_path(blocks, regions, markers, inventories=None):
    """Without inventory data, check geometry only (including crawl tunnels)."""
    return check_route(blocks, regions, markers, inventories)[0]


def _route_clear(material):
    return (material is None or material in SPRITE_MATERIALS
            or material.endswith(("_door", "_button", "_pressure_plate", "torch", "_banner")))


def _trapdoor_pickups(blocks, regions, inventories):
    """Map positions within reach of a warehouse trapdoor to its chest."""
    def visible(pos):
        material = blocks.get(pos)
        return _route_clear(material) or material.endswith(("lantern", "candle"))

    pickups = {}
    supplies = {pos for pos, items in inventories.items() if re.search(r'id:"minecraft:\w+_trapdoor"', items)}
    for kind, bottom, _, cells in regions:
        if kind != "warehouse":
            continue
        y = bottom + 2
        for x, z in cells:
            chest = x, y, z
            if chest not in supplies or not _route_clear(blocks.get((x, y + 1, z))):
                continue
            # A corner chest flanked by furniture under shelves may only
            # be accessible diagonally. Do not reach through solid walls.
            for u in range(x - 1, x + 2):
                for v in range(z - 1, z + 2):
                    if u == x or v == z:
                        pickups[u, y + 1, v] = chest
                    elif not visible((x, y + 1, v)) or not visible((u, y + 1, z)):
                        continue
                    pickups[u, y, v] = chest
    return pickups


def _route_costs(walkable):
    """Prefer the middle of passages up to five blocks wide, including bends."""
    costs = dict.fromkeys(walkable, 5)
    interior = walkable
    for cost in (3, 1):
        interior = {(x, y, z) for x, y, z in interior
                    if all((x+dx, y, z+dz) in interior for dx in (-1, 0, 1) for dz in (-1, 0, 1))}
        costs.update(dict.fromkeys(interior, cost))
    return costs


def _search_route(blocks, costs, start, end, tunnels, pickups):
    # Prefer fewer pickups, then fewer steps, then fewer turns. Use proximity
    # to the centre of a passage only to break ties between such routes.
    first = start, False, (0, 0)
    best = {first: (0, 0, 0, 0)}
    queue = [(best[first], first)]
    previous = {first: None}

    def visit(step, score):
        if step not in best or score < best[step]:
            best[step] = score
            previous[step] = state
            heapq.heappush(queue, (score, step))

    while queue:
        score, state = heapq.heappop(queue)
        if best[state] != score:
            continue
        count, distance, turns, cost = score
        current, carrying, heading = state
        if current == end:
            path, chests = [], []
            while state:
                pos = state[0]
                state = previous[state]
                if state and state[0] == pos:
                    chests.append(pickups[pos])
                else:
                    path.append(pos)
            return path[::-1], chests[::-1]
        if not carrying and current in pickups:
            visit((current, True, heading), (count + 1, distance, turns, cost))
        x, y, z = current
        for dx, dz in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            turn = heading != (dx, dz) and distance > 0
            for dy in (0, 1, -1):
                step = x + dx, y + dy, z + dz
                if step not in costs:
                    continue
                # One trapdoor per tunnel, regardless of its length.
                entering = step in tunnels and current not in tunnels
                if entering and not carrying:
                    continue
                next_state = step, carrying and not entering, (dx, dz)
                if dy:
                    a, b, c = current if dy > 0 else step
                    if not _route_clear(blocks.get((a, b + 2, c))):
                        continue
                visit(next_state, (count, distance + 1, turns + turn, cost + costs[step]))
    return [], []


def _solution_line(path, regions, walkable):
    """Offset each leg to the right in world coordinates, before camera rotation."""
    if len(path) < 2:
        return []

    directions = [(a-x, c-z) for (x, _, z), (a, _, c) in zip(path, path[1:])]

    def middle(point, direction):
        # In a two- or four-wide passage the axis lies between blocks.
        x, y, z = point
        dx, dz = direction

        def space(sign):
            for i in range(1, 4):
                if (x-sign*dz*i, y, z+sign*dx*i) not in walkable:
                    return i-1
            return 3

        left, right = space(-1), space(1)
        return (right-left)/2 if abs(right-left) == 1 and max(left, right) < 3 else 0

    # Shift to a shared passage axis only if it holds from corner to
    # corner. Side openings must not move individual vertices.
    offsets = []
    for direction, edges in groupby(directions):
        dx, dz = direction
        length = sum(1 for _ in edges)
        leg = path[len(offsets):len(offsets)+length+1]
        shifts = {middle(point, direction) for point in leg}
        distance = 0.24 + (shifts.pop() if len(shifts) == 1 else 0)
        offsets.extend([(-dz*distance, dx*distance)] * length)

    line = []
    columns = defaultdict(list)
    for i, (x, y, z) in enumerate(path):
        before, after = max(0, i-1), min(i, len(directions)-1)
        dx, dz = directions[before]
        a, b = offsets[before]
        c, d = offsets[after]
        if directions[after] == (-dx, -dz):
            # Join the outgoing and returning lanes across the turnaround.
            points = [(a, b), (c, d)]
        elif directions[after] == (dx, dz):
            points = [(a, b)]
        else:
            points = [(a+c, b+d)]
        for u, v in points:
            columns[x, z].append(len(line))
            line.append((x+u, y, z+v, None))

    _mark_solution_arrows(line, columns, regions)
    return line


def _mark_solution_arrows(line, columns, regions):
    """Prefer the turn nearest the room centre, with at most one arrow per room."""
    # A crossing replaces the arrow in its room, independently of zoom.
    corners, crossings = _solution_segments(tuple((y, x, z) for x, y, z, _ in line))
    bridges = defaultdict(set)
    for i, hits in crossings.items():
        y, x, z = corners[i]
        _, u, v = corners[i+1]
        for t, _, _ in hits:
            bridges[round(x+t*(u-x)), round(z+t*(v-z))].add(y)

    reserved = set()
    for _, bottom, top, cells in regions:
        steps = {i: (x, z) for x, z in cells for i in columns.get((x, z), ()) if bottom <= line[i][1] <= top}
        if len(steps) < 2:
            continue
        # A doorway may also belong to a room already processed.
        available = steps.keys() - reserved
        reserved.update(steps)
        if bridges and any(bottom <= y <= top for x, z in cells for y in bridges.get((x, z), ())):
            for i in steps:
                if line[i][3]:
                    line[i] = (*line[i][:3], None)
            continue
        if any(line[i][3] for i in steps):
            continue
        xs, zs = zip(*cells)
        cx, cz = (min(xs)+max(xs))/2, (min(zs)+max(zs))/2
        # Use the block centres before the right-hand offset. At an even
        # midpoint take the earlier step so the arrow lies just beyond it.
        candidates = []
        for i, (x, z) in steps.items():
            if i+1 not in steps or steps[i+1] == (x, z):
                continue
            # Test the original route, ignoring lane shifts and the short
            # connector between the two legs of a U-turn at a chest.
            px, pz = steps.get(i-1, (x, z))
            nx, nz = steps[i+1]
            turn = (x-px)*(nz-z) != (z-pz)*(nx-x)
            index = i if turn else i+1
            if index in available:
                candidates.append((not turn, (x-cx)**2 + (z-cz)**2, i, index))
        if not candidates:
            continue
        _, _, i, index = min(candidates)
        x, _, z, _ = line[i]
        a, _, b, _ = line[i+1]
        length = math.hypot(a-x, b-z)
        if length:
            u, y, v, _ = line[index]
            line[index] = (u, y, v, (u, v, (a-x)/length, (b-z)/length))


def _solution_arrow(cr, origin, target, previous, width):
    """Draw a screen-sized arrow pointing along the outgoing leg."""
    u, v = origin
    dx, dy = target[0]-u, target[1]-v
    length = math.hypot(dx, dy)
    if length < 1e-6:
        return
    dx, dy = dx/length, dy/length
    half = 1.5*width
    # On a straight run, centre the arrow on its marker.
    x, y = u-2*half*dx, v-2*half*dy
    tx, ty = -dy, dx
    tip = 2*half
    if previous is not None:
        # Align the base with the outside edge of the incoming stroke.
        # Its projection need not be perpendicular to the outgoing leg.
        a, b = u-previous[0], v-previous[1]
        span = math.hypot(a, b)
        cross = dx*b - dy*a
        if abs(cross) > 1e-6:
            span = math.copysign(span, cross)
            tx, ty = a/span, b/span
            x, y = u-ty*width/2, v+tx*width/2
            tip = 4*half-width/2
    cr.move_to(u+tip*dx, v+tip*dy)
    cr.line_to(x+half*tx, y+half*ty)
    cr.line_to(x-half*tx, y-half*ty)
    cr.close_path()


@lru_cache(maxsize=2)
def _solution_segments(points):
    """Find crossings in the floor plan once, independent of the camera."""
    # Merge straight runs so a crossing on a block centre is inside a
    # segment, while touches at corners and turnarounds are excluded.
    corners = []
    for floor, x, z in points:
        if len(corners) >= 2 and corners[-2][0] == corners[-1][0] == floor:
            _, a, b = corners[-2]
            _, u, v = corners[-1]
            if (u-a)*(z-v) == (v-b)*(x-u) and (u-a)*(x-u) + (v-b)*(z-v) > 0:
                corners.pop()
        corners.append((floor, x, z))

    # Only compare segments occupying the same part of the same floor.
    bins = defaultdict(list)
    crossings = defaultdict(list)
    for i, ((floor, x, z), (other, u, v)) in enumerate(zip(corners, corners[1:])):
        if floor != other:
            continue
        nearby = set()
        for a in range(math.floor(min(x, u)/4), math.floor(max(x, u)/4)+1):
            for b in range(math.floor(min(z, v)/4), math.floor(max(z, v)/4)+1):
                bucket = bins[floor, a, b]
                nearby.update(bucket)
                bucket.append(i)
        dx, dz = u-x, v-z
        for j in nearby:
            if j == i-1:
                continue
            _, a, b = corners[j]
            _, c, d = corners[j+1]
            ex, ez = c-a, d-b
            det = dx*ez - dz*ex
            if abs(det) < 1e-8:
                continue
            t = ((a-x)*ez - (b-z)*ex)/det
            s = ((a-x)*dz - (b-z)*dx)/det
            if 0 < t < 1 and 0 < s < 1:
                crossings[i].append((t, j, s))
    return corners, {i: sorted(hits) for i, hits in crossings.items()}


def _trace_solution(cr, points, project, scale, width, floor_y):
    """Bridge the later pass with a semicircle and a gap in the line below."""
    corners, crossings = _solution_segments(points)
    screen = [project(x, z, floor+0.5) for floor, x, z in corners]
    events = defaultdict(list)
    for i, hits in crossings.items():
        if floor_y is not None and corners[i][0] != floor_y:
            continue
        x, y = screen[i]
        dx, dy = screen[i+1][0]-x, screen[i+1][1]-y
        length = math.hypot(dx, dy)
        for k, (t, j, s) in enumerate(hits):
            # Leave room for bends and adjacent crossings.
            left = (t + hits[k-1][0])/2 if k else 0
            right = (t + hits[k+1][0])/2 if k+1 < len(hits) else 1
            u, v = screen[j]
            ex, ey = screen[j+1][0]-u, screen[j+1][1]-v
            span = math.hypot(ex, ey)
            radius = min(2*width, scale*0.45, length*0.9*min(t-left, right-t), span*max(s, 1-s)*0.75)
            if radius <= width or abs(dx*ey-dy*ex) < 1e-6:
                continue
            # Bulge towards the longer side of the underlying segment.
            sign = 1 if s <= 0.5 else -1
            clockwise = (dx*ey-dy*ex)*sign < 0
            angle = math.atan2(-dy, -dx)
            arc = cr.arc if clockwise else cr.arc_negative
            end = angle+math.pi if clockwise else angle-math.pi
            events[i].append((t, arc, (x+t*dx, y+t*dy, radius, angle, end)))
            gap = min(width/2+2, radius*0.8)
            crest = s + sign*radius/span
            start, end = max(0, crest-gap/span), min(1, crest+gap/span)
            events[j].append((start, cr.line_to, (u+start*ex, v+start*ey)))
            events[j].append((end, cr.move_to, (u+end*ex, v+end*ey)))

    for i, (x, y) in enumerate(screen):
        if floor_y is not None and corners[i][0] != floor_y:
            continue
        if not i or corners[i-1][0] != corners[i][0]:
            cr.move_to(x, y)
            continue
        for _, draw, args in sorted(events.get(i-1, ()), key=lambda item: item[0]):
            draw(*args)
        cr.line_to(x, y)


def check_route(blocks, regions, markers, inventories, *, route_info=None):
    """Return a continuous route, its trapdoor chests in visit order and any warning."""
    blocked = Text("Путь от входа до выхода не найден.", "No route from entrance to exit was found.")
    if not markers or not {"entrance", "exit"} <= markers.keys():
        return [], [], blocked

    def cell(role):
        x, y, z = markers[role]
        return x, int(y - 0.5), z

    # Map each reachable height to its position on the plan. Bushes may
    # differ in height across a passage without changing its width.
    walkable = {}
    tunnels = set()
    for kind, bottom, top, cells in regions:
        # Only stairs and the compulsory bushes in the Overgrown yard
        # change walking height. Furniture is an obstacle, not a shortcut.
        overgrown = kind == "courtyard_maze_type5"
        floor = bottom + (3 if kind == "treasury" else 2)
        heights = range(bottom + 1, top - 1) if kind.startswith("staircase_") or overgrown else (floor,)
        for x, z in cells:
            for y in heights:
                if not _route_clear(blocks.get((x, y, z))):
                    continue
                # Overgrown yards have one-block crawl tunnels under the hedge.
                overhead = blocks.get((x, y + 1, z))
                crawl = (overgrown and y == floor
                         and (overhead in ("mushroom_stem", "nether_wart_block") or (overhead or "").endswith("_leaves")))
                if not crawl and not _route_clear(overhead):
                    continue
                support = blocks.get((x, y - 1, z))
                if not _route_clear(support) and not support.endswith(("_wall", "_fence", "iron_bars")):
                    pos = x, y, z
                    walkable[pos] = (x, floor, z) if overgrown else pos
                    if crawl:
                        tunnels.add((x, y, z))

    start, end = cell("entrance"), cell("exit")
    if start not in walkable or end not in walkable:
        return [], [], blocked

    if inventories is None:
        tunnels.clear()
    pickups = _trapdoor_pickups(blocks, regions, inventories) if tunnels and inventories else {}
    flat = _route_costs(set(walkable.values()))
    costs = {pos: flat[point] for pos, point in walkable.items()}
    path, chests = _search_route(blocks, costs, start, end, tunnels, pickups)
    if path:
        if route_info is not None:
            route_info["solution_line"] = _solution_line([walkable[p] for p in path], regions, flat)
        return path, chests, ""
    if tunnels and _search_route(blocks, costs, start, end, set(), {})[0]:
        return [], [], Text("Перед лазом в «Заросшем» дворе нет доступного склада с люком. "
                          "Добавьте склад или возьмите люк с собой.",
                          "No warehouse with a trapdoor is reachable before the Overgrown tunnel. "
                          "Add a warehouse or bring a trapdoor.")
    return [], [], blocked


def surface_blocks(commands, prefix, regions=(), groups=None, *, inside=None, floor_ys=None,
                   dungeon=None, stage=None, inventories=None, markers=None, solution=None, route_info=None,
                   wall="stone_bricks", overhead=()):
    shapes, models, entities, mounts = {}, {}, [], {}
    monsters = defaultdict(list) if inside is not None else None
    chests = {}
    sources = {} if inside is not None else None
    foundation = set()
    blocks = block_map(commands, prefix, wall=wall, foundation=foundation, shapes=shapes, models=models,
                       entities=entities, monsters=monsters,
                       mounts=mounts if inside is not None else None, sources=sources,
                       chests=chests if inventories is not None or solution is not None else None)
    contents = chest_contents(chests)
    if solution is not None:
        path, stops, warning = check_route(blocks, regions, markers, contents, route_info=route_info)
        solution.extend(path)
        if route_info is not None:
            route_info.update(solution_chests=stops, solution_warning=warning)
    if inventories is not None:
        inventories.extend(contents.items())
    # Small furnishings carry a list of parts instead of a voxel mask.
    # A partial block can expose the faces of its neighbours.
    partial = {pos: shape << FACE_BITS for pos, shape in shapes.items()}
    partial.update(models)
    railings = []
    for pos, material in blocks.items():
        if material.endswith(("_fence", "_wall")):
            railings.append(pos)
        elif material == "iron_bars":
            partial[pos] = list(bars(pos, blocks))
        elif material in SPRITE_MATERIALS:
            partial[pos] = 31
        elif material == "glass" or material.endswith("_leaves"):
            # Keep each layer of the hedge and the surfaces behind it.
            partial[pos] = 63
    # Resolve connections only once all non-solid neighbours are known.
    for pos in railings:
        partial[pos] = list(railing(pos, blocks, partial))
    # Entities may share a cell with a chair or plate and never occlude neighbours.
    by_column = defaultdict(list)
    for (x, y, z), parts, kind, direction, data in entities:
        by_column[x, z].append(((x, y, z, parts, kind), direction, data))
    if groups is not None or inside is not None:
        if stage:
            stage(94, Text("Предпросмотр · группировка помещений", "Preview · grouping rooms"))
        # The editor supplies upper footprints separately from the detailed active floor.
        highest = {}
        if inside is not None and not dungeon and any(r[0].startswith("courtyard_") for r in regions):
            for _, low, _, footprint in regions:
                for x, z in footprint:
                    highest[x, z] = max(low, highest.get((x, z), low))
        # A wall hidden by the neighbouring room becomes visible when highlighted.
        for index, (kind, bottom, top, cells) in enumerate(regions):
            # Keep shifted rooms, stairs and balconies on their planned floor.
            floor_y = floor_ys[index] if floor_ys is not None else None
            layers = inside
            if inside is not None and floor_y is not None:
                layers = inside.setdefault(floor_y, {})
            occupied = {
                (x, y, z) for x, z in cells for y in range(bottom, top + 1)
                if (x, y, z) in blocks
            }
            outdoors = kind.startswith(("bridge_", "balcony_"))
            room_sources = sources
            daylight = ()
            if kind.startswith("courtyard_"):
                # Для отдельных дворов без плана определяем подземелье по грунту и потолку.
                underground = dungeon
                if underground is None:
                    underground = any(blocks[pos] in ("mycelium", "soul_sand", "netherrack", "dripstone_block") for pos in occupied)
                outdoors = not underground
                if inside is not None and outdoors:
                    covered = {(x, z) for x, z in cells
                               if (x, z) in overhead or highest[x, z] > bottom}
                    if covered:
                        outdoors = False
                        daylight = set(map(tuple, cells)) - covered
                if inside is not None and not outdoors:
                    # Решётки в выбоинах не являются окнами.
                    room_sources = {pos: sources[pos] for pos in occupied
                                    if pos in sources and blocks[pos] != "iron_bars"}
            levels = {}
            if inside is not None and not outdoors:
                levels = lighting.room_light(blocks, occupied, room_sources, cells, bottom, top,
                                             daylight=daylight)
            default = lighting.OUTDOORS if outdoors else 0
            decor = []
            for cell in cells:
                if monsters:
                    for x, y, z, parts, mob, data, roof in monsters.get(tuple(cell), ()):
                        if (y == top + 1 if roof else bottom <= y <= top):
                            level = lighting.OUTDOORS if roof else levels.get((cell[0], y, cell[1]), default)
                            mask = TRAP_LAYER if mob == "trap" else MONSTER_LAYER
                            layer = layers.setdefault(mask, {}).setdefault(kind, [])
                            layer.append((x, y, z, parts, level, mob, data))
                for entry, direction, data in by_column.get(tuple(cell), ()):
                    if bottom <= entry[1] <= top:
                        decor.append(entry)
                        if inside is not None:
                            level = levels.get(entry[:3], default)
                            if entry[1] >= bottom + (3 if kind == "treasury" else 2) + PLAN_HEIGHT:
                                direction |= ABOVE_PLAN
                            layer = layers.setdefault(direction, {}).setdefault(kind, [])
                            record = (*entry[:4], level, entry[4])
                            layer.append(record if data is None else (*record, data))
            if inside is not None:
                # Neighbours in other sections can disappear independently.
                sections = room_sections(kind, bottom, top, cells, occupied, mounts, blocks, floor_y)
                for direction, section in sections.items():
                    layer = layers.setdefault(direction, {}).setdefault(kind, [])
                    special = section & partial.keys()
                    layer.extend((*pos, partial[pos], levels.get(pos, default), blocks[pos]) for pos in special)
                    section.difference_update(special)
                    layer.extend((*face, levels.get(face[:3], default), blocks[face[:3]])
                                 for face in visible_faces(section))
            if groups is None:
                continue
            faces = groups.setdefault(kind, [])
            faces.extend(decor)
            special = occupied & partial.keys()
            faces.extend((*pos, partial[pos], blocks[pos]) for pos in special)
            occupied.difference_update(special)
            faces.extend((*face, blocks[face[:3]]) for face in visible_faces(occupied))
    if stage:
        stage(95, Text("Предпросмотр · видимые грани", "Preview · visible faces"))
    surface = [(*pos, mask, blocks.pop(pos)) for pos, mask in partial.items()]
    if foundation:
        # Cull internal faces within the translucent shell, but keep the
        # opaque walls and floor visible through it, including from below.
        shell = [pos for pos in foundation if pos in blocks]
        surface.extend((*face, blocks[face[:3]]) for face in visible_faces(blocks, shell))
        for pos in shell:
            del blocks[pos]
        # Only fading exterior blocks carry a sixth field in the GUI report.
        for i, face in enumerate(surface):
            if face[:3] in foundation:
                t = (ANCHOR_Y - face[1]) / (FOUNDATION_FADE + 1)
                surface[i] = (*face, 1 - t*t*(3 - 2*t))
    surface.extend((*face, blocks[face[:3]]) for face in visible_faces(blocks))
    surface.extend((*pos, parts, kind) for pos, parts, kind, _, _ in entities)
    return surface


def visible_faces(blocks, cells=None):
    for x, y, z in (blocks if cells is None else cells):
        mask = ((x + 1, y, z) not in blocks) | (((x - 1, y, z) not in blocks) << 1)
        mask |= (((x, y, z + 1) not in blocks) << 2) | (((x, y, z - 1) not in blocks) << 3)
        mask |= ((x, y + 1, z) not in blocks) << 4
        mask |= ((x, y - 1, z) not in blocks) << 5
        if mask:
            yield x, y, z, mask


@lru_cache(maxsize=256)
def shape_parts(shape):
    cells = {cell for i, cell in enumerate(OCTANTS) if shape & (1 << i)}
    return tuple(((x-0.5)/2, (y-0.5)/2, (z-0.5)/2,
                  mask | ((1 + x + 2*y + 4*z) << FACE_BITS))
                 for x, y, z, mask in visible_faces(cells))


# Average sRGB values of Minecraft 26.4.1 building textures.
PLANK_COLORS = {
    "oak": (162, 131, 79), "spruce": (115, 85, 49), "birch": (192, 175, 121),
    "dark_oak": (67, 43, 20), "jungle": (160, 115, 81), "acacia": (168, 90, 50),
    "mangrove": (118, 54, 49), "cherry": (227, 179, 173), "pale_oak": (228, 218, 216),
    "bamboo": (193, 173, 80), "crimson": (101, 49, 71), "warped": (43, 105, 99),
    "poplar": (150, 137, 127),
}


# Plains colour, transparent pixel count and brightness levels measured in 26.4.1.
LEAF_PALETTES = {
    "oak_leaves": ((67, 97, 27), 84, (100, 117, 153, 153, 188)),
    "birch_leaves": ((66, 85, 43), 112, (109, 109, 135, 153, 185)),
    "spruce_leaves": ((48, 76, 48), 96, (66, 85, 138, 152, 154)),
    "jungle_leaves": ((73, 103, 26), 78, (109, 135, 153, 185, 194)),
    "acacia_leaves": ((70, 100, 27), 108, (106, 135, 158, 181)),
    "dark_oak_leaves": ((70, 101, 28), 77, (109, 123, 153, 185, 185)),
}


@lru_cache(maxsize=512)
def block_color(material):
    if material in GAME_COLORS:
        return GAME_COLORS[material]
    if material.startswith("brick"):
        return BRICK_COLOR
    if material in LEAF_PALETTES:
        return LEAF_PALETTES[material][0]
    if material.endswith(("_planks", "_stairs", "_slab", "_fence", "_button", "_shelf",
                          "_trapdoor", "_pressure_plate")):
        base = material.rsplit("_", 2 if material.endswith("_pressure_plate") else 1)[0]
        if base in PLANK_COLORS:
            return PLANK_COLORS[base]
    for suffix in ("_bed", "_wall_banner"):
        if material.endswith(suffix) and material[:-len(suffix)] in DYE_COLORS:
            return DYE_COLORS[material[:-len(suffix)]]
    for name, rgb in (
        ("magma_block", (175, 67, 25)), ("lava_cauldron", (69, 71, 74)), ("lava", (255, 94, 12)), ("anvil", (66, 66, 68)), ("blast_furnace", (92, 91, 89)),
        ("packed_ice", (142, 181, 249)), ("snow_block", (246, 252, 255)),
        ("soul_lantern", (90, 234, 239)), ("cauldron", (69, 71, 74)),
        ("water", (49, 139, 224)), ("sea_lantern", (178, 232, 223)),
        ("crimson_fungus", (177, 52, 75)), ("warped_fungus", (35, 166, 157)),
        ("crimson_roots", (136, 34, 68)), ("warped_roots", (25, 117, 125)),
        ("netherrack", (113, 54, 53)), ("nether_wart", (127, 18, 28)), ("warped_wart_block", (22, 118, 109)), ("soul_sand", (81, 62, 51)),
        ("nether_sprouts", (33, 146, 136)), ("firefly_bush", (149, 179, 68)),
        ("shroomlight", (246, 147, 75)), ("cave_vines", (168, 155, 51)),
        ("red_mushroom", (192, 55, 48)), ("brown_mushroom", (157, 118, 91)),
        ("mushroom_stem", (210, 199, 182)), ("dripstone", (142, 106, 88)),
        ("carved_pumpkin", (205, 115, 22)), ("hay_block", (181, 145, 28)), ("target", (205, 123, 106)),
        ("mycelium", (111, 95, 116)), ("gravel", (132, 127, 127)),
        ("leaves", (67, 97, 27)), ("grass", (84, 109, 51)), ("glass", (143, 206, 219)),
        ("smooth_sandstone", (230, 217, 168)),
        ("sandstone", (218, 204, 158)), ("sand", (219, 207, 163)), ("cobblestone", (122, 122, 122)),
        ("deepslate", (75, 75, 82)), ("nether_brick", (69, 34, 39)),
        ("stone_brick", (122, 122, 122)), ("smooth_stone", (176, 176, 176)),
        ("oxidized_copper_chest", (82, 162, 132)), ("weathered_copper_chest", (108, 150, 110)),
        ("exposed_copper_chest", (165, 126, 101)), ("copper_chest", (193, 108, 78)),
        ("iron_block", (220, 220, 220)), ("redstone_block", (176, 25, 5)),
        ("chest", (166, 112, 38)), ("diamond_block", (98, 237, 228)),
        ("beacon", (106, 240, 225)), ("waxed_copper_bulb", (255, 195, 106)),
        ("gold_block", (246, 208, 62)), ("copper_block", (193, 108, 78)),
        ("waxed_exposed_copper", (165, 126, 101)),
        ("iron", (173, 184, 187)), ("stone", (153, 154, 158)),
        ("dark_oak", (73, 47, 24)), ("pale_oak", (224, 218, 209)),
        ("birch", (217, 202, 143)), ("cherry", (225, 175, 172)),
        ("acacia", (169, 91, 51)), ("jungle", (160, 115, 80)),
        ("mangrove", (118, 54, 48)),
        ("torch", (255, 190, 65)), ("lantern", (255, 174, 60)),
        ("oak", (186, 142, 83)), ("spruce", (126, 87, 53)),
        ("dirt_path", (148, 122, 65)), ("dirt", (134, 96, 67)),
    ):
        if name in material:
            return rgb
    return (164, 129, 90)


# Shared 16×16 brightness maps. 128 preserves the shaded block colour.
(PLAIN, STONE, MASONRY, PLANKS, FOLIAGE, BARK, TURF, STONE_BRICK,
 IRON, GOLD, DIAMOND, COPPER, REDSTONE, CHEST, PATINA) = range(15)
MINERAL_TILES = {"iron_block": IRON, "gold_block": GOLD, "diamond_block": DIAMOND,
                 "copper_block": COPPER, "redstone_block": REDSTONE}


@lru_cache(maxsize=512)
def block_texture(material):
    if material in GAME_TILES:
        return GAME_TILES[material]
    base = material.removeprefix("waxed_")
    if base == "exposed_copper" or base.startswith("cut_copper"):
        return COPPER
    if base in MINERAL_TILES:
        return MINERAL_TILES[base]
    if material.endswith("chest"):
        return PATINA if "copper" in material else CHEST
    if (material.endswith(("_fence", "_button", "_shelf", "_trapdoor", "_pressure_plate"))
            and not material.startswith("stone")):
        return PLANKS
    if material.startswith("stone_brick"):
        return STONE_BRICK
    if material.startswith("brick"):
        return RED_BRICK
    if "brick" in material or ("sandstone" in material and "smooth" not in material):
        return MASONRY
    if material.endswith(("_planks", "_stairs", "_slab")) and "stone" not in material and "copper" not in material:
        return PLANKS
    if material.endswith(("_log", "_wood", "_stem")):
        return BARK
    if material == "grass_block":
        return TURF
    if material.endswith("_leaves"):
        return LEAF_IDS.get(material, LEAF_IDS["oak_leaves"])
    if material == "moss_block":
        return FOLIAGE
    if any(name in material for name in ("stone", "deepslate", "dirt", "gravel")):
        return STONE
    return PLAIN


def brightness(kind, x, y):
    def noise(u, v):
        n = u * 173 + v * 397 + 29
        return ((n * n * 31) >> 6) % 17 - 8

    grain = noise(x, y)
    if kind == IRON:
        if x == 15 or y == 0:
            return 103
        if x == 0 or y == 15:
            return 119
        return 132 + (5 if y >= 11 else -4 if y <= 3 else 0) + grain//4
    if kind in (GOLD, DIAMOND):
        if x == 15 or y == 0:
            return 96
        if x == 0 or y == 15:
            return 117
        # Stepped bands of reflected light across a polished face.
        band = x-y
        return 128 + (28 if band in (-7, -6, 3) else 12 if -6 < band < -1 else
                      -8 if band > 6 else 3)
    if kind in (COPPER, PATINA):
        if kind == COPPER and (x in (0, 15) or y in (0, 15)):
            return 148 if x == 0 or y == 15 else 94
        return 129 + grain + 2*noise(x//3, y//2)
    if kind == CHEST:
        return 128 + noise(x//5, y) + grain//2
    if kind == REDSTONE:
        return 158 if x in (0, 15) or y in (0, 15) else 118 + 2*noise(x//2, y//2)
    if kind in (MASONRY, STONE_BRICK):
        joint = (x + 8 * (y // 8)) % 16
        if y % 8 == 7 or joint == 15:
            return (101 if kind == STONE_BRICK else 91) + grain
        if kind == STONE_BRICK:
            return (118, 127, 130, 134, 137, 142, 157)[y % 8] + grain + noise(x // 2, y // 2)
        bevel = 13 if y % 8 == 6 or joint == 0 else -10 if y % 8 == 0 else 0
        return 132 + bevel + grain + noise(x // 2, y // 2)
    if kind == PLANKS:
        if y % 4 == 3 or x == (y // 4 * 5) % 16:
            return 97 + grain
        return 139 + noise(x // 4, y) + grain // 2 + (9 if y % 4 == 2 else 0)
    if kind == BARK:
        return 128 + 3 * noise(x, 0) + noise(x, y // 5)
    if kind == TURF:
        return 128 + round(grain / 2)
    if kind == FOLIAGE:
        return 128 + 3 * noise(x // 2, y // 2) + 2 * grain
    if kind == STONE:
        return 128 + grain + noise(x // 3, y // 2)
    return 128


TEXTURES = tuple(bytes(brightness(kind, x, y) for y in range(16) for x in range(16))
                 for kind in range(PATINA+1))


def leaf_texture(material):
    # Generate a repeatable, slightly clustered pattern. Zero means transparent.
    _, holes, levels = LEAF_PALETTES[material]
    image = resources.pixels("block/" + material)
    if any(image):
        return bytes(pixel[0] for pixel in resources.normalized(image)[1])
    rng = Random(material)
    clusters = [rng.random() for _ in range(64)]
    scores = [rng.random() + 0.65*clusters[(i//32)*8 + (i%16)//2] for i in range(256)]
    gaps = set(sorted(range(256), key=scores.__getitem__)[:holes])
    mean = sum(levels) / len(levels)
    return bytes(0 if i in gaps else round(128*rng.choice(levels)/mean) for i in range(256))


LEAF_IDS = {name: i for i, name in enumerate(LEAF_PALETTES, len(TEXTURES))}
LEAF_TEXTURES = frozenset(LEAF_IDS.values())
TEXTURES += tuple(leaf_texture(name) for name in LEAF_PALETTES)
def texture_channels(kind, value):
    # Gold highlights turn pale yellow, diamond highlights approach white.
    if kind == GOLD:
        return 128 + (value-128)//2, value, max(64, 128 + 4*(value-128))
    if kind == DIAMOND:
        return 128 + 3*(value-128), value, 128 + (value-128)//2
    return value, value, value


TEXELS = tuple(tuple(texture_channels(i, v) for v in tile) for i, tile in enumerate(TEXTURES))


def _red_bricks():
    """Four courses of fired clay and pale mortar when vanilla textures are absent."""
    data = []
    for y in range(16):
        row = y//4
        for x in range(16):
            column = (x + 4*(row % 2)) % 16
            grain = (x*37 + y*13 + x*y*7) % 17 - 8
            if y % 4 == 0 or column % 8 == 7:
                rgb = (164, 151, 139)
            else:
                rgb = (177, 64, 46)
                grain += (5, -12, 9, -5, -8, 3, 0, 10)[2*row + column//8]
            data.append(tuple(c + grain for c in rgb))
    return resources.normalized(data)


RED_BRICK = len(TEXTURES)
BRICK_COLOR, BRICK_TEXELS = _red_bricks()
TEXTURES += (bytes(round(sum(pixel)/3) for pixel in BRICK_TEXELS),)
TEXELS += (BRICK_TEXELS,)


def _lichen_pixels():
    # Keep the branches connected across both pairs of opposite edges.
    rows = (
        "..o.....+o....o.",
        "..+o...o#...o.+.",
        ".o.#++..+o.o++..",
        "....o#o..++#....",
        "o...++..o#o..o.o",
        "+#o.+..o++..o#++",
        ".o++#o..#+++#o..",
        "...o++#+#..o..o.",
        "..o.#o.++o...o+.",
        ".o++..o.#+o.+#..",
        "++#o.o++..+#o.o+",
        "o..o..#+o..+o..o",
        "....o++..o.o++..",
        ".o.o#o..o+..o#o.",
        "..++....#+....+.",
        "..o.....+o....o.",
    )
    colors = {"o": (88, 125, 117), "+": (131, 171, 152), "#": (191, 212, 177)}
    return tuple(colors.get(c) for row in reversed(rows) for c in row)


def _pot_tiles():
    """Pack the pot's entity textures into block-relative 16×16 tiles."""
    side = resources.pixels("entity/decorated_pot/decorated_pot_side")
    base = resources.pixels("entity/decorated_pot/decorated_pot_base", 32, 32)
    body, shoulder, neck = [[(160, 81, 57)] * 256 for _ in range(3)]

    def clay(x, y, shade):
        grain = (x*37 + y*13 + x*y*7) % 13 - 6
        return tuple(c + shade + grain for c in (160, 81, 57))

    def sample(u, v, fallback):
        # Entity UVs start at the top. The preview stores rows bottom first.
        return (base and base[(31-v)*32+u]) or fallback

    for y in range(16):
        for x in range(1, 15):
            edge = min(x-1, 14-x, y, 15-y)
            shade = -27 if edge == 0 else 13 if edge == 1 else (y//4-2)*4
            body[y*16+x] = (side and side[y*16+x]) or clay(x, y, shade)
            if 1 <= y <= 14:
                border = x in (1, 14) or y in (1, 14)
                shoulder[y*16+x] = sample(x-1, 27-y, clay(x, y, -16 if border else 2))

    # The neck starts in the next cell. Its sides use rows 0..3,
    # leaving the centre of the same tile available for the mouth.
    for x in range(5, 11):
        neck[x] = sample(x+1, 11, clay(x, 0, -37))
    for x in range(4, 12):
        for y, shade in enumerate((-22, -6, 9), 1):
            neck[y*16+x] = sample(x+4, 11-y, clay(x, y, shade))
        for y in range(4, 12):
            rim = min(x-4, 11-x, y-4, 11-y)
            color = clay(x, y, 15) if rim == 0 else (85, 40, 28) if rim == 1 else (48, 23, 18)
            neck[y*16+x] = sample(x+4, 11-y, color)
    return {"decorated_pot": body, "decorated_pot_base": shoulder, "decorated_pot_neck": neck}


def game_tiles():
    colors, indices, loaded = {}, {}, {}
    maps, channels = list(TEXTURES), list(TEXELS)

    def add(data):
        color, tile = resources.normalized(data)
        maps.append(bytes(round(sum(pixel)/3) for pixel in tile))
        channels.append(tile)
        return color, len(maps)-1

    for material, path in resources.material_textures(PLANK_COLORS).items():
        if path not in loaded:
            data = resources.pixels("block/" + path)
            if not any(data):
                continue
            loaded[path] = add(data)
        colors[material], indices[material] = loaded[path]
        if material == "water":
            colors[material] = (49, 139, 224)
    if "glow_lichen" not in indices:
        colors["glow_lichen"], indices["glow_lichen"] = add(_lichen_pixels())
    for material, data in _pot_tiles().items():
        colors[material], indices[material] = add(data)
    return colors, indices, tuple(maps), tuple(channels)


GAME_COLORS, GAME_TILES, TEXTURES, TEXELS = game_tiles()
CUTOUTS = LEAF_TEXTURES | {idx for idx in GAME_TILES.values() if 0 in TEXTURES[idx]}
LOW_VARIATION = {TURF, *(block_texture(name) for name in MINERAL_TILES), block_texture("waxed_copper_block")}
PLANT_TILES = {name: plant_pixels(name) for name in (*sorted(SPRITE_MATERIALS), "tall_grass_top")}
SPRITES = {i: data for i, data in enumerate(PLANT_TILES.values(), len(TEXTURES))}
PLANT_IDS = dict(zip(PLANT_TILES, SPRITES))


def texture_detail(scale):
    return min(1.0, max(0.0, (scale - 9) / 15))


@lru_cache(maxsize=1024)
def cairo_tile(kind, rgb, shade, detail):
    import cairo

    pixels = array("I")
    for texel in TEXELS[kind]:
        if not texel[0]:
            pixels.append(0)
            continue
        r, g, b = (min(255, round(channel * 255 * shade * (1 + detail * (value / 128 - 1))))
                   for channel, value in zip(rgb, texel))
        pixels.append(0xff000000 | (r << 16) | (g << 8) | b)
    surface = cairo.ImageSurface.create_for_data(pixels, cairo.FORMAT_ARGB32, 16, 16)
    pattern = cairo.SurfacePattern(surface)
    pattern.set_extend(cairo.EXTEND_PAD)
    pattern.set_filter(cairo.FILTER_NEAREST)
    return pattern


@dataclass
class Section:
    blocks: list
    ranges: dict
    levels: array
    targets: tuple = ()
    target_points: tuple = ()
    shelves: frozenset = frozenset()

    @cached_property
    def groups(self):
        return {kind: self.blocks[start:end] for kind, (start, end) in self.ranges.items()}

    def illuminate(self, blocks, levels):
        for block, level in zip(blocks, levels):
            x, y, z, mask, color, tile = block
            if (level == lighting.OUTDOORS or mask & EMISSIVE
                    or (tile in SPRITES and tile != PLANT_IDS["cobweb"])):
                yield block
                continue
            factors = lighting.brightness(level)
            if tile in (block_texture("gold_block"), block_texture("diamond_block")):
                # Preserve the hue near bright lights instead of clipping each channel.
                lit = tuple(c*f for c, f in zip(color, factors))
                peak = max(1, *lit)
                rgb = tuple(c/peak for c in lit)
            else:
                rgb = tuple(min(1, c*f) for c, f in zip(color, factors))
            yield x, y, z, mask, rgb, tile

    @cached_property
    def lit(self):
        blocks = list(self.illuminate(self.blocks, self.levels))
        return blocks, {kind: blocks[start:end] for kind, (start, end) in self.ranges.items()}


def model_center(blocks):
    """Центр границ модели не зависит от плотности декора и числа деталей."""
    def midpoint(axis):
        values = [block[axis] for block in blocks]
        return (min(values) + max(values)) / 2

    return tuple(midpoint(axis) for axis in range(3))


def monster_card(text):
    from gi.repository import GLib, Gtk

    name, _, details = text.partition("\n")
    card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6, margin=10)
    title = Gtk.Label(xalign=0)
    title.set_markup(f"<b>{GLib.markup_escape_text(name)}</b>")
    card.add(title)
    if details:
        card.add(Gtk.Separator())
        card.add(Gtk.Label(label=details, xalign=0))
    card.show_all()
    return card


class MazeView:
    center = (0, 0, 0)
    background_radius = 0
    zoom_step = 1.15
    max_zoom = 1
    pending_fit = None
    gl_area = None
    default_angles = (-math.pi / 2, math.radians(15))
    inside = False
    lighting = False
    monsters = False
    solution = ()
    room_boxes = ()
    solution_line = ()
    solution_chests = ()
    solution_warning = ""
    passages = None
    show_solution = False
    floors = None
    floor_y = None
    floor_number = 1
    cut = None
    renderer = None
    labels = None

    monster_hits = ()
    outline_timer = None
    hit_projection = None
    outline_layers = None
    outline_walls = None
    selected_mob = None
    pressed_monster = None
    monster_popover = None
    hover_timer = None
    hover_text = None

    def __init__(self, area, monster_tooltip=None):
        self.monster_tooltip = monster_tooltip
        self.area = area
        self.groups = defaultdict(list)
        self.floors = {}
        self.highlighted = ()
        self.focus = []
        self.selected = []
        self.blocks = []
        self.reset()
        area.connect("draw", self.draw)
        self.bind_events(area)

    def bind_events(self, area):
        from gi.repository import Gdk
        self.double_click = Gdk.EventType.DOUBLE_BUTTON_PRESS
        area.connect("leave-notify-event", lambda *_: self.clear_hover())
        area.connect("unmap", lambda *_: self.clear_hover())
        area.add_events(Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.BUTTON_RELEASE_MASK |
                        Gdk.EventMask.POINTER_MOTION_MASK | Gdk.EventMask.LEAVE_NOTIFY_MASK |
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
        print(tr("3D-превью переключено на Cairo ({0})", "3D preview switched to Cairo ({0})").format(error), file=sys.stderr)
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

    def set_inside(self, active):
        self.inside = active
        self.redraw()

    def set_lighting(self, active):
        self.lighting = active
        if self.inside:
            self.cut = None
            self.redraw()

    def set_monsters(self, active):
        self.monsters = active
        if self.inside:
            self.cut = None
            self.redraw()

    def set_floor(self, y):
        if y != self.floor_y:
            self.floor_y = y
            if y is not None:
                self.floor_number = sorted(self.floors, key=abs).index(y) + 1
            self.update_sections(force=True)
            self.recenter()
            self.redraw()

    def update_sections(self, *, force=False):
        cp = math.cos(self.pitch)
        direction = (math.sin(self.yaw)*cp, math.cos(self.yaw)*cp, math.sin(self.pitch))
        cut = sum(1 << (2*i + (v < 0)) for i, v in enumerate(direction) if abs(v) > 1e-8)
        if not self.inside or not self.floors:
            cut = None
        if not force and cut == self.cut:
            return
        self.cut = cut
        self.focus = []
        if cut is None:
            self.blocks, self.groups = self.exterior
        else:
            self.blocks, self.groups = [], defaultdict(list)
        if self.floor_y is not None:
            self.groups = defaultdict(list)
        thresholds = plan_thresholds(self.passages or {}) if cut == 16 else set()
        for height, sections in self.floors.items():
            focused = height == self.floor_y
            if cut is None and not focused:
                continue
            for mask, section in sections.items():
                if mask == MONSTER_LAYER and cut is None:
                    continue
                if mask == TRAP_LAYER and (cut is None or not self.monsters):
                    continue
                # A corner stays until both adjoining walls are hidden.
                if hidden_section(mask, cut):
                    continue
                blocks, groups = section.lit if cut is not None and self.lighting else (section.blocks, section.groups)
                if cut == 16 and (section.shelves or mask & 15 or (mask == 32 and thresholds)):
                    blocks = [plan_block(block, mask & 15, thresholds, i in section.shelves)
                              for i, block in enumerate(blocks)]
                    groups = {kind: blocks[a:b] for kind, (a, b) in section.ranges.items()}
                if focused:
                    self.focus.extend(blocks)
                elif cut is not None:
                    self.blocks.extend(blocks)
                if focused or self.floor_y is None:
                    for kind, faces in groups.items():
                        self.groups[kind].extend(faces)
        self.outline_layers = self.outline_walls = None
        self.selected = [block for kind in self.highlighted for block in self.groups[kind]]

    def render_layers(self):
        # Both renderers draw each layer with its own depth ordering.
        dim = 0.06
        if self.blocks:
            yield 0, self.blocks, dim if self.selected or self.floor_y is not None else 1.0
        if self.focus:
            yield 1, self.focus, dim if self.selected else 1.0
        if self.selected:
            yield 2, self.selected, 1.0

    def redraw(self, area=None):
        self.clear_hover()
        self.monster_hits = ()
        self.hit_projection = None
        if self.inside or self.cut is not None:
            self.update_sections()
        if self.gl_area:
            self.gl_area.queue_render()
            self.labels.queue_draw()
        else:
            (area if area is not None else self.area).queue_draw()

    def scale(self, width, height):
        # После генерации размер области известен только при первой отрисовке.
        if self.pending_fit and min(width, height) > 1:
            span_x, span_y = self.pending_fit
            self.zoom = min(width / span_x, height / span_y) * self.diameter / min(width, height)
            self.max_zoom = max(self.max_zoom, self.zoom * self.zoom_step**6)
            self.pending_fit = None
        return self.zoom * 0.92 * min(width, height) / self.diameter

    def highlighted_blocks(self):
        # Берём полные комнаты до среза стен, чтобы ось не смещалась при вращении.
        if self.floors:
            groups = (section.groups for y, sections in self.floors.items()
                      if self.floor_y is None or y == self.floor_y
                      for mask, section in sections.items() if mask not in (MONSTER_LAYER, TRAP_LAYER))
        else:
            groups = (self.groups,)
        for group in groups:
            for kind in self.highlighted:
                yield from group.get(kind, ())

    def recenter(self):
        self.origin = None
        self.pending_fit = None
        blocks = list(self.highlighted_blocks()) if self.highlighted else []
        if not blocks and self.floor_y is not None:
            # Учитываем и скрытые стены, чтобы ракурс не влиял на центр этажа.
            blocks = [block for mask, section in self.floors[self.floor_y].items()
                      if mask not in (MONSTER_LAYER, TRAP_LAYER) for block in section.blocks]
        self.pivot = model_center(blocks) if blocks else self.center

    def fit_highlight(self):
        """Вписываем проекцию выбранных комнат с учётом размеров блоков."""
        if self.highlighted:
            self.fit_blocks(self.highlighted_blocks())

    def fit_blocks(self, blocks):
        c, s = math.cos(self.yaw), math.sin(self.yaw)
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        cx, cy, cz = self.pivot
        half_width = half_height = 0
        for x, y, z, *_ in blocks:
            x, y, z = x-cx, y-cy, z-cz
            half_width = max(half_width, abs(x*c - z*s))
            half_height = max(half_height, abs((x*s + z*c)*sp - y*cp))
        if half_width or half_height or self.selected:
            width = abs(c) + abs(s)
            self.pending_fit = (2*half_width + width, 2*half_height + width*abs(sp) + abs(cp))
            self.redraw()

    def reset(self, *_):
        self.yaw, self.pitch = self.default_angles
        self.zoom = 1
        self.recenter()
        self.redraw()

    def highlight(self, kinds):
        kinds = tuple(kinds)
        if kinds != self.highlighted:
            self.highlighted = kinds
            self.recenter()
        self.outline_layers = self.outline_walls = None
        self.selected = [block for kind in self.highlighted for block in self.groups[kind]]
        self.redraw()

    @staticmethod
    def prepare_blocks(blocks, groups=None, *, stage=None):
        """Подготовка модели без обращения к GTK из фонового потока."""
        def shaded(x, y, z, mask, rgb, texture, alpha):
            if isinstance(mask, list):
                # Named materials allow separate textures per face on furniture.
                for dx, dy, dz, faces, tint in mask:
                    if isinstance(tint, str):
                        yield x+dx, y+dy, z+dz, faces, tuple(c/255 for c in block_color(tint)), block_texture(tint)
                        continue
                    color = rgb if tint is None else tint
                    yield x+dx, y+dy, z+dz, faces, tuple(c/255 for c in color), texture if tint is None else PLAIN
                return
            variation = (x * 37 ^ y * 17 ^ z * 73) % 13 - 6
            light = (1 + variation / (500 if texture in LOW_VARIATION else 100)) / 255
            color = tuple(c * light for c in rgb)
            if alpha < 1:
                color = (*color, alpha)
            if mask >> FACE_BITS:
                for dx, dy, dz, faces in shape_parts(mask >> FACE_BITS):
                    yield x+dx, y+dy, z+dz, faces, color, texture
            else:
                yield x, y, z, mask, color, texture

        highlights = defaultdict(list)
        center, diameter = (0, 0, 0), 1
        plants = {tuple(block[:3]): block[4]
                  for block in blocks if block[4] in SPRITE_MATERIALS}

        def plant(x, y, z):
            material = plants[x, y, z]
            if material == "tall_grass" and plants.get((x, y-1, z)) == material:
                material = "tall_grass_top"
            # Keep both halves aligned and break up the grid of identical tufts.
            dx = ((x * 37 ^ z * 73) % 7 - 3) / 32
            dz = ((x * 17 ^ z * 31) % 7 - 3) / 32
            if material in ("cobweb", "cave_vines") or material.startswith("pointed_dripstone"):
                dx = dz = 0
            return x+dx, y, z+dz, 31, (1, 1, 1), PLANT_IDS[material]

        def render(faces):
            for face in faces:
                x, y, z, mask, material = face[:5]
                if material in SPRITE_MATERIALS:
                    yield plant(x, y, z)
                else:
                    alpha = face[5] if len(face) > 5 else 1
                    yield from shaded(x, y, z, mask, block_color(material), block_texture(material), alpha)

        model = list(render(blocks))
        if stage:
            stage(98, Text("Предпросмотр · размеры модели", "Preview · model dimensions"))
        if model:
            # Fit the rotation sphere once, independently of the camera angles.
            center = model_center(model)
            radius = max(math.dist(block[:3], center) for block in model)
            diameter = 2 * radius + math.sqrt(3)
        if stage:
            stage(99, Text("Предпросмотр · выделение помещений", "Preview · highlighting rooms"))
        for kind, faces in (groups or {}).items():
            highlights[kind].extend(render(faces))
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

    @classmethod
    def prepare_sections(cls, inside, inventories=None):
        sections = {}
        for direction, rooms in inside.items():
            blocks, levels = [], array("H")
            ranges = {}
            targets = []
            points = []
            shelves = set()
            for kind, layer in rooms.items():
                start = len(levels)
                for x, y, z, mask, level, material, *extra in layer:
                    if inventories and material.endswith("chest") and (x, y, z) in inventories:
                        extra = [inventories[x, y, z]]
                    if extra:
                        points.append((x, y, z))
                        targets.append((kind, len(levels), len(levels)+len(mask), material, extra[0]))
                    blocks.append((x, y, z, mask, material))
                    # All parts of a furnishing share its anchor cell's light.
                    if isinstance(mask, list):
                        count = len(mask)
                    elif mask >> FACE_BITS:
                        count = len(shape_parts(mask >> FACE_BITS))
                    else:
                        count = 1
                    if material in ("bookshelf", "chiseled_bookshelf"):
                        shelves.update(range(len(levels), len(levels)+count))
                    levels.extend([level] * count)
                ranges[kind] = (start, len(levels))
            model, *_ = cls.prepare_blocks(blocks)
            sections[int(direction)] = Section(model, ranges, levels, tuple(targets), tuple(points), frozenset(shelves))
        return sections

    def set_prepared(self, prepared, markers=None, room_diameter=0, sections=None, *, floors=None,
                     stair_markers=None, solution=(), solution_line=(), passages=None,
                     solution_chests=(), solution_warning="", room_boxes=()):
        self.blocks, self.groups, self.center, self.diameter = prepared
        self.exterior = self.blocks, self.groups
        self.floors = floors or ({0: sections} if sections else {})
        self.floor_y = None
        self.focus = []
        self.cut = None
        self.highlighted = ()
        self.has_cutouts = (any(block[-1] in CUTOUTS for block in self.blocks)
                            or any(block[-1] in CUTOUTS for floor in self.floors.values()
                                   for section in floor.values() for block in section.blocks))
        self.selected = []
        room_zoom = max(1, self.diameter / room_diameter) if room_diameter else 16
        self.max_zoom = room_zoom * self.zoom_step**6
        self.solution = solution
        self.room_boxes = room_boxes
        self.solution_line = solution_line
        self.solution_chests = solution_chests
        self.solution_warning = solution_warning
        self.passages = passages or {}
        self.markers = markers or {}
        self.stair_markers = {int(y): points for y, points in (stair_markers or {}).items()}
        self.default_angles = self.entrance_angles()
        self.reset()

    def set_blocks(self, blocks, markers=None, groups=None):
        self.set_prepared(self.prepare_blocks(blocks, groups), markers)

    def press(self, area, event):
        if event.button == 1:
            if event.type == self.double_click:
                self.reset()
            elif self.blocks or self.focus:
                self.pressed_monster = self.monster_at(event.x, event.y)
                self.origin = (1, event.x, event.y, *self.pivot)
        elif event.button == 3:
            direction = 1 if event.y < area.get_allocated_height() / 2 else -1
            if self.pitch < 0:
                direction = -direction
            self.origin = (3, event.x, event.y, self.yaw, self.pitch, direction)

    def release(self, area, event):
        if self.origin and event.button == self.origin[0]:
            self.origin = None
            if event.button == 1 and self.pressed_monster:
                text, self.pressed_monster = self.pressed_monster, None
                if text == self.monster_at(event.x, event.y):
                    self.pin_monster(area, event.x, event.y, text)

    def clear_hover(self):
        if self.hover_timer:
            from gi.repository import GLib
            GLib.source_remove(self.hover_timer)
            self.hover_timer = None
        self.hover_text = None
        if self.monster_popover and not self.monster_popover.get_modal():
            self.monster_popover.destroy()
            self.monster_popover = None

    def hover_monster(self, area, x, y):
        if self.monster_popover and self.monster_popover.get_modal():
            return
        text = self.monster_at(x, y)
        self.hover_point = (x, y)
        if text == self.hover_text:
            return
        self.clear_hover()
        if text:
            from gi.repository import GLib
            self.hover_text = text

            def show():
                self.hover_timer = None
                if not self.origin:
                    self.show_monster(area, *self.hover_point, text, pinned=False)
                return GLib.SOURCE_REMOVE

            self.hover_timer = GLib.timeout_add(350, show)

    def pin_monster(self, area, x, y, text):
        if self.monster_popover and self.hover_text == text:
            self.monster_popover.get_window().set_pass_through(False)
            self.monster_popover.set_modal(True)
            self.hover_text = None
        else:
            self.clear_hover()
            self.show_monster(area, x, y, text, pinned=True)

    def show_monster(self, area, x, y, text, *, pinned):
        from gi.repository import Gdk, Gtk

        popover = Gtk.Popover.new(area)
        self.monster_popover = popover
        popover.set_modal(pinned)
        point = Gdk.Rectangle()
        point.x, point.y, point.width, point.height = int(x), int(y)-5, 1, 11
        popover.set_pointing_to(point)
        popover.add(monster_card(text))

        def closed(widget):
            if self.monster_popover is widget:
                self.monster_popover = None
                self.hover_text = None
            widget.destroy()

        popover.connect("closed", closed)
        if pinned:
            popover.popup()
        else:
            # При анимации открытия карточка попадает под указатель и
            # вызывает leave-notify у превью ещё до окончания анимации.
            popover.realize()
            popover.get_window().set_pass_through(True)
            popover.show()

    def pan(self, start, u, v):
        # Invert the screen displacement in the plane through the pivot.
        c, s = math.cos(self.yaw), math.sin(self.yaw)
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        cx, cy, cz = start
        self.pivot = cx - u*c - v*s*sp, cy + v*cp, cz + u*s - v*c*sp

    def camera_moved(self, area):
        # Модели остаются в сцене. Дорогие контуры и области для подсказок
        # строим один раз, когда перестают приходить события движения.
        if not self.gl_area and self.inside and self.monsters and self.floors:
            from gi.repository import GLib
            if self.outline_timer:
                GLib.source_remove(self.outline_timer)

            def restore_outlines():
                self.outline_timer = None
                if self.inside and self.monsters:
                    self.area.queue_draw()
                return GLib.SOURCE_REMOVE

            self.outline_timer = GLib.timeout_add(100, restore_outlines)
        self.redraw(area)

    def drag(self, area, event):
        if not self.origin:
            self.hover_monster(area, event.x, event.y)
        else:
            button, x, y, *start = self.origin
            dx, dy = event.x - x, event.y - y
            if button == 1:
                if self.pressed_monster:
                    if not area.drag_check_threshold(int(x), int(y), int(event.x), int(event.y)):
                        return
                    self.pressed_monster = None
                scale = self.scale(area.get_allocated_width(), area.get_allocated_height())
                if not scale:
                    return
                self.pan(start, dx/scale, dy/scale)
            else:
                yaw, pitch, direction = start
                self.yaw = yaw + direction * dx * 0.009
                self.pitch = min(math.pi/2, max(-math.pi/2, pitch + dy * 0.008))
            self.camera_moved(area)

    def scroll(self, area, event):
        from gi.repository import Gdk
        delta = event.delta_y if event.direction == Gdk.ScrollDirection.SMOOTH else (
            -1 if event.direction == Gdk.ScrollDirection.UP else 1)
        self.zoom = min(self.max_zoom, max(0.25, self.zoom * self.zoom_step ** -delta))
        if math.isclose(self.zoom, self.max_zoom):
            self.zoom = self.max_zoom
        if self.origin and self.origin[0] == 1:
            self.origin = (1, event.x, event.y, *self.pivot)
        self.camera_moved(area)
        return True

    def draw(self, area, cr):
        if not self.blocks and not self.focus:
            return
        width, height = area.get_allocated_width(), area.get_allocated_height()
        c, s = math.cos(self.yaw), math.sin(self.yaw)
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        sx, sz = (1 if s >= 0 else -1), (1 if c >= 0 else -1)
        # Project box edges and sort centres from back to front.
        scale = self.scale(width, height)
        detail = round(texture_detail(scale) * 8) / 8
        use_textures = detail or self.has_cutouts
        if use_textures:
            import cairo

        dx, dz = (sx*c, sx*s*sp), (-sz*s, sz*c*sp)
        dy = (0, -cp)

        def make_faces(dx, dy, dz, textured, custom=False, upper=sp >= 0):
            faces = []
            for bit, normal, a, b, shade in (
                (1 if sx > 0 else 2, dx, dz, dy, 0.64),
                (4 if sz > 0 else 8, dz, dx, dy, 0.81),
                (16, dy, dx, dz, 1.0) if upper else (32, (-dy[0], -dy[1]), dx, dz, 0.55),
            ):
                left = (normal[0] - a[0] - b[0]) / 2
                top = (normal[1] - a[1] - b[1]) / 2
                if abs(a[0]*b[1] - a[1]*b[0]) < 1e-8:
                    continue
                inverse = None
                if textured:
                    # Map projected unit edges back to texels, even on rotated faces.
                    if not custom and detail and abs(a[0]*b[1] - a[1]*b[0]) * scale < 1:
                        continue
                    inverse = cairo.Matrix(a[0]/16, a[1]/16, b[0]/16, b[1]/16)
                    inverse.invert()
                    # dx and dz point towards the camera. Keep the texture fixed
                    # in world coordinates when either projected axis flips.
                    flip_u = sz if bit in (1, 2) else sx
                    flip_v = sz if bit in (16, 32) else 1
                    uv = cairo.Matrix(flip_u, 0, 0, flip_v, 8*(1-flip_u), 8*(1-flip_v))
                    inverse = inverse.multiply(uv)
                faces.append((bit, left, top, a, b, shade, inverse))
            return faces

        faces = make_faces(dx, dy, dz, use_textures)

        @lru_cache(maxsize=256)
        def box_faces(mask, textured):
            def scaled(edge, shift):
                size = (1 + ((mask >> shift) & 31)) / 16
                return edge[0]*size, edge[1]*size
            if mask & TILTED:
                def project_axis(axis, shift):
                    x, y, z = axis
                    depth = x*s + z*c
                    edge = scaled((x*c-z*s, depth*sp-y*cp), shift)
                    return edge, depth*cp+y*sp >= 0

                right, up, forward = torch_axes(mask & 3)
                a, right_visible = project_axis(right, 6)
                b, upper = project_axis(up, 11)
                d, front_visible = project_axis(forward, 16)
                if not right_visible:
                    a = -a[0], -a[1]
                if not front_visible:
                    d = -d[0], -d[1]
                return make_faces(a, b, d, False, upper=upper)
            return make_faces(scaled(dx, 6), scaled(dy, 11), scaled(dz, 16), textured, custom=True)

        def draw_plant(u, v, texture, tint):
            if cp < 1e-8:
                return
            import cairo
            for sign in (-1, 1):
                # Two diagonal planes, with the bottom edge resting on the lawn.
                du, dv = 0.9*(c-sign*s), 0.9*(s+sign*c)*sp
                if abs(du) < 1e-6:
                    continue
                cr.save()
                cr.transform(cairo.Matrix(du/16, dv/16, 0, -cp/16,
                                          u-du/2, v+(cp-dv)/2))
                cr.set_source(cairo_plant(texture, tint))
                cr.rectangle(0, 0, 16, 16)
                cr.fill()
                cr.restore()

        cx, cy, cz = self.pivot
        half_width, half_height = width/(2*scale) + 1, height/(2*scale) + 1

        def project(blocks):
            for x, y, z, mask, color, texture in blocks:
                # Position each railing part within the original block texture.
                crop = None
                if (detail or texture in CUTOUTS) and texture and mask & BOX:
                    crop = tuple((1 + ((mask >> shift) & 31), 8 + 16*(v-round(v)))
                                 for v, shift in zip((x, y, z), (6, 11, 16)))
                x, y, z = x-cx, y-cy, z-cz
                depth = x*s + z*c
                u, v = x*c - z*s, depth*sp - y*cp
                if abs(u) <= half_width and abs(v) <= half_height:
                    yield depth*cp + y*sp, u, v, mask, color, texture, crop

        cr.save()
        cr.translate(width/2, height/2)
        cr.scale(scale, scale)
        cr.set_line_width(0.55 / scale)

        def paint(layer):
            for _, u, v, mask, rgb, texture, crop in layer:
                if texture in SPRITES:
                    draw_plant(u, v, texture, rgb)
                    continue
                alpha = rgb[3] if len(rgb) == 4 else 1
                if alpha < 1:
                    # Composite all faces of this voxel once, including its texture.
                    cr.save()
                    pad = 1 + 1 / scale
                    cr.rectangle(u-pad, v-pad, 2*pad, 2*pad)
                    cr.clip()
                    cr.push_group()
                    rgb = rgb[:3]
                r, g, b = rgb
                custom = mask & BOX
                part = 0 if custom else mask >> FACE_BITS
                if part:
                    ox, oy, oz = OCTANTS[part-1]
                    cr.save()
                    cr.translate(u, v)
                    cr.scale(0.5, 0.5)
                    cr.set_line_width(1.1 / scale)
                    u = v = 0
                geometry = box_faces(mask, crop is not None) if custom else faces
                for bit, left, top, edge, side, shade, inverse in geometry:
                    if mask & TILTED or mask & bit:
                        cr.move_to(u + left, v + top)
                        cr.rel_line_to(*edge)
                        cr.rel_line_to(*side)
                        cr.rel_line_to(-edge[0], -edge[1])
                        cr.close_path()
                        if texture and inverse is not None and (detail or texture in CUTOUTS):
                            pattern = cairo_tile(texture, rgb, 1.0 if mask & EMISSIVE else shade, detail)
                            matrix = cairo.Matrix(*inverse)
                            if part:
                                # Sample the corresponding quarter of the block texture.
                                tx = oz if bit in (1, 2) else ox
                                ty = oz if bit in (16, 32) else oy
                                matrix = matrix.multiply(cairo.Matrix(0.5, 0, 0, 0.5, tx*8, ty*8))
                            elif crop:
                                w, tx = crop[2 if bit in (1, 2) else 0]
                                h, ty = crop[2 if bit in (16, 32) else 1]
                                matrix = matrix.multiply(cairo.Matrix(w/16, 0, 0, h/16, tx-w/2, ty-h/2))
                            matrix.translate(-u-left, -v-top)
                            pattern.set_matrix(matrix)
                            cr.set_source(pattern)
                        else:
                            if mask & EMISSIVE:
                                shade = 1.0
                            cr.set_source_rgb(r*shade, g*shade, b*shade)
                        cr.fill_preserve()
                        cr.stroke()
                if part:
                    cr.restore()
                if alpha < 1:
                    cr.pop_group_to_source()
                    cr.paint_with_alpha(alpha)
                    cr.restore()

        # Apply opacity once where the dimmed floor overlaps the rest of the maze.
        for opacity, layers in groupby(self.render_layers(), key=lambda layer: layer[2]):
            if opacity < 1:
                cr.push_group()
            for _, blocks, _ in layers:
                paint(sorted(project(blocks)))
            if opacity < 1:
                cr.pop_group_to_source()
                cr.paint_with_alpha(opacity)

        cr.restore()
        self.draw_labels(area, cr)

    def monster_at(self, x, y):
        hit = self.object_at(x, y)
        if hit:
            return self.monster_tooltip(*hit[:2])

    def object_at(self, x, y):
        if self.hit_projection and self.monster_tooltip:
            import cairo
            cr = cairo.Context(cairo.RecordingSurface(cairo.CONTENT_ALPHA, None))
            self.project_targets(cr, *self.hit_projection)
            self.hit_projection = None
        if not self.monster_hits or not self.monster_tooltip:
            return None
        import cairo
        hit = cairo.Context(cairo.RecordingSurface(cairo.CONTENT_ALPHA, None))
        hit.set_line_width(5)
        for _, bounds, path, mob, data, point in self.monster_hits:
            left, top, right, bottom = bounds
            if left-3 <= x <= right+3 and top-3 <= y <= bottom+3:
                hit.new_path()
                hit.append_path(path)
                if hit.in_fill(x, y) or hit.in_stroke(x, y):
                    return mob, data, point
        return None

    def visible_targets(self):
        for floor, sections in self.floors.items():
            if self.floor_y is not None and floor != self.floor_y:
                continue
            for mask, section in sections.items():
                if hidden_section(mask, self.cut):
                    continue
                for i, (kind, start, end, mob, data) in enumerate(section.targets):
                    if self.selected and kind not in self.highlighted:
                        continue
                    point = section.target_points[i] if section.target_points else None
                    yield section.blocks[start:end], mob, data, point, mask == MONSTER_LAYER

    def unobstructed(self, center, angles):
        # Trace from the figure towards the camera through the current wall cut.
        if self.outline_walls is None:
            scene = self.selected or (self.focus if self.floor_y is not None else self.blocks)
            walls = {(x, y, z) for x, y, z, mask, *_ in scene if not mask & BOX}
            self.outline_walls = walls, max((y for _, y, _ in walls), default=-math.inf)
        walls, top = self.outline_walls
        if not walls:
            return True
        x, y, z = center
        c, s, cp, sp = angles
        dx, dy, dz = s*cp/2, sp/2, c*cp/2
        for _ in range(math.ceil(self.diameter*2)):
            x, y, z = x+dx, y+dy, z+dz
            if y > top+.5:
                break
            if (round(x), round(y), round(z)) in walls:
                return False
        return True

    def outline_blocks(self):
        angles = math.cos(self.yaw), math.sin(self.yaw), math.cos(self.pitch), math.sin(self.pitch)
        if self.outline_layers is None or self.outline_layers[0] is not self.selected_mob:
            targets = [(blocks, model_center(blocks) if monster else None, point)
                       for blocks, _, _, point, monster in self.visible_targets() if blocks]
            self.outline_layers = self.selected_mob, targets, None, None
        _, targets, previous, layers = self.outline_layers
        # Keep GPU buffers while rotating until a figure passes behind a wall.
        visible = [center is not None and self.unobstructed(center, angles) for _, center, _ in targets]
        if visible != previous:
            dim, bright, selected = [], [], []
            for (blocks, _, point), clear in zip(targets, visible):
                (dim if clear else bright).extend(blocks)
                if self.selected_mob and self.object_targets.get(point) is self.selected_mob:
                    selected.extend(blocks)
            layers = dim, bright, selected
            self.outline_layers = self.selected_mob, targets, visible, layers
        return layers

    def project_targets(self, cr, angles, scale, width, height, *, draw=False):
        hits = []
        dim, bright = [], []
        for blocks, mob, data, point, monster in self.visible_targets():
            depth = silhouette(cr, blocks, self.pivot, angles, scale, width, height)
            if depth != -math.inf:
                bounds, path = cr.path_extents(), cr.copy_path()
                hits.append((depth, bounds, path, mob, data, point))
                if draw:
                    clear = monster and self.unobstructed(model_center(blocks), angles)
                    (dim if clear else bright).append((bounds, path))
        self.monster_hits = sorted(hits, key=lambda entry: entry[0], reverse=True)
        if dim:
            outline(cr, dim, dim=True)
        if bright:
            outline(cr, bright)

    def draw_monsters(self, cr, angles, scale, width, height):
        self.project_targets(cr, angles, scale, width, height, draw=True)

    def plane_projection(self, width, height, scale):
        """Project the room outline and its doorway symbols in the same X/Z plane."""
        cx, cy, cz = self.pivot
        c, s = math.cos(self.yaw), math.sin(self.yaw)
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)

        def project(x, z, y=0):
            x, z = x-cx, z-cz
            return (width/2 + scale*(x*c-z*s), height/2 + scale*((x*s+z*c)*sp + (cy-y)*cp))

        return project

    def draw_solution(self, cr, project, scale):
        # Keep each floor flat even over bushes and other changes in height.
        floors = self.floors or (0,)
        arrows = []
        points = []
        cr.save()
        cr.new_path()
        for x, y, z, arrow in self.solution_line:
            floor = min(floors, key=lambda h: abs(h-y))
            points.append((floor, x, z))
            if self.floor_y is not None and floor != self.floor_y:
                continue
            if arrow:
                u, v, dx, dz = arrow
                previous = None
                if len(points) > 1 and points[-2][0] == floor:
                    _, px, pz = points[-2]
                    previous = project(px, pz, floor+0.5)
                arrows.append((project(u, v, floor+0.5), project(u+dx, v+dz, floor+0.5), previous))

        # Draw in screen pixels. Composite the whole route once so the arrow
        # bases have neither a seam nor a second layer of translucent colour.
        width, border = 3, 0.75
        cr.push_group()
        _trace_solution(cr, tuple(points), project, scale, width, self.floor_y)
        line = cr.copy_path()
        cr.set_line_join(1)  # Cairo LINE_JOIN_ROUND
        cr.set_line_width(width + 2*border)
        cr.set_source_rgb(0.02, 0.10, 0.15)
        cr.stroke()

        for origin, target, previous in arrows:
            _solution_arrow(cr, origin, target, previous, width)
        cr.set_line_width(2*border)
        cr.stroke_preserve()
        cr.set_source_rgb(0.1, 0.95, 1)
        cr.fill()
        cr.append_path(line)
        cr.set_line_width(width)
        cr.stroke()
        cr.pop_group_to_source()
        cr.paint_with_alpha(0.7)
        cr.restore()

    def draw_labels(self, area, cr):
        if not self.blocks and not self.focus:
            return
        width, height = area.get_allocated_width(), area.get_allocated_height()
        scale = self.scale(width, height)
        c, s = math.cos(self.yaw), math.sin(self.yaw)
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        project = self.plane_projection(width, height, scale)
        if self.show_solution and self.solution_line:
            self.draw_solution(cr, project, scale)
        if self.inside and self.monsters and self.floors and not self.outline_timer:
            if self.gl_area:
                # OpenGL draws the outlines. Only project paths on pointer demand.
                self.hit_projection = (c, s, cp, sp), scale, width, height
            else:
                self.draw_monsters(cr, (c, s, cp, sp), scale, width, height)
        labels = []
        if min(width, height) >= 120:
            cr.save()
            cr.translate(width/2, height/2)
            cr.select_font_face("Sans", 0, 1)
            cr.set_font_size(11)
            for letter, du, dv, color in (
                ("X", c, s*sp, (0.90, 0.25, 0.21)),
                ("Y", 0, -cp, (0.20, 0.70, 0.30)),
                ("Z", -s, c*sp, (0.23, 0.51, 0.96)),
            ):
                cr.move_to(0, 0)
                cr.line_to(29*du, 29*dv)
                cr.set_source_rgba(1, 1, 1, 0.24)
                cr.set_line_width(3)
                cr.stroke_preserve()
                cr.set_source_rgba(*color, 0.56)
                cr.set_line_width(1.5)
                cr.stroke()
                length = math.hypot(du, dv)
                if length > 0.12:
                    radius = 29 + 9/length
                    cr.move_to(radius*du-4, radius*dv+4)
                    cr.text_path(letter)
                    cr.set_source_rgba(1, 1, 1, 0.40)
                    cr.set_line_width(2)
                    cr.stroke_preserve()
                    cr.set_source_rgba(*color, 0.72)
                    cr.fill()
            cr.restore()
            labels.append((width/2, height/2, 44))
        markers = self.markers
        if self.floor_y is not None:
            markers = markers | self.stair_markers.get(self.floor_y, {})
        if self.show_solution and self.solution_chests:
            markers = dict(markers)
            for i, (x, y, z) in enumerate(self.solution_chests, 1):
                key = "trapdoor" if len(self.solution_chests) == 1 else f"trapdoor:{i}"
                markers[key] = (x, y + 0.5, z)
        rooms = []
        # Test the capsule bounds against the horizontal, vertical and
        # two slanted edges of each room's projected silhouette.
        normals = ((1, 0), (0, 1), (c*sp, s), (-s*sp, c))
        for _, _, floor, x0, x1, z0, z1, bottom, top in self.room_boxes:
            if self.floor_y is not None and self.floor_y != floor:
                continue
            corners = [project(x, z, (bottom+top)/2) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
            axes = []
            for nx, ny in normals:
                values = [nx*u + ny*v for u, v in corners]
                pad = abs(ny*cp)*scale*(top-bottom)/2 + 3*math.hypot(nx, ny)
                axes.append((nx, ny, min(values)-pad, max(values)+pad))
            rooms.append(axes)
        for role, (x, y, z) in markers.items():
            if not self.show_solution and role.partition(":")[0] in ("entrance", "exit", "stair_entrance", "stair_exit"):
                continue
            if self.floor_y is not None and min(self.floors, key=lambda h: abs(h+0.5-y)) != self.floor_y:
                continue
            u, v = project(x, z, y)
            if 0 <= u <= width and 0 <= v <= height:
                # Number the first staircase only when there is more than one.
                label = role + ":1" if role + ":2" in markers else role
                px, py, angle = project_marker(role, x, y, z, self.room_boxes, project)
                labels.append(self.draw_marker(cr, label, px, py, width, height, labels, rooms, angle))
        if self.passages and scale:
            radius = min(11, max(6, scale * 0.7)) / scale
            for point, direction in self.visible_passages().items():
                self.draw_passage(cr, project, point, direction, radius)

    def visible_passages(self):
        return self.selected_passages()

    def selected_passages(self):
        # A shared doorway gets a single symbol, preferring an explicit direction.
        selected = {}
        for kind in self.highlighted:
            for floor, point, (dx, dz), role in self.passages.get(kind, ()):
                if self.floor_y is not None and floor != self.floor_y:
                    continue
                if role or tuple(point) not in selected:
                    selected[tuple(point)] = dx, dz, role
        return selected

    @staticmethod
    def draw_passage(cr, project, point, direction, radius):
        x, y, z = point
        dx, dz, role = direction
        # Door centres are half a block above and half a block inside the outline.
        x, y, z = x+dx/2, y-0.5, z+dz/2

        def vertex(outward, across):
            return project(x + radius*(outward*dx-across*dz), z + radius*(outward*dz+across*dx), y)

        cr.save()
        cr.new_path()
        if role in ("entrance", "exit"):
            inward = role == "entrance"
            sign = -1 if inward else 1
            cr.move_to(*vertex(1.3*sign, 0))
            cr.line_to(*vertex(-0.85*sign, -1))
            cr.line_to(*vertex(-0.85*sign, 1))
            color = (0.25, 1, 0.5) if inward else (1, 0.55, 0.12)
        else:
            cr.move_to(*vertex(0, -1))
            cr.line_to(*vertex(1, 0))
            cr.line_to(*vertex(0, 1))
            cr.line_to(*vertex(-1, 0))
            color = (0.55, 0.55, 0.55) if role == "closed" else (0.1, 0.95, 1)
        cr.close_path()
        cr.set_line_width(3.5)
        cr.set_source_rgb(1, 1, 1)
        cr.stroke_preserve()
        cr.set_line_width(2)
        cr.set_source_rgb(0, 0.1, 0.2)
        cr.stroke_preserve()
        cr.set_source_rgb(*color)
        cr.fill()
        cr.restore()

    def marker_geometry(self, role, x, y, width, height, margin, half_text, angle, labels, rooms):
        cx, cy, joint = label_position(x, y, width, height, margin, half_text, angle, labels, rooms)
        return x, y, cx, cy, joint

    def draw_marker(self, cr, role, x, y, width, height, labels=(), rooms=(), angle=None):
        key = role
        role, _, number = role.partition(":")
        text, color, side = MARKER_STYLES[role]
        if role in ("stair_entrance", "stair_exit"):
            destination = self.floor_number + (1 if role == "stair_entrance" else -1)
            text = text.format(destination)
        if number:
            text += tr(" · №{0}", " · #{0}").format(number)
        cr.save()
        cr.select_font_face("Sans", 0, 1)
        size = 10 if role in ("trapdoor", "roof_exit") else 13
        scale = size / 13
        cr.set_font_size(size)
        left, top, w, h, _, _ = cr.text_extents(text)
        margin = w / 2 + size + 3
        if angle is None:
            angle = math.atan2(-1, side)
        x, y, cx, cy, joint = self.marker_geometry(key, x, y, width, height, margin, w/2, angle, labels, rooms)
        cr.new_path()
        cr.save()
        cr.translate(x, y)
        cr.rotate(math.atan2(cy - y, joint - x))
        cr.scale(scale, scale)
        length = math.hypot(joint - x, cy - y) / scale
        cr.move_to(0, 0)
        for point in [(14, -7), (14, -2.5), (length, -2.5),
                      (length, 2.5), (14, 2.5), (14, 7)]:
            cr.line_to(*point)
        cr.close_path()
        cr.restore()

        # Both subpaths wind clockwise. Fill their union over the inner
        # half of the stroke so no dividing line remains at the join.
        cr.new_sub_path()
        cr.arc(cx + w/2, cy, size, -math.pi/2, math.pi/2)
        cr.arc(cx - w/2, cy, size, math.pi/2, 1.5*math.pi)
        cr.close_path()
        cr.set_line_width(3)
        cr.set_line_join(1)
        cr.set_source_rgb(1, 1, 1)
        cr.stroke_preserve()
        cr.set_source_rgb(*color)
        cr.fill()
        cr.set_source_rgb(1, 1, 1)
        cr.move_to(cx - w/2 - left, cy - h/2 - top)
        cr.show_text(text)
        cr.restore()
        return cx, cy, margin
