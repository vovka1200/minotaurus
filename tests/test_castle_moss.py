import unittest
from collections import Counter

import minotaurus as maze
from preview.maze_preview import block_map


class CastleMossTests(unittest.TestCase):
    def test_materials_and_openings(self):
        room = maze._room_geometry("bedroom", "east", (0, 0))
        for wall in maze.WALL_BLOCKS:
            with self.subTest(wall=wall):
                commands = maze._castle_moss_commands([room], 42, wall)
                if wall not in ("stone_bricks", "cobblestone"):
                    self.assertEqual(commands, [])
                    continue
                moss = "mossy_" + wall
                lines = ["fill ~1 ~ ~-2 ~5 ~3 ~2 minecraft:stone_bricks",
                         "setblock ~1 ~ ~-2 minecraft:glass",
                         "setblock ~1 ~ ~2 minecraft:air", *commands,
                         maze.BUTTON_WALL, maze.LIGHT_PLACEMENT]
                materials = maze._material_map(wall, "oak_planks", "default")
                result = maze._function_text(lines, materials).splitlines()
                blocks = block_map(result)
                self.assertIn(moss, blocks.values())
                self.assertEqual(blocks[1, 0, -2], "glass")
                self.assertNotIn((1, 0, 2), blocks)
                for line in result[-2:]:
                    self.assertIn(f'"minecraft:{moss}"', line)
                self.assertFalse(maze._castle_moss_commands([dict(room, dungeon=True)], 42, wall))

    def test_corridor_seams_are_not_facade_corners(self):
        rooms = [maze._room_geometry("corridor_type1", "east", (x, 0), 8) for x in (0, 9, 18)]
        cells = set.union(*(room["footprint"] for room in rooms))
        self.assertEqual(maze._facade_corners(cells), {(1, -2), (1, 2), (28, -2), (28, 2)})
        # Стык на нижнем этаже остаётся углом отдельной секции этажом выше.
        rooms.append(dict(rooms[0], y=7))
        lines = ["fill ~1 ~ ~-2 ~28 ~9 ~2 minecraft:stone_bricks"]
        lines += maze._castle_moss_commands(rooms, 42, "stone_bricks")
        blocks = block_map(lines)
        for x in (10, 19):
            for z in (-2, 2):
                self.assertEqual(blocks[x, 1, z], "stone_bricks")
        self.assertTrue(any(blocks[10, 8, z] == "mossy_stone_bricks" for z in (-2, 2)))

    def test_patches_rotate_with_room_and_favour_low_corners(self):
        patterns = set()
        heights = Counter()
        positions = Counter()
        for seed in range(16):
            for face in maze.DIR_ORDER:
                room = maze._room_geometry("library", face, (4, -3), 13, 9)
                room["y"] = 7
                walls = room["footprint"] - room["interior"]
                lines = [f"fill ~{x} ~7 ~{z} ~{x} ~10 ~{z} minecraft:stone_bricks" for x, z in walls]
                lines += maze._castle_moss_commands([room], seed, "stone_bricks")
                pattern = frozenset((*maze._object_point(room, (x, z), local=True), y-7)
                                    for (x, y, z), block in block_map(lines).items()
                                    if block == "mossy_stone_bricks")
                if face == maze.DIR_ORDER[0]:
                    expected = pattern
                    patterns.add(pattern)
                    for x, z, h in pattern:
                        heights[h] += 1
                        positions[min(x-1, 15-x) + 5-abs(z) <= 1] += 1
                self.assertEqual(pattern, expected)
        self.assertGreater(len(patterns), 1)
        self.assertGreater(positions[True], 5 * positions[False])
        self.assertGreater(positions[False], 0)
        self.assertGreater(heights[0], heights[1])
        self.assertGreater(heights[1], heights[2])
