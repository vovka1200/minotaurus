import math
import unittest
from unittest.mock import Mock, call, patch

import minotaurus as maze
from preview.maze_preview import MazeView, PreviewPanel, check_route, preview_data, solution_path, surface_blocks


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
        preview = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.addCleanup(preview.destroy)
        view = MazeView(Gtk.DrawingArea())
        panel = PreviewPanel(preview, view)
        bar, warning, overlay, hint = preview.get_children()
        check = next(w for w in bar.get_children() if isinstance(w, Gtk.ToggleButton)
                     and w.get_accessible().get_name() == maze.tr("Путь решения", "Solution path"))
        view.solution_warning = "Missing trapdoor"
        panel.update_types({"warehouse": 1})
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
        panel.update_types({"warehouse": 1})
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

    def test_path_follows_wide_bend_and_avoids_low_furniture(self):
        cells = {(x, z) for x in range(10) for z in range(5)} | {(x, z) for x in range(5, 10) for z in range(10)}
        regions = [("corridor_type5", -2, 4, cells)]
        markers = {"entrance": (0, 0.5, 2), "exit": (7, 0.5, 9)}
        blocks = {(x, -1, z): "stone" for x, z in cells}
        self.assertEqual(solution_path(blocks, regions, markers),
                         [(x, 0, 2) for x in range(8)] + [(7, 0, z) for z in range(3, 10)])
        blocks[3, 0, 2] = "barrel"
        path = solution_path(blocks, regions, markers)
        self.assertTrue(path)
        self.assertTrue(all(y == 0 and (x, z) != (3, 2) for x, y, z in path))

    def test_bushes_do_not_shift_the_line_or_raise_it_off_the_floor(self):
        cells = [(x, z) for x in range(9) for z in range(-1, 2)]
        blocks = {(x, -1, z): "grass_block" for x, z in cells}
        for x in (3, 4):
            for z in (-1, 0, 1):
                blocks[x, 0, z] = "oak_leaves"
            blocks[x, 1, 1] = "oak_leaves"
        regions = [(maze.MAZE_YARD5_FUNCTION_NAME, -2, 5, cells)]
        markers = {"entrance": (0, 0.5, 0), "exit": (8, 0.5, 0)}
        info = {}
        path, _, _ = check_route(blocks, regions, markers, {}, route_info=info)
        self.assertIn((3, 1, 0), path)
        self.assertEqual({y for x, y, z, arrow in info["solution_line"]}, {0})
        self.assertEqual(len({z for x, y, z, arrow in info["solution_line"]}), 1)

    def test_right_hand_lanes_and_one_arrow_per_room(self):
        cells = [(x, 0) for x in range(8)]
        branch = [(1, z) for z in range(1, 6)]
        regions = [(maze.MAZE_YARD5_FUNCTION_NAME, -2, 5, cells), ("warehouse", -2, 4, branch)]
        blocks = {(x, -1, z): "stone" for x, z in cells + branch}
        blocks[4, 1, 0] = "oak_leaves"
        blocks[1, 0, 5] = "chest"
        supplies = {(1, 0, 5): maze.warehouse_chest_items_snbt([("oak_trapdoor", 1)])}
        markers = {"entrance": (0, 0.5, 0), "exit": (7, 0.5, 0)}
        info = {}
        check_route(blocks, regions, markers, supplies, route_info=info)
        line = info["solution_line"]
        there, back = [x for x, y, z, arrow in line if z == 2]
        self.assertLess(there, 1)
        self.assertGreater(back, 1)
        self.assertAlmostEqual(1-there, back-1)
        self.assertEqual([x for x, y, z, arrow in line if z == 4], [there, back])
        arrows = [arrow for *_, arrow in line if arrow]
        self.assertEqual(len(arrows), 2)
        self.assertEqual(arrows[0], (there, 4, 0, 1))
        self.assertEqual(arrows[1], (4, 1-there, 1, 0))

    def test_turn_arrow_starts_on_outer_edge_and_follows_outgoing_leg(self):
        cells = [(x, z) for x in range(-2, 3) for z in range(-2, 3)]
        blocks = {(x, -1, z): "stone" for x, z in cells}
        blocks.update({(x, 0, z): "stone" for x, z in cells if x != 0 and z != 0})
        regions = [("room", -2, 4, cells)]
        for start, end in (((-2, 0), (0, 2)), ((0, 2), (-2, 0)), ((2, 0), (0, -2)), ((0, -2), (2, 0))):
            markers = {"entrance": (start[0], 0.5, start[1]), "exit": (end[0], 0.5, end[1])}
            info = {}
            check_route(blocks, regions, markers, {}, route_info=info)
            view = MazeView.__new__(MazeView)
            view.floors = {0: {}}
            view.solution_line = info["solution_line"]
            (x, z, dx, dz), = [arrow for *_, arrow in view.solution_line if arrow]
            self.assertEqual((round(x), round(z)), (0, 0))
            self.assertEqual((dx, dz), (end[0]/2, end[1]/2))
            for scale in (10, 48):
                cr = Mock()
                view.draw_solution(cr, lambda x, z, y: (scale*x, scale*z), scale)
                cr.close_path.assert_called_once()
                base1, base2 = cr.line_to.call_args_list[-2:]
                for u, v in (base1.args, base2.args):
                    self.assertAlmostEqual((u-scale*x)*dx + (v-scale*z)*dz, -1.5)
                tip = cr.move_to.call_args.args
                self.assertAlmostEqual(tip[0], scale*x + 16.5*dx)
                self.assertAlmostEqual(tip[1], scale*z + 16.5*dz)

    def test_only_one_arrow_at_nearest_turn_in_revisited_room(self):
        from preview.maze_preview import _solution_line

        cells = [(x, z) for x in range(5) for z in range(5)]
        path = [(0, 0, 1), (1, 0, 1), (2, 0, 1), (2, 0, 2), (3, 0, 2), (4, 0, 2),
                (5, 0, 2), (5, 0, 3), (4, 0, 3), (3, 0, 3), (3, 0, 4)]
        walkable = {(x, 0, z) for x, z in cells} | set(path)
        line = _solution_line(path, [("room", -2, 4, cells)], walkable)
        self.assertEqual([i for i, (*_, arrow) in enumerate(line) if arrow], [3])

    def test_crossing_replaces_only_its_room_arrow_at_any_zoom(self):
        from preview.maze_preview import _solution_line

        view = MazeView.__new__(MazeView)
        view.floors = {0: {}}
        cells = [(x, z) for x in range(-2, 3) for z in range(-2, 3)]
        corridor = [(x, 0) for x in range(2, 8)]
        path = [(0, 0, z) for z in range(2, -3, -1)] + [(-1, 0, -2), (-1, 0, -1), (-1, 0, 0)]
        path.extend((x, 0, 0) for x in range(8))
        regions = [("room", -2, 4, cells), ("corridor", -2, 4, corridor)]
        view.solution_line = _solution_line(path, regions, set(path))
        arrow, = [arrow for *_, arrow in view.solution_line if arrow]
        self.assertGreater(arrow[0], 2)
        for scale in (16, 48):
            cr = Mock()
            view.draw_solution(cr, lambda x, z, y: (scale*x, scale*z), scale)
            self.assertEqual(cr.arc.call_count + cr.arc_negative.call_count, 1)
            cr.close_path.assert_called_once()

    def test_straight_line_past_side_openings_and_narrowings(self):
        cells = [(x, 0) for x in range(10)] + [(x, 1) for x in (2, 3, 4)] + [(x, -1) for x in (6, 7)]
        blocks = {(x, -1, z): "stone" for x, z in cells}
        regions = [("room", -2, 4, cells)]
        markers = {"entrance": (0, 0.5, 0), "exit": (9, 0.5, 0)}
        info = {}
        check_route(blocks, regions, markers, {}, route_info=info)
        line = info["solution_line"]
        self.assertEqual(len(line), 10)
        self.assertEqual({z for x, y, z, arrow in line}, {line[0][2]})

    def test_shortest_route_avoids_extra_turns_towards_wider_areas(self):
        cells = [(x, z) for x in range(9) for z in range(4)]
        blocks = {(x, -1, z): "stone" for x, z in cells}
        regions = [("room", -2, 4, cells)]
        markers = {"entrance": (0, 0.5, 0), "exit": (8, 0.5, 3)}
        path = solution_path(blocks, regions, markers)
        directions = [(a-x, b-z) for (x, _, z), (a, _, b) in zip(path, path[1:])]
        self.assertEqual(len(directions), 11)
        self.assertEqual(sum(a != b for a, b in zip(directions, directions[1:])), 1)

    def test_even_passage_uses_axis_between_blocks(self):
        cells = [(x, z) for x in range(8) for z in range(4)]
        blocks = {(x, -1, z): "stone" for x, z in cells}
        regions = [("corridor_type5", -2, 4, cells)]
        for start, end in ((0, 7), (7, 0)):
            markers = {"entrance": (start, 0.5, 1), "exit": (end, 0.5, 1)}
            info = {}
            check_route(blocks, regions, markers, {}, route_info=info)
            arrow, = [arrow for *_, arrow in info["solution_line"] if arrow]
            self.assertEqual(arrow[0], 4 if start == 0 else 3)
            self.assertTrue(1.5 < arrow[1] < 2 if start == 0 else 1 < arrow[1] < 1.5)
            self.assertEqual(arrow[2:], (1 if start == 0 else -1, 0))

    def test_later_pass_arcs_over_the_first_on_the_same_floor(self):
        view = MazeView.__new__(MazeView)
        view.floors = {0: {}, 7: {}}
        view.pivot = 0, 0, 0
        # Both straight runs include the crossing as an intermediate vertex.
        path = [(0, 2), (0, 0), (0, -3), (-2, -3), (-2, 0), (0, 0), (2, 0)]
        for view.yaw, view.pitch in ((0, math.pi/2), (0.7, 0.5), (1.2, -0.8)):
            project = view.plane_projection(600, 400, 22)
            for points in (path, path[::-1]):
                cr = Mock()
                view.solution_line = [(x, 0, z, None) for x, z in points]
                view.draw_solution(cr, project, 22)
                arc, = cr.arc.call_args_list + cr.arc_negative.call_args_list
                x, y, radius, start, end = arc.args
                cx, cy = project(0, 0, 0.5)
                self.assertAlmostEqual(x, cx)
                self.assertAlmostEqual(y, cy)
                self.assertAlmostEqual(abs(end-start), math.pi)
                self.assertGreater(radius, 0)
                # The diameter follows the second pass even after rotation.
                u, v = project(*points[-1], 0.5)
                self.assertAlmostEqual(math.cos(end), (u-cx)/math.hypot(u-cx, v-cy))
                self.assertAlmostEqual(math.sin(end), (v-cy)/math.hypot(u-cx, v-cy))
                self.assertEqual(cr.move_to.call_count, 2)  # gap under the arc

        view.solution_line = [(x, 0 if i < 3 else 7, z, None) for i, (x, z) in enumerate(path)]
        cr = Mock()
        view.draw_solution(cr, project, 22)
        cr.arc.assert_not_called()
        cr.arc_negative.assert_not_called()

    def test_no_arc_at_turnaround_or_shared_endpoint(self):
        view = MazeView.__new__(MazeView)
        view.floors = {0: {}}
        view.solution_line = [(x, 0, z, None) for x, z in
                              [(0, 0), (0, 2), (0, 0), (1, 0), (1, 1), (0, 1)]]
        cr = Mock()
        view.draw_solution(cr, lambda x, z, y: (20*x, 20*z), 20)
        cr.arc.assert_not_called()
        cr.arc_negative.assert_not_called()

    def test_solution_stays_three_pixels_wide_with_seamless_arrows(self):
        import cairo

        view = MazeView.__new__(MazeView)
        view.floors = {0: {}}
        view.solution_line = [(-10, 0, 0, None), (0, 0, 0, (0, 0, 1, 0)), (10, 0, 0, None)]
        view.pivot = 0, 0, 0
        view.yaw, view.pitch = 0, math.pi/2

        def render(scale):
            surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 48, 15)
            view.draw_solution(cairo.Context(surface), view.plane_projection(48, 15, scale), scale)
            return list(surface.get_data().cast("I"))

        pixels = render(4)
        self.assertEqual(pixels, render(64))
        fill = pixels[7*48]
        self.assertTrue(0 < fill >> 24 < 255)
        self.assertEqual(pixels[::48].count(fill), 3)
        # No outline across the shaft or extra opacity where the arrow overlaps it.
        self.assertEqual(set(pixels[6*48:9*48]), {fill})
        self.assertEqual(pixels[4*48+16], fill)
        self.assertEqual(pixels[10*48+16], fill)

    def test_overlay_toggle_and_floor(self):
        view = MazeView.__new__(MazeView)
        view.blocks = [1]
        view.markers = view.stair_markers = {}
        view.floors = {0: {}, -7: {}}
        view.solution_line = [(0, 0, 0, None), (1, 1, 0, None), (1, -7, 0, None),
                              (2, -6, 0, (1.5, 0, 1, 0))]
        view.yaw = view.pitch = 0
        view.pivot = (0, 0, 0)
        view.scale = Mock(return_value=4)
        area, cr = Mock(), Mock()
        area.get_allocated_width.return_value = area.get_allocated_height.return_value = 100
        view.draw_labels(area, cr)
        cr.move_to.assert_not_called()
        view.show_solution = True
        view.draw_marker = Mock()
        view.solution_chests = [(0, 0, 1), (1, -7, 1)]
        view.floor_y = -7
        view.draw_labels(area, cr)
        cr.arc.assert_not_called()
        self.assertEqual(cr.move_to.call_args_list[0], call(54, 76))
        self.assertEqual(cr.line_to.call_args_list[0], call(58, 76))
        cr.close_path.assert_called_once()
        base1, base2 = cr.line_to.call_args_list[-2:]
        self.assertAlmostEqual(math.dist(base1.args, base2.args), 9)
        tip = cr.move_to.call_args.args
        self.assertAlmostEqual(tip[0] - base1.args[0], 18)
        view.draw_marker.assert_called_once()
        self.assertEqual(view.draw_marker.call_args.args[1:4], ("trapdoor:2", 54, 76))

        cr.reset_mock()
        view.floor_y = None
        view.draw_labels(area, cr)
        self.assertEqual(cr.move_to.call_args_list[:2], [call(50, 48), call(54, 76)])
        self.assertEqual(cr.line_to.call_args_list[:2], [call(54, 48), call(58, 76)])
