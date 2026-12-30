import json
import random
import unittest
from unittest.mock import Mock, patch

import minotaurus as maze
from preview.maze_preview import MazeView, surface_blocks
from preview.monsters import MONSTER_LAYER, TRAP_LAYER, monster_model, trap_model


class PreviewMonsterTests(unittest.TestCase):
    def test_trap_alignment(self):
        for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            _, entry = trap_model((3, 7, -2), (3+dx, 7, -2+dz))
            parts = entry[3]
            self.assertEqual(len({part[1] for part in parts}), 1)
            ring = [(x, z) for x, _, z, _, color in parts if color == (255, 255, 255)]
            self.assertEqual(sum(x for x, _ in ring) / len(ring), dx)
            self.assertEqual(sum(z for _, z in ring) / len(ring), dz)

    def test_trap_highlights(self):
        cells = {(f, r) for f in range(2, 8) for r in (-1, 0, 1)}
        for seed, count in ((6, 1), (42, 1), (None, 5)):
            rng = random.Random(seed) if seed is not None else None
            commands = maze.corridor_structure_commands("east", 6, rng=rng)
            lines = maze._merge_blocks(["execute positioned ~ ~-7 ~ run " + c for c in commands])
            inside = {}
            surface_blocks(lines, "", [("corridor_type1", -9, -3, cells)], {}, inside=inside)
            entries = inside[TRAP_LAYER]["corridor_type1"]
            self.assertEqual(len(entries), count)
            x, y, z, parts, _, kind, data = next(e for e in entries if e[0] == 4)
            self.assertEqual((x, y, z, kind), (4, -7, 0, "trap"))
            self.assertEqual(parts[0][-1], (255, 136, 0))
            self.assertIn("ловушк", maze._monster_tooltip(kind, data).lower())
            if seed is None:
                self.assertEqual(data, "possible")
            else:
                self.assertIn((255, 255, 255), [p[-1] for p in parts])
                self.assertIn((245, 35, 18), [p[-1] for p in parts])
                self.assertTrue(any(p[2] == (-1 if seed == 6 else 0) and p[-1] == (245, 35, 18)
                                    for p in parts))
            sections = MazeView.prepare_sections(json.loads(json.dumps(inside)))
            view = MazeView.__new__(MazeView)
            view.area = Mock()
            view.set_prepared(view.prepare_blocks([], {}), sections=sections)
            view.set_inside(True)
            count = len(view.blocks)
            view.set_monsters(True)
            self.assertEqual(len(view.blocks), count + len(sections[TRAP_LAYER].blocks))

    def test_models(self):
        for kind in maze.MONSTER_LABELS:
            with self.subTest(kind=kind):
                nbt = maze._monster_nbt(kind, random.Random(1))
                cell, (x, y, z, parts, mob, data, roof) = monster_model(
                    f"summon minecraft:{kind} ~-1.5 ~2 ~0.5 {nbt}", -7)
                self.assertEqual((cell, x, y, z, mob, roof), ((-2, 0), -2, -5, 0, kind, False))
                self.assertTrue(parts)

    def test_toggle(self):
        cells = {(x, z) for x in range(2) for z in range(2)}
        room = dict(type="warehouse", interior=cells, monsters=[("ravager", 1)])
        lines = ["fill ~ ~-1 ~ ~1 ~-1 ~1 stone", "fill ~ ~4 ~ ~1 ~4 ~1 stone"]
        lines += maze._monster_commands([room], lines, 1, "east", interior=False)
        inside, groups = {}, {}
        blocks = surface_blocks(lines, "", [("warehouse", -2, 4, cells)], groups, inside=inside)
        self.assertEqual([(x, y, z, mob) for x, y, z, _, _, mob, _ in inside[MONSTER_LAYER]["warehouse"]],
                         [(.5, 0, .5, "ravager"), (.5, 5, .5, "spider")])
        sections = MazeView.prepare_sections(json.loads(json.dumps(inside)))
        view = MazeView.__new__(MazeView)
        view.area = Mock()
        view.set_prepared(view.prepare_blocks(blocks, groups), sections=sections)
        view.highlight(["warehouse"])
        exterior = view.selected
        view.set_inside(True)
        view.set_floor(0)
        view.set_lighting(True)
        original = view.selected
        view.set_monsters(True)
        self.assertTrue(all(block in original for block in sections[MONSTER_LAYER].lit[0]))
        self.assertEqual(view.selected, original)
        self.assertEqual(view.focus, view.selected)
        view.area.get_allocated_width.return_value = 100
        view.area.get_allocated_height.return_value = 100
        with patch.object(view, "draw_monsters") as outlines:
            view.draw_labels(view.area, Mock())
            outlines.assert_called_once()
            view.set_monsters(False)
            view.draw_labels(view.area, Mock())
            outlines.assert_called_once()
        self.assertEqual(view.selected, original)
        view.set_monsters(True)
        view.set_floor(None)
        view.set_inside(False)
        self.assertEqual(view.selected, exterior)

    @patch("preview.resources.russian_names", return_value={"item.minecraft.arrow": "Стрела"})
    def test_double_chest_tooltip(self, _names):
        lines = [
            f"setblock ~{x} ~ ~ copper_chest[facing=north,type={side}]"
            + maze.warehouse_chest_items_snbt([("arrow", count)])
            for x, side, count in ((0, "left", 12), (1, "right", 5))
        ]
        inside, inventories = {}, []
        surface_blocks(lines, "", [("treasury", -3, 6, [(0, 0), (1, 0)])],
                       inside=inside, inventories=inventories)
        layers, entries = json.loads(json.dumps([inside, inventories]))
        sections = MazeView.prepare_sections(layers, {tuple(pos): data for pos, data in entries})
        cards = [maze._monster_tooltip(material, data)
                 for section in sections.values() for _, _, _, material, data in section.targets]
        self.assertEqual(cards, ["Сундук\nСтрела × 17"] * 2)

    def test_armor_stand_tooltip(self):
        nbt = maze.armor_stand_nbt(maze.MONSTER_ARMOR["diamond"], 9, entity_tag="maze")
        lines = ["setblock ~ ~-1 ~ stone",
                 "execute align xyz positioned ~0.5 ~ ~0.5 run summon minecraft:armor_stand ~ ~ ~ " + nbt]
        inside = {}
        surface_blocks(lines, "", [("armory", -3, 6, [(0, 0)])], inside=inside)
        sections = MazeView.prepare_sections(json.loads(json.dumps(inside)))
        cards = [maze._monster_tooltip(material, data)
                 for section in sections.values() for _, _, _, material, data in section.targets]
        self.assertEqual(cards, ["Стойка для брони\nАлмазные ботинки\nАлмазный шлем"])

    def test_chest_special_items(self):
        data = ",".join((maze.chest_item_snbt("experience_bottle", 2, 0),
                         maze.enchanted_book_nbt(1, "sharpness", 3),
                         maze.written_book_nbt(2, dict(title="Путеводитель", author="Автор", pages=[]))))
        with patch("preview.resources.russian_names", return_value={"enchantment.minecraft.sharpness": "Острота"}):
            text = maze._monster_tooltip("chest", data)
        self.assertIn("Бутылка опыта (+1 уровень) × 2", text)
        self.assertIn("Острота 3", text)
        self.assertIn("Книга «Путеводитель»", text)
        self.assertEqual(maze._monster_tooltip("chest", ""), "Сундук\nПусто")

    def test_tooltip(self):
        def describe(mob, *args, **kwargs):
            return maze._monster_tooltip(mob, maze._monster_nbt(mob, random.Random(1), *args, **kwargs))

        self.assertIn("Минотавр", describe("ravager", minotaur=True))
        self.assertIn("2×2", describe("spider"))
        self.assertIn("1×1", describe("cave_spider"))
        self.assertIn("Отравление, Замедление", describe("witch", ["poison", "slowness"], "none"))
        self.assertIn("Клыки", describe("evoker", ["evoker_fangs"], "none"))
        self.assertIn("Алмазные ботинки", describe("zombie", "iron_sword", "diamond"))
        self.assertIn("Неломаемый", describe("skeleton", "bow", "iron", courtyard=True))
        self.assertIn("Острота 1", describe("zombie"))

    def test_cairo_camera_motion_defers_outlines_until_last_event(self):
        import gi
        gi.require_version("Gdk", "3.0")
        from gi.repository import Gdk, GLib
        from preview.maze_preview import Section

        view = MazeView.__new__(MazeView)
        view.area = Mock()
        view.area.get_allocated_width.return_value = 100
        view.area.get_allocated_height.return_value = 100
        block = (0, 0, 0, 63, (1, 1, 1), 0)
        view.set_prepared(view.prepare_blocks([], {}),
                          sections={MONSTER_LAYER: Section([block], {}, [])})
        view.set_inside(True)
        view.set_monsters(True)
        view.monster_hits = [Mock()]
        view.origin = (3, 10, 10, 0, .6, 1)
        with patch.object(GLib, "timeout_add", side_effect=[11, 12]) as timer, \
                patch.object(GLib, "source_remove") as remove, \
                patch.object(view, "draw_monsters") as outlines:
            view.drag(view.area, Mock(x=20, y=15))
            self.assertFalse(view.monster_hits)
            view.draw_labels(view.area, Mock())
            view.scroll(view.area, Mock(direction=Gdk.ScrollDirection.UP))
            remove.assert_called_once_with(11)
            view.draw_labels(view.area, Mock())
            outlines.assert_not_called()
            self.assertTrue(view.blocks)
            view.area.reset_mock()
            timer.call_args.args[1]()
            view.area.queue_draw.assert_called_once_with()
            view.draw_labels(view.area, Mock())
            outlines.assert_called_once()

    def test_gl_reuses_outline_blocks_and_projects_only_for_hit_testing(self):
        from preview.interior import box
        from preview.maze_preview import Section

        view = MazeView.__new__(MazeView)
        view.area = view.gl_area = Mock()
        view.labels = Mock()
        view.area.get_allocated_width.return_value = 100
        view.area.get_allocated_height.return_value = 100
        block = (0, 0, 0, box(0, 0, 0, 16, 16, 16)[3], (1, 1, 1), 0)
        section = Section([block], {}, [], (("forge", 0, 1, "spider", ""),))
        view.set_prepared(view.prepare_blocks([], {}), sections={MONSTER_LAYER: section})
        view.set_inside(True)
        view.set_monsters(True)
        view.monster_tooltip = maze._monster_tooltip
        view.pivot = (0, 0, 0)
        blocks, bright, selected = view.outline_blocks()
        self.assertFalse(bright)
        self.assertEqual(blocks, [block])
        self.assertFalse(selected)
        with patch.object(view, "project_targets", wraps=view.project_targets) as project:
            view.camera_moved(view.area)
            view.draw_labels(view.area, Mock())
            self.assertIs(view.outline_blocks()[0], blocks)
            project.assert_not_called()
            for _ in range(2):
                self.assertEqual(view.monster_at(50, 50), maze._monster_tooltip("spider", ""))
            project.assert_called_once()

    def test_outline_and_hit(self):
        try:
            import cairo
        except ImportError:
            self.skipTest("Cairo не установлен")
        from preview.interior import box
        from preview.maze_preview import Section

        mask = box(0, 0, 0, 16, 16, 16)[3]
        blocks = [(x, 0, 0, mask, (1, 1, 1), 0) for x in (-.5, .5)]
        surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 80, 80)
        cr = cairo.Context(surface)
        cr.set_source_rgb(.5, .5, .5)
        cr.paint()
        view = MazeView.__new__(MazeView)
        view.origin = None
        view.pivot = (0, 0, 0)
        view.monster_tooltip = maze._monster_tooltip
        view.selected = []
        view.floors = {0: {MONSTER_LAYER: Section(blocks, {}, [], (("forge", 0, 2, "spider", ""),))}}
        cr.translate(4, 0)
        view.blocks = []
        view.draw_monsters(cr, (1, 0, 1, 0), 20, 80, 80)
        pixels = surface.get_data().cast("I")
        def red(x):
            return (pixels[40*80+x+4] >> 16) & 255
        self.assertEqual(red(40), red(0))
        self.assertGreater(red(19), red(0))
        self.assertLess(red(17), red(0))
        visible = red(19)
        view.blocks = [(0, 0, 2, 63, (1, 1, 1), 0)]
        view.diameter = 6
        view.outline_walls = None
        cr.set_source_rgb(.5, .5, .5)
        cr.paint()
        view.draw_monsters(cr, (1, 0, 1, 0), 20, 80, 80)
        self.assertGreater(red(19), visible)
        view.yaw = view.pitch = 0
        self.assertEqual(view.outline_blocks(), ([], blocks, []))
        view.yaw = 1.57
        self.assertEqual(view.outline_blocks(), (blocks, [], []))
        self.assertEqual(view.monster_at(40, 40), maze._monster_tooltip("spider", ""))
        self.assertIsNone(view.monster_at(10, 40))

    def test_outline_clips_each_object_but_merges_overlaps(self):
        import cairo
        from preview.monsters import outline

        surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 160, 60)
        cr = cairo.Context(surface)
        silhouettes = []
        for x in (10, 20, 120):
            cr.rectangle(x, 20, 20, 20)
            silhouettes.append((cr.path_extents(), cr.copy_path()))
            cr.new_path()
        outline(cr, silhouettes)
        row = surface.get_data().cast("I")[30*160:31*160]
        self.assertTrue(row[9] and row[40] and row[119] and row[140])
        self.assertFalse(any(row[10:40]))
        self.assertFalse(any(row[46:114]))
        self.assertTrue(cr.in_clip(80, 30))

    def test_selected_mob_has_thicker_white_outline(self):
        import cairo
        from preview.floor_view import FloorView
        from preview.interior import box
        from preview.maze_preview import Section

        view = FloorView.__new__(FloorView)
        view.pivot = 0, 0, 0
        view.selected = []
        points = ((-1, 0, 0), (1, 0, 0))
        mask = box(0, 0, 0, 16, 16, 16)[3]
        blocks = [(*p, mask, (1, 1, 1), 0) for p in points]
        targets = tuple(("library", i, i+1, "skeleton", "") for i in range(2))
        view.floors = {0: {MONSTER_LAYER: Section(blocks, {}, [], targets, points)}}
        view.selected_mob = {}, "library:mob:0:skeleton:0", (-1, 0)
        view.object_targets = {points[0]: view.selected_mob}
        surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 100, 80)
        view.blocks = []
        view.draw_monsters(cairo.Context(surface), (1, 0, 1, 0), 20, 100, 80)
        pixels = surface.get_data().cast("I")
        self.assertEqual(pixels[40*100+17], 0xffffffff)
        self.assertNotEqual(pixels[40*100+57], 0xffffffff)
        self.assertEqual(pixels[40*100+30], 0)

    def test_click_and_drag(self):
        view = MazeView.__new__(MazeView)
        view.blocks = [1]
        view.pivot = 0, 0, 0
        view.double_click = "double"
        view.monster_at = Mock(return_value="Паук")
        view.pin_monster = Mock()
        view.scale = Mock(return_value=10)
        view.redraw = Mock()
        view.yaw = view.pitch = 0
        area = Mock()
        click = Mock(button=1, x=20, y=30)
        view.press(area, click)
        view.release(area, click)
        view.pin_monster.assert_called_once_with(area, 20, 30, "Паук")
        view.press(area, click)
        area.drag_check_threshold.return_value = True
        view.drag(area, Mock(x=40, y=30))
        view.release(area, click)
        self.assertEqual(view.pin_monster.call_count, 1)
        self.assertEqual(view.pivot, (-2, 0, 0))

    def test_click_pins_existing_hover_card(self):
        view = MazeView.__new__(MazeView)
        card = view.monster_popover = Mock()
        view.hover_text = "Скелет"
        view.pin_monster(Mock(), 10, 20, "Скелет")
        card.set_modal.assert_called_once_with(True)
        card.get_modal.return_value = True
        view.clear_hover()
        self.assertIs(view.monster_popover, card)
        card.destroy.assert_not_called()
        card.get_modal.return_value = False
        view.clear_hover()
        card.destroy.assert_called_once_with()
        self.assertIsNone(view.monster_popover)

    def test_hover_card_passes_pointer_events_until_click(self):
        try:
            import gi
            gi.require_version("Gtk", "3.0")
            from gi.repository import Gtk
        except ImportError:
            self.skipTest("GTK не установлен")
        from unittest.mock import patch

        view = MazeView.__new__(MazeView)
        area = Mock()
        with patch.object(Gtk.Popover, "new") as create, patch("preview.maze_preview.monster_card"):
            view.show_monster(area, 20, 30, "Паук", pinned=False)
        card = create.return_value
        card.get_window().set_pass_through.assert_called_once_with(True)
        card.show.assert_called_once_with()
        card.popup.assert_not_called()
        view.hover_text = "Паук"
        view.pin_monster(area, 20, 30, "Паук")
        card.get_window().set_pass_through.assert_called_with(False)
