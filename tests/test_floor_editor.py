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

    def test_all_courtyards_offer_four_directions(self):
        for kind in maze.MAZE_COURTYARD_TYPES:
            with self.subTest(kind=kind):
                entry = maze._PlanRoom(kind)
                yard, = maze._design_group(entry, random.Random(7), "blue", None, False, False)
                self.assertEqual(len(yard["doors"]), 4)
                self.assertEqual({d["dir"] for d in yard["doors"]}, set(maze.DIR_ORDER))
                for door in yard["doors"]:
                    self.assertIn(door["cell"], yard["footprint"] - yard["interior"])
                    self.assertIn(maze._advance(door["cell"], door["dir"], -1), yard["interior"])
                    self.assertNotIn(maze._advance(door["cell"], door["dir"], 1), yard["footprint"])

    def test_maze_walls_follow_passages_and_direction(self):
        def walls(kind, enabled):
            plan = maze.DesignedPlan([[(kind, None, 1)]], [{}], [], passages=[{"0": enabled}])
            (floor,), _ = maze._design_rooms(plan, 42, "blue", False)
            room = next(r for r in floor if r["type"] == kind)
            blocks = block_map(maze.courtyard_ground_commands(
                "east", (0, 0), room["length"], room["width"], room["door_side"],
                random.Random(room["room_seed"]), kind, openings=maze._yard_openings(room), interior=False))
            # Compare internal wall positions, ignoring doors, paving and leaf colours.
            return {(x, z) for (x, y, z), block in blocks.items()
                    if y == 0 and ("leaves" in block or "brick" in block)}

        for kind in maze.ROUTE_MAZES:
            with self.subTest(kind=kind):
                original = walls(kind, [0, 1])
                self.assertTrue(original)
                for enabled in ([1, 0], [2, 3], [0, 1, 2], [0, 1, 2, 3], [3]):
                    self.assertNotEqual(walls(kind, enabled), original, enabled)
                self.assertEqual(walls(kind, [0, 1]), original)

    def test_extra_overgrown_passages_stay_reachable(self):
        kind = maze.MAZE_YARD5_FUNCTION_NAME
        for length in (23, 28):
            width = 28
            left, right = maze.library_r_extents(width)
            doors = [(1, 0)] + [maze.courtyard_exit(length, width, wall) for wall in maze.COURTYARD_EXITS]
            cells = {(f, r) for f in range(1, length+3) for r in range(left-1, right+2)}
            for count in (3, 4):
                with self.subTest(length=length, count=count):
                    lines = maze.courtyard_structure_commands(
                        "east", (0, 0), length, width, "far", kind, openings=doors[:count])
                    lines += maze.courtyard_ground_commands(
                        "east", (0, 0), length, width, "far", random.Random(42), kind, openings=doors[:count])
                    blocks = block_map(lines)
                    for f, r in doors[1:count]:
                        markers = {"entrance": (1, 0.5, 0), "exit": (f, 0.5, r)}
                        self.assertTrue(solution_path(blocks, [(kind, -2, 5, cells)], markers, {}))

    def test_passage_settings_saved_and_built(self):
        for kind, enabled in (("courtyard_type2", [2, 3]), ("courtyard_type3", [0]),
                              (maze.COURTYARD_FUNCTION_NAME, [2, 3]), (maze.COURTYARD4_FUNCTION_NAME, [2, 3]),
                              (maze.SHOOTING_RANGE, [1, 2, 3]), (maze.MINOTAUR_YARD, [2, 3]),
                              (maze.MAZE_YARD4_FUNCTION_NAME, [0, 1, 2, 3]),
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

    def corridor_distance(self, parts, start, finish):
        cells = set().union(*(r["interior"] for r in parts))
        cells.update(cell for r in parts for d in r["doors"] if d["used"] for cell in maze._door_cells(d))
        self.assertIn(start, cells)
        queue = [(start, 0)]
        cells.remove(start)
        for (x, z), steps in queue:
            if (x, z) == finish:
                return steps
            for dx, dz in maze.DIR_VECTORS.values():
                point = x+dx, z+dz
                if point in cells:
                    cells.remove(point)
                    queue.append((point, steps+1))
        self.fail(f"Disconnected corridor from {start} to {finish}")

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

    def example1(self):
        rows = [[("bedroom", None, 1), ("barracks", None, 1), ("kitchen", None, 1)], []]
        pins = [{"entrance": [-12, 0], "stairs": [34, 16], "0": [0, -4],
                 "1": [0, 11], "2": [17, 17]}, {"exit": [24, -21]}]
        return maze.DesignedPlan(rows, pins, [], treasury=False,
                                 facings=[{"0": "north", "1": "south", "2": "south"}, {}])

    def test_moved_stairs_avoid_detour_on_example1(self):
        plan = self.example1()
        # The bedroom and barracks share a long corridor with opposite openings.
        for x, steps in ((34, 26), (32, 24)):
            with self.subTest(x=x):
                plan.positions[0]["stairs"] = [x, 16]
                floor = maze._design_layout(plan, 42, "red", False)[0]
                self.assert_connected(floor)
                parts = [r for r in floor if "design_key" not in r]
                # Branch towards the stairs from the kitchen approach instead
                # of walking back to the entrance corridor to save one section.
                self.assertEqual(self.corridor_distance(parts, (17, 14), (x-3, 14)), steps)
                self.assertLess(sum(r["length"] for r in parts), 58 if x == 34 else 56)
                self.assertTrue(any({d["cell"] for d in r["doors"][2:]} == {(0, -2), (0, 2)}
                                    for r in parts if r["type"] == "corridor_type3"))

    def test_example1_living_room_step_keeps_short_stair_approach(self):
        rows = [[("bedroom", None, 1), ("barracks", None, 1), ("kitchen", None, 1),
                 ("pantry", None, 1), ("warehouse", None, 1)],
                [("library", (11, 11), 1), ("living_room", None, 1)]]
        pins = [{"entrance": [-8, 0], "stairs": [26, 16], "0": [0, -4],
                 "1": [0, 11], "2": [8, 17], "4": [8, -7]},
                {"exit": [31, -14], "0": [2, 14], "1": [2, -12]}]
        plan = maze.DesignedPlan(rows, pins, [], treasury=False,
                                 facings=[{"0": "north", "1": "south", "2": "south", "4": "north"},
                                          {"1": "north"}])

        def stair_approach(z):
            pins[1]["1"] = [2, z]
            rooms = maze._design_layout(plan, 42, "red", False)[1]
            self.assert_connected(rooms)
            parts = [r for r in rooms if "design_key" not in r]
            self.assertLessEqual(sum(r["length"] for r in parts), 72)
            self.assertTrue(all(r["length"] >= maze.CORRIDOR_MIN_LENGTH for r in parts))
            return self.corridor_distance(parts, (2, 8), (23, 14))

        # Both placements used to take 43 steps from the library to the stairs.
        self.assertLessEqual(stair_approach(-12), 39)
        self.assertLessEqual(stair_approach(-11), 43)

    def example1_with_courtyards(self):
        rows = [[("bedroom", None, 1), ("barracks", None, 1), ("kitchen", None, 1),
                 ("pantry", None, 1), ("warehouse", None, 1)],
                [("library", (11, 11), 1), ("living_room", None, 1), ("laboratory", None, 1),
                 ("warehouse", None, 1), ("courtyard_type4", None, 1), ("courtyard_type1", (5, 11), 1)], []]
        pins = [{"stairs": [26, 17], "entrance": [-8, 0], "0": [0, -4], "1": [0, 11],
                 "2": [8, 17], "4": [8, -7]},
                {"stairs": [26, -9], "0": [2, 14], "1": [4, -9], "2": [12, -21],
                 "3": [26, 0], "4": [31, 7], "5": [42, -7]}, {"exit": [27, -33]}]
        locked = {"type": "corridor_type3", "size": [3, 8], "face": "south", "position": [20, 7],
                  "sides": [["left", 7]], "side": "left", "enabled": [0, 1, 2], "automatic": True}
        plan = maze.DesignedPlan(rows, pins, [], False,
                                 facings=[{"0": "north", "1": "south", "2": "south", "4": "north"},
                                          {"1": "north", "3": "east", "5": "east"}, {}],
                                 passages=[{}, {"5": [3, 2]}, {}], yard_axes=[{}, {"5": "width"}, {}],
                                 corridors=[{}, {"corridor:1": locked}, {}])
        plan.preview_floor = 1
        return plan

    def test_example1_arched_courtyard_joins_l_shaped_yard(self):
        plan = self.example1_with_courtyards()
        _, view, read, _ = self.editor(plan)
        key = 1, "5"
        view.select(key)
        view.dragging = key, 42, -7
        view.offset = view.snap(key, -7, 4)
        self.assertEqual(view.offset, (-8, 4))
        view.release(view.area, SimpleNamespace(button=1))
        self.assertEqual(view.anchors[key], (34, -3))
        joined = read()
        floor = maze._design_layout(joined, 42, "red", False)[1]
        graph = self.assert_connected(floor)
        a, b = [i for i, room in enumerate(floor) if room["type"] in maze.JOINABLE_YARDS]
        self.assertIn(a, graph[b])
        # Turn west at the stair junction instead of looping north to Z=-20.
        turn, = [r for r in floor if r["type"].startswith("corridor_")
                 and any(d["cell"] == (34, -9) for d in r["doors"])]
        self.assertEqual({d["cell"] for d in turn["doors"] if d["used"]}, {(34, -9), (32, -16)})
        corridors = [r for r in floor if r["type"].startswith("corridor_")]
        passage = set().union(*(r["interior"] for r in corridors))
        passage.update(d["cell"] for r in corridors for d in r["doors"] if d["used"])
        self.assertTrue(all((x, -16) in passage for x in range(20, 35)))
        blocks = block_map(maze._maze_room_commands([floor[a], floor[b]], random.Random(42)))
        self.assertIn((34, -1, 3), blocks)
        for y in (0, 1):
            self.assertNotIn((34, y, 3), blocks)

        for position, passages in [([35, -3], {"5": [3, 2]}),  # misaligned
                                   ([34, -2], {"5": [3, 2]}),  # intersecting interiors
                                   ([34, -3], {"5": [2]}),  # closed opposite wall
                                   ([34, -3], {"4": [1], "5": [3]})]:  # isolated pair
            with self.subTest(position=position, passages=passages):
                joined.positions[1]["5"] = position
                joined.passages[1] = passages
                with self.assertRaises(maze._PlacementError):
                    maze._design_rooms(joined, 42, "red", False)

    def test_example1_fountain_faces_arched_courtyard_across_short_gap(self):
        plan = self.example1_with_courtyards()
        plan[1].append((maze.COURTYARD5_FUNCTION_NAME, (15, 15), 1))
        plan.positions[1]["5"] = [34, -3]
        plan.passages[1]["6"] = [0, 2]
        for centre, wall, length in ((-22, -14, 4), (-25, -17, 7)):
            with self.subTest(centre=centre):
                plan.positions[1]["6"] = [34, centre]
                floor = maze._design_layout(plan, 42, "red", False)[1]
                graph = self.assert_connected(floor)
                by_key = {r["design_key"]: i for i, r in enumerate(floor) if "design_key" in r}
                arches, fountain = by_key[1, "5"], by_key[1, "6"]
                self.assertIn(by_key[1, "4"], graph[arches])
                link, = graph[arches] & graph[fountain]
                self.assertEqual(floor[link]["type"], maze.CORRIDOR_FUNCTION_NAME)
                self.assertEqual(floor[link]["length"], length)
                self.assertEqual({d["cell"] for d in floor[link]["doors"]}, {(34, -9), (34, wall)})
                self.assertTrue(floor[by_key[1, "corridor:1"]]["fixed"])
                rooms = [floor[i] for i in (link, arches, fountain)]
                blocks = block_map(maze._maze_room_commands(rooms, random.Random(42)))
                for z in range(wall, -8):
                    self.assertIn((34, -1, z), blocks)
                    for y in (0, 1):
                        self.assertNotIn((34, y, z), blocks)

    def example3_gardens(self):
        garden = ("courtyard_type3", (15, 15), 1)
        arch = ("courtyard_type1", (5, 15), 1)
        rows = [("bedroom", None, 1), garden, garden, garden, garden,
                arch, arch, arch, ("courtyard_type5", (15, 15), 1), arch]
        pins = {"entrance": [-12, 0], "exit": [76, 1], "0": [0, -4], "1": [0, 10], "2": [32, 10],
                "3": [0, 42], "4": [32, 42], "5": [16, 42], "6": [0, 26], "7": [32, 26],
                "8": [16, 26], "9": [16, 10]}
        faces = {"0": "north", "1": "north", "2": "south", "3": "north",
                 "4": "west", "6": "west", "7": "west"}
        passages = {"1": [0, 3], "2": [3, 1], "3": [1, 3], "4": [1, 3], "5": [1, 3, 2],
                    "6": [1, 3], "7": [1, 3], "8": [2, 3], "9": [0, 1, 3, 2]}
        return rows, pins, faces, passages, dict.fromkeys(("5", "6", "7", "9"), "width")

    def test_example3_arch_between_gardens_closes_both_links_to_fountain(self):
        rows, pins, faces, passages, axes = self.example3_gardens()
        plan = maze.DesignedPlan([rows], [pins], [], False, facings=[faces], passages=[passages], yard_axes=[axes])
        floor = maze._design_layout(plan, 42, "red", False)[0]
        graph = self.assert_connected(floor)
        by_key = {r["design_key"][1]: i for i, r in enumerate(floor) if "design_key" in r}
        self.assertTrue({by_key["3"], by_key["4"]} <= graph[by_key["5"]])
        for key in ("5", "9"):
            link, = graph[by_key[key]] & graph[by_key["8"]]
            self.assertEqual(floor[link]["type"], maze.CORRIDOR_FUNCTION_NAME)
            self.assertEqual(floor[link]["length"], 4)

    def test_short_yard_link_needs_clear_span_and_an_external_door(self):
        yard = {"type": maze.COURTYARD_FUNCTION_NAME}
        a, b = dict(cell=(0, 0), dir="east"), dict(cell=(5, 0), dir="west")
        other = dict(cell=(15, 0), dir="east")
        for ports, blocked in [
                ([(yard, [a]), (yard, [b])], set()),
                ([(yard, [a, b])], set()),
                ([(yard, [a]), (yard, [b, other])], {(3, 0)}),
                ([(yard, [a]), ({"type": maze.MAZE_YARD_FUNCTION_NAME}, [b, other])], set())]:
            with self.subTest(ports=ports, blocked=blocked):
                self.assertFalse(maze._link_nearby_yards(ports, blocked, []))
                self.assertIn(a, ports[0][1])
                self.assertIn(b, ports[-1][1])

    def test_example1_warehouse_joins_long_corridors_on_middle_floor(self):
        rows = [[("bedroom", None, 1), ("barracks", None, 1), ("kitchen", None, 1),
                 ("pantry", None, 1), ("warehouse", None, 1)],
                [("library", (11, 11), 1), ("living_room", None, 1),
                 ("laboratory", None, 1), ("warehouse", None, 1)], []]
        pins = [{"entrance": [-8, 0], "stairs": [26, 16], "0": [0, -4],
                 "1": [0, 11], "2": [8, 17], "4": [8, -7]},
                {"stairs": [26, -9], "0": [2, 14], "1": [4, -9], "2": [12, -22], "3": [25, 0]},
                {"exit": [27, -33]}]
        plan = maze.DesignedPlan(rows, pins, [], treasury=False,
                                 facings=[{"0": "north", "1": "south", "2": "south", "4": "north"},
                                          {"1": "north", "3": "east"}, {}])
        for x, expected in ((26, (11, 73)), (27, (11, 74)), (30, (11, 77))):
            with self.subTest(x=x):
                pins[1]["3"] = [x, 0]
                rooms = maze._design_layout(plan, 42, "red", False)[1]
                self.assert_connected(rooms)
                parts = [r for r in rooms if "design_key" not in r]
                self.assertEqual((len(parts), sum(r["length"] for r in parts)), expected)
                junctions = [r for r in parts if r["type"] == "corridor_type3" and len(r["doors"]) == 4]
                self.assertEqual(len(junctions), 2)
                self.assertTrue(any((x-4, 1) in [d["cell"] for d in r["doors"]] for r in junctions))
                if x == 26:
                    locked = {f"corridor:{i}": maze._corridor_spec(r) for i, r in enumerate(junctions, 1)}
        plan.corridors[1] = locked
        rooms = maze._design_layout(plan, 42, "red", False)[1]
        self.assert_connected(rooms)
        self.assertEqual({r["design_key"][1]: maze._corridor_spec(r) for r in rooms if r.get("fixed")}, locked)
        self.assertLessEqual(sum(r["type"].startswith("corridor") for r in rooms), 10)

    def test_multiple_side_openings_rotate_and_match_preview(self):
        parts = maze._straight_with_branches((0, 0), "east", 16,
                                             [((4, 0), "north"), ((4, 0), "south"), ((11, 0), "north")])
        for face in maze.DIR_ORDER:
            with self.subTest(face=face):
                rooms = maze._transform_placements(parts, "east", face, (8, -2))
                room, = rooms
                passages = maze._preview_passages(rooms)["corridor_type3"]
                self.assertEqual(len(passages), 5)
                blocks = block_map(maze._maze_room_commands(rooms, random.Random(42)))
                openings = {d["cell"] for d in room["doors"]}
                self.assertEqual({(x, z) for _, (x, y, z), _, _ in passages}, openings)
                for x, z in room["footprint"] - room["interior"]:
                    for y in (0, 1):
                        self.assertEqual((x, y, z) not in blocks, (x, z) in openings)

    def test_barracks_move_windows_and_restore_clearance(self):
        plan = self.example1()
        for x, side, wall in ((16, -1, 5), (15, 1, -4), (10, 1, -4), (16, -1, 5)):
            with self.subTest(x=x):
                plan.positions[0]["2"] = (x, 5)
                floor = maze._design_layout(plan, 42, "red", False)[0]
                self.assert_connected(floor)
                barracks = next(r for r in floor if r["type"] == "barracks")
                self.assertEqual(barracks["barracks"]["window_side"], side)
                occupied = set().union(*(r["footprint"] for r in floor if r is not barracks))
                self.assertTrue(barracks["protected"].isdisjoint(occupied))
                blocks = block_map(maze._maze_room_commands(floor, random.Random(42)))
                for z in range(4, 19, 2):
                    self.assertEqual(blocks[wall, 1, z], "iron_bars")
                    self.assertIn((wall-7*side, z), barracks["protected"])

    def test_barracks_keep_each_window_with_a_free_side(self):
        plan = self.example1()
        for z, missing in ((12, set()), (5, {4, 6})):
            plan.positions[0].update({"0": (-8, z), "2": (10, 5)})
            floor = maze._design_rooms(plan, 42, "red", False)[0][0]
            room = next(r for r in floor if r["type"] == "barracks")
            blocks = block_map(maze.barracks_structure_commands(room["face"], room["origin"], room["barracks"]))
            windows = {(x, z) for (x, y, z), block in blocks.items() if y == 1 and block == "iron_bars"}
            self.assertEqual(windows, room["protected"] & room["footprint"])
            self.assertEqual({z for _, z in windows}, set(range(4, 19, 2)) - missing)
            for other in floor:
                if other is not room:
                    self.assertTrue(room["protected"].isdisjoint(other["footprint"]))

    def test_example1_kitchen_shares_wall_step_by_step_and_directly(self):
        plan = self.example1()
        plan.positions[0].update({"entrance": (-8, 0), "2": (10, 17)})
        _, view, read, _ = self.editor(plan)
        for x in (9, 8, 10, 8):
            view.move((0, "2"), (x, 17))
            self.assertEqual(read().positions[0]["2"], (x, 17))
        floor = maze._design_layout(read(), 42, "red", False)[0]
        self.assert_connected(floor)
        barracks, kitchen = [next(r for r in floor if r["type"] == kind) for kind in ("barracks", "kitchen")]
        shared = kitchen["footprint"] & barracks["footprint"]
        self.assertEqual(shared, {(5, z) for z in range(14, 21)})
        self.assertEqual(kitchen["kitchen"]["windows"], ["far"])
        blocks = block_map(maze._maze_room_commands(floor, random.Random(42)))
        self.assertEqual(blocks[8, 1, 20], "iron_bars")
        self.assertTrue(all(blocks[x, 1, z] != "iron_bars" for x, z in shared))
        view.move((0, "2"), (7, 17))
        self.assertEqual(read().positions[0]["2"], (8, 17))

    def test_edited_windows_relocate_with_furniture_and_close_when_enclosed(self):
        for kind, seed in (("bedroom", 0), ("library", 5), ("kitchen", 0), ("living_room", 2)):
            with self.subTest(kind=kind):
                plan = maze.DesignedPlan([[(kind, None, 1)]], [{"0": (0, 0)}], [], False,
                                         facings=[{"0": "east"}])
                floor = maze._design_rooms(plan, seed, "red", False)[0][0]
                room = next(r for r in floor if r["type"] == kind)
                original = room["protected"].copy()
                self.assertTrue(original)
                maze._fit_floor_windows(plan, 0, floor, seed, "red", [{"footprint": original}])
                self.assertTrue(room["protected"])
                self.assertTrue(room["protected"].isdisjoint(original))
                wall = room["protected"] & room["footprint"]
                if kind == "library":
                    layout = room[kind]
                    self.assertNotIn((room["length"] + 1, 0), layout["shelf_cells"])
                if kind == "kitchen":
                    self.assertIn((6, 0), room[kind]["crafting_tables"])
                if kind == "living_room":
                    layout = room[kind]
                    self.assertTrue(set(layout["windows"]).isdisjoint(p["wall"] for p in layout["paintings"]))
                    self.assertEqual(set(layout["windows"]), {b["wall"] for b in layout["banners"]})
                for face in maze.DIR_ORDER:
                    rotated, = maze._transform_placements([room], "east", face, (0, 0))
                    blocks = block_map(maze._room_build_commands(rotated, random.Random(seed), interior=False))
                    bars = {(x, z) for (x, y, z), block in blocks.items() if block == "iron_bars"}
                    self.assertEqual(bars, rotated["protected"] & rotated["footprint"])
                    self.assertEqual(len(bars), len(wall))
                obstacles = maze._around(room["footprint"], 1) - room["footprint"]
                maze._fit_floor_windows(plan, 0, floor, seed, "red", [{"footprint": obstacles}])
                self.assertFalse(room["protected"])
                lines = maze._room_build_commands(room, random.Random(seed), interior=False)
                self.assertFalse(any("iron_bars" in line for line in lines))

    def test_relocated_kitchen_window_preserves_pantry_door(self):
        plan = maze.DesignedPlan([[("kitchen", None, 1), ("pantry", None, 1)]],
                                 [{"0": (0, 0)}], [], False)
        floor = maze._design_rooms(plan, 0, "red", False)[0][0]
        kitchen, pantry = [next(r for r in floor if r["type"] == kind) for kind in ("kitchen", "pantry")]
        original = kitchen["protected"].copy()
        maze._fit_floor_windows(plan, 0, floor, 0, "red", [{"footprint": original}])
        self.assertTrue(kitchen["protected"].isdisjoint(pantry["footprint"] | original))
        self.assertEqual(kitchen["doors"][1]["cell"], pantry["doors"][0]["cell"])
        self.assertTrue(kitchen["kitchen"]["crafting_tables"])

    def test_compact_floor_moves_and_notifications(self):
        _, view, read, _ = self.editor(self.example1())
        for key, point in (("1", (-4, 11)), ("0", (-4, -4)), ("2", (11, 5)), ("stairs", (10, 15))):
            view.move((0, key), point)
            self.assertEqual(read().positions[0][key], point)
        floor, upper = maze._design_layout(read(), 42, "red", False)
        self.assert_connected(floor)
        self.assert_connected(upper)
        self.assertEqual(maze._maze_bounds(floor), (-12, -6, 14, 20))
        view.move((0, "2"), (4, 5))
        view.move((0, "2"), (3, 5))
        self.assertEqual(read().positions[0]["2"], (4, 5))
        message = self.notify.call_args.args[0]
        for token in ("X=0", "Z=3", maze.ROOM_LABELS["barracks"].capitalize(),
                      maze.ROOM_LABELS["kitchen"].capitalize(), maze.tr("пересекаются", "overlap")):
            self.assertIn(token, message)

    def test_report_door_offset_and_upper_floor_reservation(self):
        plan = self.example1()
        plan.positions[0].update({"1": (-4, 11), "0": (8, -4), "2": (8, 5), "stairs": (2, -5)})
        lower, upper = maze._design_layout(plan, 42, "red", False)
        self.assert_connected(upper)
        hall, = [r for r in upper if r["type"] == "corridor_type4"]
        self.assertEqual(hall["length"], 4)
        plan.positions[1]["exit"] = (-4, -12)  # Block the remaining end of the short hall.
        with self.assertRaises(maze._NoPassage) as caught:
            maze._design_layout(plan, 42, "red", False)
        self.assertEqual(caught.exception.level, 1)
        self.assertIn(maze.tr("Вход", "Entrance"), str(caught.exception))
        self.assertIn("X=-1", str(caught.exception))
        plan.positions[1]["exit"] = [24, -21]
        plan.positions[0].update({"stairs": (2, -6), "2": (7, 5)})
        lower, upper = maze._design_layout(plan, 42, "red", False)
        self.assert_connected(lower)
        self.assertTrue(any({(8, -2), (7, 2)} <= {d["cell"] for d in r["doors"] if d["used"]}
                            for r in lower if r["type"] == "corridor_type3"))
        plan.positions[0]["2"] = (7, 6)
        with self.assertRaises(maze._NoPassage) as caught:
            maze._design_layout(plan, 42, "red", False)
        for token in ("(8, 0)", "(7, 1)", "4"):
            self.assertIn(token, str(caught.exception))

    def test_two_stairs_compare_reverse_order_for_each_hall_pair(self):
        pins = {"stairs": [20, -13], "stairs:2": [1, -2]}
        plan = maze.DesignedPlan([[], []], [pins, {}], [], False, stair_keys=[list(pins)])
        floors, bounds = maze._design_rooms(plan, 3, "red", False)
        parts, doors = maze._best_design_corridors(floors[0], bounds[0], 0)
        for door in doors:
            door["used"] = True
        self.assert_connected(parts + floors[0])
        self.assertLessEqual(maze._corridor_score(parts)[0], 80)
        self.assertLess(sum(r["length"] for r in parts), 75)

    def test_three_stairs_with_two_blocked_hall_ends(self):
        pins = {"stairs": [-25, 0], "stairs:2": [0, 0], "stairs:3": [25, 0]}
        plan = maze.DesignedPlan([[], []], [pins, {}], [], False, stair_keys=[list(pins)])
        floors, bounds = maze._design_rooms(plan, 3, "red", False)
        # Both eastern approaches are reserved by objects on the other floor.
        for x in (9, 34):
            bounds[0].append((x, -6, x, -6, True, (1, "exit")))
        parts, doors = maze._best_design_corridors(floors[0], bounds[0], 0)
        for door in doors:
            door["used"] = True
        self.assert_connected(parts + floors[0])
        halls = [r for r in parts if r["type"] == "corridor_type4"]
        self.assertEqual(len(halls), 3)
        for hall in halls[1:]:
            self.assertTrue(hall["doors"][1]["used"])

    def test_passage_can_reach_turn_from_another_direction(self):
        goal = (-16, 5)
        blocked = {(x, z) for x in range(-18, 0) for z in range(-4, 5)}
        path = maze._passage_path((0, 0), {goal}, blocked, goal, (-18, -4, 11, 7), "east",
                                  maze._around([goal], 3))
        self.assertEqual(path[0], goal)
        # Starting east would force the path back across its first span.
        self.assertEqual(path[-3:], [(4, -4), (0, -4), (0, 0)])

    def test_edited_corridors_do_not_draw_random_numbers(self):
        rooms, bounds = maze._design_rooms(self.plan(), 3, "blue", False, 0)
        for level, floor in enumerate(rooms):
            parts, _ = maze._best_design_corridors(floor, bounds[level], level)
            self.assertNotIn("corridor_type5", [r["type"] for r in parts])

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

    def test_unobstructed_bends_and_offset_doors_take_shortest_path(self):
        for corner, xs, zs in ((True, range(3, 16), range(3, 16)), (False, range(4, 17), range(8))):
            for x in xs:
                for z in zs:
                    with self.subTest(corner=corner, x=x, z=z):
                        rooms = [maze._room_geometry("laboratory", "west", (1, 0), 5, 5),
                                 maze._room_geometry("laboratory", "south" if corner else "east",
                                                     (x, z-1) if corner else (x-1, z), 5, 5)]
                        parts, doors = maze._best_design_corridors(rooms, [], 0)
                        for door in doors:
                            door["used"] = True
                        self.assert_connected(rooms + parts)
                        self.assertEqual(self.corridor_distance(parts, (0, 0), (x, z)), x+z)
                        if not corner and (x, z) == (10, 2):
                            self.assertEqual(len(parts), 2)
                            self.assertEqual(parts[0]["type"], maze.CORRIDOR3_FUNCTION_NAME)
                            self.assertFalse(any(d["used"] for d in parts[0]["doors"][:2]))
                        # Verify a monotone path in the generated blocks, including both thresholds.
                        blocks = block_map(maze._maze_room_commands(parts + rooms, random.Random(42), interior=False))
                        reached = {(-1, 0)}
                        for u in range(x+1):
                            for v in range(z+1):
                                if ((u-1, v) in reached or (u, v-1) in reached) and (u, -1, v) in blocks:
                                    if (u, 0, v) not in blocks and (u, 1, v) not in blocks:
                                        reached.add((u, v))
                        self.assertIn((x, z), reached)

    def test_junction_and_bend_specs_rotate_and_validate(self):
        for kind, size, extra in [
                ("corridor_type2", [7, 7], {"positions": [3, 5, 2, 6]}),
                ("corridor_type2", [10, 4], {"positions": [9, 2, 2, 3]}),
                ("corridor_type5", [3, 4, 12], {"side": "left"}),
                ("corridor_type5", [5, 12, 6], {"side": "right"}),
                ("corridor_type5", [4, 8], {})]:
            for face in maze.DIR_ORDER:
                with self.subTest(size=size, face=face):
                    spec = dict(type=kind, face=face, size=size, position=[-9, 3],
                                enabled=list(range(4 if kind == "corridor_type2" else 2)), **extra)
                    room = maze._fixed_corridor(spec, 0, "corridor:1")
                    for door in room["doors"]:
                        door["used"] = True
                    saved = maze._corridor_spec(room)
                    self.assertEqual({k: saved[k] for k in spec}, spec)
                    rotated, = maze._transform_placements([room], face, maze.LEFT_DIRECTIONS[face], (7, -4))
                    blocks = block_map(maze._maze_room_commands([rotated], random.Random(42), interior=False))
                    self.assertEqual({(x, z) for x, y, z in blocks if y == -1}, rotated["footprint"])
                    openings = {d["cell"] for d in rotated["doors"]}
                    for x, z in rotated["footprint"] - rotated["interior"]:
                        for y in (0, 1):
                            self.assertEqual((x, y, z) not in blocks, (x, z) in openings)
        for kind, size, extra in [("corridor_type5", [4, 4, 7], {}), ("corridor_type5", [3, 8, 13], {}),
                                  ("corridor_type2", [7, 4], {"positions": [2, 3, 4, 2]}),
                                  ("corridor_type2", [5, 5], {"positions": [2, 2, 3]})]:
            with self.assertRaises(ValueError):
                maze._fixed_corridor(dict(type=kind, size=size, face="east", position=[0, 0],
                                          enabled=[0, 1], **extra), 0, "corridor:1")

    def test_compact_junction_connects_four_offset_doors_without_crossing_obstacles(self):
        ports = [dict(cell=cell, dir=face) for cell, face in
                 [((0, 3), "east"), ((8, 5), "west"), ((2, 0), "south"), ((6, 8), "north")]]
        part, = maze._passage_sections(ports, set(), (-10, -10, 18, 18))
        self.assertEqual(part["type"], maze.CORRIDOR2_FUNCTION_NAME)
        self.assertEqual({d["cell"] for d in part["doors"] if d["used"]}, {p["cell"] for p in ports})
        self.assertIsNone(maze._compact_passage(ports, {(4, 4)}))
        for cell, face, obstacle in [((8, 7), "north", (8, 4)), ((10, 2), "west", (6, 1))]:
            pair = [dict(cell=(0, 0), dir="east"), dict(cell=cell, dir=face)]
            self.assertIsNone(maze._compact_passage(pair, maze._around([obstacle], 1)))

    def test_flush_connection_does_not_cross_obstacle(self):
        ports = [dict(cell=(0, 0), dir="east"), dict(cell=(8, 0), dir="west")]
        blocked = maze._around([(4, 0)], 1)
        sections = maze._passage_sections(ports, blocked, (-16, -16, 24, 16))
        self.assertTrue(all((4, 0) not in r["interior"] for r in sections))
        self.assertTrue(any(r["type"] == "corridor_type2" for r in sections))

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

    def test_short_door_approach_turns_without_a_detour(self):
        for direction in maze.DIR_ORDER:
            for distance in (5, 6, 7):
                with self.subTest(direction=direction, distance=distance):
                    corner = (0, 0)
                    end = maze._advance(corner, direction, distance)
                    side = maze.LEFT_DIRECTIONS[direction]
                    links = {corner: {side: None, direction: end},
                             end: {maze.OPPOSITE_DIRECTIONS[direction]: corner, direction: None}}
                    turn, = maze._passage_templates(links)
                    self.assertEqual(turn["type"], maze.CORRIDOR3_FUNCTION_NAME)
                    self.assertEqual(turn["length"], distance + 3)
                    self.assertEqual({d["cell"] for d in turn["doors"] if d["used"]},
                                     {maze._advance(corner, side, 2), maze._advance(end, direction, 2)})
                    fixed = maze._fixed_corridor(maze._corridor_spec(turn), 0, "corridor:1")
                    self.assertEqual(fixed["footprint"], turn["footprint"])

    def test_short_link_between_fixed_corners_needs_a_detour(self):
        for distance in (5, 6, 7):
            a, b = (0, 0), (distance, 0)
            links = {a: {"north": None, "east": b}, b: {"west": a, "south": None}}
            with self.subTest(distance=distance), self.assertRaises(maze._NoPassage):
                maze._passage_templates(links)

    def test_connected_corridors_and_attached_pantry(self):
        kinds = set()
        for seed in range(8):
            plan = self.plan() if seed else maze.DesignedPlan(self.rows, [{}, {}])
            floors = maze._design_layout(plan, seed, "blue", False)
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

        bend = maze._room_geometry("corridor_type5", "east", (0, 0), 8, 3, turn_side="right", second_length=12)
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
            for door in (d for d in yard["doors"] if d["used"]):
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
        self.assert_mazes_separate_stairs(floor)

    def assert_mazes_separate_stairs(self, floor):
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

    def example1_with_fountain(self):
        plan = self.example1_with_courtyards()
        plan[1].append((maze.COURTYARD5_FUNCTION_NAME, (15, 15), 1))
        plan.positions[1].update({"5": [34, -3], "6": [34, -26]})
        plan.passages[1]["6"] = [0, 2]
        return plan

    def test_add_maze3_to_example1_second_floor(self):
        plan = self.example1_with_fountain()
        tree, view, read, button = self.editor(plan)
        tree.set_cursor((1,))
        choices = self.menu_choices(button(maze.tr("Добавить комнату", "Add room")))
        choices[maze.ROOM_LABELS[maze.MAZE_YARD3_FUNCTION_NAME].capitalize()].clicked()
        self.assertEqual(view.active, (1, "7"), self.notify.call_args)
        self.assertFalse(view.solution_warning)
        updated = read()
        self.assertEqual(updated[1][-1][0], maze.MAZE_YARD3_FUNCTION_NAME)
        self.assertEqual(updated.corridors, plan.corridors)
        # With the fountain closer to the arches, the exit must be routed first.
        for z in (-26, -22):
            with self.subTest(z=z):
                updated.positions[1]["6"] = [34, z]
                floor = maze._design_layout(updated, 42, "red", False)[1]
                self.assertTrue(any(r.get("fixed") and r["anchor"] == (20, 7) for r in floor))
                self.assert_mazes_separate_stairs(floor)
        button(maze.tr("Отменить действие", "Undo")).clicked()
        self.assertEqual(read()[1], plan[1])

    def test_close_maze3_exit_on_example1_second_floor(self):
        plan = self.example1_with_fountain()
        plan[1].append((maze.MAZE_YARD3_FUNCTION_NAME, (34, 34), 1))
        plan.positions[1]["7"] = [94, -39]
        plan.passages[1]["7"] = [0, 1]
        _, view, read, button = self.editor(plan)
        key = (1, "7")
        view.select(key)
        checks = [check for _, check in view.passage_controls.values()]
        self.assertEqual([i for i, c in enumerate(checks) if maze.tr("Выход", "Exit") in c.get_label()], [1])
        self.click_passage(view, 1)
        updated = read()
        self.assertEqual(updated.passages[1]["7"], [0], self.notify.call_args)
        self.assertEqual(updated.positions, plan.positions)
        self.assertEqual(updated.corridors, plan.corridors)
        self.assertEqual([normal[-1] for normal in view.selected_passages().values()], ["entrance"])
        self.assertTrue(view.solution)
        self.assertFalse(view.solution_warning)
        floor = maze._design_layout(updated, 42, "red", False)[1]
        graph = self.assert_connected(floor)
        yard = next(i for i, r in enumerate(floor) if r.get("design_key") == key)
        self.assertEqual(len(graph[yard]), 1)
        button(maze.tr("Отменить действие", "Undo")).clicked()
        self.assertEqual(read().passages[1]["7"], [0, 1])

    def test_open_maze3_exit_towards_example1_fountain(self):
        plan = self.example1_with_fountain()
        plan[1].append((maze.MAZE_YARD3_FUNCTION_NAME, (34, 34), 1))
        plan.positions[1]["7"] = [63, -21]
        plan.passages[1].update({"6": [0, 2, 3, 1], "7": [0]})
        _, view, read, _ = self.editor(plan)
        view.select((1, "7"))
        self.click_passage(view, 1)
        updated = read()
        self.assertEqual(updated.passages[1]["7"], [0, 1], self.notify.call_args)
        self.assertEqual(updated.passages[1]["6"], plan.passages[1]["6"])
        self.assertEqual(updated.positions, plan.positions)
        self.assertEqual(updated.corridors, plan.corridors)
        self.assertFalse(view.solution_warning)
        floor = maze._design_layout(updated, 42, "red", False)[1]
        self.assert_mazes_separate_stairs(floor)
        link, = [r for r in floor if {d["cell"] for d in r["doors"] if d["used"]}
                 == {(42, -26), (46, -20)}]
        self.assertEqual(link["type"], maze.CORRIDOR3_FUNCTION_NAME)
        self.assertEqual(link["length"], 9)
        path = [(x, z) for x, y, z in view.solution]
        self.assertLess(path.index((46, -20)), path.index((42, -26)))

    def test_timeout_adding_maze_keeps_plan_preview_and_history(self):
        tree, view, read, button = self.editor(maze.DesignedPlan([[], []], [{}, {}], None, False))
        tree.set_cursor((1,))
        before = read()
        active, footprints = view.active, view.footprints.copy()
        choices = self.menu_choices(button(maze.tr("Добавить комнату", "Add room")))
        with patch.object(maze, "MOVE_TIMEOUT_SECONDS", 0):
            choices[maze.ROOM_LABELS[maze.MAZE_YARD3_FUNCTION_NAME].capitalize()].clicked()
        self.assertIn(maze.tr("отменено", "cancelled"), self.notify.call_args.args[0])
        self.assertEqual(read(), before)
        self.assertEqual(read().auto_yards, before.auto_yards)
        self.assertEqual((view.active, view.footprints), (active, footprints))
        self.assertFalse(button(maze.tr("Отменить действие", "Undo")).get_sensitive())

    def test_reversed_arena_moves_button_and_lock(self):
        for pinned in (False, True):
            plan = self.overgrown_plan()
            if not pinned:
                del plan.positions[1]["exit"]
            plan.passages[1]["0"] = [1, 0]
            rooms, _ = maze._plan_maze_for_build(3, "east", None, room_plan=plan, dungeon=True)
            arena = next(r for r in rooms if r["type"] == maze.MINOTAUR_YARD)
            blocks = block_map(maze._maze_room_commands(rooms, random.Random(3)))
            outlet, entry = (d for d in arena["doors"] if d["used"])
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

    def test_empty_plan_bedroom_opens_at_corridor_midpoint(self):
        plan = maze.empty_room_plan()
        for dungeon in (False, True):
            preview, = maze._design_layout(plan, 42, "red", dungeon)
            build, _ = maze._plan_maze_for_build(42, "south", None, room_plan=plan, dungeon=dungeon)
            for rooms in (preview, build):
                with self.subTest(dungeon=dungeon, preview=rooms is preview):
                    self.assertCountEqual([room["type"] for room in rooms],
                                          ["bedroom", "corridor_type1", "corridor_type1", "corridor_type3"])
                    portals = {d["role"]: d["cell"] for r in rooms for d in r["doors"] if d["role"]}
                    bedroom = next(r for r in rooms if r["type"] == "bedroom")
                    door, = bedroom["doors"]
                    corridor = next(r for r in rooms if r["type"] == "corridor_type3")
                    self.assertEqual(door["cell"], corridor["doors"][2]["cell"])
                    middle = tuple((a+b)//2 for a, b in zip(portals["entrance"], portals["exit"]))
                    self.assertEqual(maze._advance(door["cell"], door["dir"], 2), middle)
            blocks = block_map(maze._maze_room_commands(build, random.Random(42)))
            bedroom = next(r for r in build if r["type"] == "bedroom")
            x, z = bedroom["doors"][0]["cell"]
            self.assertEqual(blocks[x, 1, z], "oak_door")
            x, z = maze._advance((x, z), bedroom["face"], 4)
            self.assertEqual(blocks[x, 1, z], "stone_bricks" if dungeon else "iron_bars")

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
            self.notify = Mock()
            pane, read, reset, _ = maze._plan_columns(
                Gtk, dialog, plan, title, seed, selectors, self.notify, preview_settings)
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

    def test_slow_move_interrupts_path_search_and_preserves_undo(self):
        _, view, read, button = self.editor(self.example1())
        key = 0, "stairs"
        view.select(key)
        before = read()
        path = maze._passage_path

        def slow_search(*args, **kwargs):
            clock.return_value += maze.MOVE_TIMEOUT_SECONDS
            path(*args, **kwargs)
            self.fail("Path search continued past the move deadline")

        self.notify.reset_mock()
        with patch.object(maze, "monotonic", return_value=10) as clock, \
                patch.object(maze, "_passage_path", side_effect=slow_search) as search:
            view.move(key, (32, 16), face="west")
        search.assert_called_once()
        self.notify.assert_called_once()
        message = self.notify.call_args.args[0]
        for token in (maze.tr("Этаж 1", "Floor 1"), maze.tr("Лестница", "Stairs"),
                      "X=32", "Z=16", str(maze.MOVE_TIMEOUT_SECONDS), maze.tr("отменено", "cancelled")):
            self.assertIn(token, message)
        self.assertEqual(read().positions, before.positions)
        self.assertEqual(read().facings, before.facings)
        self.assertEqual(view.anchors[key], (34, 16))
        undo = button(maze.tr("Отменить действие", "Undo"))
        self.assertFalse(undo.get_sensitive())
        view.move(key, (32, 16))
        self.assertEqual(view.anchors[key], (32, 16))
        undo.clicked()
        self.assertEqual(read().positions, before.positions)

    def test_drop_paints_room_before_routing_and_rolls_back_on_error(self):
        plan = maze.DesignedPlan([[("library", (7, 9), 1)]], [{"0": (32, -25)}], [], False)
        with patch.dict("os.environ", MINOTAURUS_SOFTWARE="1"):
            tree, view, read, _ = self.editor(plan)
        dialog = self.fields.dialog
        dialog.add(tree.get_toplevel())
        dialog.show_all()
        key = 0, "0"
        view.select(key)
        original = list(view.render_layers())
        painted = []

        def record_frame(*_):
            painted.append((view.offset, list(view.render_layers())))

        view.area.connect_after("draw", record_frame)
        view.dragging = key, 32, -25
        view.offset = 5, -2

        def reject(*args):
            self.assertTrue(painted)
            offset, layers = painted[-1]
            self.assertEqual(offset, (5, -2))
            self.assertNotEqual(layers, original)
            for (index, blocks, _), (_, moved, _) in zip(original, layers):
                for block, new in zip(blocks, moved):
                    x, y, z = block[:3]
                    if index != 4 and (round(x), round(z)) in view.footprints[key]:
                        self.assertEqual(new, (x+5, y, z-2, *block[3:]))
                    else:
                        self.assertEqual(new, block)
            raise ValueError("blocked")

        with patch.object(maze, "_editor_geometry", side_effect=reject) as route:
            view.release(view.area, SimpleNamespace(button=1))
        route.assert_called_once()
        self.assertEqual(list(view.render_layers()), original)
        self.assertEqual(view.offset, (0, 0))
        self.assertEqual(tuple(read().positions[0]["0"]), (32, -25))

    def test_slow_snap_cancels_drag_without_retry_on_release(self):
        pins = {"entrance": [-21, -13], "exit": [15, -13], "0": [-13, -1]}
        plan = maze.DesignedPlan([[("bedroom", None, 1)]], [pins], [], treasury=False)
        _, view, read, _ = self.editor(plan, "3")
        key = 0, "0"
        original = view.passages
        view.select(key)
        view.dragging = key, -13, -1
        view.offset = (0, -4)
        self.notify.reset_mock()
        with patch.object(maze, "MOVE_TIMEOUT_SECONDS", 0):
            view.offset = view.snap(key, 0, -7)
        self.assertIsNone(view.dragging)
        self.assertEqual(view.offset, (0, 0))
        view.release(view.area, SimpleNamespace(button=1))
        self.notify.assert_called_once()
        self.assertIs(view.passages, original)
        self.assertEqual(tuple(read().positions[0]["0"]), (-13, -1))

        # A successful snap is temporary until the release has also been checked.
        view.dragging = key, -13, -1
        view.offset = view.snap(key, 0, -7)
        self.assertIsNot(view.passages, original)
        with patch.object(maze, "MOVE_TIMEOUT_SECONDS", 0):
            view.release(view.area, SimpleNamespace(button=1))
        self.assertIsNone(view.joined)
        self.assertIs(view.passages, original)
        self.assertEqual(tuple(read().positions[0]["0"]), (-13, -1))

    def test_timeout_during_preview_restores_manual_placement(self):
        plan = maze.DesignedPlan([[("library", (7, 9), 1)]], [{"0": (32, -25)}], [], False)
        _, view, read, _ = self.editor(plan)
        before = read()
        passages = maze._preview_passages

        def slow_preview(*args):
            clock.return_value += maze.MOVE_TIMEOUT_SECONDS
            return passages(*args)

        with patch.object(maze, "monotonic", return_value=10) as clock, \
                patch.object(maze, "_preview_passages", side_effect=slow_preview) as preview:
            view.move((0, "0"), None)
        preview.assert_called_once()
        self.assertIn(maze.tr("отменено", "cancelled"), self.notify.call_args.args[0])
        self.assertEqual(read().positions, before.positions)
        self.assertEqual(read().saved_positions, before.saved_positions)
        self.assertEqual(view.anchors[0, "0"], (32, -25))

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

    def test_swap_new_maze_passages(self):
        rows = [(maze.MAZE_YARD_FUNCTION_NAME, None, 1)]
        _, view, read, button = self.editor(maze.DesignedPlan([rows], [{}], []))
        view.select((0, "0"))
        for index in (2, 3, 0, 1):
            self.click_passage(view, index)
        self.assertEqual(read().passages, [{"0": [2, 3]}])
        button(maze.tr("Поменять вход и выход", "Swap entrance and exit")).clicked()
        self.assertEqual(read().passages, [{"0": [3, 2]}])
        self.assertEqual([v[-1] for v in view.selected_passages().values()], ["exit", "entrance"])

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

    def wait_for_optimization(self):
        from gi.repository import GLib

        dialog = self.fields.dialog
        self.assertFalse(dialog.get_sensitive())
        deadline = GLib.get_monotonic_time() + 10_000_000
        while not dialog.get_sensitive():
            self.assertLess(GLib.get_monotonic_time(), deadline)
            GLib.MainContext.default().iteration(True)

    def test_optimize_visible_floor_save_build_and_undo(self):
        plan = maze.DesignedPlan([[], []], [{}, {}], [], False)
        tree, view, read, button = self.editor(plan)
        tree.set_cursor((1,))
        before = maze._design_layout(plan, 42, "red", False)
        optimize = button(maze.tr("Оптимизировать коридоры", "Optimize corridors"))
        optimize.clicked()
        self.wait_for_optimization()
        updated = read()
        self.assertIsNone(updated.optimized_routes[0])
        self.assertTrue(updated.optimized_routes[1], self.notify.call_args)
        self.assertEqual(updated.positions, plan.positions)
        self.assertEqual(updated.corridors, plan.corridors)
        self.assertEqual(view.floor_number, 2)
        after = maze._design_layout(updated, 42, "red", False)
        self.assertEqual(before[0], after[0])
        self.assert_connected(after[1])
        self.assertLess(maze._corridor_score(after.routed[1])[0], maze._corridor_score(before.routed[1])[0])
        self.assertIn("→", self.notify.call_args.args[0])
        with TemporaryDirectory() as folder:
            path = Path(folder) / "plans.json"
            maze.save_room_plans(path, {"A": maze.SavedRoomPlan(updated, 42)}, "A")
            saved, name = maze.load_room_plans(path)
            worker = maze.DesignedPlan(**json.loads(json.dumps(maze._plan_payload(saved[name].floors))))
        self.assertEqual(maze._design_layout(worker, 42, "red", False), after)
        built, _ = maze._plan_maze_for_build(42, "east", None, room_plan=worker)
        self.assertEqual(len([r for r in built if r["type"] in maze._CORRIDOR_NAMES]),
                         sum(r["type"] in maze._CORRIDOR_NAMES for floor in after for r in floor))
        # A new seed changes the generated stairs and invalidates the old route.
        self.assertEqual(maze._design_layout(worker, 3, "red", False),
                         maze._design_layout(plan, 3, "red", False))
        optimize.clicked()
        self.wait_for_optimization()
        self.assertIn(maze.tr("План остался прежним", "plan is unchanged"), self.notify.call_args.args[0])
        button(maze.tr("Отменить действие", "Undo")).clicked()
        self.assertEqual(read().optimized_routes, [None, None])
        button(maze.tr("Повторить действие", "Redo")).clicked()
        self.assertEqual(read().optimized_routes, updated.optimized_routes)

    def test_optimize_all_floors_is_one_edit(self):
        plan = maze.DesignedPlan([[], []], [{}, {}], [], False)
        with patch.object(maze.random, "getrandbits", return_value=42):
            tree, _, read, button = self.editor(plan, "")
        menu = self.menu_choices(button(maze.tr("Варианты оптимизации", "Optimization options")))
        menu[maze.tr("Оптимизировать все этажи", "Optimize all floors")].clicked()
        self.wait_for_optimization()
        self.assertTrue(all(read().optimized_routes), self.notify.call_args)
        self.assertEqual(self.fields.seed.get_text(), "42")
        undo = button(maze.tr("Отменить действие", "Undo"))
        undo.clicked()
        self.assertEqual(read().optimized_routes, [None, None])
        self.assertEqual(self.fields.seed.get_text(), "")
        self.assertFalse(undo.get_sensitive())

        # The menu command must not change the scope of the main button.
        tree.set_cursor((1,))
        optimize = button(maze.tr("Оптимизировать коридоры", "Optimize corridors"))
        self.assertIn(maze.tr("этаж 2", "floor 2"), optimize.get_tooltip_text())
        optimize.clicked()
        self.wait_for_optimization()
        self.assertEqual(list(map(bool, read().optimized_routes)), [False, True])

    def test_optimization_start_failure_leaves_editor_usable(self):
        _, _, read, button = self.editor(maze.DesignedPlan([[]], [{}], [], False))
        with patch.object(maze, "ProcessPoolExecutor", side_effect=OSError("unavailable")):
            button(maze.tr("Оптимизировать коридоры", "Optimize corridors")).clicked()
        self.assertIn("unavailable", self.notify.call_args.args[0])
        self.assertTrue(self.fields.dialog.get_sensitive())
        self.assertEqual(read().optimized_routes, [None])

    def test_optimized_courtyards_keep_maze_and_locked_corridor(self):
        from itertools import islice

        plan = self.example1_with_fountain()
        plan[1].append((maze.MAZE_YARD3_FUNCTION_NAME, (34, 34), 1))
        plan.positions[1]["7"] = [63, -21]
        plan.passages[1].update({"6": [0, 2, 3, 1], "7": [0, 1]})
        before = maze._design_layout(plan, 42, "red", False)
        trials = maze._route_trials
        with patch.object(maze, "_route_trials", lambda *args: islice(trials(*args), 40)):
            optimized = maze._optimized_plan(plan, before, [1], 42, "red", False, lambda _: None)
        self.assertTrue(optimized.optimized_routes[1])
        restored = maze.DesignedPlan(**json.loads(json.dumps(maze._plan_payload(optimized))))
        after = maze._design_layout(restored, 42, "red", False)
        self.assert_mazes_separate_stairs(after[1])
        self.assertLess(maze._corridor_score(after.routed[1])[0], maze._corridor_score(before.routed[1])[0])

        def anchors(floor):
            return {r["design_key"]: (r["footprint"], [d["cell"] for d in r["doors"] if d["used"]])
                    for r in floor if "design_key" in r}

        self.assertEqual(anchors(before[1]), anchors(after[1]))
        self.assertEqual(before[0], after[0])
        self.assertEqual(before[2], after[2])

    def test_optimize_example3_removes_detour_around_joined_yards(self):
        from itertools import islice

        # The north and south gates are connected both around the gardens
        # and through the fountain. The south gate opens into a locked bend.
        rows, pins, faces, passages, axes = self.example3_gardens()
        del pins["exit"]
        pins.update({"stairs": [39, 63], "entrance": [-17, -4], "0": [-9, -13]})
        faces["stairs"] = "east"
        passages["5"].append(0)
        bend = {"side": "right", "sides": [], "type": "corridor_type5", "size": [3, 12],
                "face": "west", "position": [20, 51], "enabled": [0, 1]}
        plan = maze.DesignedPlan([rows, []], [pins, {}], [], False, facings=[faces, {}],
                                 passages=[passages, {}], corridors=[{"corridor:2": bend}, {}],
                                 yard_axes=[axes, {}])
        before = maze._design_layout(plan, 42, "red", False)
        trials = maze._route_trials
        with patch.object(maze, "_route_trials", lambda *args: islice(trials(*args), 8)):
            optimized = maze._optimized_plan(plan, before, [0], 42, "red", False, lambda _: None)
        restored = maze.DesignedPlan(**json.loads(json.dumps(maze._plan_payload(optimized))))
        after = maze._design_layout(restored, 42, "red", False)
        self.assert_connected(after[0])
        self.assertEqual(restored.corridors, plan.corridors)
        self.assertEqual(restored.passages, plan.passages)
        old_cycles, old_length, *_ = maze._route_score(before.routed[0])
        cycles, length, *_ = maze._route_score(after.routed[0])
        self.assertLess(cycles, old_cycles)
        self.assertLessEqual(length, old_length - 90)
        self.assertFalse(any((42, 26) in p["footprint"] for p in after.routed[0]))

    def test_example3_second_floor_uses_locked_corridors_without_stair_loop(self):
        from itertools import islice

        def hall(length, face, position, enabled):
            return dict(type="corridor_type4", size=[5, length], face=face, position=position,
                        side="left", sides=[], enabled=enabled)

        fixed = {
            "corridor:1": dict(type="corridor_type5", size=[3, 6], face="south", position=[53, 67],
                               side="right", sides=[], enabled=[0, 1]),
            "corridor:2": hall(10, "south", [33, 61], [1, 2]),
            "corridor:3": hall(6, "north", [55, 25], [0, 1, 2]),
            "corridor:4": hall(6, "north", [45, -6], [1, 2]),
        }
        plan = maze.DesignedPlan([[], [("living_room", None, 1)], []],
                                 [{"stairs": [39, 63]}, {"stairs": [38, -7], "0": [46, 25]}, {}], [], False,
                                 facings=[{"stairs": "east"}, {"stairs": "west", "0": "west"}, {}],
                                 corridors=[{}, fixed, {}])
        automatic = maze._design_layout(plan, 42, "red", False)
        # Reopen the old optimized route with a bypass from the lower stairs
        # around the living room. It must remain reproducible until optimized.
        rooms, bounds = maze._design_rooms(plan, 42, "red", False)
        plan.optimized_routes[1] = dict(
            signature=maze._route_signature(rooms[1], bounds[1], fixed, False), locks=list(fixed),
            halls=[], clearance=3, start=0, reverse=False, from_exit=False, short=False, split=True, refit=True)
        before = maze._design_layout(plan, 42, "red", False)
        trials = maze._route_trials
        with patch.object(maze, "_route_trials", lambda *args: islice(trials(*args), 8)):
            optimized = maze._optimized_plan(plan, before, [1], 42, "red", False, lambda _: None)
        restored = maze.DesignedPlan(**json.loads(json.dumps(maze._plan_payload(optimized))))
        after = maze._design_layout(restored, 42, "red", False)
        self.assertEqual(restored.corridors[1], fixed)
        self.assertEqual(restored.positions, plan.positions)
        self.assertGreater(maze._route_score(before.routed[1])[0], 0)
        for layout in (automatic, after):
            graph = self.assert_connected(layout[1])
            self.assertEqual(sum(map(len, graph)), 2 * (len(graph) - 1))
            self.assertEqual(maze._route_score(layout.routed[1])[:2], (0, 99))
            self.assertEqual({r["design_key"][1] for r in layout[1] if r.get("fixed")}, set(fixed))

    def test_optimize_second_floor_again_routes_through_joined_yards(self):
        plan = self.example1_with_fountain()
        plan[1].append((maze.MAZE_YARD3_FUNCTION_NAME, (34, 34), 1))
        plan.positions[1]["7"] = [63, -27]
        plan.passages[1].update({"6": [0, 2, 3, 1], "7": [0, 1]})
        # Best result of the older search. It still loops south of the first staircase.
        rooms, bounds = maze._design_rooms(plan, 42, "red", False)
        plan.optimized_routes[1] = dict(
            signature=maze._route_signature(rooms[1], bounds[1], plan.corridors[1], False),
            locks=["corridor:1"], halls=[0, 2, 0], clearance=3, start=2,
            reverse=True, from_exit=False, short=True, split=True, refit=True)
        before = maze._design_layout(plan, 42, "red", False)
        tree, view, read, button = self.editor(plan)
        tree.set_cursor((1,))
        with patch.object(maze, "OPTIMIZE_FLOOR_SECONDS", 3):
            button(maze.tr("Оптимизировать коридоры", "Optimize corridors")).clicked()
            self.wait_for_optimization()
        updated = read()
        self.assertTrue(updated.optimized_routes[1].get("via_yards"), self.notify.call_args)
        self.assertEqual(updated.corridors, plan.corridors)
        self.assertEqual(updated.positions, plan.positions)
        self.assertEqual(updated.passages, plan.passages)
        restored = maze.DesignedPlan(**json.loads(json.dumps(maze._plan_payload(updated))))
        after = maze._design_layout(restored, 42, "red", False)
        self.assert_mazes_separate_stairs(after[1])
        old_cycles, old_length, *_ = maze._route_score(before.routed[1])
        cycles, length, *_ = maze._route_score(after.routed[1])
        self.assertLess(cycles, old_cycles)
        self.assertLessEqual(length, old_length - 60)
        path = [(x, z) for x, y, z in view.solution]
        self.assertLess(path.index((27, 10)), path.index((34, -9)))
        self.assertLess(path.index((34, -9)), path.index((64, -9)))
        self.assertLess(path.index((64, -9)), path.index((42, -26)))
        button(maze.tr("Отменить действие", "Undo")).clicked()
        self.assertEqual(read().optimized_routes, plan.optimized_routes)

    def test_lock_after_optimization_keeps_neighbours(self):
        plan = maze.DesignedPlan([[], []], [{}, {}], [], False)
        original = maze._design_layout(plan, 42, "red", False)
        optimized = maze._optimized_plan(plan, original, [0], 42, "red", False, lambda _: None)
        before = maze._design_layout(optimized, 42, "red", False)
        for i, part in enumerate(before.routed[0][:2], 1):
            optimized.corridors[0][f"corridor:{i}"] = dict(maze._corridor_spec(part), automatic=True)
        after = maze._design_layout(optimized, 42, "red", False)
        self.assertEqual(sum(bool(r.get("fixed")) for r in after[0]), 2)
        self.assertEqual([r["footprint"] for r in before[0]], [r["footprint"] for r in after[0]])

    def test_cancel_optimization_on_second_floor_discards_first(self):
        plan = maze.DesignedPlan([[], [("library", None, 3)]], [{}, {}], [], False)
        tree, view, read, button = self.editor(plan)
        from gi.repository import GLib, Gtk
        dialog = self.fields.dialog
        dialog.add(tree.get_toplevel())
        dialog.show_all()
        before = view.footprints.copy()

        menu = self.menu_choices(button(maze.tr("Варианты оптимизации", "Optimization options")))
        menu[maze.tr("Оптимизировать все этажи", "Optimize all floors")].clicked()
        self.assertFalse(dialog.get_sensitive())
        window = next(w for w in Gtk.Window.list_toplevels()
                      if w.get_title() == maze.tr("Оптимизация коридоров", "Optimizing corridors"))
        self.assertTrue(window.get_visible())
        children = window.get_content_area().get_children()
        label = next(w for w in children if isinstance(w, Gtk.Label))
        meter = next(w for w in children if isinstance(w, Gtk.ProgressBar))

        # The event loop must keep painting the meter while the search runs.
        deadline = GLib.get_monotonic_time() + 10_000_000
        while meter.get_fraction() <= 0.5:
            self.assertLess(GLib.get_monotonic_time(), deadline)
            self.assertFalse(dialog.get_sensitive())
            GLib.MainContext.default().iteration(True)
        self.assertIn(maze.tr("этаж 2 из 2", "floor 2 of 2"), label.get_text())
        self.assertIn(maze.tr("Время поиска", "Search time"), meter.get_text())
        self.assertTrue(window.get_sensitive())
        window.response(Gtk.ResponseType.CANCEL)
        self.wait_for_optimization()
        self.assertIn(maze.tr("Оптимизация отменена", "Optimization cancelled"), self.notify.call_args.args[0])
        self.assertTrue(dialog.get_sensitive())
        self.assertEqual(read().optimized_routes, [None, None])
        self.assertEqual(view.footprints, before)
        self.assertFalse(button(maze.tr("Отменить действие", "Undo")).get_sensitive())

    def test_optimization_reuses_other_floors_without_duplicating_supplies(self):
        plan = maze.DesignedPlan([[("library", None, 1)], []], [{}, {}], [], False)
        settings = {"color": "red", "structure": "castle"}
        before = maze._editor_geometry(plan, 42, settings)
        with patch.object(maze, "_restore_route", wraps=maze._restore_route) as restore:
            after = maze._editor_geometry(plan, 42, settings, previous=before.source, changed=[1])
        self.assertEqual([call.args[1] for call in restore.call_args_list], [1])
        self.assertEqual(after, maze._editor_geometry(plan, 42, settings))
        self.assertEqual(after, before)

    def test_optimization_timeout_keeps_best_and_resets_for_each_floor(self):
        plan = maze.DesignedPlan([[], []], [{}, {}], [], False)
        layout = maze._design_layout(plan, 42, "red", False)
        original = maze._route_trials
        visited = []

        def timed_trials(setup, refit):
            yield from original(setup, refit)
            clock.return_value += maze.OPTIMIZE_FLOOR_SECONDS
            maze._check_move_time()
            self.fail("Missing per-floor limit")

        with patch.object(maze, "_route_trials", timed_trials), patch.object(maze, "monotonic", return_value=0) as clock:
            updated = maze._optimized_plan(plan, layout, [0, 1], 42, "red", False, visited.append)
        self.assertEqual(visited, [0, 1])
        self.assertTrue(all(updated.optimized_routes))
        self.assertEqual(plan.optimized_routes, [None, None])
        self.assertIsNone(maze._move_deadline.get())

    def test_corridor_lock_round_trip_and_release(self):
        _, view, read, button = self.editor(maze.empty_room_plan())
        auto = next(k for k in view.anchors if k[1].startswith("auto_corridor:"))
        view.select(auto)
        cells = view.footprints[auto]
        lock = button(maze.tr("Закрепить коридор", "Lock corridor"))
        self.assertTrue(lock.get_visible())
        lock.clicked()
        self.assertEqual(view.active, (0, "corridor:1"))
        self.assertEqual(view.footprints[view.active], cells)
        plan = read()
        with TemporaryDirectory() as folder:
            path = Path(folder) / "plans.json"
            maze.save_room_plans(path, {"A": maze.SavedRoomPlan(plan)}, "A")
            saved, name = maze.load_room_plans(path)
            worker = maze.DesignedPlan(**json.loads(json.dumps(maze._plan_payload(saved[name].floors))))
        self.assertEqual(worker.corridors, plan.corridors)
        rooms = maze._design_layout(worker, 42, "red", False)[0]
        self.assert_connected(rooms)
        self.assertEqual(next(r["footprint"] for r in rooms if r.get("fixed")), cells)
        lock.clicked()
        self.assertEqual(read().corridors, [{}])
        button(maze.tr("Отменить действие", "Undo")).clicked()
        self.assertEqual(read().corridors, plan.corridors)
        button(maze.tr("Повторить действие", "Redo")).clicked()
        self.assertEqual(read().corridors, [{}])

    def test_corridor_edits_lock_automatic_section(self):
        _, view, read, button = self.editor(maze.DesignedPlan([[]], [{}], [], False))
        for action in ("rotate", "resize", "move", "close", "open"):
            with self.subTest(action=action):
                view.select((0, "auto_corridor:1"))
                if action == "rotate":
                    next(b for b, a in view.room_buttons.items() if a == "right").clicked()
                elif action == "resize":
                    view.apply_resize(*next(t for t in view.resize_targets().values() if t[0] == (3, 9)))
                elif action == "move":
                    view.move(view.active, (0, 10))
                elif action == "close":
                    self.click_passage(view, 1)
                else:
                    view.top_view()
                    view.scale = lambda *_: 30
                    area = view.area
                    project = view.plane_projection(area.get_allocated_width(), area.get_allocated_height(), 30)
                    x, y = project(*next(iter(view.wall_openings)))
                    event = SimpleNamespace(button=1, type=None, x=x, y=y)
                    view.press(area, event)
                    view.release(area, event)
                plan = read()
                self.assertEqual(view.active, (0, "corridor:1"), self.notify.call_args)
                spec = plan.corridors[0]["corridor:1"]
                self.assertEqual(len(spec["enabled"]), {"close": 1, "open": 3}.get(action, 2))
                self.assert_connected(maze._design_layout(plan, 42, "red", False)[0])
                button(maze.tr("Отпустить коридор", "Unlock corridor")).clicked()

    def test_corridor_invalid_edit_keeps_openings_and_lock_state(self):
        _, view, read, button = self.editor(maze.DesignedPlan([[]], [{}], [], False))
        view.select((0, "auto_corridor:1"))
        with patch.object(maze, "MOVE_TIMEOUT_SECONDS", 0):
            self.click_passage(view, 1)
        self.assertIn(maze.tr("состояние замка", "lock state"), self.notify.call_args.args[0])
        self.assertTrue(all(check.get_active() for _, check in view.passage_controls.values()))
        self.assertFalse(button(maze.tr("Отменить действие", "Undo")).get_sensitive())
        self.assertFalse(read().corridors[0])
        view.move(view.active, view.anchors[0, "auto_corridor:0"])
        self.assertFalse(read().corridors[0])
        self.click_passage(view, 1)
        before = read().corridors
        self.click_passage(view, 0)
        self.assertEqual(read().corridors, before)
        self.assertTrue(next(iter(view.passage_controls.values()))[1].get_active())
        self.assertIn(maze.tr("хотя бы один проход", "at least one corridor opening"), self.notify.call_args.args[0])

    def test_opening_closed_junction_passage_locks_it_and_undo_releases_it(self):
        plan = maze.DesignedPlan([[("bedroom", None, 1)]], [{}], [], False)
        _, view, read, button = self.editor(plan)
        rooms = maze._design_layout(plan, 42, "red", False)[0]
        junction = next(r for r in rooms if r["type"] == "corridor_type2")
        key = next(k for k, cells in view.footprints.items() if cells == junction["footprint"])
        view.select(key)
        index = next(i for i, door in enumerate(junction["doors"]) if not door["used"])
        self.click_passage(view, index)
        self.assertEqual(view.active, (0, "corridor:1"), self.notify.call_args)
        changed = read()
        self.assertIn(index, changed.corridors[0]["corridor:1"]["enabled"])
        self.assert_connected(maze._design_layout(changed, 42, "red", False)[0])
        button(maze.tr("Отменить действие", "Undo")).clicked()
        self.assertEqual(read().corridors, [{}])
        self.assertEqual(view.footprints[key], junction["footprint"])

    def test_plan_bridge_dimensions_and_rotation(self):
        for kind, width in maze.BRIDGE_WIDTHS.items():
            self.assertEqual(maze._corridor_sizes(kind), [(width, n) for n in range(5, 16)])
            for face in maze.DIR_ORDER:
                for length in (5, 15):
                    with self.subTest(kind=kind, face=face, length=length):
                        spec = dict(type=kind, size=[width, length], face=face,
                                    position=[7, -3], enabled=[0, 1])
                        room = maze._fixed_corridor(spec, 0, "corridor:1")
                        for enabled in ([], [0], [1]):
                            with self.assertRaises(ValueError):
                                maze._fixed_corridor(dict(spec, enabled=enabled), 0, "corridor:1")
                        self.assertEqual(maze._corridor_center(room), (7, -3))
                        blocks = block_map(maze._maze_room_commands([room], random.Random(42), interior=False))
                        self.assertEqual({(x, z) for x, y, z in blocks if y == -1}, room["interior"])

    def test_add_corridors_from_room_menu(self):
        _, view, read, button = self.editor(maze.empty_room_plan())
        choices = self.menu_choices(button(maze.tr("Добавить комнату", "Add room")))
        for kind, label in maze._CORRIDOR_NAMES.items():
            with self.subTest(kind=kind):
                choices[label].clicked()
                self.assertEqual(view.active, (0, "corridor:1"), self.notify.call_args)
                plan = read()
                self.assertEqual(plan.corridors[0]["corridor:1"]["type"], kind)
                if kind in maze.MAZE_BRIDGE_TYPES:
                    self.assertFalse(view.passage_controls)
                    self.assertFalse(view.wall_openings)
                    restored = maze.DesignedPlan(**json.loads(json.dumps(maze._plan_payload(plan))))
                    floor = maze._design_layout(restored, 42, "red", False)[0]
                    self.assert_connected(floor)
                    bridge, = [r for r in floor if r["type"] == kind]
                    self.assertTrue(all(d["used"] for d in bridge["doors"]))
                    self.assertEqual((bridge["width"], bridge["length"]), (maze.BRIDGE_WIDTHS[kind], 7))
                button(maze.tr("Отпустить коридор", "Unlock corridor")).clicked()

    def test_edit_bend_arms_and_slide_junction_opening(self):
        _, view, read, button = self.editor(maze.empty_room_plan())
        from gi.repository import Gtk
        choices = self.menu_choices(button(maze.tr("Добавить комнату", "Add room")))
        choices[maze._CORRIDOR_NAMES[maze.CORRIDOR5_FUNCTION_NAME]].clicked()
        resize = button(maze.tr("Изменить размер комнаты", "Resize room"))
        with patch.object(Gtk.Menu, "popup_at_widget"):
            resize.clicked()
        menu, = Gtk.Menu.get_for_attach_widget(resize)
        widths = menu.get_children()
        arms = widths[0].get_submenu().get_children()
        arms[0].get_submenu().get_children()[-1].activate()
        menu.emit("selection-done")
        self.assertEqual(read().corridors[0]["corridor:1"]["size"], [3, 4, 12], self.notify.call_args)
        view.apply_resize(*next(t for t in view.resize_targets().values() if t[0] == (3, 9, 5)))
        self.assertEqual(read().corridors[0]["corridor:1"]["size"], [3, 9, 5])
        button(maze.tr("Отпустить коридор", "Unlock corridor")).clicked()
        choices[maze._CORRIDOR_NAMES[maze.CORRIDOR2_FUNCTION_NAME]].clicked()
        view.apply_resize(*next(t for t in view.resize_targets().values() if t[0] == (7, 7)))
        point, move = next(iter(view.wall_openings.items()))
        move()
        spec = read().corridors[0]["corridor:1"]
        self.assertIn("positions", spec, self.notify.call_args)
        junction = maze._fixed_corridor(spec, 0, "corridor:1")
        self.assertEqual(junction["doors"][0]["cell"], point)
        self.assert_connected(maze._design_layout(read(), 42, "red", False)[0])
        button(maze.tr("Отменить действие", "Undo")).clicked()
        self.assertNotIn("positions", read().corridors[0]["corridor:1"])

    def test_choose_room_and_mob_types_only_when_adding(self):
        tree, view, read, button = self.editor(maze.DesignedPlan([[]], [{}], [], False))
        from gi.repository import Gtk
        rooms = button(maze.tr("Добавить комнату", "Add room"))
        mobs = button(maze.tr("Добавить монстра", "Add mob"))
        self.assertFalse(mobs.get_sensitive())
        self.assertEqual(set(self.menu_choices(rooms)), {v.capitalize() for v in maze.ROOM_LABELS.values()}
                         | {maze.tr("Сокровищница", "Treasury")} | set(maze._CORRIDOR_NAMES.values()))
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

    def test_corridor_size_aligns_with_room_size_in_tree(self):
        tree, _, _, button = self.editor(maze.empty_room_plan())
        choices = self.menu_choices(button(maze.tr("Добавить комнату", "Add room")))
        choices[maze._CORRIDOR_NAMES[maze.CORRIDOR_FUNCTION_NAME]].clicked()
        self.show_tree(tree)
        tree.expand_all()
        model = tree.get_model()
        column = tree.get_column(0)
        value, = (cell for cell in column.get_cells() if cell.get_property("xalign") == 1)

        def size_right_edge(row):
            column.cell_set_cell_data(model, row.iter, False, False)
            start, width = column.cell_get_position(value)
            self.assertGreater(width, 0)
            return start + width

        bedroom, corridor = model[0, 0], model[0, 1]
        self.assertEqual(corridor[1], (0, "corridor:1"))
        self.assertEqual(size_right_edge(bedroom), size_right_edge(corridor))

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

    def test_timeout_restores_courtyard_size_and_passages(self):
        plan = maze.DesignedPlan([[(maze.COURTYARD_FUNCTION_NAME, (5, 9), 1)]], [{}], [], False)
        _, view, read, button = self.editor(plan)
        from gi.repository import Gtk
        view.select((0, "0"))
        before = view.footprints.copy()
        resize = button(maze.tr("Изменить размер комнаты", "Resize room"))
        with patch.object(maze, "_design_layout", side_effect=maze._MoveTimeout), \
                patch.object(Gtk.Menu, "popup_at_widget"):
            resize.clicked()
            menu, = Gtk.Menu.get_for_attach_widget(resize)
            next(item for item in menu if item.get_label() == maze.tr("Случайный", "Random")).activate()
            menu.emit("selection-done")
            self.assertIn(maze.tr("отменено", "cancelled"), self.notify.call_args.args[0])
            self.click_passage(view, 2)
        self.assertEqual(read()[0], plan[0])
        self.assertEqual(read().passages, [{}])
        self.assertEqual(view.footprints, before)
        self.assertFalse(button(maze.tr("Отменить действие", "Undo")).get_sensitive())

    def test_busy_editor_cancels_slow_courtyard_shuffle(self):
        from threading import Event

        plan = maze.DesignedPlan([[(maze.COURTYARD_FUNCTION_NAME, None, 1)]], [{}], [], False)
        tree, view, read, button = self.editor(plan)
        from gi.repository import GLib, Gtk
        dialog = self.fields.dialog
        dialog.add(tree.get_toplevel())
        dialog.show_all()
        view.select((0, "0"))
        toolbar = button(maze.tr("Отменить действие", "Undo")).get_parent()
        busy = next(w for w in toolbar.get_children() if isinstance(w, Gtk.Spinner))
        self.assertFalse(busy.props.active)
        before = view.footprints.copy()
        observed = []
        ready = Event()

        def check_busy():
            observed.append((busy.get_mapped(), busy.props.active))
            ready.set()
            return GLib.SOURCE_REMOVE

        def slow(*args):
            GLib.idle_add(check_busy, priority=GLib.PRIORITY_DEFAULT)
            ready.wait(2)
            clock.return_value += maze.MOVE_TIMEOUT_SECONDS
            maze._check_move_time()
            self.fail("No deadline for courtyard reroll")

        with patch.object(maze, "monotonic", return_value=10) as clock, \
                patch.object(maze, "_design_layout", side_effect=slow):
            button(maze.tr("Случайный сид комнаты", "Randomize room seed")).clicked()
        self.assertEqual(observed, [(True, True)])
        self.assertFalse(busy.props.active)
        self.assertTrue(dialog.get_sensitive())
        self.assertIn(maze.tr("отменено", "cancelled"), self.notify.call_args.args[0])
        self.assertEqual(read().room_seeds, [{}])
        self.assertEqual(view.footprints, before)
        self.assertFalse(button(maze.tr("Отменить действие", "Undo")).get_sensitive())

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

    def test_resize_arched_courtyard_keeps_long_side_on_second_floor(self):
        kind = maze.COURTYARD_FUNCTION_NAME
        plan = maze.DesignedPlan([[], [(kind, None, 1)]], [{}, {"0": [42, -22]}], [], False,
                                 facings=[{}, {"0": "east"}], passages=[{}, {"0": [3, 2]}])
        plan.preview_floor = 1
        _, view, read, button = self.editor(plan, "6")
        from gi.repository import Gtk
        key = 1, "0"
        view.select(key)
        view.top_view()
        self.assertEqual(len(view.footprints[key]), 7*17)
        original = view.footprints[key]
        smaller = self.drag_size(view, 0, 2, (5, 13))
        self.assertLess(smaller, original)
        self.assertEqual(view.footprints[key], smaller)
        self.assertEqual(view.anchors[key], (42, -21))
        button(maze.tr("Отменить действие", "Undo")).clicked()
        self.assertEqual(view.footprints[key], original)
        self.assertEqual(read().yard_axes, [{}, {}])

        resize = button(maze.tr("Изменить размер комнаты", "Resize room"))
        with patch.object(Gtk.Menu, "popup_at_widget"):
            resize.clicked()
        menu, = Gtk.Menu.get_for_attach_widget(resize)
        next(item for item in menu if item.get_label() == "5 × 7").activate()
        menu.emit("selection-done")
        reduced = view.footprints[key]
        self.assertLess(reduced, original)
        self.assertEqual(len(reduced), 7*9)
        self.assertEqual(view.anchors[key], (42, -22))
        with TemporaryDirectory() as folder:
            path = Path(folder) / "plans.json"
            maze.save_room_plans(path, {"A": maze.SavedRoomPlan(read(), seed=6)}, "A")
            saved = maze.load_room_plans(path)[0]["A"].floors
        worker = maze.DesignedPlan(**json.loads(json.dumps(maze._plan_payload(saved))))
        self.assertEqual(worker.passages, plan.passages)
        self.assertEqual(worker.facings, plan.facings)
        floors, _ = maze._design_rooms(worker, 6, "red", False)
        yard = next(r for r in floors[1] if r["type"] == kind)
        self.assertEqual(yard["footprint"], reduced)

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

    def test_any_click_dismisses_notification_before_target_action(self):
        self.editor(self.plan())
        from gi.repository import Gdk, Gtk

        dialog = self.fields.dialog
        box = Gtk.Box()
        dialog.add(box)
        target = Gtk.EventBox()
        target.add(Gtk.Label(label="Toolbar"))
        box.add(target)
        overlay = Gtk.Overlay()
        box.add(overlay)
        overlay.add(Gtk.Label(label="Preview"))
        notify = maze._plan_notifications(Gtk, overlay)
        banner = next(w for w in overlay if isinstance(w, Gtk.EventBox))
        dialog.show_all()
        clicks = []

        def action(_, event):
            clicks.append((event.button, banner.get_visible()))
            notify("New message")
            return True

        target.connect("button-press-event", action)
        for button in (1, 2, 3):
            notify("Old message")
            for kind in (Gdk.EventType.BUTTON_PRESS, Gdk.EventType.BUTTON_RELEASE):
                event = Gdk.Event.new(kind)
                event.window = target.get_window()
                event.set_device(dialog.get_display().get_default_seat().get_pointer())
                event.x = event.y = 2
                event.button = button
                Gtk.main_do_event(event)
            self.assertTrue(banner.get_visible())
        self.assertEqual(clicks, [(1, False), (2, False), (3, False)])

    def test_plan_notifications_replace_and_expire(self):
        self.editor(self.plan())
        from gi.repository import GLib, Gtk

        overlay = Gtk.Overlay()
        self.addCleanup(overlay.destroy)
        overlay.add(Gtk.Label())
        notify = maze._plan_notifications(Gtk, overlay)
        overlay.show_all()
        banner = next(child for child in overlay.get_children() if isinstance(child, Gtk.EventBox))
        self.assertFalse(banner.get_visible())
        self.assertFalse(overlay.get_overlay_pass_through(banner))
        style = banner.get_style_context()
        self.assertTrue(style.has_class(Gtk.STYLE_CLASS_BACKGROUND))
        self.assertFalse(style.has_class(Gtk.STYLE_CLASS_OSD))
        with patch.object(GLib, "timeout_add", side_effect=[10, 11, 12, 13]) as schedule, \
                patch.object(GLib, "source_remove") as remove:
            icon, label = banner.get_child().get_children()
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
            from gi.repository import Gdk
            click = Gdk.Event.new(Gdk.EventType.BUTTON_PRESS)
            click.button = 1
            self.assertTrue(banner.emit("button-press-event", click))
            self.assertFalse(banner.get_visible())
            remove.assert_called_with(12)
            notify("Fourth")
            overlay.destroy()
            remove.assert_called_with(13)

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
