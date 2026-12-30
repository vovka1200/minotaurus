import random
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import minotaurus as maze
from preview.maze_preview import block_map


class PalaceTests(unittest.TestCase):
    def test_corner_steps(self):
        room = maze._room_geometry("bedroom", "east", (0, 0))
        commands = maze._roof_commands([room], palace=True)
        self.assertEqual(len(commands), 12)
        self.assertIn("setblock ~1 ~5 ~-2 minecraft:stone_bricks", commands)
        self.assertIn("setblock ~2 ~5 ~-2 minecraft:stone_brick_stairs[facing=west,half=bottom]", commands)
        self.assertIn("setblock ~1 ~5 ~-1 minecraft:stone_brick_stairs[facing=north,half=bottom]", commands)

    def test_dome_and_clearance(self):
        room = maze._room_geometry("library", "east", (0, 0), length=7, width=7)
        commands = maze._roof_commands([room], palace=True, fixtures={(5, 3, 0)})
        blocks = block_map(commands)
        self.assertEqual(blocks[5, 6, 0], "stone_bricks")
        self.assertEqual(blocks[5, 5, 0], "iron_chain")
        self.assertEqual(blocks[5, 4, 0], "iron_chain")
        self.assertIn((5, 5, 3), blocks)
        self.assertNotIn((8, 5, 3), blocks)
        self.assertNotIn((6, 4, 0), blocks)
        self.assertIn("setblock ~7 ~5 ~0 minecraft:stone_brick_stairs[facing=east,half=top]", commands)
        self.assertIn("setblock ~8 ~4 ~0 minecraft:stone_brick_stairs[facing=east,half=top]", commands)
        blocked = maze._roof_commands([room], palace=True, covered={((5, 0), 4)})
        self.assertNotIn((5, 6, 0), block_map(blocked))

    def test_inside_stairs_preserve_both_openings(self):
        for size in (9, 10, 11, 14):
            room = maze._room_geometry("library", "east", (0, 0), length=size-2, width=size-2)
            xs, zs = zip(*room["footprint"])
            cx, cz = min(xs) + max(xs), min(zs) + max(zs)
            ceiling = f"fill ~{min(xs)} ~4 ~{min(zs)} ~{max(xs)} ~4 ~{max(zs)} minecraft:stone_bricks"
            blocks = block_map([ceiling, *maze._roof_commands([room], palace=True)])
            for y, diameter in ((4, size-5), (5, size-7)):
                for x, z in room["footprint"]:
                    if (2*x-cx)**2 + (2*z-cz)**2 <= diameter**2:
                        self.assertNotIn((x, y, z), blocks)

    def test_dome_slope_and_removal(self):
        room = maze._room_geometry("library", "east", (0, 0), length=9, width=9)
        materials = maze._material_map("sandstone", "cut_sandstone", "default")
        build = maze._function_text(maze._roof_commands([room], palace=True), materials)
        remove = maze._function_text(maze._roof_commands([room], palace=True, remove=True), materials)
        for x, y, block in (
            (2, 4, "sandstone_stairs[facing=west,half=top]"),
            (3, 5, "sandstone_stairs[facing=west,half=top]"),
            (9, 5, "sandstone_stairs[facing=east,half=top]"),
            (10, 4, "sandstone_stairs[facing=east,half=top]"),
            (2, 5, "sandstone_stairs[facing=east,half=bottom]"),
            (3, 6, "sandstone_slab[type=bottom]"),
            (4, 6, "sandstone_stairs[facing=east,half=bottom]"),
            (6, 6, "sandstone"),
            (8, 6, "sandstone_stairs[facing=west,half=bottom]"),
            (9, 6, "sandstone_slab[type=bottom]"),
            (10, 5, "sandstone_stairs[facing=west,half=bottom]"),
        ):
            pos = f"~{x} ~{y} ~0"
            self.assertIn(f"setblock {pos} minecraft:{block}\n", build)
            self.assertIn(f"fill {pos} {pos} minecraft:air replace minecraft:{block.split('[')[0]}\n", remove)

    def test_inside_corners_and_lantern_chains(self):
        room = maze._room_geometry("library", "east", (0, 0), length=9, width=9)
        commands = maze._roof_commands([room], palace=True, fixtures={(8, 3, 0)})
        self.assertIn("setblock ~8 ~5 ~2 minecraft:stone_brick_stairs[facing=east,half=top,shape=inner_right]", commands)
        blocks = block_map(commands)
        self.assertEqual(blocks[8, 4, 0], "iron_chain")
        self.assertEqual(blocks[8, 5, 0], "iron_chain")
        self.assertNotIn((6, 5, 0), blocks)
        self.assertEqual(blocks[6, 6, 0], "stone_bricks")
        treasury = maze._room_geometry("treasury", "east", (0, 0))
        self.assertFalse(any("half=top" in line for line in maze._roof_commands([treasury], palace=True)))

    def test_cracked_wall_materials(self):
        command = "setblock ~ ~ ~ minecraft:cracked_stone_bricks"
        for wall in maze.WALL_BLOCKS:
            with self.subTest(wall=wall):
                materials = maze._material_map(wall, "oak_planks", "default")
                expected = (f"cracked_{wall}" if wall in ("stone_bricks", "deepslate_bricks", "nether_bricks")
                            else wall)
                self.assertEqual(maze._function_text([command], materials).strip(),
                                 f"setblock ~ ~ ~ minecraft:{expected}")

    def test_sand_replaces_only_palace_gravel(self):
        commands = ["fill ~1 ~-1 ~0 ~3 ~-1 ~0 minecraft:gravel",
                    "setblock ~4 ~-1 ~0 minecraft:dirt_path"]
        for floor, surface in (("cut_sandstone", "sand"), ("oak_planks", "gravel")):
            materials = maze._material_map("sandstone", floor, "default")
            blocks = block_map(maze._function_text(commands, materials).splitlines())
            self.assertEqual([blocks[x, -1, 0] for x in range(1, 5)], [surface] * 3 + ["dirt_path"])

    def test_sandstone_yard_walls_and_rubble(self):
        commands = maze.generate_courtyard_commands(42, "east", maze.MINOTAUR_YARD)
        materials = maze._material_map("sandstone", "cut_sandstone", "default")
        text = maze._function_text(commands, materials)
        self.assertNotIn("minecraft:cracked_", text)
        self.assertNotIn("minecraft:mossy_stone_bricks", text)
        blocks = block_map(text.splitlines())
        original = block_map(commands)
        gravel = {pos for pos, block in original.items() if block == "gravel"}
        self.assertTrue(gravel)
        self.assertEqual({pos for pos, block in blocks.items() if block == "sand"}, gravel)
        self.assertNotIn("gravel", blocks.values())
        for source, target in (("cracked_stone_bricks", "chiseled_sandstone"),
                               ("mossy_stone_bricks", "sandstone")):
            positions = {pos for pos, block in original.items() if block == source}
            self.assertTrue(positions)
            self.assertEqual({blocks[pos] for pos in positions}, {target})

    def test_room_and_corridor_finishes(self):
        room = maze._room_geometry("bedroom", "east", (0, 0))
        hall = maze._room_geometry("corridor_type1", "east", (5, 0), length=5)
        room.update(bed_color="blue", y=7)
        hall["y"] = 7
        for part in (room, hall):
            part["doors"][0]["used"] = True
        materials = maze._material_map("sandstone", "cut_sandstone", "default")
        lines = maze._maze_room_commands([room, hall], random.Random(42), interior=False, palace=True)
        blocks = block_map(maze._function_text(lines, materials).splitlines())
        self.assertEqual(blocks[3, 6, 0], "jungle_planks")
        self.assertEqual(blocks[8, 6, 0], "cut_sandstone")
        for y in (6, 11):
            self.assertEqual(blocks[3, y, 2], "sandstone")
        for y in range(7, 11):
            self.assertEqual(blocks[1, y, 2], "sandstone")
            self.assertEqual(blocks[3, y, 2], "smooth_sandstone")
        for x in (1, 6):
            self.assertNotIn((x, 7, 0), blocks)
            self.assertEqual(blocks[x, 7, 1], "cut_sandstone")
            self.assertEqual(blocks[x, 9, 0], "cut_sandstone")
        self.assertEqual(blocks[12, 7, 0], "smooth_sandstone")

    def test_special_floors(self):
        pantry = maze.pantry_structure_commands("east", (0, 0), {"corner": 1}, interior=False, palace=True)
        blocks = block_map(pantry)
        self.assertEqual(blocks[4, -1, 0], "jungle_planks")
        self.assertEqual(blocks[4, 3, 0], "snow_block")
        layout = maze.roll_treasury_layout(random.Random(42))
        blocks = block_map(maze.treasury_structure_commands("east", (0, 0), layout, palace=True))
        self.assertEqual(blocks[4, -2, 2], "jungle_planks")
        self.assertEqual(blocks[4, -2, 0], "waxed_copper_block")
        self.assertEqual(blocks[9, -2, 0], "gold_block")

    def test_forge_floor(self):
        forge = maze._room_geometry("forge", "east", (0, 0))
        forge["forge"] = maze.roll_forge_layout(random.Random(42), "blue")
        commands = maze._maze_room_commands([forge], random.Random(42), palace=True)
        self.assertEqual(block_map(commands)[2, -1, 0], "jungle_planks")

    def test_datapack(self):
        plan = [[("library", (7, 7), 1), ("bedroom", None, 1)]]
        with TemporaryDirectory() as folder, patch.object(maze, "_passes_per_floor", return_value=32), \
                patch.object(maze, "_maze_worker_count", return_value=1):
            maze.write_datapack(Path(folder), seed=42, structure="palace", room_plan=plan, floors=1)
            root = Path(folder) / "data" / maze.NAMESPACE / "function"
            for face in maze.DIR_ORDER:
                build = (root / f"maze_{face}.mcfunction").read_text()
                remove = (root / f"demaze_{face}.mcfunction").read_text()
                self.assertIn("minecraft:jungle_planks", build)
                self.assertIn("minecraft:cut_sandstone", build)
                self.assertIn("minecraft:smooth_sandstone", build)
                self.assertIn("minecraft:sandstone_stairs[facing=", build)
                self.assertIn("minecraft:iron_chain", build)
                self.assertNotIn("minecraft:stone_bricks", build)
                self.assertIn("minecraft:air replace minecraft:sandstone_stairs", remove)
                self.assertIn("minecraft:air replace minecraft:sandstone\n", remove)
