import math
import unittest
from unittest.mock import Mock, call, patch

import minotaurus as maze
from preview.maze_preview import MazeView, add_highlight_controls, check_route, preview_data, solution_path, surface_blocks


class SolutionTests(unittest.TestCase):
    def test_detour_and_blocked_door(self):
        cells = [(x, z) for x in range(3) for z in range(2)]
        regions = [("room", -2, 4, cells)]
        markers = {"entrance": (0, 0.5, 0), "exit": (2, 0.5, 0)}
        blocks = {(x, -1, z): "stone" for x, z in cells}
        for y in (0, 1):
            blocks[1, y, 0] = "stone"
            blocks[1, y, 1] = "iron_door"
        self.assertEqual(solution_path(blocks, regions, markers),
                         [(0, 0, 0), (0, 0, 1), (1, 0, 1), (2, 0, 1), (2, 0, 0)])
        blocks[1, 1, 1] = "stone"
        self.assertEqual(solution_path(blocks, regions, markers), [])

    def test_overgrown_yard_crawl_tunnel(self):
        for y, hedge in ((0, "oak_leaves"), (-7, "mushroom_stem")):
            with self.subTest(hedge=hedge):
                cells = [(x, 0) for x in range(5)]
                regions = [(maze.MAZE_YARD5_FUNCTION_NAME, y-2, y+5, cells)]
                markers = {"entrance": (0, y+0.5, 0), "exit": (4, y+0.5, 0)}
                blocks = {(x, y-1, z): "grass_block" for x, z in cells}
                for x in range(1, 4):
                    for height in range(1, 4):
                        blocks[x, y+height, 0] = hedge
                self.assertEqual(solution_path(blocks, regions, markers), [(x, y, 0) for x in range(5)])
                blocks[2, y, 0] = hedge
                self.assertEqual(solution_path(blocks, regions, markers), [])

    def test_only_accessible_warehouse_supplies_the_tunnel(self):
        cells = [(x, 0) for x in range(7)]
        regions = [(maze.MAZE_YARD5_FUNCTION_NAME, -2, 5, cells)]
        commands = ["fill ~ ~-1 ~ ~6 ~-1 ~ minecraft:stone",
                    "fill ~2 ~1 ~ ~4 ~3 ~ minecraft:oak_leaves"]
        markers = {"entrance": (0, 0.5, 0), "exit": (6, 0.5, 0)}

        def report():
            return preview_data(commands, regions, [0] * len(regions), markers, "stone", False)

        def warehouse(x, item):
            regions.append(("warehouse", -2, 4, [(x, z) for z in range(1, 4)]))
            commands.extend([f"fill ~{x} ~-1 ~1 ~{x} ~-1 ~3 minecraft:oak_planks",
                             f"setblock ~{x} ~ ~3 minecraft:chest" + maze.warehouse_chest_items_snbt([(item, 1)])])

        missing = report()
        self.assertFalse(missing["solution"])
        self.assertIn(maze.tr("люк", "trapdoor"), missing["solution_warning"])
        warehouse(5, "oak_trapdoor")
        warehouse(1, "torch")
        self.assertEqual(report()["solution_warning"], missing["solution_warning"])
        commands.append("setblock ~1 ~ ~3 minecraft:chest" + maze.warehouse_chest_items_snbt([("dark_oak_trapdoor", 1)]))
        found = report()
        self.assertFalse(found["solution_warning"])
        self.assertEqual(found["solution_chests"], [(1, 0, 3)])
        path = found["solution"]
        self.assertLess(path.index((1, 0, 2)), path.index((2, 0, 0)))
        self.assertEqual(path[-1], (6, 0, 0))
        self.assertTrue(all(math.dist(a, b) == 1 for a, b in zip(path, path[1:])))
        commands.append("setblock ~1 ~ ~3 minecraft:air")
        self.assertEqual(report()["solution_warning"], missing["solution_warning"])

    def test_corner_chest_reachable_over_low_furniture(self):
        regions = [("warehouse", -2, 4, [(0, 0), (0, 1), (1, 0), (1, 1)]),
                   (maze.MAZE_YARD5_FUNCTION_NAME, -2, 5, [(-1, 0), (-2, 0)])]
        markers = {"entrance": (0, 0.5, 0), "exit": (-2, 0.5, 0)}
        blocks = {(x, -1, 0): "stone" for x in range(-2, 1)}
        blocks[-1, 1, 0] = "oak_leaves"
        blocks[1, 0, 1] = "chest"
        for x, z in ((1, 0), (0, 1)):
            blocks[x, 0, z] = "barrel"
            blocks[x, 1, z] = "lantern"
            blocks[x, 2, z] = "oak_shelf"
        supplies = {(1, 0, 1): maze.warehouse_chest_items_snbt([("oak_trapdoor", 1)])}
        self.assertEqual(check_route(blocks, regions, markers, supplies)[1], [(1, 0, 1)])
        blocks[1, 1, 0] = blocks[0, 1, 1] = "stone"
        self.assertFalse(solution_path(blocks, regions, markers, supplies))

    def test_separate_trapdoors_and_optional_bypass(self):
        cells = [(x, 0) for x in range(9)]
        regions = [(maze.MAZE_YARD5_FUNCTION_NAME, -2, 5, cells)]
        markers = {"entrance": (0, 0.5, 0), "exit": (8, 0.5, 0)}
        blocks = {(x, -1, z): "stone" for x, z in cells}
        for x in (2, 6):
            for height in range(1, 4):
                blocks[x, height, 0] = "mushroom_stem"
        items = maze.warehouse_chest_items_snbt([("oak_trapdoor", 1)])
        for x in (0, 4):
            regions.append(("warehouse", -2, 4, [(x, 1)]))
            blocks[x, 0, 1] = "chest"
        supplies = {(0, 0, 1): items}
        self.assertFalse(solution_path(blocks, regions, markers, supplies))
        supplies[4, 0, 1] = items
        path, stops, warning = check_route(blocks, regions, markers, supplies)
        self.assertFalse(warning)
        self.assertEqual(stops, [(0, 0, 1), (4, 0, 1)])
        self.assertEqual(len(path), 9)
        for x in range(9):
            cells.append((x, -1))
            blocks[x, -1, -1] = "stone"
        for contents in (supplies, {}):
            path, stops, warning = check_route(blocks, regions, markers, contents)
            self.assertFalse(stops or warning)
            self.assertIn((2, 0, -1), path)

    def test_generated_warehouse_on_previous_floor(self):
        plan = [[("warehouse", None, 1)], [("library", None, 1), (maze.MAZE_YARD5_FUNCTION_NAME, None, 1)]]
        for dungeon in (False, True):
            with self.subTest(dungeon=dungeon), patch.object(maze, "_passes_per_floor", return_value=32), \
                    patch.object(maze, "_maze_worker_count", return_value=1):
                built = maze._build_maze_variants(42, "east", None, room_plan=plan, dungeon=dungeon)
                stats = {}
                lines = maze.maze_functions(42, None, built, False, stats)["maze"][1]["east"]
                data = stats["maze"]
                report = preview_data(lines, data["regions"], data["floor_ys"], data["markers"], "stone_bricks", dungeon)
                self.assertFalse(report["solution_warning"])
                chest, = report["solution_chests"]
                self.assertIn('id:"minecraft:oak_trapdoor"', dict(report["inventories"])[chest])
                self.assertEqual(chest[1], 0)
                path = report["solution"]
                self.assertTrue(any(math.dist(p, chest) <= math.sqrt(2) for p in path))
                self.assertEqual(path[-1][1], (-1 if dungeon else 1) * maze.FLOOR_HEIGHT)

    def test_solution_warning_follows_toggle_and_model(self):
        try:
            import gi
            gi.require_version("Gtk", "3.0")
            from gi.repository import Gtk
        except (ImportError, ValueError):
            self.skipTest("GTK 3 unavailable")
        if not Gtk.init_check()[0]:
            self.skipTest("Display unavailable")
        preview = Gtk.Box()
        self.addCleanup(preview.destroy)
        view = MazeView(Gtk.DrawingArea())
        update, _ = add_highlight_controls(preview, view)
        bar, warning = preview.get_children()
        check = next(w for w in bar.get_children() if isinstance(w, Gtk.CheckButton))
        view.solution_warning = "Missing trapdoor"
        update({"warehouse": 1})
        preview.show_all()
        self.assertTrue(check.get_sensitive())
        self.assertFalse(warning.get_visible())
        check.clicked()
        self.assertIn(view.solution_warning, warning.get_text())
        self.assertTrue(warning.get_visible())
        check.clicked()
        self.assertFalse(warning.get_visible())
        check.clicked()
        view.solution_warning = ""
        update({"warehouse": 1})
        self.assertFalse(warning.get_visible())

    def test_route_between_floors(self):
        plan = [[("library", None, 1), (maze.COURTYARD_FUNCTION_NAME, None, 1)],
                [("warehouse", None, 1)]]
        for dungeon in (False, True):
            with self.subTest(dungeon=dungeon), patch.object(maze, "_passes_per_floor", return_value=32), \
                    patch.object(maze, "_maze_worker_count", return_value=1):
                built = maze._build_maze_variants(42, "east", None, room_plan=plan, dungeon=dungeon)
                stats = {}
                lines = maze.maze_functions(42, None, built, False, stats)["maze"][1]["east"]
                data = stats["maze"]
                path = []
                surface_blocks(lines, "", data["regions"], markers=data["markers"], solution=path)
                for role, (x, y, z) in (("entrance", path[0]), ("exit", path[-1])):
                    self.assertEqual((x, y + 0.5, z), data["markers"][role])
                for (x, y, z), (a, b, c) in zip(path, path[1:]):
                    self.assertEqual(abs(x-a) + abs(z-c), 1)
                    self.assertLessEqual(abs(y-b), 1)

    def test_overlay_toggle_and_floor(self):
        view = MazeView.__new__(MazeView)
        view.blocks = [1]
        view.markers = view.stair_markers = {}
        view.floors = {0: {}, -7: {}}
        view.solution = [(0, 0, 0), (1, 0, 0), (1, -7, 0), (2, -7, 0)]
        view.yaw = view.pitch = 0
        view.pivot = (0, 0, 0)
        view.scale = Mock(return_value=4)
        area, cr = Mock(), Mock()
        area.get_allocated_width.return_value = area.get_allocated_height.return_value = 100
        view.draw_labels(area, cr)
        cr.arc.assert_not_called()
        view.show_solution = True
        view.draw_marker = Mock()
        view.solution_chests = [(0, 0, 1), (1, -7, 1)]
        view.floor_y = -7
        view.draw_labels(area, cr)
        cr.line_to.assert_not_called()
        view.draw_marker.assert_called_once()
        self.assertEqual(view.draw_marker.call_args.args[1:4], ("trapdoor:2", 54, 76))
        self.assertEqual(cr.arc.call_args_list, [call(54, 76, 1, 0, math.tau), call(58, 76, 1, 0, math.tau)])

        cr.reset_mock()
        view.scale.return_value = 2
        view.draw_labels(area, cr)
        cr.arc.assert_called_once_with(52, 63, 1, 0, math.tau)
