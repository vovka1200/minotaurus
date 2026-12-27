import random
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import minotaurus as maze
from preview.maze_preview import block_map


class DungeonTests(unittest.TestCase):
    def test_no_balcony_below_entrance(self):
        floor = maze.FloorRooms(("living_room",), level=1, dungeon=True)
        rooms = maze._try_plan_maze(1, "east", random.Random(0), floor_types=floor)
        room = next(r for r in rooms if r["type"] == "living_room")
        self.assertIsNone(room["living_room"]["balcony"])
        self.assertFalse(room["balcony_cells"])
        commands = maze.generate_living_room_commands(0, allow_balcony=False)
        self.assertNotIn("Балкон", "\n".join(commands))

    def test_dungeon_poem(self):
        kinds = [maze.COURTYARD_FUNCTION_NAME, maze.COURTYARD3_FUNCTION_NAME,
                 maze.MAZE_YARD2_FUNCTION_NAME, "library", "treasury"]
        rooms = [dict(type=kind, dungeon=True, floor_y=-7 * (kind == "treasury"))
                 for kind in kinds]
        pages = maze._labyrinth_book(rooms, {"hedges": {"spider"}})["pages"]
        text = " ".join(pages)
        self.assertIn("вглубь уходили чертоги Миноса", text)
        self.assertIn("Числом их — два,", text)
        self.assertIn("глубоком чертоге", pages[-2])
        self.assertIn("маяк", pages[-2])
        self.assertIn("нить из огня", pages[-1])
        for word in ("Гулкое эхо под сводами", "грибы", "Ариадны", "Афины", "Арахна"):
            self.assertIn(word, text)
        for word in ("небо Эллады", "оливы", "цветёт", "достигнешь вершины"):
            self.assertNotIn(word, text)

    def test_saved_structure(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "plans.json"
            path.write_text('{"plans":{"old":[[]]}}')
            plans, _ = maze.load_room_plans(path)
            self.assertEqual(plans["old"].structure, "castle")
            plans["new"] = maze.SavedRoomPlan([[]], structure="dungeon")
            maze.save_room_plans(path, plans, "new")
            self.assertEqual(maze.load_room_plans(path), (plans, "new"))

    def test_entrance_reaches_edge_of_offset_lower_floor(self):
        start = maze._room_geometry("corridor_type1", "east", (0, 0), 5)
        start["doors"][0]["role"] = "entrance"
        lower = maze._room_geometry("corridor_type1", "west", (-30, 20), 5)
        plan = [start]
        self.assertTrue(maze._bring_dungeon_entrance_to_edge(plan, [[lower]], set()))
        entrance, = [d for room in plan for d in room["doors"] if d["role"] == "entrance"]
        self.assertEqual(entrance["dir"], "west")
        self.assertEqual(entrance["cell"][0], maze._maze_bounds([lower, *plan])[0])
        for previous, current in zip(plan, plan[1:]):
            self.assertIn(current["doors"][0]["cell"],
                          [door["cell"] for door in previous["doors"] if door["used"]])

    def test_entrance_beyond_centered_square(self):
        for face, (dx, dz) in maze.DIR_VECTORS.items():
            with self.subTest(face=face):
                start = maze._room_geometry("corridor_type1", face, (0, 0), 5)
                start["doors"][0]["role"] = "entrance"
                plan = [start]
                # Дверь уже на краю прямоугольника, но нижний этаж
                # вытягивает общий габарит поперёк входного коридора.
                lower = maze._room_geometry("corridor_type1", face, (-30 * dz, 30 * dx), 5)
                width, depth = maze._maze_bbox([start, lower])
                padding = abs(width - depth) // 2
                self.assertTrue(maze._bring_dungeon_entrance_to_edge(plan, [[lower]], set()))
                entrance, = [d for r in plan for d in r["doors"] if d["role"] == "entrance"]
                x, z = entrance["cell"]
                x0, z0 = start["doors"][0]["cell"]
                self.assertEqual((x, z), (x0 - dx * (padding + 1), z0 - dz * (padding + 1)))

    def test_entrance_on_square_edge_needs_no_extension(self):
        start = maze._room_geometry("corridor_type1", "east", (0, 0), 5)
        start["doors"][0]["role"] = "entrance"
        plan = [start]
        self.assertTrue(maze._bring_dungeon_entrance_to_edge(plan, [], set()))
        self.assertEqual(plan, [start])

    def test_descent_and_beacon(self):
        plan = [[("library", None, 1), (maze.MAZE_YARD2_FUNCTION_NAME, None, 1)],
                [("bedroom", None, 1)], [("warehouse", None, 1)]]
        with patch.object(maze, "_passes_per_floor", return_value=64), \
                patch.object(maze, "_maze_worker_count", return_value=1):
            built = maze._build_maze_variants(42, "east", None, room_plan=plan, dungeon=True)
        functions = maze.maze_functions(42, None, built, False)
        for face, rooms in built[1].items():
            with self.subTest(face=face):
                levels = {r["type"]: r["floor_y"] for r in rooms}
                self.assertEqual([levels[k] for k in ("library", "bedroom", "warehouse", "treasury")],
                                 [0, -7, -14, -14])
                entrance, = [(r["y"], d["cell"]) for r in rooms for d in r["doors"]
                             if d["role"] == "entrance"]
                self.assertEqual(entrance, (0, maze.DIR_VECTORS[face]))
                dx, dz = maze.DIR_VECTORS[face]
                self.assertEqual(min(x * dx + z * dz for r in rooms for x, z in r["footprint"]), 1)
                stairs = [r for r in rooms if r["type"] in maze.SPIRAL_STAIRCASE_TYPES]
                self.assertCountEqual([r["y"] for r in stairs], [-7, -14])
                openings = {(r["y"], frozenset(maze._door_cells(d))) for r in rooms
                            if r["type"] == maze.CORRIDOR4_FUNCTION_NAME
                            for d in r["doors"] if d["used"] and d["extra_cells"]}
                for stair in stairs:
                    cells = frozenset(maze._door_cells(stair["doors"][0]))
                    self.assertIn((stair["y"], cells), openings)
                    if stair["type"] == maze.STAIRCASE2_FUNCTION_NAME:
                        x, z = stair["origin"]
                        fx, fz, rx, rz = maze.FACE_VECTORS[stair["face"]]
                        cells = frozenset((x + f*fx - rx, z + f*fz - rz) for f in (2, 3))
                    self.assertIn((stair["y"] + maze.FLOOR_HEIGHT, cells), openings)
                lines = functions["maze"][1][face]
                blocks = block_map(lines)
                self.assertNotIn("iron_bars", blocks.values())
                (x, y, z), = [pos for pos, block in blocks.items() if block == "beacon"]
                self.assertEqual(y, -13)
                self.assertEqual(blocks[x, -6, z], "glass")
                self.assertFalse(any((x, z) in r["footprint"] for r in rooms if r["floor_y"] > -14))
                self.assertIn(f"execute align xyz run fill ~{x} ~-5 ~{z} ~{x} 319 ~{z} minecraft:air", lines)
                self.assertFalse(any(" 319 " in line for line in functions["demaze"][1][face]))

    def test_five_floors_with_courtyards_under_large_maze(self):
        plan = [
            [("armory", (5, 5), 1), ("bedroom", (3, 3), 1),
             ("warehouse", (10, 10), 1), ("barracks", (8, 15), 1)],
            [("library", (9, 9), 1), ("warehouse", None, 1), ("forge", (9, 9), 1),
             ("kitchen", (5, 5), 1), ("pantry", (3, 3), 1), ("bedroom", (3, 3), 1)],
            [("bedroom", (3, 3), 1), ("living_room", (12, 12), 3)],
            [("library", (5, 5), 1), ("laboratory", (5, 5), 1),
             (maze.COURTYARD5_FUNCTION_NAME, (15, 15), 1),
             (maze.MAZE_YARD4_FUNCTION_NAME, (42, 42), 1), ("bedroom", (3, 3), 1)],
            [(maze.COURTYARD_FUNCTION_NAME, None, 5), ("bedroom", (3, 3), 1)],
        ]
        with patch.object(maze, "_passes_per_floor", return_value=12), \
                patch.object(maze, "_maze_worker_count", return_value=1):
            _, variants = maze._build_maze_variants(42, "east", None, room_plan=plan, dungeon=True)
        rooms = variants["east"]
        yards = [r for r in rooms if r["type"] == maze.COURTYARD_FUNCTION_NAME]
        above = set().union(*(r["footprint"] for r in rooms if r["floor_y"] == -21))
        self.assertEqual(len(yards), 5)
        overlap = set().union(*(yard["interior"] for yard in yards)) & above
        self.assertTrue(overlap)
        blocks = block_map(maze._maze_room_commands(rooms, random.Random(42)))
        for x, z in overlap:
            self.assertEqual(blocks[x, -23, z], "stone_bricks")
            self.assertIn((x, -22, z), blocks)
        fountain, = [r for r in rooms if r["type"] == maze.COURTYARD5_FUNCTION_NAME]
        self.assertTrue(all(blocks[x, -16, z] == "stone_bricks" for x, z in fountain["interior"]))
        self.assertIn("water", blocks.values())

    def test_no_clearance_above_courtyard_ceiling(self):
        for kind in maze.MAZE_COURTYARD_TYPES:
            with self.subTest(kind=kind):
                length, width, sides = maze.courtyard_options(kind)[0]
                yard = maze._room_geometry(kind, "east", (0, 0), length, width, sides)
                room = maze._room_geometry("bedroom", "east", (2, 0))
                room["floor_y"] = room["y"] = maze.FLOOR_HEIGHT
                self.assertTrue(maze._can_shift_branch(room, [yard], dungeon=True))
                self.assertFalse(maze._can_shift_branch(room, [yard]))
                room["y"] -= 2
                self.assertFalse(maze._can_shift_branch(room, [yard], dungeon=True))

    def test_courtyard_plants(self):
        surface = {"grass_block", "short_grass", "tall_grass", "poppy", "dandelion",
                   "cornflower", "oxeye_daisy"}
        plants = set(maze.DUNGEON_PLANTS)
        for kind in maze.MAZE_COURTYARD_TYPES:
            seen = set()
            for seed in range(10):
                with self.subTest(kind=kind, seed=seed):
                    def ground(interior):
                        rng = random.Random(seed)
                        options = rng.choice(maze.courtyard_options(kind))
                        return block_map(maze.courtyard_ground_commands(
                            "east", (0, 0), *options, rng, kind, dungeon=True, interior=interior))

                    full = ground(True)
                    self.assertTrue(surface.isdisjoint(full.values()))
                    self.assertTrue(plants.isdisjoint(ground(False).values()))
                    for (x, y, z), block in full.items():
                        if block in plants:
                            seen.add(block)
                            self.assertEqual(full[x, y-1, z], "mycelium")
            if kind not in maze.ROUTE_MAZES:
                self.assertEqual(seen, plants)

    def test_yard_lichen_and_fireflies(self):
        for kind in maze.MAZE_COURTYARD_TYPES:
            if kind == maze.MINOTAUR_YARD:
                continue
            for face in maze.DIR_ORDER:
                with self.subTest(kind=kind, face=face):
                    options = maze.courtyard_options(kind)[0]
                    def ground(dungeon, interior):
                        return maze.courtyard_ground_commands(
                            face, (0, 0), *options, random.Random(42), kind,
                            dungeon=dungeon, interior=interior)

                    lines = ground(True, True)
                    blocks = block_map(maze.courtyard_structure_commands(
                        face, (0, 0), *options, kind, dungeon=True) + lines)
                    self.assertIn("glow_lichen", blocks.values())
                    self.assertIn("firefly_bush", blocks.values())
                    for (x, y, z), block in blocks.items():
                        if block == "firefly_bush":
                            self.assertEqual(blocks[x, y-1, z], "mycelium")
                    for line in lines:
                        if "minecraft:glow_lichen[" in line:
                            x, y, z = (int(v[1:]) for v in line.split()[1:4])
                            dx, dz = maze.DIR_VECTORS[line.split("[")[1].split("=")[0]]
                            self.assertEqual(blocks[x+dx, y, z+dz], "stone_bricks")
                    for bare in (ground(True, False), ground(False, True)):
                        self.assertTrue({"glow_lichen", "firefly_bush"}.isdisjoint(block_map(bare).values()))

    def test_gravel_paths(self):
        for kind in maze.MAZE_COURTYARD_TYPES:
            for seed in range(5):
                with self.subTest(kind=kind, seed=seed):
                    lines = maze.generate_courtyard_commands(seed, "east", kind, dungeon=True)
                    blocks = block_map(lines)
                    self.assertTrue({"dirt_path", "polished_deepslate"}.isdisjoint(blocks.values()))
                    path = {(x, z) for (x, y, z), block in blocks.items() if block == "gravel"}
                    if kind == maze.MINOTAUR_YARD:
                        # Здесь гравий лежит пятнами вокруг обломков.
                        self.assertEqual(blocks[1, -1, 0], "stone")
                        self.assertTrue(path)
                        path.update((x, z) for (x, y, z), name in blocks.items() if name in ("mycelium", "stone"))
                    self.assertIn((1, 0), path)
                    self.assertGreater(len(path), 2)
                    for x, z in path:
                        self.assertEqual(blocks[x, -2, z], "deepslate_bricks" if kind == maze.MINOTAUR_YARD else "stone_bricks")
                    pending = [(1, 0)]
                    while pending:
                        x, z = pending.pop()
                        if (x, z) in path:
                            path.remove((x, z))
                            pending.extend((x+dx, z+dz) for dx, dz in maze.DIR_VECTORS.values())
                    self.assertFalse(path)

    def test_courtyard_preview_light(self):
        from preview.lighting import DAY, OUTDOORS
        from preview.maze_preview import surface_blocks

        for kind in maze.MAZE_COURTYARD_TYPES:
            options = maze.courtyard_options(kind)[0]
            _, inner, _ = maze.courtyard_layout(*options, kind)
            cells = [(x, z) for x0, x1, z0, z1 in inner
                     for x in range(x0, x1+1) for z in range(z0, z1+1)]
            for dungeon in (False, True):
                with self.subTest(kind=kind, dungeon=dungeon):
                    lines = maze.courtyard_structure_commands("east", (0, 0), *options, kind, dungeon=dungeon)
                    lines += maze.courtyard_ground_commands(
                        "east", (0, 0), *options, random.Random(42), kind, dungeon=dungeon)
                    inside = {}
                    surface_blocks(lines, "", [(kind, -2, 5, cells)], inside=inside, dungeon=dungeon)
                    levels = {block[-2] for layer in inside.values() for block in layer[kind]}
                    if dungeon:
                        self.assertFalse(any(level >> DAY for level in levels))
                        self.assertTrue(any(levels))
                    else:
                        self.assertEqual(levels, {OUTDOORS})

    def test_dim_maze_lighting(self):
        for kind, (width, _, _) in maze.HEDGE_MAZES.items():
            with self.subTest(kind=kind):
                options = maze.courtyard_options(kind)[-1]

                def ground(dungeon, interior=True):
                    return maze.courtyard_ground_commands(
                        "east", (0, 0), *options, random.Random(42), kind,
                        dungeon=dungeon, interior=interior)

                lines = ground(True)
                blocks = block_map(lines)
                self.assertNotIn("shroomlight", blocks.values())
                self.assertNotIn("crying_obsidian", blocks.values())
                self.assertIn("firefly_bush", blocks.values())
                self.assertEqual("cave_vines" in blocks.values(), width > 1)
                self.assertEqual(list(blocks.values()).count("cave_vines"),
                                 sum("cave_vines[age=25,berries=true]" in line for line in lines))
                lights = []
                for (x, y, z), block in blocks.items():
                    if block == "firefly_bush":
                        self.assertEqual(blocks[x, y-1, z], "mycelium")
                    if block == "cave_vines":
                        self.assertEqual(y, 3)
                        self.assertTrue(all(abs(x-a) + abs(z-b) >= 14 for a, b in lights))
                        lights.append((x, z))
                self.assertLessEqual(len(lights), round(options[0] * options[1] / 512))
                bare = block_map(ground(True, False))
                self.assertTrue({"firefly_bush", "cave_vines"}.isdisjoint(bare.values()))
                castle = block_map(ground(False))
                self.assertTrue({"firefly_bush", "cave_vines", "shroomlight"}.isdisjoint(castle.values()))

    def test_dungeon_maze_ceiling(self):
        for kind in maze.ROUTE_MAZES:
            with self.subTest(kind=kind):
                options = maze.courtyard_options(kind)[-1]
                lines = maze.courtyard_structure_commands("east", (0, 0), *options, kind, dungeon=True)
                lines += maze.courtyard_ground_commands(
                    "east", (0, 0), *options, random.Random(42), kind, dungeon=True)
                blocks = block_map(lines)
                if kind == maze.MINOTAUR_YARD:
                    self.assertEqual(blocks[2, 5, 0], "deepslate_bricks")
                    continue
                _, inner, _ = maze.courtyard_layout(*options, kind)
                for x0, x1, z0, z1 in inner:
                    for x in range(x0, x1 + 1):
                        for z in range(z0, z1 + 1):
                            self.assertEqual(blocks[x, 4, z], "dripstone_block")
                for line in lines:
                    if "vertical_direction=down" in line:
                        self.assertEqual(line.split()[2], "~3")

    def test_cave_yards(self):
        for kind in maze.HEDGE_MAZES:
            with self.subTest(kind=kind):
                lines = maze.generate_courtyard_commands(42, "east", kind, dungeon=True)
                text = "\n".join(lines)
                self.assertNotIn("_leaves", text)
                self.assertNotIn("_grass", text)
                self.assertIn("_mushroom_block", text)
                self.assertIn("pointed_dripstone[vertical_direction=up]", text)
                self.assertIn("pointed_dripstone[vertical_direction=down]", text)
                if kind == maze.MAZE_YARD5_FUNCTION_NAME:
                    self.assertIn("oak_trapdoor", text)
