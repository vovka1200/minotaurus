from unittest.mock import Mock, patch
import re
import random
import unittest
from collections import Counter

import minotaurus as maze

PATH_BLOCKS = ("minecraft:dirt_path", "minecraft:gravel")


class LibraryTests(unittest.TestCase):
    def test_shelf_books_have_enchantments(self):
        limits = dict(maze.LIBRARY_ENCHANTMENTS)
        for seed in range(10):
            shelves = [cmd for cmd in maze.generate_library_commands(seed)
                       if "minecraft:chiseled_bookshelf[" in cmd]
            self.assertTrue(shelves)
            for cmd in shelves:
                books = re.findall(
                    r'Slot:(\d)b,components:\{"minecraft:stored_enchantments":'
                    r'\{"minecraft:(\w+)":(\d+)\}', cmd
                )
                self.assertEqual(len(books), cmd.count('id:"minecraft:enchanted_book"'))
                self.assertTrue(1 <= len(books) <= 5)
                self.assertEqual(len({name for _, name, _ in books}), len(books))
                for slot, name, level in books:
                    self.assertIn(f"slot_{slot}_occupied=true", cmd)
                    self.assertTrue(1 <= int(level) <= limits[name])

    def test_interior_bookshelf_wall_and_aisles(self):
        rng = random.Random(42)
        for width in range(5, 11):
            lo, hi = maze.library_r_extents(width)
            for length in range(5, 11):
                for _ in range(10):
                    layout = maze.roll_library_layout(rng, width, length)
                    wall = {(f, r) for f, r in layout["shelf_cells"]
                            if 2 < f < length + 1 and lo < r < hi}
                    if min(width, length) < 7 or max(width, length) < 8:
                        self.assertFalse(wall)
                        continue
                    self.assertGreaterEqual(len(wall), 3)
                    self.assertTrue(any(len(set(axis)) == 1 for axis in zip(*wall)))
                    obstacles = set(layout["shelf_cells"]) - wall
                    obstacles.update(layout["lecterns"])
                    obstacles.update((c["f"], c["r"]) for c in layout["candles"])
                    obstacles.add(layout["chest"]["cell"])
                    obstacles.add(maze.library_center(length, width))
                    obstacles.add(layout["cartography_table"])
                    for f, r in wall:
                        self.assertFalse(any((f + df, r + dr) in obstacles
                                             for df in (-1, 0, 1)
                                             for dr in (-1, 0, 1)))


class CorridorLightTests(unittest.TestCase):
    def test_torch_distribution(self):
        rng = Mock()
        rng.randint.side_effect = range(1, 101)
        counts = Counter(len(maze.corridor_torch_commands(rng, "a", "b"))
                         for _ in range(100))
        self.assertEqual(counts, {0: 85, 1: 13, 2: 2})

    def test_all_corridor_types(self):
        for generate in (
            maze.generate_corridor_commands, maze.generate_corridor_type2_commands,
            maze.generate_corridor_type3_commands, maze.generate_corridor_type4_commands,
            maze.generate_corridor_type5_commands,
        ):
            for seed in (None, 42):
                commands = generate(seed)
                self.assertFalse(any("minecraft:lantern" in c or "candle[" in c
                                     for c in commands))
                torches = [c for c in commands if "minecraft:wall_torch" in c]
                if seed is None:
                    self.assertTrue(torches)
                    self.assertTrue(all("corridor_light {roll:" in c for c in torches))
                else:
                    self.assertLessEqual(len(torches), 2)


class LaboratoryTests(unittest.TestCase):
    def test_optional_candles(self):
        sizes = set()
        for seed in range(30):
            candles = maze.roll_laboratory_candles(random.Random(seed))
            sizes.add(len(candles))
            commands = maze.laboratory_structure_commands("east", (0, 0), candles)
            self.assertEqual(sum("lit=true" in cmd for cmd in commands), len(candles))
            for r, (color, count) in candles.items():
                self.assertIn(count, range(1, 5))
                self.assertIn(f"setblock ~4 ~0 ~{r} minecraft:birch_planks", commands)
                self.assertIn(f"setblock ~4 ~1 ~{r} minecraft:{color}[candles={count},lit=true]", commands)
        self.assertEqual(sizes, {0, 1, 2})

    def test_structure_and_supplies(self):
        origin = (13, -7)
        for face in maze.DIR_ORDER:
            with self.subTest(face=face):
                room = maze._room_geometry("laboratory", face, origin)
                self.assertEqual(len(room["interior"]), 25)
                self.assertEqual(len(room["doors"]), 1)
                commands = maze._room_build_commands(room, None)
                text = "\n".join(commands)
                center = maze.rel(face, 4, 3, 0, origin)
                self.assertIn(f"setblock {center} minecraft:lantern[hanging=true]", commands)
                self.assertEqual(text.count("minecraft:lantern"), 1)
                self.assertNotRegex(text, r"chain|glass_pane|iron_bars")
                self.assertEqual(text.count("minecraft:oak_door["), 2)
                self.assertEqual(text.count("minecraft:brewing_stand"), 1)
                self.assertEqual(text.count("minecraft:birch_planks"), 2)
                shelves = [cmd for cmd in commands if maze.SHELF_BLOCK in cmd]
                self.assertEqual(len(shelves), 2)
                effects = set()
                for shelf in shelves:
                    self.assertIn(f"facing={maze.OPPOSITE_DIRECTIONS[face]}", shelf)
                    self.assertEqual(shelf.count("minecraft:glass_bottle"), 1)
                    self.assertEqual(shelf.count("minecraft:potion_contents"), 2)
                    effects.update(re.findall(r'potion:"minecraft:(\w+)"', shelf))
                self.assertEqual(len(effects), 4)
                chests = [cmd for cmd in commands if "minecraft:chest[" in cmd]
                self.assertEqual(len(chests), 4)
                for item in ("glass_bottle", "potion_contents", "nether_wart", "red_dye"):
                    self.assertEqual(sum(item in cmd for cmd in chests), 1)


class ArmoryTests(unittest.TestCase):
    def test_bow_and_crossbow_on_separate_shelves(self):
        for seed in range(100):
            shelves = maze.roll_armory_layout(random.Random(seed))["shelves"]
            ranged = []
            for shelf in shelves:
                items = [name for name, count in shelf["items"]]
                self.assertLessEqual(len(items), 3)
                self.assertTrue(set(items).intersection(maze.ARMORY_SWORDS))
                self.assertTrue(set(items).intersection(maze.ARMORY_SPEARS))
                ranged.extend(name for name in items if name in ("bow", "crossbow"))
            self.assertCountEqual(ranged, ["bow", "crossbow"])


class PreviewTests(unittest.TestCase):
    def test_gl_context_failure_requests_software_preview(self):
        from maze_preview import MazeView

        view = MazeView.__new__(MazeView)
        view.gl_area = Mock()
        view.fallback = Mock()
        error = RuntimeError("no GL context")
        view.gl_area.get_error.return_value = error
        view.init_gl(view.gl_area)
        view.fallback.assert_called_once_with(error)
        self.assertIsNone(view.renderer)

    def test_gl_drag_redraws_geometry_and_labels(self):
        from maze_preview import MazeView

        view = MazeView.__new__(MazeView)
        view.gl_area, view.labels = Mock(), Mock()
        view.origin = (10, 10, 0, 0.6, 1)
        view.drag(view.gl_area, Mock(x=20, y=15))
        view.gl_area.queue_render.assert_called_once_with()
        view.labels.queue_draw.assert_called_once_with()

    def test_drag_moves_grabbed_edge_with_pointer(self):
        import math
        from maze_preview import MazeView

        view = MazeView.__new__(MazeView)
        area = Mock()
        area.get_allocated_height.return_value = 600
        for start_y, z in [(250, -10), (350, 10)]:
            view.yaw, view.pitch, view.zoom = 0, 0.6, 1.5
            view.press(area, Mock(button=1, x=400, y=start_y))
            view.drag(area, Mock(x=420, y=start_y))
            first_x = -z * math.sin(view.yaw)
            self.assertGreater(first_x, 0)
            view.drag(area, Mock(x=440, y=600 - start_y))
            self.assertGreater(-z * math.sin(view.yaw), first_x)
            self.assertEqual(view.zoom, 1.5)
            view.release(area, Mock(button=1))
            self.assertIsNone(view.origin)

    def test_rotation_keeps_render_scale(self):
        from maze_preview import MazeView

        view = MazeView.__new__(MazeView)
        view.area = Mock()
        view.area.get_allocated_width.return_value = 800
        view.area.get_allocated_height.return_value = 600
        view.groups = {}
        view.set_blocks([(0, 0, 0, 31, "stone"), (40, 4, 2, 31, "stone")])
        cr = Mock()
        view.draw(view.area, cr)
        initial = cr.scale.call_args.args[0]
        view.zoom = 1.5
        for view.yaw, view.pitch in [(0, 0.1), (1.57, 0.7), (3, 1.5)]:
            view.draw(view.area, cr)
            self.assertAlmostEqual(cr.scale.call_args.args[0], initial * 1.5)

    def test_highlight_exposes_shared_faces_and_separates_floors(self):
        from maze_preview import surface_blocks

        groups = {}
        regions = [("library", 0, 0, [(0, 0)]), ("bedroom", 1, 1, [(0, 0)])]
        surface_blocks(["fill ~ ~ ~ ~1 ~1 ~ minecraft:stone_bricks"], "", regions, groups)
        self.assertEqual(groups["library"], [(0, 0, 0, 31)])
        self.assertEqual(groups["bedroom"], [(0, 1, 0, 31)])

    def test_floor_offsets_air_and_hidden_faces(self):
        from maze_preview import surface_blocks

        blocks = surface_blocks([
            "east execute positioned ~ ~7 ~ run fill ~1 ~ ~ ~-1 ~ ~ minecraft:stone_bricks",
            "east setblock ~ ~7 ~ minecraft:air",
            "east setblock ~1 ~8 ~ minecraft:oak_planks",
            "west setblock ~ ~ ~ minecraft:stone_bricks",
        ], "east ")
        self.assertCountEqual(blocks, [
            (-1, 7, 0, 31, "stone_bricks"),
            (1, 7, 0, 15, "stone_bricks"),
            (1, 8, 0, 31, "oak_planks"),
        ])


class StartupTests(unittest.TestCase):
    @patch("sys.platform", "linux")
    def test_linux_saves(self):
        self.assertEqual(maze._minecraft_saves_dir(), maze.Path.home() / ".minecraft" / "saves")

    @patch("sys.platform", "win32")
    def test_windows_saves(self):
        home = maze.Path.home()
        with patch.dict("os.environ", {"APPDATA": str(home / "Custom")}):
            self.assertEqual(maze._minecraft_saves_dir(), home / "Custom" / ".minecraft" / "saves")
        with patch.dict("os.environ", {"APPDATA": ""}):
            self.assertEqual(maze._minecraft_saves_dir(), home / "AppData/Roaming/.minecraft/saves")

    @patch("sys.argv", ["minotaurus.py"])
    @patch.object(maze, "run_gui")
    def test_no_arguments_open_gui(self, gui):
        maze.main()
        gui.assert_called_once_with()

    @patch.object(maze, "run_gui")
    @patch.object(maze, "write_datapack", return_value=[])
    @patch.object(maze, "_format_chest_stats", return_value=[])
    @patch("builtins.print")
    def test_arguments_keep_console_mode(self, _print, _stats, write, gui):
        for option in (["--cli"], ["--seed", "42"]):
            with self.subTest(option=option), patch("sys.argv", ["minotaurus.py", *option]):
                write.reset_mock()
                maze.main()
                write.assert_called_once()
                gui.assert_not_called()


class Corridor2Tests(unittest.TestCase):
    def test_sizes_and_openings(self):
        for face in maze.DIR_ORDER:
            for size in range(3, 8):
                origin = (11, -9)
                room = maze._room_geometry("corridor_type2", face, origin, size)
                self.assertEqual((room["width"], room["length"]), (size, size))
                self.assertEqual(len(room["interior"]), size ** 2)
                self.assertEqual(len(room["footprint"]), (size + 2) ** 2)
                commands = maze.corridor_type2_structure_commands(face, origin, size)
                openings = {cmd for cmd in commands if cmd.startswith("setblock ")}
                self.assertEqual(openings, {
                    f"setblock ~{x} ~{y} ~{z} minecraft:air"
                    for door in room["doors"] for x, z in [door["cell"]] for y in (0, 1)
                })

    def test_size_selection(self):
        runtime = maze.generate_corridor_type2_commands()
        for size in range(3, 8):
            floor = maze.corridor_type2_structure_commands(size=size)[1]
            self.assertTrue(any(cmd.endswith(f"{{size:{size}}} run {floor}") for cmd in runtime))
        for seed in range(20):
            size = random.Random(seed).randint(3, 7)
            commands = maze.generate_corridor_type2_commands(seed)
            self.assertIn(maze.corridor_type2_structure_commands(size=size)[1], commands)


class VaseTests(unittest.TestCase):
    def test_vase_rarity(self):
        vases = maze.fill_vases(random.Random(42), [(i, 0) for i in range(10000)])
        counts = Counter(
            "sherd" if item.endswith("_pottery_sherd") else item
            for _, _, item in vases
        )
        self.assertEqual([item for item, _ in counts.most_common()], [
            "terracotta", "water_bucket", "milk_bucket", "redstone",
            "gunpowder", "slime_ball", "sherd",
        ])
        self.assertEqual(sum(maze.VASE_LOOT.values()), 100)

    def test_vase_contents(self):
        rng = random.Random(42)
        allowed = {
            f'minecraft:decorated_pot{{item:{{id:"minecraft:{item}",count:1}}}}'
            for item in ("terracotta", "water_bucket", "milk_bucket", "redstone",
                         "gunpowder", "slime_ball", *maze.VASE_SHERDS)
        }
        corridor = set()
        warehouse = set()
        for _ in range(20):
            vases = maze.roll_corridor_vases(rng, [(i, 0) for i in range(10)])
            layout = maze.roll_warehouse_layout(rng, 9, 9)
            for blocks, commands, count in (
                (corridor, maze.corridor_vase_commands("east", vases), len(vases)),
                (warehouse, maze.warehouse_structure_commands("east", (0, 0), layout),
                 len(layout["vases"])),
            ):
                pots = [cmd.split()[-1] for cmd in commands if "minecraft:decorated_pot" in cmd]
                self.assertEqual(len(pots), count)
                blocks.update(pots)
        for blocks in (corridor, warehouse):
            self.assertTrue(blocks)
            self.assertLessEqual(blocks, allowed)


class FloorTests(unittest.TestCase):
    def test_roof_battlements(self):
        room = maze._room_geometry("bedroom", "east", (0, 0))
        commands = maze._roof_commands([room])
        perimeter = room["footprint"] - room["interior"]
        self.assertCountEqual(
            [cmd.split()[1:4] for cmd in commands],
            [[f"~{x}", "~5", f"~{z}"] for x, z in perimeter],
        )
        for x, z, facing in ((4, -2, "east"), (5, 0, "south"),
                             (4, 2, "west"), (1, 0, "north")):
            self.assertIn(
                f"setblock ~{x} ~5 ~{z} minecraft:stone_brick_stairs[facing={facing},half=bottom]",
                commands,
            )
        adjacent = maze._room_geometry("bedroom", "east", (5, 0))
        joined = maze._roof_commands([room, adjacent])
        self.assertFalse(any(cmd.startswith("setblock ~6 ~5 ~0 ") for cmd in joined))
        upper = dict(room, y=maze.FLOOR_HEIGHT)
        stacked = maze._roof_commands([upper, room])
        self.assertEqual(stacked, maze._roof_commands([upper]))
        self.assertTrue(all(cmd.split()[2] == "~12" for cmd in stacked))
        removed = maze._roof_commands([upper, room], remove=True)
        self.assertCountEqual([cmd.split()[1:4] for cmd in stacked],
                         [cmd.split()[1:4] for cmd in removed])

    def test_roof_passages(self):
        lower = maze._room_geometry("bedroom", "east", (0, 0))
        upper = maze._room_geometry("bedroom", "east", (5, 0))
        for rise in range(1, 8):
            upper["y"] = rise
            rooms = [lower, upper]
            commands = maze._roof_commands(rooms)
            self.assertFalse(any("minecraft:ladder" in c for c in commands))
            self.assertEqual(any(c.startswith(f"setblock ~6 ~{5 + rise} ~0 ") for c in commands),
                             rise > 5)
            supports = []
            if rise <= 5:
                for i in range(rise):
                    step_y = 4 + rise - i
                    self.assertIn(
                        f"setblock ~{5-i} ~{step_y} ~0 minecraft:stone_brick_stairs[facing=east,half=bottom]",
                        commands,
                    )
                    for y in range(5, step_y):
                        supports.append(f"setblock ~{5-i} ~{y} ~0 minecraft:stone_bricks")
            self.assertCountEqual([c for c in commands if c.endswith("minecraft:stone_bricks")],
                                  supports)
            self.assertCountEqual(
                [c.split()[1:4] for c in commands],
                [c.split()[1:4] for c in maze._roof_commands(rooms, remove=True)],
            )

    def test_short_stair_roof(self):
        room = maze._room_geometry(maze.STAIRCASE3_FUNCTION_NAME, "east", (0, 0))
        for rise, facing, x, step in ((2, "east", 2, 1), (-2, "west", 5, -1)):
            commands = maze._roof_commands([dict(room, rise=rise)])
            for i in range(2):
                self.assertIn(
                    f"setblock ~{x + step*i} ~{5 + min(0, rise) + i} ~0 "
                    f"minecraft:stone_brick_stairs[facing={facing},half=bottom]",
                    commands,
                )

    def test_bridge_span(self):
        from maze_preview import surface_blocks

        for face in maze.DIR_ORDER:
            for length in (5, 15):
                bridge = maze._room_geometry(maze.BRIDGE_FUNCTION_NAME, face, (0, 0), length)
                bridge["y"] = maze.FLOOR_HEIGHT
                commands = maze._fill_under_commands([bridge], "stone")
                commands += maze._maze_room_commands([bridge], None)
                blocks = {(x, y, z): m for x, y, z, _, m in surface_blocks(commands, "")}
                fx, fz, rx, rz = maze.FACE_VECTORS[face]
                for f in range(2, length + 2):
                    for r in range(-2, 3):
                        x, z = fx * f + rx * r, fz * f + rz * r
                        if abs(r) == 2:
                            self.assertNotIn((x, z), bridge["footprint"])
                            self.assertNotIn((x, 6, z), blocks)
                            continue
                        self.assertNotIn((x, 5, z), blocks)
                        if abs(r) == 1:
                            self.assertEqual(blocks[x, 7, z], "oak_fence")
                        else:
                            self.assertEqual(blocks[x, 6, z], "oak_planks")
                            self.assertNotIn((x, 7, z), blocks)
                        self.assertNotIn((x, 8, z), blocks)

    def test_fill_under_respects_lower_rooms_and_clearance(self):
        def room(kind, y, *xs):
            return dict(type=kind, y=y, footprint={(x, 0) for x in xs},
                        protected=set(), doors=[])

        lower = room("bedroom", 0, 0)
        lower["protected"].add((1, 0))
        yard = room(maze.COURTYARD_FUNCTION_NAME, 0, 2)
        upper = room("bedroom", 21, 0, 1, 2, 3, 4)
        self.assertEqual(maze._fill_under_commands([lower, yard], "stone"), [])
        self.assertCountEqual(maze._fill_under_commands([upper, lower, yard], "stone"), [
            "fill ~0 ~5 ~0 ~1 ~18 ~0 stone",
            "fill ~1 ~-2 ~0 ~1 ~-1 ~0 stone",
            "fill ~3 ~-2 ~0 ~4 ~18 ~0 stone",
        ])

    def test_fill_under_leaves_entire_gap_above_courtyard(self):
        for kind in maze.MAZE_COURTYARD_TYPES:
            def level(room_type, y):
                return dict(type=room_type, y=y, footprint={(0, 0)}, protected=set(), doors=[])

            rooms = [level(kind, 7), level("bedroom", 35), level("bedroom", 49)]
            self.assertEqual(maze._fill_under_commands(rooms, "stone"), [
                "fill ~0 ~-2 ~0 ~0 ~4 ~0 stone",
                "fill ~0 ~40 ~0 ~0 ~46 ~0 stone",
            ], kind)

    def test_fill_under_build_and_remove(self):
        room = maze._room_geometry("corridor_type1", "east", (0, 0), 5)
        room["y"] = maze.FLOOR_HEIGHT
        built = (0, {face: [room] for face in maze.DIR_ORDER})

        def added(generator):
            normal, _ = generator(42, "east", None, built=built)
            filled, _ = generator(42, "east", None, built=built, fill_under=True)
            return Counter(filled) - Counter(normal)

        blocks = added(maze._maze_commands)
        self.assertTrue(blocks)
        self.assertEqual(added(maze._demaze_commands), Counter(
            cmd.replace("minecraft:stone_bricks", "minecraft:air")
            for cmd in blocks.elements()
        ))

    def test_courtyard_path_material(self):
        for kind in maze.MAZE_COURTYARD_TYPES:
            seen = set()
            for seed in range(10):
                commands = maze.generate_courtyard_commands(seed, "east", kind)
                materials = {cmd.split()[-1] for cmd in commands if cmd.endswith(PATH_BLOCKS)}
                self.assertEqual(len(materials), 1)
                seen.update(materials)
            self.assertEqual(seen, set(PATH_BLOCKS))

    def test_courtyard_variants(self):
        options = maze.courtyard_options()
        self.assertEqual(len(set(options)), 30)
        for length, width, side in options:
            self.assertEqual(min(length, width), 5)
            self.assertIn(max(length, width), range(7, 16, 2))
            for face in maze.DIR_ORDER:
                room = maze._room_geometry(
                    maze.COURTYARD_FUNCTION_NAME, face, (7, -9), length, width, side
                )
                commands = maze._maze_room_commands([room], random.Random(42))
                self.assertEqual(len(room["interior"]), length * width)
                self.assertEqual(len(room["doors"]), 2)
                for door in room["doors"]:
                    x, z = door["cell"]
                    wall = door["wall"]
                    self.assertEqual(sum(a for a, _ in wall), x * len(wall))
                    self.assertEqual(sum(b for _, b in wall), z * len(wall))
                    self.assertIn(f"fill ~{x} ~0 ~{z} ~{x} ~1 ~{z} minecraft:air", commands)
                    self.assertTrue(any(
                        f"~{x} ~-1 ~{z}" in cmd and cmd.endswith(PATH_BLOCKS)
                        for cmd in commands
                    ))
                peaks = [cmd for cmd in commands if cmd.startswith("setblock")
                         and cmd.split()[2] == "~5" and cmd.endswith("minecraft:stone_bricks")]
                self.assertEqual(len(peaks), (max(length, width) + 1) // 2)

                lower = [cmd for cmd in commands if cmd.endswith(",half=top]")]
                self.assertEqual(len(lower), 4 * len(peaks))
                for cmd in lower:
                    _, x, y, z, block = cmd.split()
                    self.assertIn(y, ("~3", "~4"))
                    facing = block.split("facing=")[1].split(",")[0]
                    upper = maze.OPPOSITE_DIRECTIONS[facing]
                    self.assertIn(
                        f"setblock {x} ~{int(y[1:])+1} {z} "
                        f"minecraft:stone_brick_stairs[facing={upper},half=bottom]",
                        commands,
                    )

    def test_courtyard_type2(self):
        kind = maze.COURTYARD2_FUNCTION_NAME
        options = maze.courtyard_options(kind)
        self.assertEqual({len(sides) + 1 for _, _, sides in options}, {2, 3, 4})
        self.assertEqual({max(l, w) for l, w, _ in options}, set(range(7, 16, 2)))
        for length, width, sides in options:
            self.assertEqual(min(length, width), 7)
            for face in maze.DIR_ORDER:
                room = maze._room_geometry(kind, face, (7, -9), length, width, sides)
                for door in room["doors"]:
                    door["used"] = True
                commands = maze._maze_room_commands([room], random.Random(42))
                self.assertEqual(len(room["interior"]), length * width)
                self.assertEqual(len(room["doors"]), 1 + len(sides))
                for door in room["doors"]:
                    x, z = door["cell"]
                    self.assertIn(f"fill ~{x} ~0 ~{z} ~{x} ~1 ~{z} minecraft:air", commands)
                    self.assertTrue(any(
                        f"~{x} ~-1 ~{z}" in cmd and cmd.endswith(PATH_BLOCKS)
                        for cmd in commands
                    ))
                arches = (max(length, width) + 1) // 2
                heights = Counter(cmd.split()[2] for cmd in commands
                                  if cmd.startswith("setblock") and "stone_brick" in cmd)
                self.assertEqual(heights, {"~3": 2*arches, "~4": 4*arches, "~5": 5*arches})

    def test_courtyard_type3(self):
        kind = maze.COURTYARD3_FUNCTION_NAME
        options = maze.courtyard_options(kind)
        self.assertEqual([(l, w) for l, w, _ in options], [(n, n) for n in range(10, 16)])
        for size, width, sides in options:
            for face in maze.DIR_ORDER:
                room = maze._room_geometry(kind, face, (7, -9), size, width, sides)
                self.assertEqual(len(room["interior"]), size ** 2)
                self.assertEqual(len(room["doors"]), 4)
                for door in room["doors"]:
                    door["used"] = True
                    wall = door["wall"]
                    for axis, coord in enumerate(door["cell"]):
                        center = sum(c[axis] for c in wall) / len(wall)
                        self.assertLessEqual(abs(coord - center), 0.5)
                commands = maze._maze_room_commands([room], random.Random(42))
                paths = set()
                plants = {}
                for cmd in commands:
                    if cmd.endswith(PATH_BLOCKS):
                        x, _, z, xx, _, zz = map(int, re.findall(r"~(-?[0-9]+)", cmd))
                        paths.update((a, b) for a in range(min(x, xx), max(x, xx)+1)
                                     for b in range(min(z, zz), max(z, zz)+1))
                    if cmd.startswith("setblock"):
                        x, y, z = map(int, re.findall(r"~(-?[0-9]+)", cmd))
                        self.assertNotIn((x, y, z), plants)
                        plants[x, y, z] = cmd.split()[-1]
                self.assertEqual(len(paths), 2 * size + 3)
                self.assertTrue(all(d["cell"] in paths for d in room["doors"]))
                self.assertTrue(paths.isdisjoint((x, z) for x, y, z in plants))
                trees = [(x, z) for (x, y, z), block in plants.items()
                         if block == "minecraft:oak_fence"]
                self.assertTrue(0 < len(trees) <= 4)
                for x, z in trees:
                    self.assertTrue(plants[x, 1, z].endswith("_leaves[persistent=true]"))

    def test_courtyard_type4(self):
        kind = maze.COURTYARD4_FUNCTION_NAME
        options = maze.courtyard_options(kind)
        self.assertEqual({(w, side) for _, w, side in options},
                         {(w, side) for w in range(3, 11) for side in ("left", "right")})
        for length, width, side in options:
            for face in maze.DIR_ORDER:
                room = maze._room_geometry(kind, face, (7, -9), length, width, side)
                self.assertEqual(len(room["interior"]), width * (2 * length - width))
                self.assertEqual(len(room["doors"]), 2)
                turns = maze.LEFT_DIRECTIONS if side == "left" else maze.RIGHT_DIRECTIONS
                self.assertEqual(room["doors"][1]["dir"], turns[face])
                for door in room["doors"]:
                    door["used"] = True
                paths, grass = set(), set()
                for cmd in maze._maze_room_commands([room], random.Random(42)):
                    if cmd.startswith("setblock"):
                        x, _, z = map(int, re.findall(r"~(-?[0-9]+)", cmd))
                        self.assertIn((x, z), room["interior"] - paths)
                        continue
                    if not cmd.endswith((*PATH_BLOCKS, "minecraft:grass_block")):
                        continue
                    x, _, z, xx, _, zz = map(int, re.findall(r"~(-?[0-9]+)", cmd))
                    cells = paths if cmd.endswith(PATH_BLOCKS) else grass
                    cells.update((a, b) for a in range(min(x, xx), max(x, xx)+1)
                                 for b in range(min(z, zz), max(z, zz)+1))
                self.assertEqual(grass, room["interior"])
                self.assertEqual(paths - grass, {d["cell"] for d in room["doors"]})
                (x, z), (xx, zz) = [d["cell"] for d in room["doors"]]
                self.assertEqual(len(paths), abs(x-xx) + abs(z-zz) + 1)

    def test_courtyard_type5(self):
        from maze_preview import surface_blocks

        kind = maze.COURTYARD5_FUNCTION_NAME
        options = maze.courtyard_options(kind)
        self.assertEqual([(l, w) for l, w, _ in options], [(n, n) for n in range(7, 16)])
        for size, width, sides in options:
            for face in maze.DIR_ORDER:
                room = maze._room_geometry(kind, face, (0, 0), size, width, sides)
                self.assertEqual(len(room["doors"]), 4)
                for door in room["doors"]:
                    door["used"] = True
                commands = maze._maze_room_commands([room], random.Random(42))
                blocks = {(x, y, z): m for x, y, z, _, m in surface_blocks(commands, "")}
                self.assertIn("water", blocks.values())
                paths = {(x, z) for (x, y, z), m in blocks.items()
                         if y == -1 and m in ("dirt_path", "gravel")}
                expected = set()
                for door in room["doors"]:
                    x, z = door["cell"]
                    expected.add((x, z))
                    expected.update((x+dx, z+dz) for dx, dz, _, _ in maze.FACE_VECTORS.values()
                                    if (x+dx, z+dz) in room["interior"])
                xs, zs = zip(*room["interior"])
                for x, z in room["interior"]:
                    depth = min(x-min(xs), max(xs)-x, z-min(zs), max(zs)-z)
                    if depth == 1:
                        expected.add((x, z))
                    if depth == 2:
                        self.assertEqual(blocks[x, 0, z], "stone_bricks")
                self.assertEqual(paths, expected)

    def test_courtyard_clearance(self):
        for kind in maze.MAZE_COURTYARD_TYPES:
            length, width, sides = maze.courtyard_options(kind)[0]
            yard = maze._room_geometry(kind, "east", (0, 0), length, width, sides)
            commands = maze._room_build_commands(yard, random.Random(42))
            top = 5 + maze.FLOOR_HEIGHT + 1
            self.assertTrue(any(f" ~{top} " in cmd and cmd.endswith("minecraft:air")
                                for cmd in commands))
            room = maze._room_geometry("bedroom", "east", (2, 0))
            room["floor_y"] = 2 * maze.FLOOR_HEIGHT
            for bottom in (top, top + 1):
                room["y"] = bottom + 2
                self.assertEqual(maze._can_shift_branch(room, [yard]), bottom > top)

    def test_courtyard_above_high_room(self):
        yard = maze._room_geometry(maze.COURTYARD_FUNCTION_NAME, "east", (0, 0), 7)
        yard["y"] = maze.FLOOR_HEIGHT
        kitchen = maze._room_geometry("kitchen", "east", (0, 0))
        kitchen["kitchen"] = maze.roll_kitchen_layout(random.Random(42))
        commands = maze._maze_room_commands([yard, kitchen], random.Random(42))
        floor = next(i for i, cmd in enumerate(commands) if "grass_block" in cmd)
        self.assertIn("positioned ~ ~7 ~", commands[floor])
        self.assertGreater(floor, max(i for i, cmd in enumerate(commands)
                                      if cmd.startswith("fill ") and " ~5 " in cmd))

    def test_corridor_floor_above_high_room(self):
        corridor = maze._room_geometry("corridor_type4", "east", (0, 0), 8)
        corridor["y"] = maze.FLOOR_HEIGHT
        kitchen = maze._room_geometry("kitchen", "east", (0, 2))
        kitchen["kitchen"] = maze.roll_kitchen_layout(random.Random(42))
        commands = maze._maze_room_commands([corridor, kitchen], random.Random(42))
        self.assertIn("execute positioned ~ ~7 ~ run fill ~2 ~-1 ~-2 ~9 ~-1 ~2 minecraft:oak_planks", commands)
        self.assertEqual(maze.FLOOR_HEIGHT - 2, maze.KITCHEN_HEIGHT)
        self.assertEqual(maze.FLOOR_HEIGHT - 2, maze.LIVING_ROOM_HEIGHT)
        ceiling = max(int(cmd.split()[i][1:]) for cmd in commands
                      if cmd.startswith("fill ") for i in (2, 5))
        self.assertLess(ceiling, maze.FLOOR_HEIGHT - 1)

    def test_living_room_music_disc_selection(self):
        def disc(seed):
            return maze.roll_living_room_layout(random.Random(seed), 10, 10)["music_disc"]

        discs = [disc(seed) for seed in range(20)]
        self.assertEqual(discs, [disc(seed) for seed in range(20)])
        self.assertGreater(len(set(discs)), 1)
        self.assertTrue(set(discs).issubset(maze.LIVING_ROOM_MUSIC_DISCS))

    def test_living_room_jukebox(self):
        for face in maze.RIGHT_DIRECTIONS:
            for width in maze.LIVING_ROOM_SIZES:
                layout = maze.roll_living_room_layout(random.Random(1), width, 10)
                origin = (7, -3)
                commands = maze.living_room_structure_commands(face, origin, layout)
                disc = layout["music_disc"]
                left, _ = maze.living_room_r_extents(width)
                blocks = [
                    "minecraft:jukebox",
                    "minecraft:hopper[facing=down]",
                    f"minecraft:chest[facing={face},type=single]"
                    '{Items:[{id:"minecraft:' + disc + '",count:1,Slot:0b}]}',
                ]
                for height, block in enumerate(blocks):
                    pos = maze.rel(face, 2, height, left, origin)
                    self.assertIn(f"setblock {pos} {block}", commands)

    def test_living_room_window_clearance(self):
        layout = {"length": 10, "width": 10, "extra_door": None, "windows": ["far", "left", "right"]}
        room = maze._room_geometry("living_room", "east", (0, 0), living_layout=layout)
        centers = maze.living_room_wall_centers(10, 10)
        for wall, (dx, dz) in {"far": (1, 0), "left": (0, -1), "right": (0, 1)}.items():
            for x, z in centers[wall]:
                for d in range(8):
                    self.assertIn((x + d*dx, z + d*dz), room["protected"])
                self.assertNotIn((x + 8*dx, z + 8*dz), room["protected"])

    def test_short_stairs(self):
        for face in maze.DIR_ORDER:
            for rise in (2, -2):
                stairs = maze.generate_staircase_type3_commands(face, rise=rise)
                uphill = face if rise > 0 else maze.OPPOSITE_DIRECTIONS[face]
                steps = [cmd for cmd in stairs if "oak_stairs" in cmd]
                self.assertEqual(len(steps), 2)
                for i, step in enumerate(steps):
                    f = 3+i if rise > 0 else 4-i
                    pos = maze.rel(face, f, min(0, rise)+i, 0)
                    self.assertEqual(step, f"setblock {pos} minecraft:oak_stairs[facing={uphill},half=bottom]")
                for f, y in ((2, 0), (5, rise)):
                    pos = maze.rel(face, f, y-1, 0)
                    self.assertIn(f"setblock {pos} minecraft:oak_planks", stairs)
                for f, y in ((1, 0), (6, rise)):
                    self.assertIn(f"fill {maze.rel(face, f, y, 0)} "
                                  f"{maze.rel(face, f, y+1, 0)} minecraft:air", stairs)

    def test_short_branch_respects_other_floors(self):
        def plan(blockers):
            branch = maze._room_geometry("corridor_type1", "east", (0, 0), 4)
            branch["short_branch"] = True
            room = maze._room_geometry("bedroom", "east", (5, 0))
            rooms = [branch, room]
            for level in blockers:
                rooms.append(dict(room, y=level*maze.FLOOR_HEIGHT))
            maze._add_short_stairs(rooms, random.Random(42))
            return rooms

        for level in (1, -1):
            stairs, room, _ = plan([level])
            self.assertEqual(stairs["rise"], -2*level)
            self.assertEqual(room["y"], stairs["rise"])
            self.assertEqual(maze._vertical_bounds(stairs), (-4, 4) if level == 1 else (-2, 6))
        self.assertEqual(plan([1, -1])[0]["type"], "corridor_type1")

    def test_compact_room_stats(self):
        stats = {"maze": {
            "room_counts": {"armory": 2, "kitchen": 1},
            "armory_chest_items": {"arrow": 8, "iron_sword": 1},
            "armory_shelf_items": {"iron_sword": 2},
        }, "armory": {"armory_chest_items": {"arrow": 100}}}
        self.assertEqual(maze._chest_rows(stats), [
            ("Кухня", 1, {}),
            ("Оружейная", 2, {"arrow": 8, "iron_sword": 3}),
        ])
        lines = maze._format_chest_stats(stats)
        self.assertEqual(len(lines), 3)
        self.assertEqual(lines[1].split(), ["Кухня", "1", "—"])
        self.assertEqual(lines[2].split(), ["Оружейная", "2", "arrow×8,", "iron_sword×3"])

    def test_turned_staircase(self):
        for face in maze.DIR_ORDER:
            origin = (11, -7)
            straight = maze.generate_staircase_type1_commands(face, origin)
            turned = maze.generate_staircase_type2_commands(face, origin)

            def opening(f, r, end_f, end_r, y=maze.FLOOR_HEIGHT):
                start = maze.rel(face, f, y, r, origin)
                end = maze.rel(face, end_f, y + 2, end_r, origin)
                return f"fill {start} {end} minecraft:air"

            for commands in (straight, turned):
                self.assertIn(opening(1, 0, 1, 1, y=0), commands)
                steps = [cmd for cmd in commands if "minecraft:oak_stairs" in cmd]
                self.assertEqual([cmd.split()[2] for cmd in steps],
                                 [f"~{y}" for y in range(maze.FLOOR_HEIGHT)])
                self.assertIn(f"fill {maze.rel(face, 2, 6, 0, origin)} "
                              f"{maze.rel(face, 3, 6, 1, origin)} minecraft:oak_planks", commands)
                torches = [cmd for cmd in commands if "wall_torch" in cmd]
                self.assertEqual(len(torches), 1)
                self.assertIn(maze.rel(face, 7, 6, 2, origin), torches[0])
            self.assertIn(opening(1, 0, 1, 1), straight)
            self.assertIn(opening(2, -1, 3, -1), turned)
            self.assertNotIn(opening(1, 0, 1, 1), turned)
            self.assertEqual(set(straight) - set(turned), {opening(1, 0, 1, 1)})

    def test_library_limit_with_extra_rooms(self):
        for floors in range(1, 7):
            for seed in range(20):
                for floor in maze._floor_rooms(150, floors, random.Random(seed)):
                    kinds = (*floor.branches, floor.entrance, floor.exit)
                    self.assertTrue(1 <= kinds.count("library") <= 3)

    def test_rooms_scale_courtyards_and_bridges(self):
        for rooms, yards, bridges in (
            (8, 5, [0, 1, 1, 1, 1]),
            (11, 5, [0, 1, 1]),
            (12, 6, [0, 2, 1]),
            (16, 7, [0, 2, 2]),
            (16, 7, [0]),
        ):
            rng = random.Random(42)
            specs = maze._floor_rooms(rooms, len(bridges), rng)
            kinds = [kind for spec in specs for kind in spec.courtyards]
            self.assertEqual(len(kinds), yards)
            self.assertEqual(set(kinds), set(maze.MAZE_COURTYARD_TYPES))
            self.assertEqual([spec.bridges for spec in specs], bridges)
            if rooms == 16:
                for spec in specs:
                    for _ in range(100):
                        plan = maze._try_plan_maze(rooms, "east", rng, floor_types=spec)
                        if plan:
                            break
                    self.assertTrue(plan)
                    counts = Counter(room["type"] for room in plan)
                    self.assertEqual(counts[maze.BRIDGE_FUNCTION_NAME], spec.bridges)
                    for kind in maze.MAZE_COURTYARD_TYPES:
                        self.assertEqual(counts[kind], spec.courtyards.count(kind))

    def test_rooms_at_corridor_ends(self):
        rng = random.Random(42)
        for total, floors in ((8, 2), (8, 3), (10, 3)):
            distribution = maze._floor_rooms(total, floors, rng)
            self.assertIsNone(distribution[0].entrance)
            self.assertIsNone(distribution[-1].exit)
            for level, spec in enumerate(distribution):
                if level < floors - 1:
                    self.assertIn(spec.exit, ("library", "warehouse"))
                if level:
                    self.assertIn(spec.entrance, ("library", "warehouse"))
                for _ in range(100):
                    plan = maze._try_plan_maze(total, "east", rng, floor_types=spec)
                    if plan:
                        break
                self.assertTrue(plan)
                for role, kind in (("entrance", spec.entrance), ("exit", spec.exit)):
                    door = next(d for r in plan for d in r["doors"] if d["role"] == role)
                    self.assertEqual(door["used"], kind is not None)
                    if kind:
                        self.assertTrue(any(
                            r["type"] == kind and r["doors"][0]["cell"] == door["cell"]
                            for r in plan
                        ))

    def test_connections_and_room_counts(self):
        for floors in (1, 2, 3, 4):
            with patch.object(maze, "_maze_worker_count", return_value=1):
                total, variants = maze._build_maze_variants(40 + floors, "east", 8, floors=floors)
            self.assertEqual(total, {1: 8, 2: 9, 3: 10, 4: 12}[floors])
            stats = {}
            maze._maze_commands(40 + floors, "east", 8, stats, built=(total, variants))
            arrows = Counter()
            buttons = Counter()
            for room in variants["east"]:
                if room["type"] in ("armory", "warehouse", "library"):
                    for cmd in maze._room_build_commands(room, random.Random(42)):
                        for count in re.findall(r'minecraft:arrow",count:(\d+)', cmd):
                            arrows[room["floor_y"]] += int(count)
                        for count in re.findall(r'minecraft:oak_button",count:(\d+)', cmd):
                            buttons[room["floor_y"]] += int(count)
            self.assertEqual(buttons, {i * maze.FLOOR_HEIGHT: 1 for i in range(floors)})
            self.assertEqual(arrows, {i * maze.FLOOR_HEIGHT: 64 for i in range(floors)})
            markers = stats["maze"]["markers"]
            self.assertEqual(set(markers), {"entrance", "exit"})
            self.assertEqual(markers["entrance"][1], 0.5)
            self.assertEqual(markers["exit"][1], (floors - 1) * maze.FLOOR_HEIGHT + 0.5)
            yard_counts = stats["maze"]["courtyard_counts"]
            self.assertEqual(sum(stats["maze"]["room_counts"].values()), total)
            for kind, name in maze.MAZE_COURTYARD_TYPES.items():
                self.assertGreaterEqual(yard_counts[kind], 1)
                self.assertIn(f"{name:<10}  {yard_counts[kind]:>4}  —", maze._format_chest_stats(stats))
            for face, rooms in variants.items():
                with self.subTest(floors=floors, face=face):
                    required = {*maze.MAZE_ROOM_TYPES, *maze.MAZE_CORRIDOR_ROOM_TYPES}
                    if floors == 1:
                        self.assertFalse(any(r["type"] in maze.STAIRCASE_TYPES for r in rooms))
                        self.assertEqual({r["y"] for r in rooms}, {0})
                    else:
                        required.add(maze.STAIRCASE3_FUNCTION_NAME)
                    self.assertFalse(required.difference(r["type"] for r in rooms))
                    bridges = [r for r in rooms if r["type"] == maze.BRIDGE_FUNCTION_NAME]
                    self.assertEqual(sorted(r["y"] for r in bridges),
                                     [i * maze.FLOOR_HEIGHT for i in range(1, floors)])
                    for bridge in bridges:
                        self.assertTrue(5 <= bridge["length"] <= 15)
                        self.assertEqual(len(bridge["interior"]), 3 * bridge["length"])
                        self.assertTrue(all(d["used"] for d in bridge["doors"]))
                    yards = [r for r in rooms if r["type"] in maze.MAZE_COURTYARD_TYPES]
                    self.assertEqual(Counter(r["type"] for r in yards), yard_counts)
                    if floors == 4:
                        self.assertTrue(any(yard["y"] == 0 for yard in yards))
                    for yard in yards:
                        for other in rooms:
                            if other["floor_y"] <= yard["y"]:
                                continue
                            if yard["footprint"] & other["footprint"]:
                                bottom, _ = maze._vertical_bounds(other)
                                self.assertGreater(bottom - (yard["y"] + 5) - 1, maze.FLOOR_HEIGHT)
                        self.assertTrue(all(d["used"] for d in yard["doors"]))
                    for index, room in enumerate(rooms):
                        if room["type"] == maze.STAIRCASE3_FUNCTION_NAME:
                            child = rooms[index + 1]
                            self.assertEqual(room["doors"][1]["cell"], child["doors"][0]["cell"])
                            self.assertEqual(child["y"], room["y"] + room["rise"])
                            self.assertEqual(child["floor_y"], room["y"])
                            self.assertGreaterEqual(room["length"], 4)
                            self.assertEqual(len(room["interior"]), room["length"])
                        if room["type"] == "living_room":
                            for other in rooms:
                                low, high = maze._vertical_bounds(other)
                                if other is not room and low <= room["y"]+3 and high >= room["y"]+1:
                                    self.assertFalse(room["protected"] & other["footprint"])
                    layouts = set()
                    for level in range(floors):
                        corridors = [
                            r for r in rooms if r["y"] == level * maze.FLOOR_HEIGHT
                            and r["type"] in maze.MAZE_CORRIDOR_ROOM_TYPES
                        ]
                        # Убираем перенос и поворот по первому коридору.
                        first = corridors[0]
                        steps = -maze.DIR_INDEX[first["face"]]
                        x, z = maze._rotate_cell(first["origin"], steps)
                        normalized = maze._transform_placements(
                            corridors, first["face"], maze.DIR_ORDER[0], (-x, -z)
                        )
                        layouts.add(maze._corridor_layout(normalized))
                    self.assertEqual(len(layouts), floors)
                    kinds = Counter(r["type"] for r in rooms if r["type"] in maze.MAZE_ROOM_TYPES)
                    self.assertEqual(set(kinds), set(maze.MAZE_ROOM_TYPES))
                    self.assertEqual(kinds["library"] + kinds["warehouse"], total - (maze.MAZE_MIN_ROOMS - 2))
                    for level in range(floors):
                        libraries = [r for r in rooms if r["type"] == "library"
                                     and r["floor_y"] == level * maze.FLOOR_HEIGHT]
                        self.assertTrue(1 <= len(libraries) <= 3)
                        self.assertTrue(any("minecraft:enchanting_table" in cmd
                                            for r in libraries
                                            for cmd in maze._room_build_commands(r, None)))
                    counts = Counter(
                        r["floor_y"] for r in rooms if r["type"] in maze.MAZE_ROOM_TYPES
                    )
                    self.assertEqual(counts, Counter(maze.FLOOR_HEIGHT * (i % floors) for i in range(total)))
                    roles = sorted(
                        (d["role"], r["y"]) for r in rooms for d in r["doors"] if d["role"]
                    )
                    self.assertEqual(roles, [("entrance", 0), ("exit", maze.FLOOR_HEIGHT * (floors - 1))])
                    stairs = [r for r in rooms if r["type"] in maze.SPIRAL_STAIRCASE_TYPES]
                    self.assertEqual(len({r["type"] for r in stairs}), min(2, floors - 1))
                    heights = [r["floor_y"] for r in rooms]
                    self.assertEqual(heights, sorted(heights, reverse=True))
                    self.assertCountEqual([r["y"] for r in stairs], range(0, maze.FLOOR_HEIGHT * (floors - 1), maze.FLOOR_HEIGHT))
                    openings = Counter(
                        (r["y"], frozenset(maze._door_cells(d)))
                        for r in rooms if r["type"] == maze.CORRIDOR4_FUNCTION_NAME
                        for d in r["doors"] if d["used"] and d["extra_cells"]
                    )
                    expected = Counter()
                    for room in rooms:
                        cells = frozenset(maze._door_cells(room["doors"][0]))
                        if room["type"] in ("living_room", *maze.SPIRAL_STAIRCASE_TYPES):
                            expected[room["y"], cells] += 1
                        if room["type"] in maze.SPIRAL_STAIRCASE_TYPES:
                            if room["type"] == maze.STAIRCASE2_FUNCTION_NAME:
                                x, z = room["origin"]
                                fx, fz, rx, rz = maze.FACE_VECTORS[room["face"]]
                                cells = frozenset(
                                    (x + f * fx - rx, z + f * fz - rz) for f in (2, 3)
                                )
                            expected[room["y"] + maze.FLOOR_HEIGHT, cells] += 1
                    self.assertEqual(openings, expected)


if __name__ == "__main__":
    unittest.main()
