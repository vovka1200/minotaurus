import json
import math
import random
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

import minotaurus as maze
from preview.floor_view import FloorView
from preview.maze_preview import MazeView, block_map, solution_path
from preview.monsters import MONSTER_LAYER, TRAP_LAYER


class FloorEditorTests(unittest.TestCase):
    rows = [
        [("library", (7, 9), 1, [("skeleton", 1, "bow", "iron", "guard")]),
         ("library", (5, 5), 1), ("courtyard_type1", None, 1)],
        [("kitchen", None, 1), ("pantry", None, 1)],
    ]

    def plan(self):
        return maze.DesignedPlan(self.rows, [{"0": [32, -25], "stairs": [-24, -23]}, {}])

    def test_round_trip_and_worker_payload(self):
        plan = self.plan()
        plan.positions[0]["entrance"] = [-62, 18]
        plan.positions[1]["exit"] = [64, -32]
        plan.facings[0].update({"0": "south", "stairs": "west", "entrance": "north"})
        plan.facings[1].update({"0": "north", "exit": "south"})
        plan.room_seeds = [{"0": 0, "2": 18}, {"1": 47}]
        with TemporaryDirectory() as folder:
            path = Path(folder) / "plans.json"
            maze.save_room_plans(path, {"A": maze.SavedRoomPlan(plan)}, "A")
            plans, name = maze.load_room_plans(path)
            saved = plans[name].floors
            self.assertEqual(saved.positions, plan.positions)
            self.assertEqual(saved.facings, plan.facings)
            self.assertEqual(saved.room_seeds, plan.room_seeds)
            payload = json.loads(json.dumps(maze._plan_payload(saved)))
            worker = maze.DesignedPlan(**payload)
            self.assertEqual(maze._design_layout(worker, 17, "red", False),
                             maze._design_layout(plan, 17, "red", False))

    def test_room_seed_changes_only_one_maze_in_all_build_directions(self):
        kind = maze.MAZE_YARD_FUNCTION_NAME
        plan = maze.DesignedPlan([[(kind, (5, 7), 2)]], [{"0": (5, 10), "1": (45, 10)}], [], False)

        def build(seed):
            plan.room_seeds[0]["0"] = seed
            _, variants = maze._build_maze_variants(42, "east", None, room_plan=plan)
            return {face: [r for r in rooms if r["type"] == kind] for face, rooms in variants.items()}

        before, after = build(0), build(7)
        for face in maze.DIR_ORDER:
            first, second = before[face]
            changed, other = after[face]
            self.assertEqual(changed["room_seed"], 7)
            self.assertEqual(first["doors"], changed["doors"])
            self.assertEqual(second, other)
            self.assertNotEqual(maze._maze_room_commands([first], random.Random(42)),
                                maze._maze_room_commands([changed], random.Random(42)))
            self.assertEqual(maze._maze_room_commands([changed], random.Random(42)),
                             maze._maze_room_commands([changed], random.Random(17)))

    def test_room_seeds_validate_floor_keys_and_values(self):
        for seeds in ([], [None], [{"exit": 1}], [{"1": 0}], [{"0": True}], [{"0": "7"}]):
            with self.subTest(seeds=seeds), self.assertRaises(ValueError):
                maze.DesignedPlan([[("library", None, 1)]], [{}], room_seeds=seeds)

    def test_multiple_stairs_saved_and_built_on_both_floors(self):
        keys = [["stairs", "stairs:2"]]
        plan = maze.DesignedPlan([[], []], [{"stairs:2": [-24, 17]}, {}], [], False, stair_keys=keys)
        with TemporaryDirectory() as folder:
            path = Path(folder) / "plans.json"
            maze.save_room_plans(path, {"A": maze.SavedRoomPlan(plan)}, "A")
            plans, name = maze.load_room_plans(path)
            payload = json.loads(json.dumps(maze._plan_payload(plans[name].floors)))
        worker = maze.DesignedPlan(**payload)
        self.assertEqual(worker.stair_keys, keys)
        for dungeon in (False, True):
            floors = maze._design_layout(worker, 3, "blue", dungeon)
            for floor in floors:
                self.assert_connected(floor)
                shafts = {r["design_key"][1]: r["anchor"] for r in floor
                          if r["type"] == maze.STAIRCASE_FUNCTION_NAME}
                self.assertEqual(set(shafts), {"stairs", "stairs:2"})
                self.assertEqual(shafts["stairs:2"], (-24, 17))
            _, variants = maze._build_maze_variants(3, "east", None, room_plan=worker, dungeon=dungeon)
            rooms = variants["east"]
            stairs = maze._stair_markers(rooms)
            self.assertEqual(set(stairs[0]), {"stair_entrance", "stair_entrance:2"})
            other = (-1 if dungeon else 1)*maze.FLOOR_HEIGHT
            self.assertEqual(set(stairs[other]), {"stair_exit", "stair_exit:2"})
            blocks = block_map(maze._maze_room_commands(rooms, random.Random(3)))
            regions = [(r["type"], *maze._vertical_bounds(r), r["footprint"]) for r in rooms]
            for shaft in (r for r in rooms if r["type"] == maze.STAIRCASE_FUNCTION_NAME):
                x, z = shaft["doors"][0]["cell"]
                markers = {"entrance": (x, 0.5, z), "exit": (x, other+0.5, z)}
                self.assertTrue(solution_path(blocks, regions, markers))

    def test_reset_restores_seeded_layout_and_keeps_stairs(self):
        plan = self.plan()

        def room(seed):
            floors = maze._design_layout(plan, seed, "red", False)
            for floor in floors:
                stair, = [r for r in floor if r["type"] == maze.STAIRCASE_FUNCTION_NAME]
                self.assertEqual(stair["anchor"], (-24, -23))
            return next(r for r in floors[0] if r.get("design_key") == (0, "0"))

        for seed in (17, 91):
            self.assertEqual(room(seed)["anchor"], (32, -25))
        del plan.positions[0]["0"]
        self.assertNotEqual(room(17)["anchor"], (32, -25))
        self.assertNotEqual(room(17)["anchor"], room(91)["anchor"])
        self.assertEqual(room(17)["monsters"], self.rows[0][0][3])

    def test_overlapping_pins_and_bad_coordinates(self):
        for pins in ([{"exit": [0, 0]}, {}], [{}, {"entrance": [0, 0]}]):
            with self.assertRaises(ValueError):
                maze.DesignedPlan(self.rows, pins)
        with self.assertRaises(ValueError):
            maze.DesignedPlan(self.rows, [{}, {}], facings=[{"0": "up"}, {}])
        for point in ([-24, -23], [True, 1], [1.25, 0], [1], [0, 100000]):
            with self.subTest(point=point), self.assertRaises(ValueError):
                plan = maze.DesignedPlan(self.rows, [{"0": point, "stairs": [-24, -23]}, {}])
                maze._design_layout(plan, 42, "red", False)

    def test_passage_settings_require_at_least_one_valid_door(self):
        for enabled in ([], [0, 0], [1, False], [-1], [4], "0", None):
            with self.subTest(enabled=enabled), self.assertRaises(ValueError):
                maze.DesignedPlan([[("courtyard_type3", None, 1)]], [{}], passages=[{"0": enabled}])
        with self.assertRaises(ValueError):
            maze.DesignedPlan([[("bedroom", None, 1)]], [{}], passages=[{"0": [1]}])

    def test_passage_settings_saved_and_built(self):
        for kind, enabled in (("courtyard_type2", [2, 3]), ("courtyard_type3", [0]),
                              (maze.TRAINING_HALL, [2, 3]), (maze.TRAINING_HALL, [0, 1, 2, 3]),
                              ("living_room", [1]), (maze.MINOTAUR_YARD, [1])):
            plan = maze.DesignedPlan([[(kind, None, 1)]], [{}], [], passages=[{"0": enabled}])
            with TemporaryDirectory() as folder:
                path = Path(folder) / "plans.json"
                maze.save_room_plans(path, {"A": maze.SavedRoomPlan(plan)}, "A")
                saved = maze.load_room_plans(path)[0]["A"].floors
                worker = maze.DesignedPlan(**json.loads(json.dumps(maze._plan_payload(saved))))
            self.assertEqual(worker.passages, plan.passages)
            for dungeon in (False, True):
                with self.subTest(kind=kind, dungeon=dungeon):
                    floor, = maze._design_layout(worker, 3, "blue", dungeon)
                    self.assert_connected(floor)
                    _, variants = maze._build_maze_variants(3, "east", None, room_plan=worker, dungeon=dungeon)
                    rooms = variants["east"]
                    room = next(r for r in rooms if r["type"] == kind)
                    self.assertEqual([i for i, d in enumerate(room["doors"]) if d["used"]], enabled)
                    blocks = block_map(maze._maze_room_commands(rooms, random.Random(3)))
                    markers = {d["role"]: (d["cell"][0], 0.5, d["cell"][1])
                               for r in rooms for d in r["doors"] if d["role"]}
                    regions = [(r["type"], *maze._vertical_bounds(r), r["footprint"]) for r in rooms]
                    self.assertTrue(solution_path(blocks, regions, markers))
                    for door in room["doors"]:
                        for x, z in maze._door_cells(door):
                            if door["used"]:
                                self.assertTrue(solution_path(blocks, regions, dict(markers, exit=(x, 0.5, z))))
                            else:
                                for y in (0, 1):
                                    self.assertIn("bricks", blocks[x, y, z])

    def assert_connected(self, rooms):
        connections = {}
        interior, occupied = set(), set()
        graph = [set() for _ in rooms]
        for index, room in enumerate(rooms):
            self.assertTrue(room["interior"].isdisjoint(occupied))
            self.assertTrue(room["footprint"].isdisjoint(interior))
            interior.update(room["interior"])
            occupied.update(room["footprint"])
            for door in room["doors"]:
                if not door["used"]:
                    continue
                for cell in maze._door_cells(door):
                    if cell in connections:
                        other, direction = connections.pop(cell)
                        self.assertEqual(door["dir"], maze.OPPOSITE_DIRECTIONS[direction])
                        graph[index].add(other)
                        graph[other].add(index)
                    else:
                        connections[cell] = index, door["dir"]
        self.assertFalse(connections)
        seen = {0}
        queue = [0]
        for node in queue:
            queue.extend(graph[node] - seen)
            seen.update(graph[node])
        self.assertEqual(len(seen), len(rooms))
        return graph

    def test_bedroom_flush_with_side_of_junction(self):
        pins = {"entrance": [-21, -13], "exit": [15, -13], "0": [-13, -9]}
        plan = maze.DesignedPlan([[("bedroom", None, 1)]], [pins], [], treasury=False)
        floor, = maze._design_layout(plan, 3, "blue", False)
        graph = self.assert_connected(floor)
        bed = next(i for i, r in enumerate(floor) if r["type"] == "bedroom")
        junction, = graph[bed]
        self.assertEqual(floor[junction]["type"], "corridor_type3")
        self.assertEqual(floor[junction]["doors"][2]["cell"], (-13, -11))
        self.assertEqual(floor[bed]["doors"][0]["cell"], (-13, -11))
        entrance = next(r for r in floor if r.get("design_key") == (0, "entrance"))
        self.assertEqual(floor[bed]["footprint"] & entrance["footprint"], {(-15, -11)})

        # Verify the shared doorway remains walkable after both walls are built.
        _, variants = maze._build_maze_variants(3, "east", None, room_plan=plan, fill_under=1)
        for rooms in variants.values():
            room = next(r for r in rooms if r["type"] == "bedroom")
            x, z = next(d["cell"] for r in rooms for d in r["doors"] if d["role"] == "entrance")
            u, v = maze._advance(room["doors"][0]["cell"], room["face"], 1)
            markers = {"entrance": (x, 0.5, z), "exit": (u, 0.5, v)}
            regions = [(r["type"], *maze._vertical_bounds(r), r["footprint"]) for r in rooms]
            blocks = block_map(maze._maze_room_commands(rooms, random.Random(3)))
            self.assertTrue(solution_path(blocks, regions, markers))

        for point in ([-13, -11], [-16, -12], [-23, -13]):
            pins["0"] = point
            with self.subTest(point=point), self.assertRaises(ValueError):
                maze._design_rooms(plan, 3, "blue", False)

    def test_facing_doors_use_fewest_balanced_sections(self):
        for distance in (4, 6, 10, 16, 17, 20, 32, 33, 50):
            with self.subTest(distance=distance):
                ports = [dict(cell=(0, 0), dir="east"), dict(cell=(distance, 0), dir="west")]
                sections = maze._passage_sections(ports, set(), (-10, -10, 60, 10))
                lengths = [r["length"] for r in sections]
                self.assertEqual(len(sections), math.ceil(distance/16))
                self.assertLessEqual(max(lengths)-min(lengths), 1)
                self.assertTrue(all(3 <= n <= 15 for n in lengths))
                self.assertTrue(all(r["type"] == "corridor_type1" for r in sections))
                self.assertEqual(sections[0]["doors"][0]["cell"], (0, 0))
                self.assertEqual(sections[-1]["doors"][1]["cell"], (distance, 0))
                for a, b in zip(sections, sections[1:]):
                    self.assertEqual(a["doors"][1]["cell"], b["doors"][0]["cell"])

    def test_straight_route_respects_obstacles(self):
        ports = [dict(cell=(0, 0), dir="east"), dict(cell=(20, 0), dir="west")]
        blocked = maze._around([(10, 0)], 2)
        sections = maze._passage_sections(ports, blocked, (-10, -20, 30, 20))
        self.assertTrue(all((10, 0) not in r["footprint"] for r in sections))
        self.assertTrue(any(r["type"] == "corridor_type2" for r in sections))

    def test_long_junction_absorbs_short_straights(self):
        links = {
            (-4, 0): {"west": None, "east": (0, 0)},
            (0, 0): {"west": (-4, 0), "east": (4, 0), "south": None},
            (4, 0): {"west": (0, 0), "east": None},
        }
        junction, = maze._passage_templates(links)
        self.assertEqual((junction["type"], junction["length"]), ("corridor_type3", 11))
        self.assertEqual({d["cell"] for d in junction["doors"] if d["used"]},
                         {(-6, 0), (6, 0), (0, 2)})

    def test_connected_corridors_and_attached_pantry(self):
        kinds = set()
        for seed in range(8):
            floors = maze._design_layout(self.plan(), seed, "blue", False)
            for rooms in floors:
                graph = self.assert_connected(rooms)
                for index, room in enumerate(rooms):
                    kind = room["type"]
                    if not kind.startswith("corridor_type"):
                        continue
                    kinds.add(kind)
                    self.assertNotEqual(room["width"], 1)
                    if kind == "corridor_type5":
                        self.assertEqual(len(graph[index]), 2)
                        self.assertTrue(any(rooms[n]["type"] in (*maze.MAZE_ROOM_TYPES, *maze.MAZE_COURTYARD_TYPES)
                                            for n in graph[index]))
                    elif kind == "corridor_type4":
                        self.assertTrue(room["doors"][2]["used"])
                    else:
                        self.assertIn(room["length"], range(3, 16))
            kitchen, pantry = [r for r in floors[1] if r["type"] in ("kitchen", "pantry")]
            self.assertEqual(kitchen["doors"][1]["cell"], pantry["doors"][0]["cell"])
        self.assertEqual(kinds, {f"corridor_type{i}" for i in range(1, 6)})

    def test_generated_path_and_exact_removal(self):
        for dungeon in (False, True):
            built = maze._build_maze_variants(42, "east", None, room_plan=self.plan(), dungeon=dungeon)
            self.assertEqual(built[0], 4)
            for direction, rooms in built[1].items():
                with self.subTest(dungeon=dungeon, direction=direction):
                    markers = {door["role"]: (door["cell"][0], room["y"]+0.5, door["cell"][1])
                               for room in rooms for door in room["doors"] if door["role"]}
                    regions = [(r["type"], *maze._vertical_bounds(r), r["footprint"]) for r in rooms]
                    blocks = block_map(maze._maze_room_commands(rooms, random.Random(42)))
                    self.assertTrue(solution_path(blocks, regions, markers))

        bend = maze._room_geometry("corridor_type5", "east", (0, 0), 8, 3, turn_side="right")
        bend.update(y=0, dungeon=True)
        bodies = {}
        maze._demaze_commands(42, "east", None, built=(0, {face: [bend] for face in maze.DIR_ORDER}), bodies=bodies)
        fills = [line.replace("minecraft:air", "minecraft:stone") for line in bodies["east"] if line.startswith("fill ")]
        self.assertEqual({(x, z) for x, _, z in block_map(fills)}, bend["footprint"])

    def test_move_portals_and_preserve_minotaur_route(self):
        for vault in (False, True):
            for arena in (False, True):
                rows = [(maze.MINOTAUR_YARD, None, 1)] if arena else []
                pins = {"entrance": [-55, -23], "exit": [38, 22]}
                plan = maze.DesignedPlan([rows], [pins], [], vault)
                with self.subTest(vault=vault, arena=arena):
                    floor, = maze._design_layout(plan, 42, "red", False)
                    doors = {d["role"]: list(d["cell"]) for r in floor for d in r["doors"] if d["role"]}
                    self.assertEqual(doors, pins)
                    _, variants = maze._build_maze_variants(42, "east", None, room_plan=plan, fill_under=1)
                    for direction, rooms in variants.items():
                        markers = {d["role"]: (d["cell"][0], 0.5, d["cell"][1])
                                   for r in rooms for d in r["doors"] if d["role"]}
                        x, z = maze._rotate_cell((94, 45), maze.DIR_INDEX[direction])
                        self.assertEqual(markers["exit"], (x, 0.5, z))
                        regions = [(r["type"], *maze._vertical_bounds(r), r["footprint"]) for r in rooms]
                        blocks = block_map(maze._maze_room_commands(rooms, random.Random(42)))
                        path = solution_path(blocks, regions, markers)
                        self.assertTrue(path)
                        if arena:
                            yard = next(r for r in rooms if r["type"] == maze.MINOTAUR_YARD)
                            self.assertTrue(yard["interior"].intersection((x, z) for x, y, z in path))

    def overgrown_plan(self):
        rows = [[("bedroom", None, 1), ("warehouse", None, 1), (maze.MAZE_YARD5_FUNCTION_NAME, None, 1)],
                [(maze.MINOTAUR_YARD, None, 1)]]
        positions = [{"entrance": [-21, -13], "stairs": [8, -23], "0": [-19, -8],
                      "1": [-14, -23], "2": [-6, 13]}, {"exit": [34, -29], "0": [33, 4]}]
        facings = [{"stairs": "east", "0": "west", "1": "north"}, {"exit": "west", "0": "east"}]
        return maze.DesignedPlan(rows, positions, [], facings=facings)

    def stacked_plan(self):
        plan = self.overgrown_plan()
        plan[0][1:] = [("warehouse", (10, 10), 1), (maze.MAZE_YARD5_FUNCTION_NAME, (28, 28), 1)]
        plan.positions[0].update({"stairs": (86, 8), "1": (-14, -25), "2": (-7, 12)})
        plan.positions[1]["exit"] = (29, -25)
        plan.room_seeds[0]["2"] = 5706294832557267491
        return plan

    def test_other_floor_and_blocked_treasury_flash(self):
        plan = self.stacked_plan()
        _, view, read, _ = self.editor(plan, "3")
        import cairo
        from gi.repository import GLib

        key = (0, "2")
        view.select(key)
        view.top_view()
        view.pivot = 0, 0, 0
        view.scale = lambda *_: 4
        area = Mock()
        area.get_allocated_width.return_value = area.get_allocated_height.return_value = 500

        def render():
            surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 500, 500)
            with patch.object(MazeView, "draw_labels"):
                view.draw(area, cairo.Context(surface))
            def pixel(x, z):
                import sys
                offset = 4*((250+4*z)*500 + 250+4*x)
                return int.from_bytes(surface.get_data()[offset:offset+4], sys.byteorder)
            return pixel

        self.assertNotIn((1, "0"), view.footprints)
        normal = render()
        self.assertEqual(normal(-7, 12) >> 24, 255)
        self.assertEqual(normal(33, 13) >> 24, 255)  # The current corridor stays clear.
        self.assertTrue(0 < normal(33, 4) >> 24 < 64)
        with patch.object(GLib, "timeout_add", return_value=123) as timer:
            view.move(key, (24, -23))  # The treasury still needs its own shaft.
            delay, expire = timer.call_args.args
            self.assertEqual(delay, 1000)
            self.assertEqual({(bottom, top) for bottom, top, _ in view.conflict},
                             {(maze.FLOOR_HEIGHT-3, maze.FLOOR_HEIGHT+8)})
            flash = render()
            for point in ((14, -18), (21, -25)):
                color = flash(*point)
                self.assertGreater((color >> 16) & 255, color & 255)
            self.assertEqual(flash(-7, 12), normal(-7, 12))
            self.assertFalse(expire())
        self.assertEqual(render()(21, -25), normal(21, -25))
        self.assertEqual(read().positions, plan.positions)

        view.move(key, (-14, -25))  # Same-floor collision with the warehouse.
        self.assertTrue(view.conflict)
        view.select((1, "0"))
        self.assertFalse(view.conflict)
        self.assertIsNone(view.conflict_timer)
        self.assertNotIn(key, view.footprints)
        view.pivot = 0, 0, 0
        self.assertTrue(0 < render()(-7, 12) >> 24 < 64)

    def test_move_courtyard_under_corridor_then_under_entire_maze(self):
        from preview.lighting import OUTDOORS
        _, view, read, _ = self.editor(self.stacked_plan(), "3")
        key = 0, "2"
        view.select(key)

        def levels():
            section = view.floors[0][32]
            start, end = section.ranges[maze.MAZE_YARD5_FUNCTION_NAME]
            return set(section.levels[start:end])

        self.assertEqual(levels(), {OUTDOORS})
        for point in ((-6, 12), (13, 12), (33, 4)):
            view.move(key, point)
            self.assertEqual(view.anchors[key], point)
            self.assertFalse(view.conflict or view.solution_warning)
            if point == (13, 12):
                self.assertIn(OUTDOORS, levels())
                self.assertLess(min(levels()), OUTDOORS)
        self.assertNotIn(OUTDOORS, levels())
        self.assertEqual(read().positions[0]["2"], (33, 4))

    def test_overlapping_manual_yards_preserve_upper_floor_and_route(self):
        plan = self.stacked_plan()
        plan.positions[0]["2"] = (33, 4)
        _, variants = maze._build_maze_variants(3, "east", None, room_plan=plan, fill_under=1)
        for face, rooms in variants.items():
            with self.subTest(face=face):
                yard = next(r for r in rooms if r["type"] == maze.MAZE_YARD5_FUNCTION_NAME)
                arena = next(r for r in rooms if r["type"] == maze.MINOTAUR_YARD)
                self.assertTrue(yard["footprint"] <= arena["footprint"])
                blocks = block_map(maze._maze_variant_commands(rooms, 3, face, 4, fill_under=1))
                self.assertTrue(all((x, 5, z) in blocks and (x, 6, z) in blocks for x, z in yard["footprint"]))
                markers = {d["role"]: (d["cell"][0], r["y"]+0.5, d["cell"][1])
                           for r in rooms for d in r["doors"] if d["role"]}
                regions = [(r["type"], *maze._vertical_bounds(r), r["footprint"]) for r in rooms]
                self.assertTrue(solution_path(blocks, regions, markers))

    def test_partial_cover_clears_only_up_to_nearest_floor(self):
        for face in maze.DIR_ORDER:
            yard = maze._room_geometry(maze.COURTYARD5_FUNCTION_NAME, face, (0, 0), 15, 15,
                                       maze.COURTYARD_EXITS)
            upper = {cell for cell in yard["interior"] if cell[0] % 3 == 0}
            higher = {cell for cell in yard["interior"] if cell[0] % 3 == 1}
            maze._courtyard_clearance([[yard], [dict(type="bedroom", footprint=upper)],
                                       [dict(type="bedroom", footprint=higher)]])
            lines = ["fill ~-20 ~5 ~-20 ~20 ~13 ~20 minecraft:stone"]
            lines.extend(maze._room_build_commands(yard, random.Random(3)))
            blocks = block_map(lines)
            for x, z in yard["interior"]:
                first = 5 if (x, z) in upper else 12 if (x, z) in higher else 14
                self.assertEqual([y for y in range(5, 14) if (x, y, z) in blocks], list(range(first, 14)))

    def test_other_floors_are_plain_shells_at_their_actual_heights(self):
        from preview.maze_preview import PLAIN

        for structure, step in (("castle", maze.FLOOR_HEIGHT), ("dungeon", -maze.FLOOR_HEIGHT),
                                ("dark_fortress", -maze.FLOOR_HEIGHT)):
            tree, view, _, _ = self.editor(self.overgrown_plan(), "3", structure=structure)
            with self.subTest(structure=structure):
                blocks = {(x, y, z) for x, y, z, *_ in view.other_floors}
                self.assertEqual({b[-1] for b in view.other_floors}, {PLAIN})
                self.assertIn((33, step-2, 4), blocks)  # Subfloor and walkable floor.
                self.assertIn((33, step-1, 4), blocks)
                self.assertNotIn((33, step, 4), blocks)
                self.assertNotIn((33, step+1, 4), blocks)  # No maze or furniture.
                self.assertIn((13, step+4, 4), blocks)
                self.assertNotIn((13, step+5, 4), blocks)
                self.assertNotIn((13, step, 5), blocks)
                self.assertNotIn((13, step+1, 5), blocks)  # West door.
                # The landing shares a wall with the corridor but must not duplicate the shaft.
                self.assertNotIn((8, -23), {(x, z) for x, y, z in blocks})
                view.set_inside(True)
                view.highlight(["warehouse"])
                self.assertIs(next(view.render_layers())[1], view.other_floors)
                tree.set_cursor((1,))
                self.assertIn((-6, -step-1, 13), {b[:3] for b in view.other_floors})

    def test_overgrown_before_stairs_in_both_directions(self):
        plan = self.overgrown_plan()
        _, view, read, button = self.editor(plan, "3")
        view.select((0, "2"))
        west, north = (-18, 0, 14), (-6, 0, -1)
        for start, end in ((west, north), (north, west)):
            self.assertEqual(read().positions, plan.positions)
            self.assertEqual(view.anchors[0, "2"], (-6, 13))
            self.assertFalse(view.solution_warning)
            self.assertEqual(len(view.solution_chests), 1)
            self.assertLess(view.solution.index(start), view.solution.index(end))
            for (x, _, z), role in ((start, "entrance"), (end, "exit")):
                self.assertEqual(view.selected_passages()[x, 0.5, z][-1], role)
            if start == west:
                button(maze.tr("Поменять вход и выход", "Swap entrance and exit")).clicked()
        with TemporaryDirectory() as folder:
            path = Path(folder) / "plans.json"
            maze.save_room_plans(path, {"A": maze.SavedRoomPlan(read())}, "A")
            saved = maze.load_room_plans(path)[0]["A"].floors
        self.assertEqual(saved.passages, [{"2": [1, 0]}, {}])
        for plan in (plan, saved):
            _, variants = maze._build_maze_variants(3, "east", None, room_plan=plan, roof_exit=True)
            rooms = variants["east"]
            self.assertFalse(maze.distribute_trapdoors(rooms))
            markers = {d["role"]: (d["cell"][0], r["y"]+0.5, d["cell"][1])
                       for r in rooms for d in r["doors"] if d["role"]}
            regions = [(r["type"], *maze._vertical_bounds(r), r["footprint"]) for r in rooms]
            blocks = block_map(maze._maze_room_commands(rooms, random.Random(3)))
            self.assertTrue(solution_path(blocks, regions, markers))
            yard = next(r for r in rooms if r["type"] == maze.MAZE_YARD5_FUNCTION_NAME)
            # Blocking either doorway must cut the route to the second floor.
            for door in yard["doors"]:
                x, z = door["cell"]
                self.assertFalse(solution_path(blocks | {(x, 0, z): "stone", (x, 1, z): "stone"}, regions, markers))

    def test_editor_routes_to_trapdoor_on_previous_floor(self):
        plan = maze.DesignedPlan([[("warehouse", None, 1)], [(maze.MAZE_YARD5_FUNCTION_NAME, None, 1)]],
                                 [{}, {}], [])
        for structure in ("castle", "dungeon"):
            tree, view, _, _ = self.editor(plan, "3", structure=structure)
            self.assertTrue(view.solution)
            self.assertEqual(len(view.solution_chests), 1)
            tree.set_cursor((1,))
            self.assertTrue(view.solution)
            self.assertFalse(view.solution_warning or view.solution_chests)
            self.assertTrue(any((x, z) in view.footprints[1, "0"] for x, y, z in view.solution))

    def test_multiple_mazes_separate_all_staircases(self):
        rows = [[], [(kind, None, 1) for kind in maze.HEDGE_MAZES], []]
        plan = maze.DesignedPlan(rows, [{}, {}, {}], [], stair_keys=[["stairs", "stairs:2"]]*2)
        floor = maze._design_layout(plan, 3, "blue", True)[1]
        graph = self.assert_connected(floor)
        stairs = [(i, r["design_key"][0]) for i, r in enumerate(floor) if r["type"] == maze.STAIRCASE_FUNCTION_NAME]
        for yard, room in enumerate(floor):
            if room["type"] not in maze.HEDGE_MAZES:
                continue
            queue = [i for i, owner in stairs if owner == 0]
            seen = {yard, *queue}
            for node in queue:
                queue.extend(graph[node] - seen)
                seen.update(graph[node])
            self.assertFalse(any(i in seen for i, owner in stairs if owner == 1))

    def test_reversed_arena_moves_button_and_lock(self):
        for pinned in (False, True):
            plan = self.overgrown_plan()
            if not pinned:
                del plan.positions[1]["exit"]
            plan.passages[1]["0"] = [1, 0]
            rooms, _ = maze._plan_maze_for_build(3, "east", None, room_plan=plan, dungeon=True)
            arena = next(r for r in rooms if r["type"] == maze.MINOTAUR_YARD)
            blocks = block_map(maze._maze_room_commands(rooms, random.Random(3)))
            outlet, entry = arena["doors"]
            x, z = maze._advance(entry["cell"], entry["dir"], 1)
            self.assertEqual(blocks[x, arena["y"]+2, z], "stone_button")
            x, z = outlet["cell"]
            self.assertEqual(blocks[x, arena["y"]+2, z], maze.TREASURY_LOCK.removeprefix("minecraft:"))
            self.assertEqual([p[-1] for p in maze._preview_passages(rooms)[maze.MINOTAUR_YARD]], ["exit", "entrance"])

    def test_route_around_other_door_approaches(self):
        plan = maze.DesignedPlan([[], []], [{"entrance": [-10, 24]}, {"exit": [38, -20]}])
        for seed in (2, 34):
            _, last = maze._design_layout(plan, seed, "red", True)
            graph = self.assert_connected(last)
            arena = next(i for i, r in enumerate(last) if r["type"] == maze.MINOTAUR_YARD)
            stairs = next(i for i, r in enumerate(last) if r["type"] == maze.STAIRCASE_FUNCTION_NAME)
            vault = next(i for i, r in enumerate(last) if r["type"] == "treasury")
            seen = {arena, stairs}
            queue = [stairs]
            for node in queue:
                queue.extend(graph[node] - seen)
                seen.update(graph[node])
            self.assertNotIn(vault, seen)

    def test_yard_selection_survives_save_and_generation(self):
        for keys in ([], ["yard:courtyard_type1"]):
            with self.subTest(keys=keys), TemporaryDirectory() as folder:
                plan = maze.DesignedPlan([[], []], [{}, {}], keys)
                path = Path(folder) / "plans.json"
                maze.save_room_plans(path, {"A": maze.SavedRoomPlan(plan)}, "A")
                plans, name = maze.load_room_plans(path)
                payload = json.loads(json.dumps(maze._plan_payload(plans[name].floors)))
                worker = maze.DesignedPlan(**payload)
                self.assertEqual(worker.auto_yards, keys)
                for dungeon in (False, True):
                    rooms, _ = maze._plan_maze_for_build(42, "east", None, room_plan=worker, dungeon=dungeon)
                    yards = [r["type"] for r in rooms if r["type"] in maze.MAZE_COURTYARD_TYPES]
                    self.assertEqual(yards, [key.removeprefix("yard:") for key in keys])
                    self.assertEqual(sum(r["type"] == "treasury" for r in rooms), 1)

    def test_exit_without_treasury(self):
        for rows in ([[]], [[("warehouse", None, 1)], []],
                     [[("warehouse", None, 1)], [(maze.MINOTAUR_YARD, None, 1)]]):
            plan = maze.DesignedPlan(rows, [{} for _ in rows], [], treasury=False)
            for dungeon in (False, True):
                with self.subTest(rows=rows, dungeon=dungeon):
                    rooms, _ = maze._plan_maze_for_build(42, "east", None, room_plan=plan, dungeon=dungeon)
                    self.assertFalse(any(r["type"] == "treasury" for r in rooms))
                    markers = {door["role"]: (door["cell"][0], room["y"]+0.5, door["cell"][1])
                               for room in rooms for door in room["doors"] if door["role"]}
                    self.assertEqual(set(markers), {"entrance", "exit"})
                    regions = [(r["type"], *maze._vertical_bounds(r), r["footprint"]) for r in rooms]
                    lines = maze._maze_room_commands(rooms, random.Random(42))
                    self.assertTrue(solution_path(block_map(lines), regions, markers))
                    self.assertNotIn("minecraft:lever", "\n".join(lines))
                    self.assertNotIn("маяк", "\n".join(maze._labyrinth_book(rooms, {})["pages"]))

    def test_remove_treasury_from_saved_plan(self):
        plan = maze.DesignedPlan([[]], [{}], [], treasury=False)
        with TemporaryDirectory() as folder:
            path = Path(folder) / "plans.json"
            maze.save_room_plans(path, {"A": maze.SavedRoomPlan(plan)}, "A")
            plans, name = maze.load_room_plans(path)
            payload = json.loads(json.dumps(maze._plan_payload(plans[name].floors)))
            worker = maze.DesignedPlan(**payload)
            self.assertFalse(worker.treasury)
            del payload["treasury"]
            self.assertTrue(maze.DesignedPlan(**payload).treasury)
            stats = {}
            maze.write_datapack(Path(folder), 42, stats=stats, room_plan=worker, structure="dungeon")
            self.assertEqual(stats["maze"]["treasury_count"], 0)
            tick = Path(folder) / "data/minecraft/tags/function/tick.json"
            self.assertNotIn("minotaurus:treasury_shutter", json.loads(tick.read_text())["values"])
            build = Path(folder) / "data/minotaurus/function/maze_east.mcfunction"
            self.assertNotIn("minecraft:beacon", build.read_text())

    def editor(self, plan, seed_text="42", preview_settings=None, structure="castle"):
        try:
            import gi
            gi.require_version("Gtk", "3.0")
            from gi.repository import Gtk
        except (ImportError, ValueError):
            self.skipTest("GTK 3 unavailable")
        if not Gtk.init_check()[0]:
            self.skipTest("Display unavailable")

        def children(widget):
            yield widget
            if isinstance(widget, Gtk.Container):
                for child in widget.get_children():
                    yield from children(child)

        dialog = Gtk.OffscreenWindow()
        self.addCleanup(dialog.destroy)
        title, seed = Gtk.Entry(text="A"), Gtk.Entry(text=seed_text)
        controls, selectors = maze._appearance_controls(Gtk, None, seed, "Seed", title=title)
        selectors["structure"].set_active_id(structure)
        with patch("preview.floor_view.FloorView", wraps=FloorView) as factory:
            views = []
            def capture(*args):
                views.append(FloorView(*args))
                return views[-1]
            factory.side_effect = capture
            pane, read, reset = maze._plan_columns(Gtk, dialog, plan, title, seed, selectors, Mock(), preview_settings)
        self.fields = SimpleNamespace(dialog=dialog, title=title, seed=seed, selectors=selectors, reset=reset)
        self.addCleanup(controls.destroy)
        self.addCleanup(pane.destroy)
        view, = views
        tree = next(w for w in children(pane) if isinstance(w, Gtk.TreeView))

        def button(label):
            return next(w for w in children(pane) if isinstance(w, Gtk.Button)
                        and label in (w.get_tooltip_text(), w.get_label(), w.get_accessible().get_name()))
        return tree, view, read, button

    def test_undo_redo_floor_and_placement_with_branching(self):
        tree, view, read, button = self.editor(maze.DesignedPlan([[]], [{}], [], False))
        undo = button(maze.tr("Отменить действие", "Undo"))
        redo = button(maze.tr("Повторить действие", "Redo"))
        self.assertFalse(undo.get_sensitive())
        self.assertFalse(redo.get_sensitive())
        button(maze.tr("Добавить этаж", "Add floor")).clicked()
        key = 0, "stairs"
        view.select(key)
        view.move(key, (-24, 17))
        view.pivot = 3, 0, 7
        undo.clicked()
        self.assertEqual(view.pivot, (3, 0, 7))
        self.assertEqual(read().positions, [{}, {}])
        undo.clicked()
        self.assertEqual(len(read()), 1)
        self.assertFalse(undo.get_sensitive())
        redo.clicked()
        self.assertEqual(read().stair_keys, [["stairs"]])
        self.assertEqual(view.active, key)
        view.move(key, (1000, 0))
        self.assertTrue(redo.get_sensitive())
        redo.clicked()
        self.assertEqual(view.anchors[key], (-24, 17))
        self.show_tree(tree)
        self.click_position(tree, key, False)
        self.assertEqual(read().saved_positions[0]["stairs"], ((-24, 17), None))
        undo.clicked()
        self.assertEqual(read().saved_positions, [{}, {}])
        self.assertEqual(read().positions[0]["stairs"], (-24, 17))
        tree.set_cursor((0,))
        self.assertTrue(redo.get_sensitive())
        button(maze.tr("Добавить лестницу", "Add stairs")).clicked()
        self.assertFalse(redo.get_sensitive())
        self.assertEqual(read().stair_keys, [["stairs", "stairs:2"]])

    def test_undo_redo_incomplete_plan(self):
        plan = maze.DesignedPlan([[("kitchen", None, 1), ("pantry", None, 1)]], [{}], [], False)
        _, view, read, button = self.editor(plan)
        view.select((0, "0"))
        button(maze.tr("Удалить", "Delete")).clicked()
        with self.assertRaises(ValueError):
            read()
        button(maze.tr("Отменить действие", "Undo")).clicked()
        self.assertEqual(read(), plan)
        self.assertEqual(view.active, (0, "0"))
        self.assertIn(view.active, view.anchors)
        button(maze.tr("Повторить действие", "Redo")).clicked()
        with self.assertRaises(ValueError):
            read()

    def test_history_shortcuts_typing_appearance_and_cancel(self):
        plan = self.plan()
        _, _, read, button = self.editor(plan)
        from gi.repository import Gdk
        fields = self.fields
        appearance = maze._appearance_values(fields.selectors)

        def press(key, shift=False):
            event = Gdk.Event.new(Gdk.EventType.KEY_PRESS)
            event.keyval = key
            event.state = Gdk.ModifierType.CONTROL_MASK
            if shift:
                event.state |= Gdk.ModifierType.SHIFT_MASK
            self.assertTrue(fields.dialog.emit("key-press-event", event))

        fields.title.set_text("AB")
        fields.title.set_text("ABC")
        fields.seed.set_text("-")
        fields.selectors["structure"].set_active_id("dungeon")
        press(Gdk.KEY_z)
        self.assertEqual(maze._appearance_values(fields.selectors), appearance)
        self.assertEqual(fields.seed.get_text(), "-")
        press(Gdk.KEY_Cyrillic_ya)
        self.assertEqual(fields.seed.get_text(), "42")
        press(Gdk.KEY_z)
        self.assertEqual(fields.title.get_text(), "A")
        press(Gdk.KEY_Z, shift=True)
        self.assertEqual(fields.title.get_text(), "ABC")
        press(Gdk.KEY_y)
        self.assertEqual(fields.seed.get_text(), "-")
        fields.reset(plan, "Saved", "17", appearance)
        self.assertEqual(fields.title.get_text(), "Saved")
        self.assertEqual(fields.seed.get_text(), "17")
        self.assertEqual(read().positions, plan.positions)
        self.assertFalse(button(maze.tr("Отменить действие", "Undo")).get_sensitive())
        self.assertFalse(button(maze.tr("Повторить действие", "Redo")).get_sensitive())

    def test_stair_height_and_opening_follow_current_floor(self):
        for structure, lower in (("castle", 0), ("dungeon", 1)):
            plan = maze.DesignedPlan([[], []], [{}, {}], [], False)
            tree, view, _, _ = self.editor(plan, structure=structure)
            for level in (0, 1, 0):
                with self.subTest(structure=structure, level=level):
                    tree.set_cursor((level,))
                    view.select((level, "back" if level else "stairs"))
                    heights = [b[1] for b in view.exterior[1][maze.STAIRCASE_FUNCTION_NAME]]
                    base = 0 if level == lower else -maze.FLOOR_HEIGHT
                    self.assertEqual((min(heights), max(heights)), (base-2, base+maze.STAIRCASE_TOP))
                    role = "exit" if level else "entrance"
                    (point, direction), = view.selected_passages().items()
                    self.assertEqual(direction[-1], role)
                    self.assertEqual(point[1], 0.5)
                    self.assertEqual(view.markers["stair_" + role], point)
                    cr = Mock()
                    cr.text_extents.return_value = (0, 0, 120, 14, 120, 0)
                    view.draw_marker(cr, "stair_" + role, 250, 150, 500, 300)
                    label = maze.tr("Выход на {0}-й этаж", "Exit to floor {0}").format(2 if level == 0 else 1)
                    cr.show_text.assert_called_once_with(label)
                    self.assertIn((0, "stairs"), view.marker_hits)
                    self.assertTrue(view.solution)
                    self.assertTrue(all(y == 0 for x, y, z in view.solution))

    def test_middle_floor_route_runs_from_stair_exit_to_stair_entrance(self):
        plan = maze.DesignedPlan([[], [], []], [{}, {}, {}], [], False)
        tree, view, _, _ = self.editor(plan)
        tree.set_cursor((1,))
        self.assertEqual(view.marker_keys, {"stair_exit": (0, "stairs"), "stair_entrance": (1, "stairs")})
        self.assertTrue(view.solution)
        for role, step in (("stair_exit", view.solution[0]), ("stair_entrance", view.solution[-1])):
            x, _, z = view.markers[role]
            self.assertEqual(math.dist((x, 0, z), step), 0.5)

    def test_add_and_remove_stairs_from_either_floor(self):
        tree, view, read, button = self.editor(maze.DesignedPlan([[], []], [{}, {}], [], False))
        add = button(maze.tr("Добавить лестницу", "Add stairs"))
        remove = button(maze.tr("Удалить", "Delete"))
        self.assertTrue(add.get_sensitive())
        add.clicked()
        key = 0, "stairs:2"
        self.assertEqual(view.active, key)
        self.assertEqual(view.marker_keys["stair_entrance:2"], key)
        view.move(key, (-24, 17))
        view.select((1, "back:2"))
        self.assertFalse(add.get_sensitive())
        self.assertEqual(view.marker_keys["stair_exit:2"], key)
        self.assertEqual(view.anchors[key], (-24, 17))
        button(maze.tr("Повернуть вправо на 90°", "Rotate right 90°")).clicked()
        self.assertIn("stairs:2", read().facings[0])
        remove.clicked()
        self.assertEqual(view.active, (0, "stairs"))
        self.assertFalse(remove.get_sensitive())
        self.assertEqual(read().stair_keys, [["stairs"]])
        self.assertEqual(read().positions, [{}, {}])
        self.assertEqual(read().facings, [{}, {}])
        tree.set_cursor((0,))
        add.clicked()
        view.select((0, "stairs"))
        remove.clicked()
        self.assertEqual(read().stair_keys, [["stairs:2"]])
        self.assertEqual(view.marker_keys["stair_entrance"], key)
        tree.set_cursor((1,))
        remove.clicked()
        self.assertEqual(read().stair_keys, [])
        self.assertFalse(add.get_sensitive())

    def test_drag_bedroom_snaps_to_junction_before_release(self):
        pins = {"entrance": [-21, -13], "exit": [15, -13], "0": [-13, -1]}
        plan = maze.DesignedPlan([[("bedroom", None, 1)]], [pins], [], treasury=False)
        _, view, read, _ = self.editor(plan, "3")
        area = view.area
        view.scale = lambda *_: 10
        w, h = area.get_allocated_width(), area.get_allocated_height()
        project = view.plane_projection(w, h, 10)
        event = SimpleNamespace(button=1, type=None)
        event.x, event.y = project(-13, -1)
        view.press(area, event)
        key = 0, "0"
        original = view.passages

        def drag(x, z):
            event.x, event.y = project(x, z)
            view.drag(area, event)

        for z in (-6, -7, -8, -9):
            drag(-13, z)
            self.assertEqual(view.offset, (0, -8))
            self.assertIn((-13, 0.5, -11), view.selected_passages())
            self.assertEqual(len(view.passages["corridor_type1"]), len(original["corridor_type1"])-2)
            self.assertEqual(tuple(read().positions[0]["0"]), (-13, -1))
        drag(-13, -5)
        self.assertEqual(view.offset, (0, -4))
        self.assertIs(view.passages, original)
        drag(-11, -8)
        self.assertEqual(view.offset, (2, -7))
        drag(-12, -8)
        self.assertEqual(view.offset, (0, -8))
        view.release(area, event)
        self.assertEqual(tuple(read().positions[0]["0"]), (-13, -9))
        self.assertEqual(view.anchors[key], (-13, -9))
        self.assertIsNone(view.joined)
        self.assertIn((-13, 0.5, -11), view.selected_passages())

    def passage_checks(self, tree):
        from gi.repository import Gtk
        details = tree.get_parent().get_parent().get_children()[-1]
        grid = next(row for row in details.get_children() if isinstance(row, Gtk.Grid))
        return [child for child in grid.get_children() if isinstance(child, Gtk.CheckButton)]

    def test_enable_second_living_room_door_and_keep_selection_after_delete(self):
        rows = [("bedroom", None, 1), ("living_room", None, 1)]
        tree, view, read, button = self.editor(maze.DesignedPlan([rows], [{}], []))
        view.select((0, "0"))
        only, = self.passage_checks(tree)
        self.assertTrue(only.get_active())
        self.assertFalse(only.get_sensitive())
        view.select((0, "1"))
        next(c for c in self.passage_checks(tree) if not c.get_active()).clicked()
        self.assertEqual(len(view.selected_passages()), 2)
        self.assertEqual(read().passages, [{"1": [0, 1]}])
        first = next(c for c in self.passage_checks(tree) if c.get_parent().child_get_property(c, "left-attach") == 1)
        first.clicked()
        self.assertEqual(read().passages, [{"1": [1]}])
        view.select((0, "0"))
        button(maze.tr("Удалить", "Delete")).clicked()
        self.assertEqual(read().passages, [{"0": [1]}])
        self.assertEqual(len(view.selected_passages()), 1)

    def click_passage(self, view, index):
        area = SimpleNamespace(get_allocated_width=lambda: 1000, get_allocated_height=lambda: 800)
        project = view.plane_projection(1000, 800, view.scale(1000, 800))
        (x, y, z), ((dx, dz, _), _) = list(view.passage_controls.items())[index]
        u, v = project(x+dx/2, z+dz/2, y-0.5)
        event = SimpleNamespace(button=1, type=None, x=u, y=v)
        self.assertTrue(view.press(area, event))
        view.release(area, event)
        self.assertIsNone(view.dragging)

    def test_training_room_four_passages(self):
        rows = [(maze.TRAINING_HALL, None, 1)]
        _, view, read, _ = self.editor(maze.DesignedPlan([rows], [{}], []))
        view.select((0, "0"))
        self.assertEqual(set(view.selected_passages().values()),
                         {(*direction, None) for direction in maze.DIR_VECTORS.values()})
        self.click_passage(view, 3)
        self.click_passage(view, 2)
        self.assertEqual(read().passages, [{"0": [0, 1]}])
        self.assertEqual({v[-1] for v in view.selected_passages().values()}, {"entrance", "exit"})

    def test_reopen_living_room_door_by_icon(self):
        rows = [("living_room", None, 1)]
        _, view, read, _ = self.editor(maze.DesignedPlan([rows], [{}], [], passages=[{"0": [1]}]))
        view.select((0, "0"))
        self.click_passage(view, 0)
        self.assertEqual(read().passages, [{"0": [1, 0]}])
        self.click_passage(view, 1)
        self.assertEqual(read().passages, [{"0": [0]}])
        self.click_passage(view, 1)
        self.assertEqual(read().passages, [{"0": [0, 1]}])

    def test_click_passage_icons(self):
        name = "yard:courtyard_type3"
        _, view, read, _ = self.editor(maze.DesignedPlan([[]], [{}], [name]))
        view.select((0, name))
        for index, expected in (
            (0, ["closed", None, None, None]),
            (1, ["closed", "closed", "entrance", "exit"]),
            (2, ["closed", "closed", "closed", "entrance"]),
            (3, ["closed", "closed", "closed", "entrance"]),
            (0, ["exit", "closed", "closed", "entrance"]),
            (2, [None, "closed", None, None]),
            (1, [None, None, None, None]),
        ):
            self.click_passage(view, index)
            visible = view.visible_passages()
            self.assertEqual([visible[p][-1] for p in view.passage_controls], expected)
            if expected[0] == "exit":
                self.assertEqual(read().passages[0][name], [3, 0])

    def test_toggle_automatic_yard_passages_and_rotate(self):
        name = "yard:courtyard_type3"
        tree, view, read, button = self.editor(maze.DesignedPlan([[]], [{}], [name]))

        def checks():
            return self.passage_checks(tree)

        view.select((0, name))
        self.assertEqual(len(checks()), 4)
        for n in (3, 2, 1):
            next(c for c in checks() if c.get_active()).clicked()
            self.assertEqual(len(view.selected_passages()), n)
        self.assertFalse(next(c for c in checks() if c.get_active()).get_sensitive())
        saved = read().passages
        self.assertEqual(len(saved[0][name]), 1)
        (dx, dz, role), = view.selected_passages().values()
        self.assertEqual(role, "entrance")
        button(maze.tr("Повернуть вправо на 90°", "Rotate right 90°")).clicked()
        self.assertEqual(read().passages, saved)
        self.assertEqual(list(view.selected_passages().values()), [(-dz, dx, "entrance")])
        next(c for c in checks() if not c.get_active()).clicked()
        self.assertEqual(len(view.selected_passages()), 2)
        self.assertTrue(all(c.get_sensitive() for c in checks()))
        button(maze.tr("Удалить", "Delete")).clicked()
        self.assertEqual(read().passages, [{}])

    def test_passages_for_selected_room_and_drag(self):
        _, view, _, _ = self.editor(self.plan())
        self.assertFalse(view.selected_passages())
        view.select((0, "0"))
        (point, normal), = view.selected_passages().items()
        self.assertEqual(normal[-1], "entrance")
        x, y, z = point
        view.highlight(["library"])
        self.assertEqual(len(view.selected_passages()), 2)
        view.offset = 8, -9
        self.assertNotIn(point, view.selected_passages())
        self.assertEqual(view.selected_passages()[x+8, y, z-9], normal)
        view.highlight([])
        view.offset = 0, 0
        view.select((0, "stairs"))
        (centre, direction), = view.selected_passages().items()
        self.assertEqual(direction[-1], "entrance")
        self.assertTrue(any(v % 1 == 0.5 for v in (centre[0], centre[2])))
        view.select((1, "back"))
        self.assertEqual(view.selected_passages()[centre][-1], "exit")

    def test_only_open_door_is_an_entrance(self):
        room = maze._room_geometry("corridor_type4", "east", (0, 0), 6, door_side="right")
        room["doors"][2]["used"] = True
        vault = maze._room_geometry("treasury", "north", (0, 0))
        vault["doors"][0]["role"] = "exit"
        passages = maze._preview_passages([room, vault])
        self.assertEqual(passages["corridor_type4"], [(0, (4.5, 0.5, 3), (0, 1), "entrance")])
        self.assertEqual(passages["treasury"], [(0, (0, 0.5, -1), (0, 1), "entrance")])
        self.assertEqual(vault["doors"][0]["role"], "exit")

    def test_open_passages_and_floor_filter(self):
        room = maze._room_geometry("corridor_type2", "east", (0, 0), 3)
        room["doors"][0]["role"] = "entrance"
        room["doors"][1]["role"] = "exit"
        room["doors"][2]["used"] = True
        upper = dict(room, y=7, floor_y=7)
        view = MazeView.__new__(MazeView)
        view.passages = json.loads(json.dumps(maze._preview_passages([room, upper])))
        view.highlighted = ("corridor_type2",)
        self.assertEqual(len(view.selected_passages()), 6)
        view.floor_y = 0
        self.assertEqual(view.selected_passages(), {
            (1, 0.5, 0): (-1, 0, "entrance"),
            (5, 0.5, 0): (1, 0, "exit"),
            (3, 0.5, -2): (0, -1, None),
        })

    def test_terminal_corridors(self):
        for portal in ("entrance", "exit"):
            for index in (0, 1):
                room = maze._room_geometry("corridor_type1", "south", (0, 0), 5)
                room["doors"][index]["role"] = portal
                room["doors"][1-index]["used"] = True
                doors = maze._preview_passages([room])["corridor_type1"]
                self.assertEqual(doors[index][-1], portal)
                self.assertEqual(doors[1-index][-1], "exit" if portal == "entrance" else "entrance")
                self.assertIsNone(room["doors"][1-index]["role"])
        corridor = maze._room_geometry("corridor_type1", "east", (0, 0), 5)
        vault = maze._room_geometry("treasury", "east", (6, 0))
        for door in corridor["doors"] + vault["doors"]:
            door["used"] = True
        passages = maze._preview_passages([corridor, vault])
        self.assertEqual([p[-1] for p in passages["corridor_type1"]], ["entrance", "exit"])
        self.assertEqual(passages["treasury"][0][-1], "entrance")

    def test_passage_shapes_follow_outline_plane(self):
        view = MazeView.__new__(MazeView)
        view.pivot = 0, 2, 0
        view.yaw = math.pi/2
        cr = Mock()
        for pitch in (math.pi/6, -math.pi/6, 0):
            view.pitch = pitch
            project = view.plane_projection(200, 200, 10)
            # The east wall of cell (2, 0) is at x=2.5 in the y=0 outline.
            u, v = project(2.5, 0)
            for role, sign in (("entrance", -1), ("exit", 1), (None, 0)):
                cr.reset_mock()
                MazeView.draw_passage(cr, project, (2, 0.5, 0), (1, 0, role), 1)
                tip = cr.move_to.call_args.args
                if role:
                    self.assertAlmostEqual(tip[0], u)
                    self.assertAlmostEqual(tip[1], v + sign*13*math.sin(pitch))
                    self.assertEqual(cr.line_to.call_count, 2)
                else:
                    self.assertAlmostEqual(tip[0], u+10)
                    self.assertAlmostEqual(tip[1], v)
                    self.assertEqual(cr.line_to.call_count, 3)
                    self.assertAlmostEqual(cr.line_to.call_args_list[0].args[1], v+10*math.sin(pitch))

    def test_select_next_after_delete(self):
        plan = maze.DesignedPlan([[("bedroom", None, 1), ("kitchen", None, 1), ("forge", None, 1)]],
                                 [{}], ["yard:courtyard_type1", "yard:courtyard_type2"])
        tree, view, read, button = self.editor(plan)
        remove = button(maze.tr("Удалить", "Delete"))
        view.select((0, "1"))
        remove.clicked()
        self.assertEqual(view.active, (0, "1"))
        self.assertEqual(read()[0][1][0], "forge")
        remove.clicked()
        self.assertEqual(view.active, (0, "yard:courtyard_type1"))
        remove.clicked()
        self.assertEqual(view.active, (0, "yard:courtyard_type2"))
        remove.clicked()
        self.assertEqual(view.active, (0, "0"))

    def test_delete_automatic_yards_and_restore(self):
        key = "yard:courtyard_type1"
        other = "yard:courtyard_type2"
        plan = maze.DesignedPlan([[]], [{key: [23, 18]}], [key, other])
        tree, view, read, button = self.editor(plan)
        remove = button(maze.tr("Удалить", "Delete"))
        for item, remaining in ((key, [other]), (other, [])):
            view.select((0, item))
            self.assertTrue(remove.get_sensitive())
            remove.clicked()
            self.assertEqual(read().auto_yards, remaining)
            self.assertEqual(read().positions, [{}])
            self.assertNotIn((0, item), view.anchors)
        self.assertFalse(remove.get_sensitive())
        button(maze.tr("Вернуть автоматические дворы", "Restore automatic courtyards")).clicked()
        self.assertIsNone(read().auto_yards)
        self.assertIn((0, key), view.anchors)
        view.select((0, key))
        remove.clicked()
        self.assertNotIn((0, key), view.anchors)
        self.assertIn((0, other), view.anchors)
        self.assertEqual(len(read().auto_yards), len(maze.MAZE_COURTYARD_TYPES)-1)

    def test_delete_last_manual_courtyard(self):
        tree, view, read, button = self.editor(self.plan())
        view.select((0, "2"))
        button(maze.tr("Удалить", "Delete")).clicked()
        self.assertEqual(read().auto_yards, [])
        self.assertFalse(any(key.startswith("yard:") for _, key in view.anchors))
        self.assertEqual(len(read()[0]), 2)

    def test_delete_and_restore_treasury(self):
        plan = maze.DesignedPlan([[(maze.MINOTAUR_YARD, None, 1)]], [{}])
        tree, view, read, button = self.editor(plan)
        key = (0, "treasury")
        self.assertIn(key, view.footprints)
        self.assertNotIn(key, view.anchors)
        view.select(key)
        remove = button(maze.tr("Удалить", "Delete"))
        self.assertTrue(remove.get_sensitive())
        remove.clicked()
        self.assertFalse(read().treasury)
        self.assertNotIn(key, view.footprints)
        self.assertTrue(view.solution)
        button(maze.tr("Вернуть сокровищницу", "Restore treasury")).clicked()
        self.assertTrue(read().treasury)
        self.assertIn(key, view.footprints)

    def menu_choices(self, button):
        from gi.repository import Gtk
        columns = button.get_popover().get_child().get_children()
        return {choice.get_label(): choice for column in columns if isinstance(column, Gtk.Box)
                for choice in column.get_children() if isinstance(choice, Gtk.Button)}

    def test_add_treasury_from_room_menu_only_on_last_floor(self):
        plan = maze.DesignedPlan([[], [("library", None, 1)]], [{}, {}], [], False)
        tree, view, read, button = self.editor(plan)
        menu = button(maze.tr("Добавить комнату", "Add room"))
        choice = self.menu_choices(menu)[maze.tr("Сокровищница", "Treasury")]
        self.assertFalse(choice.get_sensitive())
        tree.set_cursor((1,))
        view.select((1, "0"))
        self.assertTrue(choice.get_sensitive())
        choice.clicked()
        self.assertTrue(read().treasury)
        self.assertEqual(read()[1], [("library", None, 1)])
        self.assertIn((1, "treasury"), view.footprints)
        self.assertFalse(choice.get_sensitive())
        button(maze.tr("Удалить", "Delete")).clicked()
        self.assertFalse(read().treasury)
        self.assertTrue(choice.get_sensitive())

    def test_choose_room_and_mob_types_only_when_adding(self):
        tree, view, read, button = self.editor(maze.DesignedPlan([[]], [{}], [], False))
        from gi.repository import Gtk
        rooms = button(maze.tr("Добавить комнату", "Add room"))
        mobs = button(maze.tr("Добавить монстра", "Add mob"))
        self.assertFalse(mobs.get_sensitive())
        self.assertEqual(set(self.menu_choices(rooms)), {v.capitalize() for v in maze.ROOM_LABELS.values()}
                         | {maze.tr("Сокровищница", "Treasury")})
        self.assertEqual(set(self.menu_choices(mobs)), set(maze.MONSTER_LABELS.values()))
        self.assertFalse(read()[0])

        def pickers():
            left = tree.get_parent().get_parent()
            return [child for row in left.get_children()[-1].get_children()
                    for child in row.get_children() if isinstance(child, Gtk.ComboBoxText)]

        self.menu_choices(rooms)[maze.ROOM_LABELS["library"].capitalize()].clicked()
        self.assertEqual(view.active, (0, "0"))
        self.assertTrue(mobs.get_sensitive())
        self.assertFalse(pickers())
        self.menu_choices(mobs)[maze.MONSTER_LABELS["pillager"]].clicked()
        self.assertFalse(pickers())
        self.assertEqual(read()[0][0][3][0][:3], ("pillager", 1, "crossbow"))
        self.menu_choices(mobs)[maze.MONSTER_LABELS["witch"]].clicked()
        self.assertEqual([m[0] for m in read()[0][0][3]], ["pillager", "witch"])
        self.menu_choices(rooms)[maze.ROOM_LABELS["bedroom"].capitalize()].clicked()
        self.assertFalse(mobs.get_sensitive())
        self.assertFalse(pickers())
        self.assertEqual([r[0] for r in read()[0]], ["library", "bedroom"])

    def show_tree(self, tree):
        from gi.repository import Gtk
        window = Gtk.OffscreenWindow()
        self.addCleanup(window.destroy)
        tree.get_parent().remove(tree)
        window.add(tree)
        window.set_default_size(360, 400)
        window.show_all()

    def click_position(self, tree, node, manual):
        from gi.repository import Gdk, Gtk
        tree.expand_all()
        while Gtk.events_pending():
            Gtk.main_iteration_do(False)
        model = tree.get_model()
        paths = {}
        model.foreach(lambda _, path, row: paths.update({model[row][1]: path.copy()}))
        path = paths[node]
        column = tree.get_column(0)
        column.cell_set_cell_data(model, model.get_iter(path), False, False)
        icons = column.get_cells()[:2]
        self.assertEqual([cell.get_property("icon-name") for cell in icons],
                         ["media-playlist-shuffle-symbolic", "find-location-symbolic"])
        self.assertEqual([cell.get_sensitive() for cell in icons],
                         [not model[path][5], model[path][5]])
        area = tree.get_cell_area(path, column)
        event = Gdk.Event.new(Gdk.EventType.BUTTON_PRESS)
        event.button = 1
        event.x = area.x + icons[0].get_preferred_width(tree).natural_size * (int(manual) + 0.5)
        event.y = area.y + area.height / 2
        tree.emit("button-press-event", event)
        self.assertEqual(model[path][5], manual)

    def test_room_position_switch_remembers_latest_drag_after_reopening(self):
        plan = maze.DesignedPlan([[("library", (7, 9), 1)]], [{}], [], False)
        tree, view, read, _ = self.editor(plan)
        self.show_tree(tree)
        key = (0, "0")
        initial = view.anchors[key]
        self.click_position(tree, key, True)
        self.assertEqual(read().positions[0]["0"], initial)
        view.move(key, (32, -25))
        self.assertNotIn("X 32", tree.get_model()[0, 0][0])
        self.assertIn("X 32", tree.get_model()[0, 0][3])
        self.click_position(tree, key, False)
        self.assertEqual(read().positions, [{}])
        self.assertEqual(view.anchors[key], initial)
        with TemporaryDirectory() as folder:
            path = Path(folder) / "plans.json"
            maze.save_room_plans(path, {"A": maze.SavedRoomPlan(read())}, "A")
            saved = maze.load_room_plans(path)[0]["A"].floors
        tree, view, read, _ = self.editor(saved)
        self.show_tree(tree)
        self.assertEqual(view.anchors[key], initial)
        self.click_position(tree, key, True)
        self.assertEqual(view.anchors[key], (32, -25))
        self.assertEqual(read().positions[0]["0"], (32, -25))

    def test_position_switch_shared_by_both_stair_rows(self):
        tree, view, read, _ = self.editor(maze.DesignedPlan([[], []], [{"stairs": [-24, 17]}, {}], []))
        self.show_tree(tree)
        self.click_position(tree, (1, "back"), False)
        self.assertEqual(read().positions, [{}, {}])
        self.click_position(tree, (0, "stairs"), True)
        self.assertEqual(view.anchors[0, "stairs"], (-24, 17))
        self.assertEqual(read().positions, [{"stairs": (-24, 17)}, {}])

    def test_restore_rotated_exit_after_adding_floor(self):
        tree, view, read, button = self.editor(maze.DesignedPlan([[]], [{}], [], False))
        self.show_tree(tree)
        view.select((0, "exit"))
        button(maze.tr("Повернуть вправо на 90°", "Rotate right 90°")).clicked()
        point = view.anchors[0, "exit"]
        self.click_position(tree, (0, "exit"), False)
        button(maze.tr("Добавить этаж", "Add floor")).clicked()
        self.click_position(tree, (1, "exit"), True)
        self.assertEqual(read().positions, [{}, {"exit": point}])
        self.assertEqual(read().facings, [{}, {"exit": "south"}])

    def test_double_click_room_in_tree_centres_view_without_size_menu(self):
        tree, view, read, _ = self.editor(self.plan())
        from gi.repository import Gdk, Gtk
        self.show_tree(tree)
        path = Gtk.TreePath((0, 0))
        tree.set_cursor(path)
        area = tree.get_cell_area(path, tree.get_column(0))
        event = Gdk.Event.new(Gdk.EventType.DOUBLE_BUTTON_PRESS)
        event.button = 1
        event.x, event.y = area.x + area.width / 2, area.y + area.height / 2
        view.yaw, view.pitch, view.zoom = 0.6, 0.8, 2
        before = read().positions
        with patch.object(Gtk.Menu, "popup_at_rect") as popup:
            self.assertTrue(tree.emit("button-press-event", event))
            popup.assert_not_called()
        self.assertEqual(view.pivot, (32, 0, -25))
        self.assertEqual((view.yaw, view.pitch, view.zoom), (0.6, 0.8, 2))
        self.assertEqual(read().positions, before)

    def test_room_size_menu_in_tree(self):
        rows = [("library", (9, 7), 1), ("bedroom", None, 1)]
        tree, view, read, _ = self.editor(maze.DesignedPlan([rows], [{}], [], False))
        from gi.repository import Gdk, Gtk
        self.show_tree(tree)
        column = tree.get_column(0)
        library, bedroom = Gtk.TreePath((0, 0)), Gtk.TreePath((0, 1))
        model = tree.get_model()
        self.assertEqual(model[library][0], maze.ROOM_LABELS["library"].capitalize())
        self.assertEqual(model[library][2], "9 × 7")
        self.assertEqual(model[bedroom][2], "3 × 3")
        arrow, = (cell for cell in column.get_cells()
                  if isinstance(cell, Gtk.CellRendererText) and cell.get_property("text") == "▾")
        for path, enabled in ((bedroom, False), (library, True)):
            column.cell_set_cell_data(model, model.get_iter(path), False, False)
            self.assertTrue(arrow.get_visible())
            self.assertEqual(arrow.get_sensitive(), enabled)
        column.cell_set_cell_data(model, model.get_iter_first(), False, False)
        self.assertFalse(arrow.get_visible())

        event = Gdk.Event.new(Gdk.EventType.BUTTON_PRESS)
        event.button = 1
        def click_arrow(path):
            area = tree.get_cell_area(path, column)
            event.x, event.y = area.x + area.width - 7, area.y + area.height / 2
            tree.emit("button-press-event", event)

        with patch.object(Gtk.Menu, "popup_at_rect") as popup:
            click_arrow(bedroom)
            tree.row_activated(bedroom, column)
            popup.assert_not_called()
            click_arrow(library)
            self.assertEqual(view.active, (0, "0"))
            menu, = Gtk.Menu.get_for_attach_widget(tree)
            choices = menu.get_children()
            self.assertEqual([c.get_label() for c in choices if c.get_active()], ["9 × 7"])
            before = view.footprints[view.active]
            choices[1].activate()
            menu.emit("selection-done")
            self.assertEqual(read()[0][0], ("library", (5, 5), 1))
            self.assertNotEqual(view.footprints[view.active], before)
            self.assertEqual(model[library][2], "5 × 5")
            tree.row_activated(library, column)
            menu, = Gtk.Menu.get_for_attach_widget(tree)
            menu.get_children()[0].activate()
            menu.emit("selection-done")
            self.assertEqual(read()[0], [("library", None, 1), rows[1]])
            self.assertIn(maze.tr("Случайный", "Random"), model[library][2])

    def test_shuffle_room_keeps_manual_dimensions_and_supports_undo(self):
        kind = maze.MAZE_YARD_FUNCTION_NAME
        rows = [(kind, (5, 7), 1), ("bedroom", None, 1)]
        plan = maze.DesignedPlan([rows], [{"0": (5, 10)}], [], False)
        _, view, read, button = self.editor(plan)
        key = 0, "0"
        view.select(key)
        view.top_view()
        shuffle = button(maze.tr("Случайный сид комнаты", "Randomize room seed"))
        self.assertEqual(view.room_buttons[shuffle], "bottom")
        self.assertEqual(shuffle.get_image().get_icon_name()[0], "media-playlist-shuffle-symbolic")
        cells = view.footprints[key]
        doors = view.selected_passages()
        with patch.object(maze.random, "getrandbits", return_value=0):
            shuffle.clicked()
        self.assertEqual(read().room_seeds, [{"0": 0}])
        self.assertEqual(read().positions, plan.positions)
        self.assertEqual(read()[0], rows)
        self.assertEqual(view.footprints[key], cells)
        self.assertNotEqual(view.selected_passages(), doors)
        self.assertEqual(self.fields.seed.get_text(), "42")
        self.assertEqual((view.yaw, view.pitch), (0, math.pi/2))
        button(maze.tr("Отменить действие", "Undo")).clicked()
        self.assertEqual(read().room_seeds, [{}])
        self.assertEqual(view.selected_passages(), doors)
        button(maze.tr("Повторить действие", "Redo")).clicked()
        self.assertEqual(read().room_seeds, [{"0": 0}])
        view.select((0, "1"))
        self.assertTrue(shuffle.get_visible())
        view.select((0, "entrance"))
        self.assertFalse(shuffle.get_visible())

    def test_shuffle_room_random_size_and_failed_reroll(self):
        plan = maze.DesignedPlan([[("library", None, 1)]], [{}], [], False)
        _, view, read, button = self.editor(plan)
        key = 0, "0"
        view.select(key)
        shuffle = button(maze.tr("Случайный сид комнаты", "Randomize room seed"))
        before = len(view.footprints[key])
        with patch.object(maze.random, "getrandbits", return_value=1):
            shuffle.clicked()
        self.assertIsNone(read()[0][0][1])
        self.assertNotEqual(before, len(view.footprints[key]))
        cells = view.footprints[key]
        with patch.object(maze, "_design_layout", side_effect=ValueError("blocked")):
            shuffle.clicked()
        self.assertEqual(read().room_seeds, [{"0": 1}])
        self.assertEqual(view.footprints[key], cells)

    def test_resize_room_from_outline(self):
        rows = [("library", (9, 7), 1), ("bedroom", None, 1)]
        tree, view, read, button = self.editor(maze.DesignedPlan([rows], [{}], [], False))
        from gi.repository import Gtk
        resize = button(maze.tr("Изменить размер комнаты", "Resize room"))
        self.assertIs(resize.get_parent(), view.overlay)
        view.select((0, "0"))
        self.assertTrue(resize.get_visible())
        view.top_view()
        with patch.object(Gtk.Menu, "popup_at_widget") as popup:
            resize.clicked()
            self.assertIs(popup.call_args.args[0], resize)
        menu, = Gtk.Menu.get_for_attach_widget(resize)
        self.assertEqual([item.get_label() for item in menu if item.get_active()], ["9 × 7"])
        next(item for item in menu if item.get_label() == "5 × 5").activate()
        menu.emit("selection-done")
        self.assertEqual(read()[0][0], ("library", (5, 5), 1))
        self.assertEqual(tree.get_model()[0, 0][2], "5 × 5")
        self.assertEqual((view.yaw, view.pitch), (0, math.pi/2))
        for key in ((0, "1"), (0, "entrance")):
            view.select(key)
            self.assertFalse(resize.get_visible())
        tree.set_cursor((0,))
        self.assertFalse(resize.get_visible())

    def drag_size(self, view, dx, dz, expected):
        button = next(b for b, name in view.room_buttons.items() if name == "top")
        self.assertTrue(button.get_visible())
        fixed = "bottom"
        corner = view.control_corners(view.corners)[fixed]
        before = view.footprints[view.active]
        view.scale = lambda *_: 16
        project = view.plane_projection(600, 400, 16)
        start = SimpleNamespace(button=1, x_root=250, y_root=150)
        u, v = project(0, 0)
        x, y = project(dx, dz)
        end = SimpleNamespace(button=1, x_root=250+x-u, y_root=150+y-v)
        with patch.object(button, "clicked") as click:
            view.resize_press(button, start)
            view.resize_drag(button, end)
            size, cells = view.resize_preview
            self.assertEqual(size, expected)
            self.assertEqual(view.control_corners(view.corners)[fixed], corner)
            self.assertEqual(view.footprints[view.active], before)
            view.resize_release(button, end)
            click.assert_not_called()
        self.assertIsNone(view.resize_preview)
        return cells

    def test_drag_resize_handle_snaps_to_library_sizes_after_rotation(self):
        plan = maze.DesignedPlan([[("library", (7, 7), 1)]], [{}], [], False, facings=[{"0": "east"}])
        _, view, read, _ = self.editor(plan)
        view.select((0, "0"))
        view.yaw, view.pitch = -0.3, 0.8
        for dx, dz, size in ((1.6, -0.4, (7, 9)), (-2.2, -1.7, (9, 7))):
            preview = self.drag_size(view, dx, dz, size)
            self.assertEqual(view.footprints[view.active], preview)
            self.assertEqual(read()[0][0][1], size)
            self.assertEqual(read().positions[0]["0"], view.anchors[view.active])
            self.assertEqual((view.yaw, view.pitch), (-0.3, 0.8))
        view.yaw = -math.pi/2
        preview = self.drag_size(view, 2, 2, (11, 9))
        self.assertEqual(view.footprints[view.active], preview)

    def test_drag_warehouse_by_one_block_rejects_blocked_side(self):
        pins = {"entrance": (-21, -13), "0": (-14, -23)}
        rows = [("warehouse", (10, 7), 1)]
        plan = maze.DesignedPlan([rows], [pins], [], False, facings=[{"0": "north"}])
        _, view, read, _ = self.editor(plan, seed_text="3")
        view.select((0, "0"))
        view.top_view()
        before = view.footprints[view.active]
        view.yaw = math.pi
        self.drag_size(view, 0, 1, (10, 8))
        view.top_view()
        self.assertEqual(read()[0], rows)
        self.assertEqual(read().positions[0], pins)
        self.assertEqual(view.footprints[view.active], before)
        self.assertTrue(view.conflict)
        preview = self.drag_size(view, 0, -1, (10, 8))
        self.assertFalse(view.conflict)
        self.assertEqual(read()[0][0][1], (10, 8))
        self.assertEqual(view.footprints[view.active], preview)

    def test_blocked_warehouse_resize_keeps_preview_and_allows_retry(self):
        rows = [("warehouse", (10, 7), 1)]
        pins = {"entrance": (-21, -13), "0": (-14, -23)}
        plan = maze.DesignedPlan([rows], [pins], [], False, facings=[{"0": "north"}])
        tree, view, read, _ = self.editor(plan, seed_text="3")
        from gi.repository import Gtk
        self.show_tree(tree)
        path = Gtk.TreePath((0, 0))
        key = (0, "0")

        def resize(label):
            with patch.object(Gtk.Menu, "popup_at_rect"):
                tree.row_activated(path, tree.get_column(0))
            menu, = Gtk.Menu.get_for_attach_widget(tree)
            next(item for item in menu if item.get_label() == label).activate()
            menu.emit("selection-done")

        before = view.footprints[key].copy()
        # Extending the warehouse leaves too little room for the entrance junction.
        resize("10 × 8")
        self.assertEqual(view.footprints[key], before)
        self.assertEqual(view.active, key)
        self.assertEqual(tree.get_model()[path][2], "10 × 7")
        self.assertEqual(read()[0], rows)
        resize("8 × 7")
        self.assertNotEqual(view.footprints[key], before)
        self.assertEqual(read()[0], [("warehouse", (8, 7), 1)])

    def test_plan_tree_toolbar_uses_distinct_icons_in_one_row(self):
        tree, _, _, button = self.editor(self.plan())
        from gi.repository import Gtk

        bar = tree.get_parent().get_parent().get_children()[0]
        self.assertEqual(bar.get_orientation(), Gtk.Orientation.HORIZONTAL)
        titles = [maze.tr("Добавить этаж", "Add floor"), maze.tr("Добавить комнату", "Add room"),
                  maze.tr("Добавить лестницу", "Add stairs"), maze.tr("Добавить монстра", "Add mob"),
                  maze.tr("Скопировать", "Copy"), maze.tr("Вставить", "Paste"),
                  maze.tr("Удалить", "Delete"), maze.tr("Отменить действие", "Undo"),
                  maze.tr("Повторить действие", "Redo")]
        actions = [w for w in bar if isinstance(w, Gtk.Button)]
        self.assertEqual(actions, [button(title) for title in titles])
        icons = set()
        shortcuts = {maze.tr("Отменить действие", "Undo"): " (Ctrl+Z)",
                     maze.tr("Повторить действие", "Redo"): " (Ctrl+Shift+Z / Ctrl+Y)"}
        for widget, title in zip(actions, titles):
            self.assertFalse(widget.get_label())
            self.assertEqual(widget.get_tooltip_text(), title + shortcuts.get(title, ""))
            self.assertEqual(widget.get_accessible().get_name(), title)
            icon, _ = widget.get_image().get_icon_name()
            icons.add(icon)
            info = Gtk.IconTheme.get_default().lookup_icon(icon, 16, 0)
            self.assertIsNotNone(info)
            self.assertIsNotNone(info.load_icon())
        self.assertEqual(len(icons), len(titles))

    def test_plan_notifications_replace_and_expire(self):
        self.editor(self.plan())
        from gi.repository import GLib, Gtk

        overlay = Gtk.Overlay()
        self.addCleanup(overlay.destroy)
        overlay.add(Gtk.Label())
        notify = maze._plan_notifications(Gtk, overlay)
        overlay.show_all()
        banner = next(child for child in overlay.get_children() if isinstance(child, Gtk.Box))
        self.assertFalse(banner.get_visible())
        self.assertTrue(overlay.get_overlay_pass_through(banner))
        style = banner.get_style_context()
        self.assertTrue(style.has_class(Gtk.STYLE_CLASS_BACKGROUND))
        self.assertFalse(style.has_class(Gtk.STYLE_CLASS_OSD))
        with patch.object(GLib, "timeout_add", side_effect=[10, 11, 12]) as schedule, \
                patch.object(GLib, "source_remove") as remove:
            icon, label = banner.get_children()
            notify("First", success=True)
            self.assertTrue(icon.get_visible())
            self.assertEqual(icon.get_icon_name()[0], "emblem-ok-symbolic")
            self.assertTrue(icon.get_style_context().has_class("success"))
            notify("Second")
            remove.assert_called_once_with(10)
            self.assertTrue(banner.get_visible())
            self.assertEqual(icon.get_icon_name()[0], "dialog-warning-symbolic")
            self.assertFalse(icon.get_style_context().has_class("success"))
            self.assertEqual(label.get_text(), "Second")
            schedule.call_args.args[1]()
            self.assertFalse(banner.get_visible())
            notify("Third")
            overlay.destroy()
            remove.assert_called_with(12)

    def test_plan_toolbar_uses_theme_icons_without_remmina(self):
        _, _, _, button = self.editor(self.plan())
        from gi.repository import Gtk

        lookup = Gtk.IconTheme.lookup_icon

        def without_remmina(theme, name, size, flags):
            if not name.startswith("org.remmina."):
                return lookup(theme, name, size, flags)

        with patch.object(Gtk.IconTheme, "lookup_icon", without_remmina):
            _, _, _, fallback = self.editor(self.plan())
        for title, action, standard in (
            (maze.tr("Добавить этаж", "Add floor"), "duplicate", "list-add"),
            (maze.tr("Добавить комнату", "Add room"), "fit-window", "window-new"),
            (maze.tr("Добавить лестницу", "Add stairs"), "dynres", "go-up"),
        ):
            icon = f"org.remmina.Remmina-{action}-symbolic"
            if Gtk.IconTheme.get_default().lookup_icon(icon, 16, 0):
                self.assertEqual(button(title).get_image().get_icon_name()[0], icon)
            self.assertEqual(fallback(title).get_image().get_icon_name()[0], standard + "-symbolic")

    def test_individual_armor_and_full_set(self):
        tree, _, read, _ = self.editor(self.plan())
        from gi.repository import Gtk
        self.show_tree(tree)
        tree.expand_all()
        armor = (0, 0, 0, 1)

        def pieces():
            return [row[2] for row in tree.get_model()[armor].iterchildren()]

        def choose(path, label):
            with patch.object(Gtk.Menu, "popup_at_rect"):
                tree.row_activated(Gtk.TreePath(path), tree.get_column(0))
                menu, = Gtk.Menu.get_for_attach_widget(tree)
                next(c for c in menu.get_children() if c.get_label() == label).activate()
                menu.emit("selection-done")

        self.assertEqual(pieces(), [maze._armor_material_label("iron", slot) for slot in maze.ARMOR_SLOTS])
        choose((*armor, 0), maze._armor_material_label("diamond", "head"))
        choose((*armor, 2), maze.tr("Нет", "None"))
        parts = ["diamond", "iron", "none", "iron"]
        plan = read()
        self.assertEqual(plan[0][0][3][0][3], parts)
        with TemporaryDirectory() as folder:
            path = Path(folder) / "plans.json"
            maze.save_room_plans(path, {"A": maze.SavedRoomPlan(plan)}, "A")
            plans, name = maze.load_room_plans(path)
            room = maze._editable_floor(plans[name].floors[0])[0]
            self.assertEqual(room.monsters[0].armor, parts)
        data = maze._monster_nbt("skeleton", random.Random(7), "bow", parts)
        for item in ("diamond_helmet", "iron_chestplate", "iron_boots"):
            self.assertIn(item, data)
        self.assertNotIn("leggings", data)
        choose(armor, maze.ARMOR_LABELS["golden"])
        self.assertEqual(read()[0][0][3][0][3], "golden")
        self.assertEqual(pieces(), [maze._armor_material_label("golden", slot) for slot in maze.ARMOR_SLOTS])

    def test_courtyard_armor_requires_only_helmet(self):
        def room(parts):
            return maze._plan_row((maze.COURTYARD_FUNCTION_NAME, None, 1,
                                   [("skeleton", 1, "bow", parts)]))

        room(["iron", "none", "none", "none"])
        for parts in (["none", "iron", "iron", "iron"], ["iron"], ["iron"] * 3 + ["bow"]):
            with self.assertRaises(ValueError):
                room(parts)

    def test_mob_choices_in_tree_clear_room_selection(self):
        tree, view, read, _ = self.editor(self.plan())
        from gi.repository import Gdk, Gtk
        self.show_tree(tree)
        tree.expand_all()
        tree.set_cursor((0, 0))
        self.assertEqual(view.active, (0, "0"))
        tree.set_cursor((0, 0, 0))
        self.assertIsNone(view.active)
        column = tree.get_column(0)
        with patch.object(Gtk.Menu, "popup_at_rect"):
            for i, value in enumerate(("none", "none", "normal")):
                path = Gtk.TreePath((0, 0, 0, i))
                if i == 0:
                    while Gtk.events_pending():
                        Gtk.main_iteration()
                    area = tree.get_cell_area(path, column)
                    event = Gdk.Event.new(Gdk.EventType.BUTTON_PRESS)
                    event.button = 1
                    event.x, event.y = area.x + 10, area.y + area.height / 2
                    tree.emit("button-press-event", event)
                    self.assertFalse(Gtk.Menu.get_for_attach_widget(tree))
                    event.x = area.x + area.width - 7
                    tree.emit("button-press-event", event)
                else:
                    tree.row_activated(path, column)
                menu, = Gtk.Menu.get_for_attach_widget(tree)
                choices = menu.get_children()
                active, = [item for item in choices if item.get_active()]
                self.assertEqual(active.get_label(), tree.get_model()[path][2])
                room, = maze._editable_floor([read()[0][0]])
                slot = tree.get_model()[path][1][3]
                title, options, _ = maze._mob_fields(room, room.monsters[0])[slot]
                self.assertEqual(tree.get_model()[path][0], title)
                choices[list(options).index(value)].activate()
                menu.emit("selection-done")
                self.assertEqual(read()[0][0][3][0][i+2], value)
                self.assertEqual(tree.get_model()[path][2], options[value])
                self.assertIsNone(view.active)

    def test_plan_toolbar_copy_delete_and_paste_weapon(self):
        tree, _, read, button = self.editor(self.plan())
        tree.expand_all()
        tree.set_cursor((0, 0, 0, 0))
        paste = button(maze.tr("Вставить", "Paste"))
        self.assertFalse(paste.get_sensitive())
        button(maze.tr("Скопировать", "Copy")).clicked()
        undo = button(maze.tr("Отменить действие", "Undo"))
        self.assertFalse(undo.get_sensitive())
        button(maze.tr("Удалить", "Delete")).clicked()
        self.assertEqual(read()[0][0][3][0][2], "none")
        self.assertTrue(paste.get_sensitive())
        paste.clicked()
        self.assertEqual(read()[0][0][3][0][2], "bow")
        undo.clicked()
        self.assertEqual(read()[0][0][3][0][2], "none")
        self.assertTrue(paste.get_sensitive())
        undo.clicked()
        self.assertEqual(read()[0][0][3][0][2], "bow")
        self.assertFalse(undo.get_sensitive())

    def test_preview_buttons_keep_text_and_plan_buttons_fall_back_without_icons(self):
        _, _, _, button = self.editor(self.plan())
        from gi.repository import Gtk

        theme = Gtk.IconTheme.get_default()
        for title, icon in ((maze.tr("Вид сверху", "Top view"), "view-grid"),
                            (maze.tr("Сбросить вид", "Reset view"), "view-refresh")):
            widget = button(title)
            self.assertEqual(widget.get_label(), title)
            if theme.lookup_icon(icon+"-symbolic", 16, 0) or theme.lookup_icon(icon, 16, 0):
                self.assertIsNotNone(widget.get_image())
                self.assertTrue(widget.get_always_show_image())
        with patch.object(Gtk.IconTheme, "lookup_icon", return_value=None):
            _, _, _, button = self.editor(self.plan())
            for title in (maze.tr("Добавить комнату", "Add room"), maze.tr("Удалить", "Delete")):
                self.assertIsNone(button(title).get_image())
                self.assertEqual(button(title).get_label(), title)

    def test_preview_toolbar_uses_icon_toggles_in_one_row(self):
        _, view, _, button = self.editor(self.plan())
        from gi.repository import Gtk

        bar = button(maze.tr("Сбросить вид", "Reset view")).get_parent()
        self.assertEqual(bar.get_orientation(), Gtk.Orientation.HORIZONTAL)
        self.assertEqual(button(maze.tr("Выделить помещения ▾", "Highlight rooms ▾")).get_parent(), bar)
        for title in (maze.tr("Внутри", "Inside"), maze.tr("Освещение", "Lighting"),
                      maze.tr("Монстры, ловушки и сундуки", "Mobs, traps and chests"),
                      maze.tr("Путь решения", "Solution path")):
            toggle = button(title)
            self.assertEqual(toggle.get_parent(), bar)
            self.assertIsInstance(toggle, Gtk.ToggleButton)
            self.assertNotIsInstance(toggle, Gtk.CheckButton)
            self.assertFalse(toggle.get_label())
            self.assertIsNotNone(toggle.get_image())
            self.assertIn(title, toggle.get_tooltip_text())
        inside = button(maze.tr("Внутри", "Inside"))
        for active in (False, True):
            inside.set_active(active)
            self.assertEqual(view.inside, active)
            self.assertEqual(button(maze.tr("Освещение", "Lighting")).get_sensitive(), active)
            self.assertEqual(button(maze.tr("Монстры, ловушки и сундуки", "Mobs, traps and chests")).get_sensitive(), active)

    def test_floor_preview_settings_survive_reopening_on_another_floor(self):
        settings = {}
        tree, view, _, button = self.editor(self.plan(), preview_settings=settings)
        from preview.maze_preview import ROOM_NAMES
        menu = button(maze.tr("Выделить помещения ▾", "Highlight rooms ▾"))
        checks = menu.get_popover().get_child().get_children()
        next(c for c in checks if c.get_label().startswith(ROOM_NAMES["library"])).clicked()
        self.assertEqual(view.highlighted, ("library",))
        button(maze.tr("Освещение", "Lighting")).clicked()
        button(maze.tr("Монстры, ловушки и сундуки", "Mobs, traps and chests")).clicked()
        button(maze.tr("Внутри", "Inside")).clicked()
        button(maze.tr("Путь решения", "Solution path")).clicked()
        tree.set_cursor((1,))
        self.assertFalse(view.highlighted)
        tree.get_toplevel().destroy()
        self.assertEqual(settings, dict(inside=False, lighting=False, monsters=False,
                                        solution=True, highlights=["library"]))

        tree, view, _, button = self.editor(self.plan(), preview_settings=settings)
        self.assertFalse(view.inside or view.lighting or view.monsters)
        self.assertTrue(view.show_solution and view.solution)
        self.assertEqual(view.highlighted, ("library",))
        button(maze.tr("Снять выделение", "Clear highlights")).clicked()
        button(maze.tr("Внутри", "Inside")).clicked()
        button(maze.tr("Освещение", "Lighting")).clicked()
        tree.get_toplevel().destroy()
        self.assertEqual(settings, dict(inside=True, lighting=True, monsters=False,
                                        solution=True, highlights=[]))

    def test_mob_rotation_button_at_lower_right(self):
        view = FloorView.__new__(FloorView)
        view.mob_button = Mock()
        view.mob_button.get_preferred_size.return_value = None, SimpleNamespace(width=30, height=30)
        area = SimpleNamespace(get_allocated_width=lambda: 800, get_allocated_height=lambda: 600)
        for x, z, radius in ((2, 3, .5), (2.5, 3.5, 1)):
            view.selected_mob = {}, "mob", (x, z)
            view.pivot = x, 0, z
            for yaw, pitch, scale in ((0, math.pi/2, 20), (.7, .8, 48), (1.2, -.6, 12)):
                view.yaw, view.pitch = yaw, pitch
                view.scale = lambda *_: scale
                project = view.plane_projection(800, 600, scale)
                corners = [project(x+i, z+j, -.5) for i in (-radius, radius) for j in (-radius, radius)]
                rect = SimpleNamespace()
                self.assertTrue(view.position_room_button(area, view.mob_button, rect))
                self.assertAlmostEqual(rect.x, max(u for u, _ in corners)+2, delta=.5)
                self.assertAlmostEqual(rect.y, max(v for _, v in corners)+2, delta=.5)

    def test_tree_selects_same_kind_mobs_by_row(self):
        plan = maze.DesignedPlan([[("library", (7, 9), 1, [("skeleton", 2)])]], [{}], [], False)
        tree, view, _, _ = self.editor(plan, preview_settings={"inside": False, "monsters": False})
        tree.expand_all()
        for i in (1, 0):
            tree.set_cursor((0, 0, i))
            self.assertEqual(view.selected_mob[1], f"library:mob:{i}:skeleton:0")
            tree.set_cursor((0, 0, i, 1, 0))
            self.assertEqual(view.selected_mob[1], f"library:mob:{i}:skeleton:0")
        tree.set_cursor((0, 0))
        self.assertIsNone(view.selected_mob)

    def test_click_mob_rotate_and_move(self):
        plan = maze.DesignedPlan([[("library", (7, 9), 1, [("skeleton", 1)])]], [{}], [], False)
        tree, view, read, button = self.editor(plan)
        control = button(maze.tr("Повернуть монстра на 90°", "Rotate mob 90°"))
        self.assertFalse(control.get_visible())
        area = Mock()
        area.get_allocated_width.return_value = 800
        area.get_allocated_height.return_value = 600
        section = view.floors[0][MONSTER_LAYER]
        hit = next((mob, data, pos) for (_, _, _, mob, data), pos in zip(section.targets, section.target_points)
                   if mob == "skeleton")
        event = Mock(button=1, x=400, y=300)
        with patch.object(view, "object_at", return_value=hit):
            view.press(area, event)
            view.release(area, event)
        model, row = tree.get_selection().get_selected()
        self.assertEqual(model[row][1], (0, "0", 0))
        self.assertTrue(control.get_visible())
        self.assertTrue(view.position_room_button(area, control, SimpleNamespace()))
        for yaw in (90, 180):
            control.clicked()
            self.assertTrue(control.get_visible())
            section = view.floors[0][MONSTER_LAYER]
            data = next(data for _, _, _, mob, data in section.targets if mob == "skeleton")
            self.assertIn(f"Rotation:[{yaw}f,0f]", data)
        room, key, point = view.selected_mob
        target = view.selected_mob
        for dx, dz in maze.DIR_VECTORS.values():
            view.move_object(target, dx, dz)
            if view.selected_mob is not target:
                self.assertEqual(view.selected_mob[1], key)
                point = point[0]+dx, point[1]+dz
                break
        else:
            self.fail("No adjacent cell for the rotated skeleton")
        saved = read()
        self.assertEqual(saved.object_moves[0]["0"][key][:2], maze._object_point(room, point, local=True))
        worker = maze.DesignedPlan(**json.loads(json.dumps(maze._plan_payload(saved))))
        _, variants = maze._build_maze_variants(42, "east", None, room_plan=worker, monsters=True)
        for face, rooms in variants.items():
            library = next(r for r in rooms if r["type"] == "library")
            turns = maze.DIR_INDEX[library["face"]] - maze.DIR_INDEX[room["face"]]
            lines = maze._maze_room_commands(rooms, random.Random(42))
            mobs = maze._monster_commands(rooms, lines, 42, face, interior=True)
            self.assertIn(f"Rotation:[{(180+90*turns)%360}f,0f]", next(s for s in mobs if "minecraft:skeleton " in s))
        view.set_monsters(False)
        self.assertFalse(control.get_visible())

    def test_top_view_darkens_only_bookshelves(self):
        _, view, _, _ = self.editor(self.plan())
        view.top_view()
        sections = view.floors[0]
        for lit in (False, True):
            view.set_lighting(lit)
            shelves = [b for section in sections.values() for i, b in enumerate(section.lit[0] if lit else section.blocks)
                       if i in section.shelves and b[3] & 16 and b[1] == 1]
            self.assertTrue(shelves)
            for x, y, z, mask, color, tile in shelves:
                self.assertIn((x, y, z, mask, tuple(c*.55 for c in color), tile), view.groups["library"])
        view.pitch -= .1
        view.redraw()
        self.assertIn(shelves[0], view.groups["library"])

    def test_move_boss_keeps_arena_marker_at_center(self):
        plan = maze.DesignedPlan([[(maze.MINOTAUR_YARD, None, 1)]], [{}], [], False)
        _, view, read, _ = self.editor(plan)
        target, = [item for item in view.object_targets.values() if ":ravager:" in item[1]]
        room, key, (x, z) = target
        self.assertEqual((x+.5, z+.5), maze._arena_center(room))
        view.move_object(target, 1, 0)
        saved = read()
        local = maze._object_point(room, (x+1, z), local=True)
        self.assertEqual(saved.object_moves[0]["0"][key], local)
        _, variants = maze._build_maze_variants(42, "east", None, room_plan=saved, monsters=True)
        for face, rooms in variants.items():
            yard = next(r for r in rooms if r["type"] == maze.MINOTAUR_YARD)
            cx, cz = maze._arena_center(yard)
            a, b = maze._object_point(yard, local)
            u, v = int(a+.5), int(b+.5)
            commands = maze._maze_room_commands(rooms, random.Random(42))
            mobs = maze._monster_commands(rooms, commands, 42, face, interior=True)
            boss, = [line for line in mobs if line.startswith("summon minecraft:ravager ")]
            self.assertTrue(boss.startswith(f"summon minecraft:ravager ~{u} ~0 ~{v} "))
            self.assertIn(maze.BOSS_TAG, boss)
            self.assertIn(f"execute positioned ~{cx} ~0 ~{cz} summon minecraft:marker "
                          f"positioned ~{u-cx} ~ ~{v-cz} run function minotaurus:boss_init", mobs)
            self.assertIn(maze._remove_arena(yard), mobs)

    def test_spider_drag_draws_four_cells_without_diagonals(self):
        import cairo

        view = FloorView.__new__(FloorView)
        view.marker_hits, view.footprints, view.active = {}, {}, None
        view.resize_preview = None
        target = {}, "library:mob:0:spider:0", (.5, .5)
        view.object_targets = {(.5, 0, .5): target}
        view.object_drag, view.object_offset = (target, (0, 0)), (1, 1)
        view.scale = lambda *_: 20
        view.plane_projection = lambda *_: lambda x, z, y: (20*x-10, 20*z-10)
        surface = cairo.ImageSurface(cairo.FORMAT_A8, 40, 40)
        with patch.object(MazeView, "draw_labels"):
            view.draw_labels(Mock(), cairo.Context(surface))
        alpha = surface.get_data()
        for x, z in ((0, 0), (0, 20), (20, 0), (20, 20)):
            self.assertEqual(alpha[(z+9)*40+x+10], alpha[(z+4)*40+x+4])
        self.assertGreater(alpha[20*40+10], alpha[4*40+4])

    def test_move_both_chest_halves_and_reserve_wide_mob(self):
        room = dict(type="library", face="east", origin=(0, 0), design_key=(0, "0"), y=0,
                    interior={(x, z) for x in range(6) for z in range(5)},
                    monsters=[("spider", 1), ("skeleton", 1)], doors=[],
                    object_moves={"library:chest:0": (2, 1), "library:mob:0:spider:0": (4.5, 1.5)})
        lines = ["fill ~0 ~-1 ~0 ~5 ~-1 ~4 minecraft:stone",
                 "setblock ~0 ~0 ~0 minecraft:chest[facing=north,type=left]",
                 "setblock ~1 ~0 ~0 minecraft:chest[facing=north,type=right]"]
        targets = {}
        commands = maze._furniture_commands(room, lines, targets)
        self.assertEqual(set(targets), {(2, 0, 1), (3, 0, 1)})
        self.assertIn("~2 ~0 ~1 minecraft:chest[facing=north,type=left]", commands[1])
        self.assertIn("~3 ~0 ~1 minecraft:chest[facing=north,type=right]", commands[2])
        maze._monster_commands([room], commands, 42, "east", interior=True, include_roof=False, targets=targets)
        self.assertEqual(targets[4.5, 0, 1.5][1], "library:mob:0:spider:0")
        self.assertTrue(set(targets).isdisjoint({(x, 0, z) for x in (4, 5) for z in (1, 2)}))

    def test_drag_objects_and_build_rotated_plan(self):
        plan = maze.DesignedPlan([[("bedroom", None, 1), ("library", (7, 9), 1, [("skeleton", 1)])]],
                                 [{}], [], False)
        _, view, read, button = self.editor(plan)
        area = Mock()
        area.get_allocated_width.return_value = 800
        area.get_allocated_height.return_value = 600

        def drag(name, local):
            pos, target = next((p, t) for p, t in view.object_targets.items() if t[1] == name)
            room, _, start = target
            end = maze._object_point(room, local)
            project = view.plane_projection(800, 600, view.scale(800, 600))
            hit = next((mob, data, pt) for section in view.floors[0].values()
                       for (_, _, _, mob, data), pt in zip(section.targets, section.target_points) if pt == pos)
            with patch.object(view, "object_at", return_value=hit):
                x, y = project(*start)
                view.press(area, Mock(button=1, x=x, y=y))
                x, y = project(*end)
                event = Mock(button=1, x=x, y=y)
                view.drag(area, event)
                view.release(area, event)

        drag("bedroom:stand:0", (3, 1))
        drag("bedroom:chest:0", (3, 1))
        self.assertEqual(read().object_moves, [{"0": {"bedroom:stand:0": (3, 1)}}])
        drag("bedroom:chest:0", (3, -1))
        drag("library:mob:0:skeleton:0", (2, 0))
        saved = read()
        self.assertEqual(saved.object_moves[0]["1"]["library:mob:0:skeleton:0"], (2, 0))
        button(maze.tr("Отменить действие", "Undo")).clicked()
        self.assertNotIn("1", read().object_moves[0])
        button(maze.tr("Повторить действие", "Redo")).clicked()
        self.assertEqual(read().object_moves, saved.object_moves)
        saved = maze.DesignedPlan(**json.loads(json.dumps(maze._plan_payload(saved))))
        _, variants = maze._build_maze_variants(42, "east", None, room_plan=saved, monsters=True)
        for face, rooms in variants.items():
            bedroom = next(r for r in rooms if r["type"] == "bedroom")
            library = next(r for r in rooms if r["type"] == "library")
            commands = maze._maze_room_commands(rooms, random.Random(42))
            entities = []
            blocks = block_map(commands, entities=entities)
            x, z = maze._object_point(bedroom, (3, -1))
            self.assertEqual(blocks[x, 0, z], "chest")
            x, z = maze._object_point(bedroom, (3, 1))
            self.assertIn((x, 0, z), [pos for pos, _, kind, *_ in entities if kind == "armor_stand"])
            x, z = maze._object_point(library, (2, 0))
            mobs = maze._monster_commands(rooms, commands, 42, face, interior=True)
            self.assertTrue(any(line.startswith(f"summon minecraft:skeleton ~{x+.5} ~0 ~{z+.5} ") for line in mobs))

    def test_floor_preview_tracks_mob_edits_and_layers(self):
        tree, view, read, button = self.editor(self.plan())
        self.assertTrue(view.inside and view.lighting and view.monsters)
        self.assertTrue(view.solution)
        self.assertIn("library", view.groups)
        view.highlight(["library"])
        self.assertTrue(view.selected)
        self.assertEqual(view.selected, view.groups["library"])
        view.highlight([])
        mobs = view.floors[0][MONSTER_LAYER]
        self.assertTrue(any(target[3] == "skeleton" for target in mobs.targets))
        count = len(view.blocks)
        view.set_monsters(False)
        self.assertEqual(len(view.blocks), count - len(view.floors[0][TRAP_LAYER].blocks))
        self.assertIn(mobs.lit[0][0], view.blocks)
        lit = view.blocks
        view.set_lighting(False)
        self.assertNotEqual(view.blocks, lit)
        view.select((0, "0"))
        self.menu_choices(button(maze.tr("Добавить монстра", "Add mob")))[maze.MONSTER_LABELS["zombie"]].clicked()
        self.assertFalse(view.lighting or view.monsters)
        mobs = view.floors[0][MONSTER_LAYER]
        self.assertTrue(any(target[3] == "zombie" and target[0] == "library" for target in mobs.targets))
        self.assertTrue(any(target[3].endswith("chest") for section in view.floors[0].values()
                            for target in section.targets))

    def test_saved_plan_restores_floor_pan_zoom_and_rotation(self):
        tree, view, read, _ = self.editor(self.plan())
        view.top_view()
        view.scale(800, 600)
        view.pivot, view.zoom = (7, 0, -15), 3
        tree.set_cursor((1,))
        view.scale(800, 600)
        view.yaw, view.pitch, view.pivot, view.zoom = 0.7, -0.5, (-5, 0, 8), 2
        with TemporaryDirectory() as folder:
            path = Path(folder) / "plans.json"
            plan = read()
            self.assertNotIn("cameras", maze._plan_payload(plan))
            maze.save_room_plans(path, {"A": maze.SavedRoomPlan(plan)}, "A")
            plans, _ = maze.load_room_plans(path)
        tree, view, _, _ = self.editor(plans["A"].floors)
        self.assertEqual(view.floor_number, 2)
        view.scale(800, 600)
        self.assertEqual((view.yaw, view.pitch, view.pivot, view.zoom), (0.7, -0.5, (-5, 0, 8), 2))
        tree.set_cursor((0,))
        view.scale(800, 600)
        self.assertEqual((view.yaw, view.pitch, view.pivot, view.zoom), (0, math.pi/2, (7, 0, -15), 3))

    def test_switch_floors_restores_top_view_and_individual_rotation(self):
        tree, view, _, button = self.editor(self.plan())
        top = button(maze.tr("Вид сверху", "Top view"))
        top.clicked()
        view.pivot, view.zoom = (100, 0, -200), 12
        tree.set_cursor((1,))
        self.assertEqual((view.yaw, view.pitch), (0, math.pi/2))
        self.assertEqual(view.pivot, (view.center[0], 0, view.center[2]))
        view.yaw, view.pitch = 0.7, -0.5
        tree.set_cursor((0,))
        self.assertEqual((view.yaw, view.pitch), (0, math.pi/2))
        self.assertEqual(view.pivot, (view.center[0], 0, view.center[2]))
        self.assertIsNotNone(view.pending_fit)
        view.yaw, view.pitch = -1.2, 0.3
        tree.set_cursor((1,))
        self.assertEqual((view.yaw, view.pitch), (0.7, -0.5))
        top.clicked()
        tree.set_cursor((0,))
        self.assertEqual((view.yaw, view.pitch), (-1.2, 0.3))
        tree.set_cursor((1,))
        self.assertEqual((view.yaw, view.pitch), (0, math.pi/2))
        self.assertFalse(button(maze.tr("Отменить действие", "Undo")).get_sensitive())
        view.yaw, view.pitch = 0.9, 0.4
        button(maze.tr("Скопировать", "Copy")).clicked()
        self.assertEqual(view.floor_number, 3)
        self.assertEqual((view.yaw, view.pitch), (0.9, 0.4))

    def test_floor_rotation_follows_floor_after_deletion(self):
        tree, view, _, button = self.editor(self.plan())
        tree.set_cursor((1,))
        view.yaw, view.pitch = 1.2, 0.6
        tree.set_cursor((0,))
        view.top_view()
        button(maze.tr("Удалить", "Delete")).clicked()
        self.assertEqual(view.floor_number, 1)
        self.assertEqual((view.yaw, view.pitch), (1.2, 0.6))

    def test_top_view_fits_whole_floor_after_zoom_and_pan(self):
        _, view, _, button = self.editor(self.plan())
        view.select((0, "0"))
        view.highlight(["library"])
        top = button(maze.tr("Вид сверху", "Top view"))
        for inside, width, height in ((True, 800, 400), (False, 400, 800)):
            view.set_inside(inside)
            view.fit_highlight()
            view.pivot, view.zoom = (100, 0, -200), 12
            top.clicked()
            self.assertEqual(view.pivot, (view.center[0], 0, view.center[2]))
            self.assertEqual(view.active, (0, "0"))
            self.assertEqual(view.highlighted, ("library",))
            scale = view.scale(width, height)
            project = view.plane_projection(width, height, scale)
            for x, y, z, *_ in view.blocks:
                u, v = project(x, z, y)
                self.assertTrue(scale/2 <= u <= width-scale/2)
                self.assertTrue(scale/2 <= v <= height-scale/2)

    def test_pan_keeps_rotation_on_floor(self):
        view = FloorView.__new__(FloorView)
        view.center = 4, 3, 10
        view.highlighted = ()
        view.recenter()
        self.assertEqual(view.pivot, (4, 0, 10))
        view.yaw = 0.6
        for pitch in (math.pi/6, -math.pi/6, 0, math.pi/2):
            view.pitch = pitch
            view.pan((4, 0, 10), 3, 5)
            self.assertEqual(view.pivot[1], 0)
            u, v = view.plane_projection(400, 300, 10)(4, 10)
            self.assertAlmostEqual(u, 230)
            self.assertAlmostEqual(v, 200 if pitch else 150)

    def test_double_click_centres_room_without_moving_or_refitting(self):
        view = FloorView.__new__(FloorView)
        view.area = area = Mock()
        area.get_allocated_width.return_value = 800
        area.get_allocated_height.return_value = 600
        view.double_click = "double"
        view.select, view.move = Mock(), Mock()
        view.room_buttons, view.marker_hits = {}, {}
        view.set_blocks([(0, 0, 0, 31, "stone"), (25, 0, 25, 31, "stone")])
        cells = {(x, z) for x in range(3, 11) for z in range(-4, 2)}
        view.set_rooms([dict(design_key=(0, "0"), footprint=cells, anchor=(6, -2))])
        view.pivot = 1, 0, 2
        view.yaw, view.pitch, view.zoom = 0.6, 0.8, 2
        project = view.plane_projection(800, 600, view.scale(800, 600))
        x, y = project(4, -3)
        event = SimpleNamespace(button=1, type=None, x=x, y=y)
        # GTK emits a regular press before the double press.
        view.press(area, event)
        event.type = view.double_click
        view.press(area, event)
        self.assertIsNone(view.dragging)
        view.release(area, event)
        view.move.assert_not_called()
        self.assertEqual(view.pivot, (6.5, 0, -1.5))
        self.assertEqual((view.yaw, view.pitch, view.zoom), (0.6, 0.8, 2))

        event.x, event.y = 0, 0
        view.press(area, event)
        self.assertEqual(view.zoom, 1)
        self.assertEqual((view.yaw, view.pitch), view.default_angles)

    def test_background_click_clears_room_but_pan_keeps_it(self):
        tree, view, _, _ = self.editor(self.plan())
        view.select((0, "0"))
        area = view.area
        view.plane = lambda *_: (10000, 10000)
        event = SimpleNamespace(button=1, type=None, x=10, y=10)
        view.press(area, event)
        event.x += 50
        view.drag(area, event)
        view.release(area, event)
        self.assertEqual(view.active, (0, "0"))

        view.press(area, event)
        view.release(area, event)
        self.assertIsNone(view.active)
        model, row = tree.get_selection().get_selected()
        self.assertEqual(model[row][1], (0,))

    def test_rotate_below_floor_and_move_room(self):
        _, view, read, _ = self.editor(self.plan())
        area = view.area
        x, y = area.get_allocated_width()/2, area.get_allocated_height()/2
        rotate = SimpleNamespace(button=3, x=x, y=y)
        view.press(area, rotate)
        rotate.y -= 400
        view.drag(area, rotate)
        view.release(area, rotate)
        self.assertAlmostEqual(view.pitch, -math.pi/2)

        view.yaw = 0
        view.pivot = 32, 0, -25
        view.scale = lambda *_: 5
        move = SimpleNamespace(button=1, type=None, x=x, y=y)
        view.press(area, move)
        move.y += 15
        view.drag(area, move)
        view.release(area, move)
        self.assertEqual(tuple(read().positions[0]["0"]), (32, -28))

        view.pitch = 0
        view.press(area, move)
        self.assertIsNone(view.dragging)
        self.assertEqual(view.origin[0], 1)
        view.release(area, move)

    def test_drag_portal_labels_and_reset(self):
        tree, view, read, button = self.editor(maze.DesignedPlan([[]], [{}], []))
        import cairo
        cr = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 500, 300))
        view.yaw, view.pitch = 0, math.pi/2
        view.scale = lambda *_: 5
        for role, step in (("entrance", -20), ("exit", 20)):
            x, z = view.anchors[0, role]
            cx, cy, _ = view.draw_marker(cr, role, 250, 150, 500, 300)
            event = SimpleNamespace(button=1, type=None, x=cx, y=cy)
            view.press(view.area, event)
            event.y += step*5
            view.drag(view.area, event)
            view.release(view.area, event)
            self.assertEqual(view.active, (0, role))
            self.assertEqual(read().positions[0][role], (x, z+step))
            self.assertEqual(view.markers[role], (x, 0.5, z+step))
        button(maze.tr("Добавить этаж", "Add floor")).clicked()
        self.assertEqual([set(p) for p in read().positions], [{"entrance"}, {"exit"}])
        button(maze.tr("Удалить", "Delete")).clicked()
        self.show_tree(tree)
        for role in ("entrance", "exit"):
            self.click_position(tree, (0, role), False)
        self.assertEqual(read().positions, [{}])

    def test_turn_entrance_and_exit_corridors(self):
        plan = maze.DesignedPlan([[]], [{}], [], treasury=False)
        tree, view, read, button = self.editor(plan)
        self.show_tree(tree)
        left = button(maze.tr("Повернуть влево на 90°", "Rotate left 90°"))
        right = button(maze.tr("Повернуть вправо на 90°", "Rotate right 90°"))
        for role in ("entrance", "exit"):
            key = 0, role
            view.select(key)
            self.assertTrue(left.get_visible() and right.get_visible())
            cells = view.footprints[key]
            x, z = view.anchors[key]
            cx = (min(a for a, _ in cells) + max(a for a, _ in cells))//2
            cz = (min(b for _, b in cells) + max(b for _, b in cells))//2
            right.clicked()
            self.assertEqual(view.footprints[key], {(cx-(b-cz), cz+(a-cx)) for a, b in cells})
            door = cx-(z-cz), cz+(x-cx)
            self.assertEqual(view.anchors[key], door)
            self.assertEqual(view.markers[role], (door[0], 0.5, door[1]))
            self.assertEqual(read().facings[0][role], "south")
            self.assertEqual(read().positions[0][role], door)
            self.assertTrue(view.solution)
            left.clicked()
            self.assertEqual(view.footprints[key], cells)
            self.assertEqual(view.anchors[key], (x, z))
            self.click_position(tree, key, False)
            self.assertNotIn(role, read().facings[0])

    def test_rotated_entrance_faces_the_player_in_all_variants(self):
        pins = {"entrance": [-21, -13], "exit": [15, -13], "0": [-13, -1]}
        for dungeon in (False, True):
            for entrance in maze.DIR_ORDER:
                plan = maze.DesignedPlan([[("bedroom", None, 1)]], [pins], [], False,
                                         facings=[{"entrance": entrance, "exit": "south"}])
                _, variants = maze._build_maze_variants(3, "east", None, room_plan=plan, dungeon=dungeon)
                for face, rooms in variants.items():
                    with self.subTest(dungeon=dungeon, entrance=entrance, face=face):
                        doors = {d["role"]: d for r in rooms for d in r["doors"] if d["role"]}
                        self.assertEqual(doors["entrance"]["cell"], maze.DIR_VECTORS[face])
                        self.assertEqual(doors["entrance"]["dir"], maze.OPPOSITE_DIRECTIONS[face])
                        markers = {role: (d["cell"][0], 0.5, d["cell"][1]) for role, d in doors.items()}
                        regions = [(r["type"], *maze._vertical_bounds(r), r["footprint"]) for r in rooms]
                        blocks = block_map(maze._maze_room_commands(rooms, random.Random(3)))
                        self.assertTrue(solution_path(blocks, regions, markers))

    def test_turn_room_and_reset_only_position(self):
        tree, view, read, button = self.editor(self.plan())
        key = 0, "0"
        view.select(key)
        original = view.footprints[key]
        x, z = view.anchors[key]
        right = button(maze.tr("Повернуть вправо на 90°", "Rotate right 90°"))
        left = button(maze.tr("Повернуть влево на 90°", "Rotate left 90°"))
        resize = button(maze.tr("Изменить размер комнаты", "Resize room"))
        for control in (left, right, resize):
            self.assertIs(control.get_parent(), view.overlay)
            self.assertTrue(control.get_visible())
        button(maze.tr("Вид сверху", "Top view")).clicked()
        self.assertEqual((view.yaw, view.pitch), (0, math.pi/2))
        view.pivot = x, 0, z
        view.scale = lambda *_: 12
        area = SimpleNamespace(get_allocated_width=lambda: 400, get_allocated_height=lambda: 300)
        for yaw, pitch, offset in ((0, math.pi/2, (0, 0)), (0.4, -0.8, (3, -2))):
            view.yaw, view.pitch = yaw, pitch
            view.offset = offset
            project = view.plane_projection(400, 300, 12)
            corners = [project(a+offset[0], b+offset[1]) for a, b in view.corners]
            free = set(corners) - {min(corners), max(corners)}
            upper = min(free, key=lambda point: point[1])
            for control, (u, v) in ((left, min(corners)), (right, max(corners)), (resize, upper)):
                rect = SimpleNamespace()
                view.position_room_button(area, control, rect)
                self.assertAlmostEqual(rect.x + rect.width/2, u, delta=0.5)
                self.assertAlmostEqual(rect.y + rect.height/2, v, delta=0.5)
        view.offset = (0, 0)
        right.clicked()
        self.assertEqual(view.anchors[key], (x, z))
        self.assertEqual(view.footprints[key], {(x-(b-z), z+(a-x)) for a, b in original})
        face = read().facings[0]["0"]
        left.clicked()
        self.assertEqual(view.footprints[key], original)
        right.clicked()
        self.show_tree(tree)
        self.click_position(tree, key, False)
        self.assertNotIn("0", read().positions[0])
        self.assertEqual(read().facings[0]["0"], face)
        self.assertTrue(view.solution)
        view.select((0, "entrance"))
        self.assertTrue(left.get_visible() and right.get_visible())

    def test_tree_drag_and_reset(self):
        tree, view, read, _ = self.editor(self.plan())
        model = tree.get_model()
        self.assertEqual(maze.TRAITS["guard"], model[0, 0, 0, 2][2])
        view.yaw, view.pitch = 0, math.pi/2
        view.pivot = 32, 0, -25
        view.scale = lambda *_: 5
        event = SimpleNamespace(button=1, type=None, x=view.area.get_allocated_width()/2, y=view.area.get_allocated_height()/2)
        view.press(view.area, event)
        event.x += 25
        view.drag(view.area, event)
        view.release(view.area, event)
        self.assertEqual(tuple(read().positions[0]["0"]), (37, -25))
        self.show_tree(tree)
        self.click_position(tree, (0, "0"), False)
        self.assertEqual(read().positions, [{"stairs": [-24, -23]}, {}])
        view.select((0, "stairs"))
        view.move((0, "stairs"), (-33, 14))
        self.assertEqual(tuple(read().positions[0]["stairs"]), (-33, 14))
        self.click_position(tree, (0, "stairs"), False)
        self.assertEqual(read().positions, [{}, {}])
