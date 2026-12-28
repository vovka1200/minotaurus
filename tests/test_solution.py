import math
import unittest
from unittest.mock import Mock, call, patch

import minotaurus as maze
from preview.maze_preview import MazeView, solution_path, surface_blocks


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
        view.floor_y = -7
        view.draw_labels(area, cr)
        cr.line_to.assert_not_called()
        self.assertEqual(cr.arc.call_args_list, [call(54, 76, 1, 0, math.tau), call(58, 76, 1, 0, math.tau)])

        cr.reset_mock()
        view.scale.return_value = 2
        view.draw_labels(area, cr)
        cr.arc.assert_called_once_with(52, 63, 1, 0, math.tau)
