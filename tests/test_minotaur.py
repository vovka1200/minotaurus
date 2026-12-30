import random
import unittest
from unittest.mock import patch

import minotaurus as maze
from preview.maze_preview import block_map


MASONRY = {"stone_bricks", "mossy_stone_bricks", "cracked_stone_bricks", "deepslate_bricks", "cracked_deepslate_bricks"}


class MinotaurTests(unittest.TestCase):
    def test_passages(self):
        for seed in range(20):
            commands = maze.generate_courtyard_commands(seed, "east", maze.MINOTAUR_YARD)
            blocks = block_map(commands)
            corners = {(x, z) for x in (2, 41) for z in (-20, 19)}
            self.assertEqual({(x, z) for (x, y, z), name in blocks.items() if name == "chest"}, corners)
            for cmd in commands:
                if "minecraft:chest[" in cmd:
                    self.assertEqual(cmd.count("count:1"), 1)
                    self.assertIn("minecraft:splash_potion" if "slowness" in cmd else "minecraft:potion", cmd)
            for (x, y, z), name in blocks.items():
                if name in ("iron_bars", "oak_fence"):
                    self.assertIn(y, (1, 2))
            walls = {(x, z) for (x, y, z), name in blocks.items()
                     if y == 3 and 2 <= x <= 41 and -20 <= z <= 19 and name in MASONRY}
            damaged = {(x, z) for x, z in walls
                       if any(blocks.get((x, y, z)) not in MASONRY for y in range(3))}
            # У тройного скола верхний ряд занимает две соседние колонки.
            self.assertIn(len(damaged), range(49, 52))
            exposed = [sum((x+dx, z+dz) not in walls for dx, dz in maze.DIR_VECTORS.values())
                       for x, z in damaged]
            self.assertTrue(all(exposed))
            # Выступающие углы с двух сторон открыты в проход, а не в стену двора.
            self.assertGreaterEqual(sum(2 < x < 41 and -20 < z < 19 and
                                        sum((x+i, z+j) not in walls for i, j in maze.DIR_VECTORS.values()) >= 2
                                        for x, z in damaged), 19)
            # На каждой половине каждой стены есть хотя бы одна перемычка.
            for start in (0, 20):
                for edge in (0, 39):
                    self.assertTrue(any((2+edge, -20+i) in walls for i in range(start, start+20)))
                    self.assertTrue(any((2+i, -20+edge) in walls for i in range(start, start+20)))
            # Обход по площадкам с проверкой полного сечения 4×3.
            nodes = {(x, z) for x in range(2, 39, 6) for z in range(-20, 17, 6)}
            queue = [(2, -20)]
            for x, z in queue:
                degree = 0
                for dx, dz in maze.DIR_VECTORS.values():
                    other = x+6*dx, z+6*dz
                    if other not in nodes:
                        continue
                    f, r = min(x, other[0]), min(z, other[1])
                    if any(blocks.get((f+(i if dx else j), y, r+(j if dx else i))) not in (None, "glow_lichen")
                           for i in (4, 5) for j in range(4) for y in range(3)):
                        continue
                    degree += 1
                    if other not in queue:
                        queue.append(other)
                self.assertGreaterEqual(degree, 2)
            self.assertEqual(set(queue), nodes)

    def test_dungeon_dripstone_keeps_ravager_passages_clear(self):
        castle = maze.generate_courtyard_commands(42, "east", maze.MINOTAUR_YARD)
        self.assertNotIn("pointed_dripstone", block_map(castle).values())
        for seed in range(10):
            lines = maze.generate_courtyard_commands(seed, "east", maze.MINOTAUR_YARD, dungeon=True)
            columns = {}
            for (x, y, z), block in block_map(lines, models={}).items():
                if block.startswith("pointed_dripstone"):
                    columns.setdefault((x, z), {})[y] = block
                    if y < 3:
                        # В обе стороны остаётся проход шириной два блока.
                        self.assertIn((x-2) % 6, (0, 3))
                        self.assertIn((z+20) % 6, (0, 3))
            small = {4: "pointed_dripstone_down"}
            medium = {4: "pointed_dripstone_down_frustum", 3: "pointed_dripstone_down",
                      0: "pointed_dripstone"}
            large = {4: "pointed_dripstone_down_base", 3: "pointed_dripstone_down_frustum",
                     2: "pointed_dripstone_down", 1: "pointed_dripstone", 0: "pointed_dripstone_up_frustum"}
            shapes = list(columns.values())
            self.assertEqual(shapes.count(small), 50)
            self.assertEqual(shapes.count(medium), 15)
            self.assertEqual(shapes.count(large), 3)
            self.assertEqual(len(shapes), shapes.count(small) + 18)

    def test_dungeon_mushrooms_favour_stalagmites_but_leave_gaps(self):
        for seed in range(10):
            lines = maze.generate_courtyard_commands(seed, "east", maze.MINOTAUR_YARD, dungeon=True)
            blocks = block_map(lines)
            mushrooms = {(x, z) for (x, y, z), name in blocks.items() if name in maze.DUNGEON_MUSHROOMS}
            near = alone = 0
            for x, z in mushrooms:
                neighbours = {(x+i, z+j) for i, j in maze.DIR_VECTORS.values()}
                self.assertTrue(neighbours.isdisjoint(mushrooms))
                if any(blocks.get((i, 0, j)) == "pointed_dripstone" for i, j in neighbours):
                    near += 1
                elif all((x+i, z+j) not in mushrooms for i in (-1, 1) for j in (-1, 1)):
                    alone += 1
            self.assertGreater(near, len(mushrooms) / 4)
            self.assertGreater(alone, 0)

    def test_rubble_matches_missing_blocks(self):
        for seed in range(20):
            lines = maze.generate_courtyard_commands(seed, "east", maze.MINOTAUR_YARD)
            blocks = block_map(lines)
            rubble = {(x, z) for (x, y, z), name in blocks.items()
                      if y == 0 and blocks.get((x, -1, z)) == "gravel"
                      and name in ("cracked_stone_bricks", "stone_brick_stairs", "stone_brick_slab")}
            self.assertEqual(len({line.split()[-1] for line in lines if "stone_brick_stairs" in line}), 8)
            distances = []
            damaged = {}
            for n, line in enumerate(lines):
                if not line.startswith("setblock "):
                    continue
                x, y, z = (int(t[1:] or 0) for t in line.split()[1:4])
                if y or (x, z) not in rubble:
                    continue
                # При установке каждого обломка предыдущая команда вынимает блок.
                f, h, r = (int(t[1:] or 0) for t in lines[n-1].split()[1:4])
                self.assertIn(blocks[f, 3, r], MASONRY)
                self.assertNotIn(blocks.get((f, h, r)), MASONRY)
                self.assertNotIn((f, h, r), damaged)
                if blocks[x, 0, z] in ("cracked_stone_bricks", "stone_brick_slab"):
                    open_sides = {(i, j) for i, j in maze.DIR_VECTORS.values()
                                  if blocks.get((f+i, 3, r+j)) not in MASONRY}
                    self.assertTrue(any((-j, i) in open_sides for i, j in open_sides))
                if blocks[x, 0, z] == "cracked_stone_bricks":
                    self.assertNotIn((f, h, r), blocks)
                damaged[f, h, r] = blocks[x, 0, z]
                distances.append((f-x)**2 + (r-z)**2)
            self.assertIn(list(damaged.values()).count("cracked_stone_bricks"), range(1, 4))
            self.assertEqual(len(damaged), len(rubble))
            self.assertTrue(set(distances) <= {1, 2, 4})
            self.assertEqual(distances.count(4), len(rubble) // 2)
            # Крупные выбоины начинаются с двух вынутых по вертикали блоков.
            large = 0
            pieces = 0
            for f, h, r in damaged:
                if h != 1 or (f, 2, r) not in damaged:
                    continue
                large += 1
                self.assertIn(blocks[f, 1, r], ("oak_fence", "iron_bars"))
                self.assertEqual(blocks[f, 2, r], blocks[f, 1, r])
                parts = [damaged[f, 1, r], damaged[f, 2, r]]
                parts.extend(damaged[f+i, 2, r+j] for i, j in maze.DIR_VECTORS.values()
                             if (f+i, 2, r+j) in damaged)
                self.assertEqual(parts[0], "stone_brick_stairs")
                self.assertIn(parts[1], ("stone_brick_slab", "stone_brick_stairs"))
                if len(parts) == 3:
                    self.assertEqual(parts[2], "stone_brick_stairs")
                pieces += len(parts) - 1
            self.assertIn(large, range(1, 9))
            self.assertEqual(len(rubble), 48 + pieces)
            columns = {(x, z) for x, _, z in damaged}
            for (x, y, z), name in blocks.items():
                if name == "gravel" and (x, z) not in rubble:
                    self.assertTrue(any((x+dx, z+dz) in columns for dx, dz in maze.DIR_VECTORS.values()))

    def test_castle_moss_grows_in_patches(self):
        for seed in range(5):
            lines = maze.generate_courtyard_commands(seed, "east", maze.MINOTAUR_YARD)
            blocks = block_map(lines)
            moss = {pos for pos, name in blocks.items() if name == "mossy_stone_bricks"}
            self.assertTrue(any(x in (1, 42) or z in (-21, 20) for x, _, z in moss))
            self.assertTrue(any(2 <= x <= 41 and -20 <= z <= 19 for x, _, z in moss))
            while moss:
                patch = [moss.pop()]
                for x, y, z in patch:
                    neighbours = {(x+i, y, z+j) for i, j in maze.DIR_VECTORS.values()}
                    neighbours.update(((x, y-1, z), (x, y+1, z)))
                    patch.extend(neighbours & moss)
                    moss.difference_update(neighbours)
                self.assertGreaterEqual(len(patch), 4)
        dungeon = maze.generate_courtyard_commands(42, "east", maze.MINOTAUR_YARD, dungeon=True)
        self.assertNotIn("mossy_stone_bricks", block_map(dungeon).values())

    def test_cracked_bricks_border_breaches(self):
        for dungeon in (False, True):
            lines = maze.generate_courtyard_commands(42, "east", maze.MINOTAUR_YARD, dungeon=dungeon)
            blocks = block_map(lines)
            cracked = "cracked_deepslate_bricks" if dungeon else "cracked_stone_bricks"
            cracks = {(x, y, z) for (x, y, z), name in blocks.items()
                      if name == cracked and blocks.get((x, -1, z)) != "gravel"}
            holes = {(x, h, z) for (x, y, z), name in blocks.items()
                     if y == 3 and name in MASONRY and 2 <= x <= 41 and -20 <= z <= 19
                     for h in (1, 2) if blocks.get((x, h, z)) not in MASONRY}

            def neighbours(x, y, z):
                return {(x+i, y, z+j) for i, j in maze.DIR_VECTORS.values()} | {(x, y-1, z), (x, y+1, z)}

            self.assertTrue(cracks)
            for pos in holes:
                self.assertTrue(neighbours(*pos) & cracks)
            intact = {pos for pos in cracks if not neighbours(*pos) & holes}
            self.assertTrue(any(x in (1, 42) or z in (-21, 20) for x, _, z in intact))
            self.assertTrue(any(2 <= x <= 41 and -20 <= z <= 19 for x, _, z in intact))
            while intact:
                patch = [intact.pop()]
                for pos in patch:
                    adjacent = neighbours(*pos) & intact
                    patch.extend(adjacent)
                    intact.difference_update(adjacent)
                self.assertGreaterEqual(len(patch), 4)

    def test_castle_yard_keeps_stone_bricks_for_every_wall_material(self):
        yard = maze.generate_courtyard_commands(42, "east", maze.MINOTAUR_YARD)
        ordinary = "setblock ~ ~ ~ minecraft:stone_bricks"
        for wall in maze.WALL_BLOCKS:
            material = maze._material_map(wall, "oak_planks", "default")
            lines = maze._function_text([ordinary, *yard, ordinary], material).splitlines()
            self.assertEqual(lines[0], f"setblock ~ ~ ~ minecraft:{wall}")
            self.assertEqual(lines[-1], lines[0])
            self.assertEqual(lines[1:-1], [line.replace("replace minecraft:stone_bricks", f"replace minecraft:{wall}")
                                          for line in yard])

    def test_worn_grass_in_castle_passages(self):
        for seed in range(10):
            blocks = block_map(maze.generate_courtyard_commands(seed, "east", maze.MINOTAUR_YARD))
            worn = {(x, z) for (x, y, z), name in blocks.items() if y == -1 and name == "dirt_path"}
            self.assertTrue(12 <= len(worn) <= 49)
            while worn:
                patch = [worn.pop()]
                for x, z in patch:
                    self.assertNotIn((x, 0, z), blocks)
                    adjacent = {(x+i, z+j) for i, j in maze.DIR_VECTORS.values()} & worn
                    patch.extend(adjacent)
                    worn.difference_update(adjacent)
                self.assertTrue(3 <= len(patch) <= 7)

    def test_castle_and_dungeon_plants(self):
        surface = {"short_grass", "tall_grass", "poppy", "dandelion", "cornflower", "oxeye_daisy"}
        for dungeon in (False, True):
            lines = maze.generate_courtyard_commands(42, "east", maze.MINOTAUR_YARD,
                                                     dungeon=dungeon, monsters=True)
            blocks = block_map(lines)
            plants = set(maze.DUNGEON_PLANTS) if dungeon else surface
            other = surface if dungeon else set(maze.DUNGEON_PLANTS)
            self.assertTrue(other.isdisjoint(blocks.values()))
            self.assertTrue(plants.issubset(blocks.values()))
            for (x, y, z), name in blocks.items():
                if name not in plants:
                    continue
                self.assertEqual(blocks[x, -1, z], "mycelium" if dungeon else "grass_block")
                self.assertTrue((x-2) % 6 in (0, 3) or (z+20) % 6 in (0, 3))
                neighbours = {blocks.get((x+dx, 0, z+dz)) for dx, dz in maze.DIR_VECTORS.values()}
                self.assertNotIn("iron_door", neighbours)
                if name == "tall_grass":
                    self.assertEqual(blocks[x, 1-y, z], "tall_grass")
                if name == "tall_grass" or name in maze.DUNGEON_ROOTS:
                    self.assertTrue(neighbours & (MASONRY | {"iron_block"}))

    def test_ground_and_light(self):
        from preview.lighting import COOL, DAY, OUTDOORS
        from preview.maze_preview import surface_blocks

        cells = [(x, z) for x in range(2, 42) for z in range(-20, 20)]
        for dungeon in (False, True):
            lines = maze.generate_courtyard_commands(42, "east", maze.MINOTAUR_YARD, dungeon=dungeon)
            sources, models = {}, {}
            blocks = block_map(lines, sources=sources, models=models)
            ground = "mycelium" if dungeon else "grass_block"
            expected = {ground, "gravel"} if dungeon else {ground, "gravel", "dirt_path"}
            self.assertEqual({blocks[x, -1, z] for x, z in cells}, expected)
            inside = {}
            surface_blocks(lines, "", [(maze.MINOTAUR_YARD, -2, 5, cells)], inside=inside)
            levels = {b[-2] for layer in inside.values() for b in layer[maze.MINOTAUR_YARD]}
            self.assertEqual(levels == {OUTDOORS}, not dungeon)
            self.assertTrue({"shroomlight", "soul_lantern", "cave_vines"}.isdisjoint(blocks.values()))
            self.assertIn("firefly_bush", blocks.values())
            from preview.interior import EMISSIVE
            candles = [pos for pos, name in blocks.items() if name == "candle"]
            self.assertEqual(len(candles), 20)
            for pos in candles:
                self.assertEqual(pos in sources, dungeon)
                self.assertEqual(any(part[3] & EMISSIVE for part in models[pos]), dungeon)
            for x, z in cells:
                if blocks.get((x, 3, z)) in MASONRY:
                    self.assertEqual(blocks.get((x, 4, z)), "deepslate_bricks" if dungeon else None)
                if blocks.get((x, 0, z)) == "firefly_bush":
                    self.assertEqual(blocks[x, -1, z], ground)
                    self.assertTrue(any(blocks.get((x+d, 0, z)) in MASONRY for d in (-1, 1)))
                    self.assertTrue(any(blocks.get((x, 0, z+d)) in MASONRY for d in (-1, 1)))
            if dungeon:
                self.assertFalse(any(level >> DAY for level in levels))
                self.assertEqual(max(level >> COOL for level in levels), 7)
                self.assertGreater(max(level & 15 for level in levels), 3)

    def test_light_along_both_sides_of_partitions(self):
        cells = set((x, z) for x in range(2, 42) for z in range(-20, 20))
        for dungeon in (False, True):
            for seed in range(5):
                lines = maze.generate_courtyard_commands(seed, "east", maze.MINOTAUR_YARD, dungeon=dungeon)
                blocks = block_map(lines)
                walls = {(x, z) for x, z in cells if blocks.get((x, 3, z)) in MASONRY}
                paths = cells - walls
                def adjacent(points):
                    return {(x+dx, z+dz) for x, z in points for dx, dz in maze.DIR_VECTORS.values()} & paths

                lit = {(x, z) for (x, y, z), name in blocks.items() if name in ("glow_lichen", "candle")}
                for _ in range(3):
                    lit.update(adjacent(lit))
                self.assertFalse(adjacent(walls) - lit)

    def test_lichen_grows_in_connected_patches(self):
        for dungeon in (False, True):
            lines = maze.generate_courtyard_commands(42, "east", maze.MINOTAUR_YARD, dungeon=dungeon)
            patches = {}
            for line in lines:
                if "minecraft:glow_lichen[" in line:
                    pos = tuple(int(t[1:] or 0) for t in line.split()[1:4])
                    patches[pos] = line.split("[")[1]
            self.assertGreater(len(patches), 200)
            shoots = {pos: side for pos, side in patches.items() if pos[1] >= 2}
            self.assertLess(len(shoots), len(patches) * 0.15)
            self.assertEqual(max(y for x, y, z in shoots), 4 if dungeon else 3)
            for (x, y, z), side in shoots.items():
                self.assertEqual(patches[x, y-1, z], side)
                for dx, dz in maze.DIR_VECTORS.values():
                    self.assertNotIn((x+dx, y, z+dz), shoots)
            for axis in (0, 1, 2):
                pairs = 0
                for pos, side in patches.items():
                    neighbour = list(pos)
                    neighbour[axis] += 1
                    pairs += patches.get(tuple(neighbour)) == side
                self.assertGreater(pairs, 20)

    def test_candles_spread_across_yard(self):
        from itertools import combinations

        for seed in range(20):
            lines = maze.generate_courtyard_commands(seed, "east", maze.MINOTAUR_YARD, dungeon=bool(seed % 2))
            points = [tuple(int(t[1:] or 0) for t in line.split()[1:4:2])
                      for line in lines if "minecraft:candle[" in line]
            self.assertEqual(len(points), 20)
            self.assertEqual(len({(x >= 22, z >= 0) for x, z in points}), 4)
            self.assertGreaterEqual(min((x-u)**2 + (z-v)**2 for (x, z), (u, v) in combinations(points, 2)), 25)

    def test_lichen_on_inner_perimeter_follows_wall_cut(self):
        from preview.maze_preview import ABOVE_PLAN, surface_blocks

        cells = [(x, z) for x in range(1, 43) for z in range(-21, 21)]
        for dungeon in (False, True):
            lines = maze.generate_courtyard_commands(42, "east", maze.MINOTAUR_YARD, dungeon=dungeon)
            inside = {}
            surface_blocks(lines, "", [(maze.MINOTAUR_YARD, -2, 5, cells)], inside=inside)
            sides = set()
            for mask, rooms in inside.items():
                mask &= ~ABOVE_PLAN
                for x, y, z, _, _, material in rooms[maze.MINOTAUR_YARD]:
                    if material != "glow_lichen" or not mask:
                        continue
                    self.assertTrue({1: x == 41, 2: x == 2, 4: z == 19, 8: z == -20}[mask])
                    sides.add(mask)
            self.assertEqual(sides, {1, 2, 4, 8})

    def test_dim_light_attachments(self):
        counts = set()
        for seed, face in enumerate(maze.DIR_ORDER):
            lines = maze.generate_courtyard_commands(seed, face, maze.MINOTAUR_YARD, dungeon=True)
            blocks = block_map(lines)
            supports = []
            for line in lines:
                if "minecraft:glow_lichen[" in line:
                    x, y, z = (int(t[1:] or 0) for t in line.split()[1:4])
                    side = line.split("[")[1].split("=")[0]
                    dx, dz = maze.DIR_VECTORS[side]
                    self.assertIn(blocks[x+dx, y, z+dz], MASONRY | {"iron_block"})
                if "minecraft:candle[" in line:
                    x, y, z = (int(t[1:] or 0) for t in line.split()[1:4])
                    counts.add(int(line.split("candles=")[1][0]))
                    self.assertIn("lit=true", line)
                    supports.append(blocks[x, y-1, z].removeprefix("cracked_"))
                    if supports[-1] == "deepslate_brick_stairs":
                        prefix = f"setblock {maze.rel('east', x, y-1, z)} minecraft:deepslate_brick_stairs"
                        self.assertTrue(any(c.startswith(prefix) and "half=top" in c for c in lines))
            self.assertCountEqual(supports, ["deepslate_bricks"] * 16 + ["deepslate_brick_stairs"] * 4)
        self.assertEqual(counts, {1, 2, 3, 4})

    def test_sculpted_door_frames(self):
        from preview.maze_preview import block_shape
        for dungeon in (False, True):
            brick = "deepslate_brick" if dungeon else "stone_brick"
            for face in maze.DIR_ORDER:
                lines = maze.generate_courtyard_commands(42, face, maze.MINOTAUR_YARD, dungeon=dungeon)
                shapes = {}
                blocks = block_map(lines, shapes=shapes)
                doors = [(x, z) for (x, y, z), name in blocks.items() if y == 0 and name == "iron_door"]
                self.assertEqual(len(doors), 2)
                for x, z in doors:
                    self.assertEqual(blocks[x, -1, z], "stone")
                    self.assertEqual(blocks[x, 3, z], brick + "s")
                    self.assertNotIn((x, 3, z), shapes)
                    sides = [side for side, (dx, dz) in maze.DIR_VECTORS.items()
                             if blocks.get((x+dx, 0, z+dz)) == brick + "_stairs"]
                    self.assertEqual(len(sides), 2)
                    self.assertEqual(maze.OPPOSITE_DIRECTIONS[sides[0]], sides[1])
                    for side in sides:
                        dx, dz = maze.DIR_VECTORS[side]
                        self.assertEqual(blocks[x+dx, -1, z+dz], "stone")
                        for h in range(4):
                            facing = side if h == 2 else maze.OPPOSITE_DIRECTIONS[side]
                            half = "bottom" if h == 2 else "top"
                            state = f"{brick}_stairs[facing={facing},half={half}]"
                            self.assertEqual(shapes[x+dx, h, z+dz], block_shape(state))

    def test_door_frames_exclude_armory_buttons_and_beacon_lever(self):
        plan = [[("library", None, 1)], [(maze.MINOTAUR_YARD, None, 1)]]
        with patch.object(maze, "_passes_per_floor", return_value=16), \
                patch.object(maze, "_maze_worker_count", return_value=1):
            _, variants = maze._build_maze_variants(42, "east", None, room_plan=plan, dungeon=True)
        for face, rooms in variants.items():
            commands = maze._maze_room_commands(rooms, random.Random(42))
            yard = next(room for room in rooms if room["type"] == maze.MINOTAUR_YARD)
            entry = yard["doors"][0]
            passage = next(room for room in rooms if room["doors"][-1]["cell"] == entry["cell"])
            self.assertEqual((passage["type"], passage["width"], passage["length"]), ("corridor_type1", 1, 3))
            self.assertEqual(len(passage["interior"]), 3)
            doors = [(door, room["y"]) for room in rooms if room["type"] in (maze.MINOTAUR_YARD, "treasury")
                     for door in room["doors"]]
            self.assertEqual(len(doors), 3)
            for wall in maze.WALL_BLOCKS:
                # Пол из материала стен тоже допускает установку кнопок.
                materials = maze._material_map(wall, wall, "default")
                text = maze._function_text(commands, materials)
                blocks = block_map(maze._merge_blocks(text.splitlines()))
                masonry = {blocks.get((x, yard["y"]+h, z)) for x, z in yard["footprint"] for h in range(5)}
                self.assertTrue({"deepslate_bricks", "cracked_deepslate_bricks",
                                 "deepslate_brick_slab", "deepslate_brick_stairs"} <= masonry)
                if wall != "deepslate_bricks":
                    self.assertNotIn(wall, masonry)
                x, z = entry["cell"]
                dx, dz = maze.DIR_VECTORS[entry["dir"]]
                y = yard["y"]
                for h in range(5):
                    for sign in (-1, 1):
                        self.assertEqual(blocks[x+dx+sign*dz, y+h, z+dz-sign*dx], "iron_block")
                self.assertEqual(blocks[x, y+2, z], "iron_block")
                for u, v in passage["interior"]:
                    for h in range(4):
                        button = (u, h, v) == (x+dx, 2, z+dz)
                        self.assertEqual(blocks.get((u, y+h, v)), "stone_button" if button else None)
                self.assertEqual(list(blocks.values()).count("diamond_block"), 1)
                self.assertIn('"minecraft:can_place_on":{blocks:"minecraft:diamond_block"}', text)
                for door, y in doors:
                    x, z = door["cell"]
                    dx, dz = maze.DIR_VECTORS[door["dir"]]
                    forbidden = (wall, "diamond_block")
                    self.assertEqual(blocks[x, y, z], "iron_door")
                    for sign in (-1, 1):
                        for h in (y, y+1):
                            jamb = "deepslate_brick_stairs" if door in yard["doors"] else "iron_block"
                            self.assertEqual(blocks[x+sign*dz, h, z-sign*dx], jamb)
                            # Опоры кнопки в клетке вплотную к двери с любой стороны.
                            u, v = x+sign*dx, z+sign*dz
                            for a, b in maze.DIR_VECTORS.values():
                                self.assertNotIn(blocks.get((u+a, h, v+b)), forbidden)
                        for h in (y-1, y+2):
                            self.assertNotIn(blocks.get((x+sign*dx, h, z+sign*dz)), forbidden)
                            if h == y-1 and door in yard["doors"]:
                                self.assertEqual(blocks[x, h, z], "stone")
                                self.assertEqual(blocks[x+sign*dz, h, z-sign*dx], "stone")
                            else:
                                self.assertNotIn(blocks.get((x, h, z)), forbidden)

    def test_boss_and_regular_ravager(self):
        room = maze._room_geometry(maze.MINOTAUR_YARD, "east", (0, 0), 40, 40, "left")
        room.update(y=-7, monsters=[("ravager", 2)])
        lines = maze._monster_commands([room], ["fill ~2 ~-8 ~-20 ~41 ~-8 ~19 minecraft:stone"],
                                       42, "east", interior=False)
        boss, ordinary = [line for line in lines if line.startswith("summon minecraft:ravager ")]
        self.assertIn("Health:200.0f", boss)
        self.assertIn('id:"minecraft:max_health",base:200.0d', boss)
        self.assertIn(maze.BOSS_TAG, boss)
        self.assertNotIn(maze.BOSS_TAG, ordinary)
        self.assertNotIn("max_health", ordinary)
        self.assertEqual(sum("boss_init" in line for line in lines), 1)
        self.assertIn("positioned ~22 ~-7 ~0", maze._remove_arena(room))

    def test_boss_functions(self):
        for dungeon in (True, False):
            functions = {name: "\n".join(lines) for name, (lines, _) in maze._boss_functions(dungeon).items()}
            top = 4 if dungeon else maze.COURTYARD_CLEAR_TOP
            self.assertIn(f"data.top set value {top}", functions["boss_init"])
            self.assertIn("positioned ~-20 ~ ~-20", functions["boss_tick"])
            self.assertIn("dx=39,dy=$(top),dz=39", functions["boss_update"])
            self.assertIn("scores={mino_id=$(id)}", functions["boss_update"])
            self.assertIn("unless entity @s[tag=minotaurus_enraged]", functions["boss_update"])
            self.assertIn("if loaded ~39 ~ ~39", functions["boss_missing"])
            self.assertIn("bossbar remove minotaurus:minotaur_$(id)", functions["boss_remove"])
            self.assertIn('DeathLootTable:"minotaurus:empty"', functions["boss_remove"])

    def test_boss_combat(self):
        functions = {name: "\n".join(lines) for name, (lines, _) in maze._boss_functions(False).items()}
        update = functions["boss_update"]
        self.assertIn("if score #fighters mino_id matches 1.. as @e[type=minecraft:ravager", update)
        self.assertIn("mino_switch matches ..0 run function minotaurus:boss_switch", update)
        switch = functions["boss_switch"]
        self.assertIn("dx=39,dy=$(top),dz=39,nbt=!{Health:0.0f},gamemode=!creative,gamemode=!spectator", switch)
        self.assertIn("on target if entity @s[type=minecraft:player]", switch)
        self.assertIn("scores={mino_prev=$(id)}] remove minotaurus_candidate", switch)
        self.assertIn("modifier add minotaurus:switch -1 add_multiplied_total", switch)
        self.assertLess(switch.index("modifier remove minotaurus:switch"), switch.index("if score #fighters"))
        self.assertIn("if score #fighters mino_id matches 2..", switch)
        self.assertIn("by @a[tag=minotaurus_candidate,sort=random,limit=1]", switch)
        self.assertIn("tag @a[tag=minotaurus_candidate] remove minotaurus_candidate", switch)
        self.assertIn("random value 160..240", functions["boss_reset_switch"])
        self.assertIn("random value 80..120", functions["boss_reset_switch"])
        self.assertIn("mino_roar 400", functions["boss_reset_roar"])
        self.assertIn("mino_roar 200", functions["boss_reset_roar"])
        self.assertIn("mino_roar 0", functions["boss_rage"])
        self.assertIn("nbt={StunTick:0,RoarTick:0}] run data merge entity @s {StunTick:1}",
                      functions["boss_combat"])

    def test_minotaur_does_not_drop_beacon_lever(self):
        tables = maze._monster_loot_tables()
        for table in ("minotaur", "monster"):
            for pool in tables[table]["pools"]:
                for entry in pool["entries"]:
                    self.assertNotEqual(entry.get("name"), "minecraft:lever", table)

    def test_key_and_song(self):
        pools = maze._monster_loot_tables()["minotaur"]["pools"]
        self.assertEqual(pools[0]["rolls"], 1)
        self.assertNotIn("conditions", pools[0])
        button, = pools[0]["entries"]
        self.assertNotIn("conditions", button)
        self.assertEqual(button["name"], "minecraft:stone_button")
        self.assertEqual(button["modifier"]["components"]["minecraft:can_place_on"],
                         {"blocks": "minecraft:iron_block"})
        loot = pools[-1]
        entry, = loot["entries"]
        self.assertEqual(entry["name"], "minecraft:redstone_torch")
        self.assertEqual(entry["modifier"][0], {"type": "minecraft:set_count", "count": 2})
        self.assertEqual(entry["modifier"][1]["components"]["minecraft:can_place_on"],
                         {"blocks": maze.TREASURY_LOCK})
        for monsters, manual in ((True, False), (False, False), (True, True)):
            rows = [(maze.MINOTAUR_YARD, None, 1, [("zombie", 1)]) if manual else (maze.MINOTAUR_YARD, None, 1)]
            with patch.object(maze, "_passes_per_floor", return_value=8), \
                    patch.object(maze, "_maze_worker_count", return_value=1):
                _, variants = maze._build_maze_variants(42, "east", None, room_plan=[rows], monsters=monsters)
            boss = monsters and not manual
            for face, rooms in variants.items():
                lines = maze._maze_variant_commands(rooms, 1, face, 0, monsters=monsters)
                text = "\n".join(lines)
                self.assertEqual(text.count('DeathLootTable:"minotaurus:minotaur"'), int(boss))
                self.assertEqual(text.count("function minotaurus:boss_init"), int(boss))
                self.assertEqual(text.count('id:"minecraft:redstone_torch",count:2'), int(not boss))
                self.assertEqual("потомок героев" in text, boss)
                blocks = block_map(lines)
                locks = [pos for pos, name in blocks.items() if name == maze.TREASURY_LOCK.split(":")[1]]
                self.assertEqual(len(locks), 2)
                yard = next(r for r in rooms if r["type"] == maze.MINOTAUR_YARD)
                hall = next(r for r in rooms if r["type"] == "treasury")
                link = next(r for r in rooms if r["doors"][0]["cell"] == yard["doors"][1]["cell"])
                self.assertEqual(link["type"], "corridor_type1")
                self.assertEqual(link["length"], 3)
                self.assertEqual(link["doors"][1]["cell"], hall["doors"][0]["cell"])
                x, z = yard["doors"][0]["cell"]
                dx, dz = maze.DIR_VECTORS[yard["face"]]
                self.assertEqual(blocks[x, 2, z], "iron_block")
                self.assertEqual(blocks[x-dx, 2, z-dz], "stone_button")
                for door in (yard["doors"][1], hall["doors"][0]):
                    x, z = door["cell"]
                    self.assertIn((x, 2, z), locks)
                    dx, dz = maze.DIR_VECTORS[hall["face"]]
                    self.assertNotIn((x-dx, 2, z-dz), blocks)
                    for y in (0, 1):
                        self.assertEqual(blocks[x, y, z], "iron_door")
                if boss:
                    xs, zs = zip(*yard["interior"])
                    x, z = min(xs)+20, min(zs)+20
                    self.assertIn(f"summon minecraft:ravager ~{x} ~0 ~{z} ", text)

    def test_move_old_yard_to_final_floor(self):
        plan = [[(maze.MINOTAUR_YARD, (33, 33), 1, [])], [("library", None, 1)]]
        first, last = maze.planned_floors(plan, random.Random(42))
        self.assertFalse(first.courtyards)
        self.assertEqual(last.courtyards, (maze.MINOTAUR_YARD,))
        self.assertEqual(last.sizes[maze.MINOTAUR_YARD], [(40, 40)])

    def test_lock_controller(self):
        text = "\n".join(maze._copper_lock_tick_commands())
        self.assertNotIn("redstone_block", text)
        for face in maze.DIR_ORDER:
            for y, half in enumerate(("lower", "upper")):
                self.assertIn(f"redstone_wall_torch[lit=true] run setblock ~ ~{y} ~ "
                              f"minecraft:iron_door[half={half},facing={face},open=true] strict", text)
