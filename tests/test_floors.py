from unittest.mock import Mock, patch
import json
import re
import random
import unittest
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory

import minotaurus as maze

PATH_BLOCKS = ("minecraft:dirt_path", "minecraft:gravel")


class StartChestTests(unittest.TestCase):
    def test_chest_and_poem_in_all_directions(self):
        plan = [[("library", None, 1, [("witch", 1)]), (maze.COURTYARD_FUNCTION_NAME, None, 1)],
                [("warehouse", None, 1, [("skeleton", 1)])]]
        with patch.object(maze, "_passes_per_floor", return_value=32), \
                patch.object(maze, "_maze_worker_count", return_value=1):
            built = maze._build_maze_variants(42, "east", None, room_plan=plan)
        stats = {}
        functions = maze.maze_functions(42, None, built, False, stats, monsters=True)
        self.assertEqual(stats["maze"]["start_items"]["arrow"], 10)
        poem = json.loads((maze.BOOKS_DIR / "labyrinth.json").read_text(encoding="utf-8"))
        for face, lines in functions["maze"][1].items():
            chest, = [line for line in lines if maze.START_CHEST_NAME in line]
            pos = maze.rel(face, 0, 0, 1)
            self.assertIn(f"setblock {maze.rel(face, 0, 1, 1)} minecraft:air", lines)
            self.assertTrue(chest.startswith(f"setblock {pos} minecraft:chest["))
            self.assertEqual(re.findall(r'id:"minecraft:(\w+)",count:(\d+)', chest), [
                ("iron_sword", "1"), ("bow", "1"), ("arrow", "10"), ("apple", "1"),
                ("potion", "1"), ("redstone_torch", "1"), ("written_book", "1"),
            ])
            self.assertIn('potion:"minecraft:healing"', chest)
            self.assertIn('author:"Минотавр"', chest)
            self.assertIn("Числом их — два", chest)
            self.assertEqual("ловушек" in chest, any("minecraft:dispenser[" in line for line in lines))
            pages, _ = json.JSONDecoder().raw_decode(chest.split("pages:", 1)[1])
            self.assertIn(poem["rooms"]["warehouse"] + "\n" + poem["monsters"]["skeleton"], pages)
            self.assertIn(poem["rooms"]["library"] + "\n" + poem["monsters"]["witch"], pages)
            self.assertNotIn(poem["rooms"]["forge"], chest)
            for mob, verse in poem["monsters"].items():
                summoned = any(f"summon minecraft:{mob} " in line for line in lines)
                endings = [verse] + [v[mob] for v in poem["endings"].values() if mob in v]
                self.assertEqual(any(p.splitlines()[-1] in endings or verse in p for p in pages), summoned, mob)
            self.assertIn(poem["monsters"]["witch"], chest)
            self.assertTrue(any(f"if block {pos} minecraft:chest" in line
                                and maze.START_CHEST_NAME in line
                                and line.endswith(f"run setblock {pos} minecraft:air")
                                for line in functions["demaze"][1][face]))

    def test_poem_without_monsters(self):
        rooms = [{"type": "treasury", "floor_y": 0}]
        book = maze._labyrinth_book(rooms, {})
        text = "\n".join(book["pages"])
        self.assertIn("Стражей на бой я не звал", text)
        self.assertIn("Ярус один", text)
        self.assertNotIn("Ярус за ярусом", text)
        poem = json.loads((maze.BOOKS_DIR / "labyrinth.json").read_text(encoding="utf-8"))
        self.assertFalse(set(maze.MAZE_ROOM_TYPES) - poem["rooms"].keys())
        self.assertEqual(set(poem["monsters"]), set(maze.MONSTER_LABELS))

    def test_poem_traps(self):
        for dungeon, mobs in product((False, True), ({}, {"library": {"witch"}})):
            rooms = [dict(type="corridor_type1", dungeon=dungeon), dict(type="library")]
            for traps in (False, True):
                pages = maze._labyrinth_book(rooms, mobs, traps=traps)["pages"]
                warnings = [page for page in pages if "ловушек" in page]
                self.assertEqual(len(warnings), int(traps))
                if traps:
                    self.assertIn("Дрогнет под пяткою твердь", warnings[0])
                    self.assertIn("пернатая кара", warnings[0])

    def test_poem_floor_count(self):
        for count, words in ((12, "двенадцать"), (20, "двадцать"), (35, "тридцать пять")):
            rooms = [dict(type="library", floor_y=7 * i) for i in range(count)]
            pages = maze._labyrinth_book(rooms, {})["pages"]
            self.assertIn(f"Числом их — {words},", "\n".join(pages))

    def test_minotaur_meeting(self):
        for dungeon in (False, True):
            room = dict(type=maze.MINOTAUR_YARD, dungeon=dungeon)
            pages = maze._labyrinth_book([room], {maze.MINOTAUR_YARD: {"minotaur"}})["pages"]
            self.assertEqual("Гелиос" in pages[-5], not dungeon)
            self.assertEqual("Слёзы роняет и камень" in pages[-5], dungeon)
            self.assertIn("В сердце моего дома встречу тебя, о герой!", pages[-3])
            for mobs in ({}, {maze.MINOTAUR_YARD: {"witch"}}):
                peaceful = maze._labyrinth_book([room], mobs)["pages"]
                self.assertIn(pages[-5].splitlines()[0], "\n".join(peaceful))
                self.assertNotIn(pages[-3], peaceful)

    def test_poem_tercets(self):
        poem = json.loads((maze.BOOKS_DIR / "labyrinth.json").read_text(encoding="utf-8"))
        for dungeon in (False, True):
            rooms = [dict(type=kind, dungeon=dungeon) for kind in poem["rooms"] if kind != "roof"]
            for mobs in ({}, {"pantry": {"stray"}, "roof": {"spider"}},
                         {"library": set(maze.MONSTER_LABELS)}):
                pages = maze._labyrinth_book(rooms, mobs, traps=True)["pages"]
                for page in pages:
                    self.assertEqual(len(page.splitlines()), 3, page)
                    self.assertNotIn("\n\n", page)
                if "pantry" in mobs:
                    self.assertIn(poem["rooms"]["pantry"] + "\n" + poem["monsters"]["stray"], pages)
                    self.assertIn(poem["rooms"]["roof"] + "\n" + poem["monsters"]["spider"], pages)
                if "library" in mobs:
                    for mob, line in poem["monsters"].items():
                        self.assertIn(poem["endings"]["library"].get(mob, line), "\n".join(pages))

    def test_poem_challenge_and_prophecy(self):
        poem = json.loads((maze.BOOKS_DIR / "labyrinth.json").read_text(encoding="utf-8"))
        rooms = [{"type": "library"}] * 2 + [{"type": "treasury"}]
        for mobs in (set(), {"witch"}, {"ravager"}, {"witch", "ravager"}):
            with self.subTest(mobs=mobs):
                pages = maze._labyrinth_book(rooms, {"library": mobs} if mobs else {})["pages"]
                text = "\n".join(pages)
                self.assertIn("без нити", pages[0])
                self.assertEqual(text.count(poem["rooms"]["library"]), 1)
                self.assertEqual(poem["warning"] in pages, bool(mobs))
                self.assertEqual(poem["quiet"] in pages, not mobs)
                self.assertEqual(poem["monsters"]["ravager"] in text, "ravager" in mobs)
                self.assertNotIn(poem["battle"], pages)
                self.assertIn("маяк", pages[-2])
                self.assertIn("нить из огня", pages[-1])


class TreasuryTests(unittest.TestCase):
    def test_treasury(self):
        for face in maze.DIR_ORDER:
            for seed in range(10):
                lines = maze.treasury_structure_commands(
                    face, (0, 0), maze.roll_treasury_layout(random.Random(seed))
                )
                text = "\n".join(lines)
                self.assertNotIn("minecraft:lantern", text)
                self.assertEqual(text.count("minecraft:waxed_copper_bulb[lit=true,powered=false]"), 47)
                self.assertEqual(text.count("summon minecraft:item_frame"), 24)
                self.assertEqual(text.count("minecraft:iron_door["), 2)
                self.assertNotIn("button", text)
                self.assertIn("minecraft:stone_pressure_plate", text)
                self.assertEqual(text.count("minecraft:beacon"), 1)
                toward_door = maze.OPPOSITE_DIRECTIONS[face]
                for offset, state in (
                    (-1, f"{maze.RIGHT_DIRECTIONS[face]},shape=outer_right"),
                    (0, toward_door),
                    (1, f"{maze.LEFT_DIRECTIONS[face]},shape=outer_left"),
                ):
                    pos = maze.rel(face, 3, -1, offset)
                    self.assertIn(f"setblock {pos} minecraft:waxed_cut_copper_stairs[facing={state}]", lines)
                self.assertEqual(text.count("minecraft:sticky_piston["), 3)
                for f, y, state in (
                    (7, 5, "diamond_block"),
                    (9, 6, "piston_head[facing=down,type=sticky]"),
                    (9, 7, "sticky_piston[facing=down,extended=true]"),
                    (11, 6, f"sticky_piston[facing={toward_door},extended=true]"),
                    (11, 7, f"sticky_piston[facing={toward_door},extended=true]"),
                    (9, 8, "glass"),
                ):
                    self.assertIn(f"setblock {maze.rel(face, f, y, 0)} minecraft:{state}", lines)
                self.assertIn(f"Rotation:[{maze.ARMOR_STAND_YAWS[face]}f,0f]", text)
                self.assertIn(f"setblock {maze.rel(face, 9, 1, 0)} minecraft:beacon", lines)
                self.assertEqual(text.count("minecraft:gold_block"), 3)
                for radius in range(1, 4):
                    low = maze.rel(face, 9-radius, 1-radius, -radius)
                    high = maze.rel(face, 9+radius, 1-radius, radius)
                    self.assertIn(f"fill {low} {high} minecraft:gold_block", lines)
                chests = [line for line in lines if "copper_chest[" in line]
                self.assertEqual(len(chests), 16)
                blocks = [line.split("minecraft:", 1)[1].split("[", 1)[0] for line in chests]
                self.assertEqual(blocks[::2], blocks[1::2])
                self.assertEqual(Counter(blocks[::2]), {
                    "waxed_copper_chest": 2, "waxed_exposed_copper_chest": 2,
                    "waxed_weathered_copper_chest": 2, "waxed_oxidized_copper_chest": 2,
                })
                for direction in maze.DIR_ORDER:
                    for side in ("left", "right"):
                        self.assertEqual(text.count(f"chest[facing={direction},type={side}]"), 2)
                self.assertEqual("".join(chests).count('id:"minecraft:nether_star",count:1,'), 1)
                self.assertEqual("".join(chests).count('id:"minecraft:written_book",count:1,'), 1)
                guide = next(line for line in chests if "written_book_content" in line)
                self.assertEqual(text.count('"minecraft:enchantment_glint_override":false'), 1)
                self.assertRegex(guide, r'id:"minecraft:written_book",count:1,Slot:\d+b,components:'
                                        r'\{"minecraft:enchantment_glint_override":false,')
                self.assertIn('title:"Песнь о маяке"', guide)
                self.assertIn("В доме Гермеса, на складе, ключ в сундуке я оставил.", guide)
                self.assertIn("Над головою алмаз отыщи меж огнями Гефеста.", guide)
                self.assertIn("Снизу к нему прикрепи ключ, пробуждающий жизнь механизмов.", guide)
                self.assertNotIn("{location}", guide)
                for chest in chests:
                    slots = [int(slot) for slot in re.findall(r"Slot:(\d+)b", chest)]
                    self.assertEqual(len(slots), len(set(slots)))
                    self.assertTrue(all(0 <= slot < 27 for slot in slots))
                    self.assertNotEqual(slots, list(range(len(slots))))
                    gems = [int(n) for item, n in re.findall(r'id:"minecraft:(\w+)",count:(\d+)', chest)
                            if item in maze.TREASURY_GEMS]
                    self.assertGreaterEqual(len(gems), 9)
                    self.assertTrue(all(1 <= n <= 9 for n in gems))
                    for item in ("diamond", "gold_ingot", "gold_nugget", "enchanted_book"):
                        self.assertIn(f'id:"minecraft:{item}"', chest)

    def test_floor_and_chest_clearance(self):
        from preview.maze_preview import block_map

        layout = maze.roll_treasury_layout(random.Random(42))
        blocks = block_map(maze.treasury_structure_commands("east", (0, 0), layout))
        for x, z in product(range(-6, 7), repeat=2):
            expected = "iron_block"
            if max(abs(x), abs(z)) <= 3:
                expected = "gold_block"
            elif not x or not z:
                expected = "waxed_copper_block"
            self.assertEqual(blocks[9+x, -2, z], expected)
            ceiling = "waxed_copper_bulb" if x % 2 == z % 2 == 0 else "iron_block"
            if (x, z) == (0, 0):
                ceiling = "iron_block"
            elif (x, z) == (-2, 0):
                ceiling = "diamond_block"
            self.assertEqual(blocks[9+x, 5, z], ceiling)
            self.assertEqual(blocks[9+x, 8, z], "glass" if x == z == 0 else "stone_bricks")
        self.assertEqual(blocks[9, 1, 0], "beacon")
        for y in range(2, 5):
            self.assertNotIn((9, y, 0), blocks)
        self.assertNotIn((7, 4, 0), blocks)
        self.assertNotIn("lever", blocks.values())
        for (x, y, z), block in blocks.items():
            if block in ("redstone_block", "sticky_piston", "piston_head"):
                self.assertIn(y, (6, 7))
        for z in (-1, 0, 1):
            self.assertEqual(blocks[3, -1, z], "waxed_cut_copper_stairs")
        self.assertEqual(blocks[2, 0, 0], "stone_pressure_plate")
        self.assertEqual(maze._vertical_bounds({"type": "treasury"}), (-3, 8))
        for (x, y, z), block in blocks.items():
            if block.endswith("copper_chest"):
                self.assertEqual(y, -1)
                self.assertNotIn((x, y+1, z), blocks)

    def test_shutter_datapack(self):
        layout = maze.roll_treasury_layout(random.Random(42))
        variants = {}
        for face in maze.DIR_ORDER:
            room = maze._room_geometry("treasury", face, (0, 0))
            room.update(y=7, floor_y=7, treasury=layout)
            variants[face] = [room]
        with TemporaryDirectory() as folder, patch.object(
            maze, "_build_maze_variants", return_value=(0, variants)
        ):
            root = Path(folder)
            functions = root / "data/minotaurus/function"
            tick = root / "data/minecraft/tags/function/tick.json"
            maze.write_datapack(root, seed=42)
            self.assertIn("minotaurus:treasury_shutter", json.loads(tick.read_text())["values"])
            controller = (functions / "treasury_shutter.mcfunction").read_text()
            self.assertIn("if block ^ ^ ^ minecraft:iron_block", controller)
            self.assertIn("if block ^ ^ ^-1 minecraft:iron_block", controller)
            self.assertIn(maze.SHUTTER_TAG, (functions / "demaze.mcfunction").read_text())
            for face in maze.DIR_ORDER:
                build = (functions / f"maze_{face}.mcfunction").read_text()
                self.assertIn(maze.SHUTTER_TAG, build)
                self.assertIn(f"setblock {maze.rel(face, 9, 15, 0)} minecraft:glass", build)
            maze.write_datapack(root, seed=42, interior=False)
            self.assertNotIn("minotaurus:treasury_shutter", json.loads(tick.read_text())["values"])

    def test_warehouse_lever(self):
        plan = [[("warehouse", None, 2), (maze.COURTYARD_FUNCTION_NAME, None, 1)]]
        with patch.object(maze, "_passes_per_floor", return_value=32), \
                patch.object(maze, "_maze_worker_count", return_value=1):
            _, variants = maze._build_maze_variants(42, "east", None, room_plan=plan)
        for rooms in variants.values():
            lines = [(room["type"], line) for room in rooms
                     for line in maze._room_build_commands(room, random.Random(42))
                     if "minecraft:lever" in line]
            self.assertEqual(len(lines), 1)
            kind, line = lines[0]
            self.assertEqual(kind, "warehouse")
            self.assertIn("minecraft:chest[", line)
            self.assertRegex(line, r'id:"minecraft:lever",count:1,Slot:\d+b,components:'
                                   r'\{"minecraft:can_place_on":\{blocks:"minecraft:diamond_block"\}\}')

    def test_treasury_lever_without_warehouse(self):
        plan = [[(maze.COURTYARD_FUNCTION_NAME, None, 1)]]
        with patch.object(maze, "_passes_per_floor", return_value=32), \
                patch.object(maze, "_maze_worker_count", return_value=1):
            _, variants = maze._build_maze_variants(42, "east", None, room_plan=plan)
        for rooms in variants.values():
            hall, = [room for room in rooms if room["type"] == "treasury"]
            lines = maze._room_build_commands(hall, None)
            text = "\n".join(lines)
            self.assertEqual(text.count('id:"minecraft:lever",count:1,'), 1)
            self.assertEqual(text.count('id:"minecraft:nether_star",count:1,'), 1)
            self.assertEqual(text.count('id:"minecraft:written_book",count:1,'), 1)
            self.assertIn("В зале сокровищ ключ я сокрыл в сундуке меднобоком.", text)
            chest = next(line for line in lines if "minecraft:lever" in line)
            self.assertIn("copper_chest[", chest)
            self.assertIn('"minecraft:can_place_on":{blocks:"minecraft:diamond_block"}', chest)
            slots = re.findall(r"Slot:(\d+)b", chest)
            self.assertEqual(len(slots), len(set(slots)))

    def test_manual_plan_without_chests(self):
        floor, = maze.planned_floors([[]], random.Random(42))
        self.assertTrue(floor.treasury)
        room = maze._room_geometry("treasury", "east", (0, 0))
        room["treasury"] = maze.roll_treasury_layout(random.Random(42))
        maze.distribute_door_buttons([room], random.Random(42))
        commands = maze._room_build_commands(room, None)
        self.assertFalse(any(maze.BUTTON_WALL in line for line in commands))
        self.assertEqual(maze._spare_torches([room], False), 1)
        bare = "\n".join(maze._room_build_commands(room, None, interior=False))
        self.assertNotRegex(bare, "chest|door|pressure_plate|summon|gold_block|beacon|lever|piston")


class CrateTests(unittest.TestCase):
    def test_bedroom_torches(self):
        counts = set()
        for seed in range(20):
            stats = {}
            commands = maze.generate_bedroom_commands(seed, "east", stats)
            count = stats["bedroom"]["chest_items"]["torch"]
            counts.add(count)
            chest = next(line for line in commands if "minecraft:chest[" in line)
            self.assertEqual(chest.count('id:"minecraft:torch"'), 1)
            self.assertIn(f'id:"minecraft:torch",count:{count},Slot:3b', chest)
            self.assertIn('blocks:["minecraft:stone_bricks","minecraft:oak_planks","minecraft:birch_planks","minecraft:barrel"]', chest)
        self.assertEqual(counts, {1, 2, 3})
        for wall, floor in product(maze.WALL_BLOCKS, maze.FLOOR_BLOCKS):
            materials = maze._material_map(wall, floor, "spruce")
            text = maze._function_text(commands, materials)
            blocks = dict.fromkeys((wall, floor, "spruce_planks", "barrel"))
            expected = ",".join(f'"minecraft:{block}"' for block in blocks)
            self.assertIn('"minecraft:can_place_on":{blocks:[' + expected + ']}', text)

    def test_barrel_loot(self):
        rng = random.Random(23)
        outcomes = set()
        for _ in range(200):
            crate = maze.roll_lit_crate(rng, 4, -1)
            base = maze.crate_commands(lambda f, y, r: f"{f} {y} {r}", crate)[0]
            if crate["blocks"] == ["birch_planks"]:
                self.assertNotIn("Items", base)
                continue
            bottles = re.search(r'id:"minecraft:glass_bottle",count:([12]),Slot:0b', base)
            self.assertIsNotNone(bottles)
            potions = re.findall(r'potion:"minecraft:(\w+)"', base)
            self.assertLessEqual(len(potions), 1)
            self.assertEqual(base.count("Slot:"), 1 + len(potions))
            outcomes.add((int(bottles[1]), *potions))
        self.assertEqual(outcomes, {(n, *p) for n in (1, 2)
                                    for p in ((), ("healing",), ("strong_healing",))})

    def test_lit_crates(self):
        rng = random.Random(42)
        variants = set()
        counts = set()
        for _ in range(300):
            crate = maze.roll_lit_crate(rng, 4, -1)
            base, = crate["blocks"]
            light = crate["light"]
            if "candle" in light:
                color, count = light.split("[candles=")
                self.assertIn(color, maze.CANDLE_TYPES)
                self.assertRegex(count, r"^[1-4],lit=true\]$")
                counts.add(int(count[0]))
                light = "candle"
            variants.add((base, light))
        self.assertEqual(counts, {1, 2, 3, 4})
        self.assertEqual(variants, set(product(("birch_planks", "barrel[facing=up]"),
                                               ("torch", "lantern", "candle"))))


class WarehouseTests(unittest.TestCase):
    def test_warehouse_lights(self):
        materials = maze._material_map("bricks", "sandstone", "spruce")
        placement = ('"minecraft:can_place_on":{blocks:["minecraft:bricks","minecraft:sandstone",'
                     '"minecraft:spruce_planks","minecraft:barrel"]}')
        torches, lanterns = set(), set()
        for seed in range(20):
            stats = {}
            commands = maze.generate_warehouse_commands(seed, "east", stats)
            text = maze._function_text(commands, materials)
            chests = [line for line in text.splitlines() if "minecraft:chest[" in line]
            self.assertEqual(len(chests), stats["warehouse"]["warehouse_chests"])
            totals = Counter()
            for chest in chests:
                counts = {}
                for item in ("torch", "lantern"):
                    stacks = re.findall(f'id:"minecraft:{item}",count:([0-9]+)', chest)
                    self.assertLessEqual(len(stacks), 1)
                    if stacks:
                        self.assertGreater(int(stacks[0]), 0)
                    counts[item] = int(stacks[0]) if stacks else 0
                torches.add(counts["torch"])
                lanterns.add(counts["lantern"])
                self.assertEqual(chest.count(placement), 1 + bool(counts["lantern"]))
                totals.update(counts)
            for item, count in totals.items():
                self.assertEqual(stats["warehouse"]["warehouse_items"].get(item, 0), count)
        self.assertEqual(torches, set(range(1, 11)))
        self.assertEqual(lanterns, set(range(6)))

    def test_one_trapdoor_per_warehouse(self):
        for width, length in product(range(7, 11), repeat=2):
            layout = maze.roll_warehouse_layout(random.Random(width * length), width, length)
            commands = maze.warehouse_structure_commands("east", (0, 0), layout)
            text = "\n".join(commands)
            self.assertEqual(text.count('id:"minecraft:oak_trapdoor"'), 1)
            lapis, = re.findall(r'id:"minecraft:lapis_lazuli",count:(\d+)', text)
            self.assertIn(int(lapis), range(3, 16))
            self.assertIn('id:"minecraft:oak_trapdoor",count:1,', text)
            self.assertIn('"minecraft:can_place_on":{blocks:"#minecraft:leaves"}', text)

    def test_ceiling_cobwebs(self):
        counts = set()
        for width, length in product(range(7, 11), repeat=2):
            corners = set(product((2, length + 1), maze.warehouse_r_extents(width)))
            for seed in range(20):
                layout = maze.roll_warehouse_layout(random.Random(seed), width, length)
                webs = set(layout["cobwebs"])
                counts.add(len(webs))
                self.assertEqual(len(webs), len(layout["cobwebs"]))
                for f, r in webs:
                    self.assertTrue(any(abs(f - cf) + abs(r - cr) <= 1
                                        for cf, cr in corners & webs))
                face = maze.DIR_ORDER[seed % 4]
                origin = (13, -7)
                commands = maze.warehouse_structure_commands(face, origin, layout)
                self.assertCountEqual(
                    [cmd for cmd in commands if "minecraft:cobweb" in cmd],
                    [f"setblock {maze.rel(face, f, 3, r, origin)} minecraft:cobweb"
                     for f, r in webs],
                )
        self.assertEqual(counts, set(range(1, 10)))

    def test_center_pile(self):
        materials = [set(), set()]
        heights = set()
        lighting = set()
        for width, length in product(range(7, 11), repeat=2):
            for seed in range(12):
                layout = maze.roll_warehouse_layout(random.Random(seed), width, length)
                pile = layout["pile"]
                commands = maze.warehouse_structure_commands("east", (0, 0), layout)
                self.assertEqual(bool(pile), min(width, length) >= 9)
                if not pile:
                    continue
                cf, cr = maze.warehouse_center(length, width)
                cells = {(c["f"], c["r"]) for c in pile}
                self.assertIn((cf, cr), cells)
                self.assertEqual(len(cells), len(pile))
                heights.add(max(len(c["blocks"]) for c in pile))
                for crate in pile:
                    f, r = crate["f"], crate["r"]
                    self.assertFalse(crate.get("loot"))
                    blocks, light = crate["blocks"], crate["light"]
                    height = len(blocks)
                    for y, block in enumerate(blocks):
                        materials[y].add(block)
                        pos = maze.rel("east", f, y, r, (0, 0))
                        self.assertIn(f"setblock {pos} minecraft:{block}", commands)
                    self.assertLessEqual(max(abs(f - cf), abs(r - cr)), 1)
                    self.assertIn(height, (1, 2))
                    pos = maze.rel("east", f, 1, r, (0, 0))
                    lighting.add(bool(light))
                    if light:
                        self.assertIn(blocks[0], maze.CRATE_BASES)
                        self.assertEqual(height, 1)
                        self.assertIn(f"setblock {pos} minecraft:{light}", commands)
        expected = {"birch_planks"} | {
            f"barrel[facing={face}]" for face in (*maze.DIR_ORDER, "up", "down")
        }
        self.assertEqual(materials, [expected, expected])
        self.assertEqual(heights, {1, 2})
        self.assertEqual(lighting, {True, False})


class PantryTests(unittest.TestCase):
    def test_pantry_sides_and_storage(self):
        for face in maze.DIR_ORDER:
            for seed in range(24):
                kitchen = maze._room_geometry("kitchen", face, (2, 4))
                rooms = [kitchen]
                maze._attach_pantry(rooms, 0, set(), random.Random(seed))
                pantry = rooms[1]
                self.assertEqual(pantry["face"], kitchen["doors"][1]["dir"])
                self.assertIn(pantry["face"], (maze.LEFT_DIRECTIONS[face], maze.RIGHT_DIRECTIONS[face]))
                self.assertEqual(pantry["doors"][0]["cell"], kitchen["doors"][1]["cell"])
                self.assertFalse(pantry["footprint"] & kitchen["protected"])
                layout = pantry["pantry"]
                cells = {(c["f"], c["r"]) for c in layout["chests"]}
                self.assertEqual(len(cells), len(layout["chests"]))
                self.assertTrue(3 <= len(cells) <= 5)
                self.assertFalse(cells & {(3, 0), (4, 0), (3, layout["corner"])})
                for chest in layout["chests"]:
                    items = dict(chest["items"])
                    self.assertTrue(all(32 <= items[m] <= 64 for m in maze.PANTRY_MEATS))
                    self.assertTrue({"apple", "red_mushroom", "brown_mushroom"} <= items.keys())
                commands = "\n".join(maze._room_build_commands(pantry, None))
                self.assertIn('minecraft:barrel[facing=up]{Items:[{id:"minecraft:glass_bottle"', commands)
                self.assertEqual(commands.count("minecraft:oak_button["), 1)
                self.assertEqual(commands.count("minecraft:oak_pressure_plate["), 1)
                outside = maze.rel(pantry["face"], 0, 1, -layout["corner"], pantry["origin"])
                inside = maze.rel(pantry["face"], 2, 0, 0, pantry["origin"])
                self.assertIn(f"setblock {outside} minecraft:oak_button[", commands)
                self.assertIn(f"setblock {inside} minecraft:oak_pressure_plate[", commands)
                for block in ("iron_door", "snow_block", "packed_ice", "stone_bricks", "soul_lantern"):
                    self.assertIn("minecraft:" + block, commands)

    def test_optional_pantries_without_plan(self):
        for seed, expected in ((0, 0), (1, 1)):
            rooms = [maze._room_geometry("kitchen", "east", (0, 0))]
            self.assertTrue(maze._plan_kitchens(rooms, set(), random.Random(seed)))
            self.assertEqual(len(rooms), 1 + expected)
            self.assertIn("kitchen", rooms[0])
            for face in maze.DIR_ORDER:
                commands = maze.generate_kitchen_commands(seed, face)
                self.assertEqual(sum("minecraft:soul_lantern" in c for c in commands), expected)

    def test_datapack_optimizes_rooms_and_service_functions(self):
        room = maze._room_geometry("corridor_type1", "east", (0, 0), 5)
        room["y"] = 0
        built = (0, {face: [room] for face in maze.DIR_ORDER})
        lines = ["setblock ~0 ~ ~ minecraft:stone_bricks", "setblock ~1 ~ ~ minecraft:oak_planks"]
        merged = "fill ~0 ~0 ~0 ~1 ~0 ~0 minecraft:bricks"
        stages = []
        with (
            TemporaryDirectory() as folder,
            patch.object(maze, "_build_maze_variants", return_value=built),
            patch.object(maze, "generate_corridor_commands", return_value=lines),
            patch.object(maze, "_pantry_snow_functions", return_value={"pantry_snow": (lines.copy(), {})}),
        ):
            maze.write_datapack(Path(folder), seed=42, wall="bricks", floor="bricks",
                                stage=lambda n, label: stages.append(n))
            functions = Path(folder) / "data" / maze.NAMESPACE / "function"
            corridor = (functions / "corridor_type1.mcfunction").read_text()
            self.assertEqual(stages, list(range(73, 93)))
            for face in maze.DIR_ORDER:
                self.assertIn(f"@s[y_rotation={maze.YAW_RANGES[face]}] {maze._anchor_prefix()} run {merged}", corridor)
            self.assertEqual((functions / "pantry_snow.mcfunction").read_text(), merged + "\n")

    def test_pantry_snow(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            functions = root / "data/minotaurus/function"
            room = maze._room_geometry("corridor_type1", "east", (0, 0), 5)
            room["y"] = 0
            built = (0, {face: [room] for face in maze.DIR_ORDER})
            with patch.object(maze, "_build_maze_variants", return_value=built):
                _, load, *_ = maze.write_datapack(root, seed=42)
            timer = functions / "pantry_snow.mcfunction"
            burst = functions / "pantry_flakes.mcfunction"
            self.assertEqual(load, root / "data/minecraft/tags/function/load.json")
            self.assertEqual(json.loads(load.read_text())["values"], ["minotaurus:pantry_snow"])
            schedule = timer.read_text()
            self.assertIn("schedule function minotaurus:pantry_snow 5s replace", schedule)
            self.assertIn("if entity @a[distance=..10] run function minotaurus:pantry_flakes", schedule)
            self.assertIn("unless block ~ ~2 ~ minecraft:snow_block run kill @s", schedule)
            lines = burst.read_text().splitlines()
            self.assertIn("random value 1..3", lines[0])
            self.assertEqual(len(lines), 4)
            for count, line in enumerate(lines[1:], 1):
                self.assertIn(f"{{count:{count}}} run particle minecraft:snowflake", line)
                self.assertTrue(line.endswith(f" {count} normal @a[distance=..10]"))

        room = maze._room_geometry("pantry", "east", (0, 0))
        room["pantry"] = maze.roll_pantry_layout(random.Random(42))
        commands = maze._room_build_commands(room, None)
        markers = [line for line in commands if maze.PANTRY_SNOW_TAG in line]
        self.assertEqual(len(markers), 2)
        self.assertIn("distance=..0.1", markers[0])
        self.assertIn("summon minecraft:marker ~4.5 ~1.5 ~0.5", markers[1])
        self.assertIn(maze.MAZE_ENTITY_TAG, markers[1])
        standalone = maze.generate_kitchen_commands(1)
        self.assertFalse(any(maze.MAZE_ENTITY_TAG in line for line in standalone))
        remove, _ = maze._demaze_commands(
            42, "east", 0, built=(0, {face: [room] for face in maze.DIR_ORDER})
        )
        self.assertIn(f"kill @e[type=minecraft:marker,tag={maze.MAZE_ENTITY_TAG},tag={maze.PANTRY_SNOW_TAG}]", remove)

    def test_pantry_meat_shelves(self):
        counts = set()
        for seed in range(50):
            layout = maze.roll_pantry_layout(random.Random(seed))
            shelves = layout["shelves"]
            counts.add(len(shelves))
            cells = {(s["f"], s["r"]) for s in shelves}
            self.assertEqual(len(cells), len(shelves))
            chests = {(c["f"], c["r"]) for c in layout["chests"]}
            self.assertFalse(cells & chests)
            self.assertIn((5, 0), cells)
            self.assertTrue({(5, -1), (5, 1)} <= chests)
            gaps = {(5, 0), (4, -1), (4, 1)} - chests
            self.assertEqual(len(cells & gaps), min(len(gaps), len(shelves)))
            niches = {(f, 2 * r) for f, r in chests if f < 5} | {(2, -layout["corner"])}
            self.assertTrue(cells <= gaps | niches)
            for shelf in shelves:
                meats = dict(shelf["items"])
                self.assertEqual(len(meats), 3)
                self.assertTrue(meats.keys() <= set(maze.PANTRY_MEATS))
            for face in maze.DIR_ORDER:
                commands = maze.pantry_structure_commands(face, (0, 0), layout)
                blocks = [cmd for cmd in commands if maze.SHELF_BLOCK in cmd]
                self.assertEqual(len(blocks), len(shelves))
                for cmd in blocks:
                    self.assertEqual(cmd.split()[2], "~1")
                    self.assertEqual(cmd.count("Slot:"), 3)
        self.assertEqual(counts, {2, 3, 4, 5})

    def test_kitchen_furnace_fronts_and_fuel(self):
        from preview.maze_preview import block_map

        fueled = set()
        for side, seed in product((None, "left", "right"), range(32)):
            layout = maze.roll_kitchen_layout(random.Random(seed), side)
            commands = maze.kitchen_structure_commands("east", (0, 0), layout)
            blocks = block_map(commands)
            self.assertIn("smoker", blocks.values())
            for line in commands:
                if "minecraft:smoker[" in line or "minecraft:furnace[" in line:
                    _, x, _, z, state = line.split()
                    dx, dz = maze.DIR_VECTORS[state.split("facing=")[1].split(",")[0]]
                    self.assertNotIn((int(x[1:])+dx, 0, int(z[1:])+dz), blocks)
                    fueled.add('id:"minecraft:coal"' in state)
                    if 'id:"minecraft:coal"' in state:
                        self.assertIn("Slot:1b", state)
        self.assertEqual(fueled, {False, True})

    def test_kitchen_furniture_and_food(self):
        for side in (None, "left", "right"):
            for seed in range(32):
                layout = maze.roll_kitchen_layout(random.Random(seed), side)
                f, r = layout["cauldron"]
                self.assertTrue(any(abs(x-f) + abs(z-r) == 1 for x, z in layout["crafting_tables"]))
                cells = [*layout["furnaces"], *layout["counter_cells"], *layout["crafting_tables"],
                         (f, r), *((c["f"], c["r"]) for c in layout["chests"] + layout["crates"])]
                self.assertEqual(len(cells), len(set(cells)))
                if side:
                    opposite = 2 if side == "left" else -2
                    self.assertNotIn((4, -opposite), cells)
                    chests = {(c["f"], c["r"]) for c in layout["chests"]}
                    self.assertEqual(len(chests), len(layout["furnaces"]))
                    self.assertFalse(any(z == -opposite for _, z in chests))
                    available = {(x, opposite) for x in range(2, 7)} - (set(cells) - chests)
                    self.assertEqual(len(chests & available), min(len(chests), len(available)))
                self.assertTrue({"pumpkin", "sugar", "egg", "wheat"} <= dict(layout["chests"][0]["items"]).keys())
                self.assertTrue(layout["barrels"])
                for barrel in layout["barrels"]:
                    self.assertTrue(all(item.startswith("cooked_") for item, _ in barrel["items"]))

    def test_blocked_sides(self):
        for reserved in ({(4, -5)}, {(4, 5)}, {(4, 5), (4, -5)}):
            rooms = [maze._room_geometry("kitchen", "east", (0, 0))]
            maze._attach_pantry(rooms, 0, reserved, random.Random(42))
            self.assertEqual(len(rooms), 3 - len(reserved))
            self.assertEqual(len(rooms[0]["doors"]), len(rooms))
            for room in rooms:
                self.assertFalse(room["footprint"] & reserved)


class ArmorLootTests(unittest.TestCase):
    def test_armor_has_no_enchantments(self):
        for armor in maze.ARMOR_SETS:
            with self.subTest(material=armor[0]):
                stand = maze.armor_stand_nbt(armor, 15, 0)
                chest = maze.warehouse_chest_items_snbt(maze.armor_loot_items((armor, 15)))
                for nbt in (stand, chest):
                    for item in armor:
                        self.assertIn(f'id:"minecraft:{item}"', nbt)
                    self.assertNotIn("enchantments", nbt)
                    self.assertNotIn("Enchantments", nbt)

    def test_armor_size_weights(self):
        totals = Counter()
        for bits, weight in zip(maze.ARMOR_MASKS, maze.ARMOR_MASK_WEIGHTS, strict=True):
            totals[bits.bit_count()] += weight
        self.assertEqual(totals, {1: 40, 2: 24, 3: 12, 4: 4})

    def test_stands_and_barracks_chests_use_selected_slots(self):
        for bits in range(1, 16):
            rng = random.Random(42)
            armor = maze.ARMOR_SETS[0]
            expected = [(item, 1) for i, item in enumerate(armor) if bits & (1 << i)]
            with patch.object(rng, "choices", side_effect=lambda pool, **kw:
                              [bits if pool == maze.ARMOR_MASKS else armor]):
                for roll in (maze.roll_armor_loot, maze.roll_armory_armor_loot):
                    self.assertCountEqual(maze.armor_loot_items(roll(rng)), expected)
                for bed in maze.roll_barracks_layout(rng, 8)["beds"]:
                    items = [item for item in bed["items"] if item[0] in armor]
                    self.assertCountEqual(items, expected)

    def test_in_game_armor_selection(self):
        commands = maze.bedroom_armor_commands()
        summons = [cmd for cmd in commands if "run summon" in cmd]
        self.assertEqual(len(summons), 5 * 15)
        for cmd in summons:
            bits = int(re.search(r"armor_mask:(\d+)", cmd)[1])
            self.assertEqual(cmd.count("count:1"), bits.bit_count())


class GuiSettingsTests(unittest.TestCase):
    def gui_modules(self):
        try:
            import gi
            gi.require_version("Gtk", "3.0")
            gi.require_foreign("cairo")
            from gi.repository import GLib, Gtk
        except (ImportError, ValueError):
            self.skipTest("Нужен GTK 3 с Cairo")
        if not Gtk.init_check()[0]:
            self.skipTest("Нужен дисплей")

        return GLib, Gtk

    def widgets(self, parent):
        from gi.repository import Gtk

        yield parent
        if isinstance(parent, Gtk.Container):
            for child in parent.get_children():
                yield from self.widgets(child)

    def test_inline_controls_follow_settings(self):
        GLib, Gtk = self.gui_modules()
        windows = []

        def labels(control):
            field = control.get_parent()
            result = []
            for child in field.get_children():
                if isinstance(child, Gtk.Label):
                    self.assertTrue(field.get_overlay_pass_through(child))
                    result.append(child.get_text())
            return result

        def run():
            root, = windows
            try:
                controls = {w.get_accessible().get_name(): w for w in self.widgets(root)
                            if isinstance(w, (Gtk.ComboBoxText, Gtk.Scale, Gtk.Switch))}
                entries = {w.get_accessible().get_name(): w for w in self.widgets(root)
                           if isinstance(w, Gtk.Entry)}
                floors = controls["Этажей"]
                rooms = controls["Минимум комнат"]
                floors.set_value(maze.GUI_MAX_FLOORS)
                self.assertIn("Минимум комнат · всего 109", labels(rooms))
                rooms.set_value(109)
                floors.set_value(1)
                self.assertEqual(entries["Минимум комнат"].get_text(), "30")
                fill = controls["Заполнять"]
                fill.set_value(maze.FILL_TO_GROUND)
                self.assertEqual(entries["Заполнять"].get_text(), "до земли")
                self.assertEqual(labels(controls["Тип"]), ["Тип"])
                controls["Тип"].set_active_id("dungeon")
                self.assertFalse(fill.is_sensitive())
                modes = {w.get_label(): w for w in self.widgets(root)
                         if isinstance(w, Gtk.RadioButton) and w.get_label() in maze.DIFFICULTIES.values()}
                self.assertEqual(set(modes), set(maze.DIFFICULTIES.values()))
                self.assertTrue(modes["Легко"].get_active())
                self.assertFalse(modes["Сложно"].is_sensitive())
                controls["Добавить монстров"].set_active(True)
                self.assertTrue(modes["Сложно"].is_sensitive())
                modes["Сложно"].clicked()
                self.assertEqual([k for k, v in modes.items() if v.get_active()], ["Сложно"])
                controls["Добавить монстров"].set_active(False)
            finally:
                root.destroy()

        with TemporaryDirectory() as folder, \
                patch.object(GLib, "get_user_config_dir", return_value=folder), \
                patch.object(Gtk.Window, "show_all", lambda window: windows.append(window)), \
                patch.object(Gtk, "main", run), patch.object(Gtk, "main_quit"):
            path = Path(folder) / "minotaurus/settings.json"
            maze._save_config(path, {"difficulty": "easy"})
            maze.run_gui()
            self.assertEqual(maze._load_gui_settings(path)["difficulty"], "hard")

    def test_settings_history_groups_related_changes_and_restores_plan_overrides(self):
        GLib, Gtk = self.gui_modules()
        from gi.repository import Gdk
        windows = []

        def run():
            root, = windows
            try:
                widgets = list(self.widgets(root))
                controls = {w.get_accessible().get_name(): w for w in widgets
                            if isinstance(w, (Gtk.Button, Gtk.ComboBoxText, Gtk.Scale, Gtk.Switch))}
                entries = {w.get_accessible().get_name(): w for w in widgets if isinstance(w, Gtk.Entry)}
                undo, redo = controls["Отменить действие"], controls["Повторить действие"]
                floors, rooms = controls["Этажей"], controls["Минимум комнат"]
                manual = next(w for w in widgets if isinstance(w, Gtk.RadioButton) and w.get_label() == "План")
                seed, selector = entries["Seed"], controls["Выбор плана"]
                structure, color = controls["Тип"], controls["Цвет декора"]
                self.assertFalse(undo.get_sensitive() or redo.get_sensitive())
                floors.set_value(1)
                self.assertEqual(rooms.get_value(), maze.gui_room_limit(1))
                undo.clicked()
                self.assertEqual((floors.get_value(), rooms.get_value()), (maze.GUI_MAX_FLOORS, 109))
                self.assertFalse(undo.get_sensitive())
                seed.set_text("7")
                seed.set_text("73")
                self.assertFalse(redo.get_sensitive())
                manual.clicked()
                self.assertEqual(seed.get_text(), "11")
                structure.set_active_id("dungeon")
                selector.set_active_id("B")
                self.assertEqual((seed.get_text(), color.get_active_id()), ("22", "blue"))
                undo.clicked()
                self.assertEqual((selector.get_active_id(), seed.get_text(), color.get_active_id()), ("A", "11", "red"))
                self.assertEqual(structure.get_active_id(), "dungeon")
                undo.clicked()
                self.assertEqual(structure.get_active_id(), "castle")
                undo.clicked()
                self.assertFalse(manual.get_active())
                self.assertEqual(seed.get_text(), "73")
                event = Gdk.Event.new(Gdk.EventType.KEY_PRESS)
                event.state = Gdk.ModifierType.CONTROL_MASK
                event.keyval = Gdk.KEY_Cyrillic_ya
                self.assertTrue(root.emit("key-press-event", event))
                self.assertEqual(seed.get_text(), "42")
                self.assertFalse(undo.get_sensitive())
                for _ in range(4):
                    redo.clicked()
                self.assertTrue(manual.get_active())
                self.assertEqual((selector.get_active_id(), seed.get_text(), color.get_active_id()), ("B", "22", "blue"))
                self.assertFalse(redo.get_sensitive())
                controls["Добавить монстров"].set_active(True)
                hard = next(w for w in widgets if isinstance(w, Gtk.RadioButton) and w.get_label() == "Сложно")
                hard.clicked()
                undo.clicked()
                self.assertFalse(hard.get_active())
                self.assertTrue(controls["Добавить монстров"].get_active())
                undo.clicked()
                self.assertFalse(controls["Добавить монстров"].get_active())
                entries["Папка мира"].set_text("world")
                undo.clicked()
                self.assertEqual(entries["Папка мира"].get_text(), "")
                self.assertFalse(hard.get_active())
            finally:
                root.destroy()

        with TemporaryDirectory() as folder, \
                patch.object(GLib, "get_user_config_dir", return_value=folder), \
                patch.object(Gtk.Window, "show_all", lambda window: windows.append(window)), \
                patch.object(Gtk, "main", run), patch.object(Gtk, "main_quit"):
            config = Path(folder) / "minotaurus"
            maze._save_config(config / "settings.json", {"floors": maze.GUI_MAX_FLOORS, "rooms": 109, "seed": "42"})
            plans = {"A": maze.SavedRoomPlan([[]], seed=11, color="red"),
                     "B": maze.SavedRoomPlan([[]], seed=22, color="blue")}
            maze.save_room_plans(config / "room-plan.json", plans, "A")
            maze.run_gui()
            self.assertEqual(maze._load_gui_settings(config / "settings.json")["plan_structures"], {"A": "dungeon"})
            self.assertEqual(maze.load_room_plans(config / "room-plan.json")[1], "B")

    def test_language_switch_preserves_plan_and_updates_existing_widgets(self):
        import os
        from preview.maze_preview import MARKER_STYLES, ROOM_NAMES

        GLib, Gtk = self.gui_modules()
        windows = []
        name = "План 1"

        def run():
            root, = windows
            try:
                picker = next(w for w in root.get_titlebar().get_children() if isinstance(w, Gtk.ComboBox))
                self.assertEqual([(row[0], row[2]) for row in picker.get_model()],
                                 [("ru", "Русский"), ("en", "English")])
                self.assertTrue(all(row[1] for row in picker.get_model()))
                controls = {w.get_accessible().get_name(): w for w in self.widgets(root)
                            if isinstance(w, (Gtk.ComboBoxText, Gtk.Entry))}
                seed = controls["Seed"]
                seed.set_text("12345")
                controls["Цвет декора"].set_active_id("blue")
                layout = root.get_child()
                toolbar = layout.get_child_at(0, 0)
                self.assertIsInstance(layout.get_child_at(0, 1), Gtk.ScrolledWindow)
                self.assertIsInstance(layout.get_child_at(1, 0), Gtk.Notebook)
                actions = [w for w in toolbar if isinstance(w, Gtk.Button)]
                self.assertTrue(all(w.get_image() and not w.get_label() for w in actions))
                self.assertEqual([w.get_sensitive() for w in actions], [True, False, False, False, True, False])
                export_icon, _ = actions[3].get_image().get_icon_name()
                theme = Gtk.IconTheme.get_default()
                archive_icon = "org.gnome.ArchiveManager-symbolic"
                expected_icon = archive_icon if theme.has_icon(archive_icon) else "package-x-generic-symbolic"
                self.assertEqual(export_icon, expected_icon)
                info = theme.lookup_icon(export_icon, 16, 0)
                self.assertIsNotNone(info)
                _, symbolic = info.load_symbolic_for_context(actions[3].get_style_context())
                self.assertTrue(symbolic)
                picker.set_active_id("en")
                self.assertEqual([w.get_tooltip_text() for w in actions],
                                 ["Generate", "Stop", "Install", "Export to ZIP",
                                  "Undo (Ctrl+Z)", "Redo (Ctrl+Shift+Z / Ctrl+Y)"])
                self.assertEqual([w.get_accessible().get_name() for w in actions],
                                 ["Generate", "Stop", "Install", "Export to ZIP", "Undo", "Redo"])
                self.assertEqual(picker.get_tooltip_text(), "Interface language")
                self.assertEqual(controls["Выбор плана"].get_active_id(), name)
                self.assertEqual(controls["Цвет декора"].get_active_text(), "Blue")
                self.assertEqual(controls["Заполнять"].get_text(), "to ground")
                self.assertEqual(seed.get_text(), "12345")
                self.assertEqual(maze.MONSTER_LABELS["zombie"], "Zombie")
                self.assertEqual(MARKER_STYLES["entrance"][0], "Entrance")
                self.assertEqual(ROOM_NAMES["bedroom"], "Bedroom")
                self.assertEqual(os.environ["MINOTAURUS_GUI_LANGUAGE"], "en")
                picker.set_active_id("ru")
                self.assertEqual([w.get_tooltip_text() for w in actions],
                                 ["Генерировать", "Остановить", "Инсталлировать", "Экспортировать в ZIP",
                                  "Отменить действие (Ctrl+Z)", "Повторить действие (Ctrl+Shift+Z / Ctrl+Y)"])
                self.assertEqual(controls["Цвет декора"].get_active_text(), "Синий")
                self.assertEqual(seed.get_text(), "12345")
                picker.set_active_id("en")
            finally:
                root.destroy()

        with TemporaryDirectory() as folder, patch.dict(os.environ), \
                patch.object(GLib, "get_user_config_dir", return_value=folder), \
                patch.object(Gtk.Window, "show_all", lambda window: windows.append(window)), \
                patch.object(Gtk, "main", run), patch.object(Gtk, "main_quit"):
            config = Path(folder) / "minotaurus"
            maze._save_config(config / "settings.json", {"manual": True, "fill_under": maze.FILL_TO_GROUND})
            plan = maze.SavedRoomPlan([[("bedroom", None, 1)]], seed=73)
            maze.save_room_plans(config / "room-plan.json", {name: plan}, name)
            original = maze.tr("ru", "en")
            try:
                maze.localization.set_language("ru")
                maze.run_gui()
                self.assertEqual(json.loads((config / "settings.json").read_text())["language"], "en")
            finally:
                maze.localization.set_language(original)

    def test_save_selected_plan_before_generation(self):
        GLib, Gtk = self.gui_modules()
        name = "План 3"
        old = maze.SavedRoomPlan([[("bedroom", None, 1)]])
        new = maze.SavedRoomPlan([[("library", None, 1)], [("warehouse", None, 1)]],
                                 seed=73, color="pink", structure="dungeon", stairs="oak")

        def edit(gtk, root, plan, title, seed, appearance, save, preview_settings, **transfers):
            preview_settings["lighting"] = False
            save(title, new)

        def run():
            root, = windows
            try:
                buttons = [w for w in self.widgets(root) if isinstance(w, Gtk.Button)]
                next(b for b in buttons if b.get_tooltip_text() == "Редактировать план").clicked()
                next(b for b in buttons if b.get_tooltip_text() == "Генерировать").clicked()
            finally:
                root.destroy()

        windows = []
        with TemporaryDirectory() as folder, \
                patch.object(GLib, "get_user_config_dir", return_value=folder), \
                patch.object(Gtk.Window, "show_all", lambda window: windows.append(window)), \
                patch.object(Gtk, "main", run), patch.object(Gtk, "main_quit"), \
                patch.object(maze, "edit_room_plan", edit), \
                patch.object(maze, "_start_gui_build", side_effect=OSError) as start:
            config = Path(folder) / "minotaurus"
            maze._save_config(config / "settings.json", {"manual": True, "highlights": ["bedroom"],
                                                        "monsters": True, "difficulty": "hard",
                                                        "plan_preview": {"highlights": ["library"]}})
            path = config / "room-plan.json"
            maze.save_room_plans(path, {name: old, "Другой": old}, name)
            maze.run_gui()
            settings = maze._load_gui_settings(config / "settings.json")
            self.assertEqual(settings["plan_preview"], {"highlights": ["library"], "lighting": False})
            self.assertEqual(settings["highlights"], ["bedroom"])
            plans, selected = maze.load_room_plans(path)
            self.assertEqual((list(plans), selected), ([name, "Другой"], name))
            command, = start.call_args.args
            self.assertEqual(command[command.index("--difficulty") + 1], "hard")
            self.assertEqual(json.loads(command[command.index("--room-plan") + 1]),
                             json.loads(json.dumps(new.floors)))
            for key in ("seed", *maze.APPEARANCE_FIELDS):
                flag = "--" + key.replace("_", "-")
                self.assertEqual(command[command.index(flag) + 1], str(getattr(new, key)))

    def test_demo_copy_import_and_export(self):
        GLib, Gtk = self.gui_modules()
        windows = []
        steps = iter([Gtk.ResponseType.ACCEPT, Gtk.ResponseType.YES, Gtk.ResponseType.APPLY,
                      Gtk.ResponseType.ACCEPT, Gtk.ResponseType.DELETE_EVENT])
        titles = []

        def respond(dialog):
            title = next(w for w in self.widgets(dialog.get_content_area()) if isinstance(w, Gtk.Entry))
            titles.append(title.get_text())
            response = next(steps)
            if response == Gtk.ResponseType.YES:
                title.set_text("Exported")
            return response

        def run():
            root, = windows
            try:
                buttons = {w.get_tooltip_text(): w for w in self.widgets(root) if isinstance(w, Gtk.Button)}
                delete = buttons[maze.tr("Удалить план", "Delete plan")]
                self.assertFalse(delete.get_sensitive())
                buttons[maze.tr("Редактировать план", "Edit plan")].clicked()
                self.assertTrue(delete.get_sensitive())
                buttons[maze.tr("Импорт плана", "Import plan")].clicked()
            finally:
                root.destroy()

        with TemporaryDirectory() as folder, \
                patch.object(GLib, "get_user_config_dir", return_value=folder), \
                patch.object(Gtk.Window, "show_all", lambda window: windows.append(window)), \
                patch.object(Gtk, "main", run), patch.object(Gtk, "main_quit"), \
                patch.object(Gtk.Dialog, "run", respond), patch.object(maze, "_confirm_action", return_value=True), \
                patch.object(maze, "_choose_plan_file", return_value=Path(folder) / "Example1.json"):
            config = Path(folder) / "minotaurus"
            maze._save_config(config / "settings.json", {"manual": True})
            maze.run_gui()
            self.assertEqual(titles, ["Example1"] * 2 + ["Exported"] * 3)
            plans, selected = maze.load_room_plans(config / "room-plan.json")
            self.assertEqual(set(plans), {"Example1", "Exported", "Exported (2)"})
            self.assertEqual(selected, "Exported (2)")
            updated, _, demos = maze._load_plan_library(config / "room-plan.json", Path(folder))
            self.assertEqual(demos, {"★ Example1"})
            self.assertEqual(updated["★ Example1"].seed, plans["Exported"].seed)

    def test_create_plan_choices(self):
        GLib, Gtk = self.gui_modules()
        windows = []

        def run():
            root, = windows
            try:
                create = next(w for w in self.widgets(root) if isinstance(w, Gtk.Button)
                              and w.get_tooltip_text() == maze.tr("Создать план", "Create plan"))
                for response in (Gtk.ResponseType.CANCEL, Gtk.ResponseType.DELETE_EVENT,
                                 Gtk.ResponseType.OK, Gtk.ResponseType.ACCEPT):
                    choice.return_value = response
                    create.clicked()
            finally:
                root.destroy()

        with TemporaryDirectory() as folder, \
                patch.object(GLib, "get_user_config_dir", return_value=folder), \
                patch.object(Gtk.Window, "show_all", lambda window: windows.append(window)), \
                patch.object(Gtk, "main", run), patch.object(Gtk, "main_quit"), \
                patch.object(Gtk.MessageDialog, "run") as choice, patch.object(maze, "edit_room_plan") as editor:
            maze._save_config(Path(folder) / "minotaurus/settings.json", {"manual": True, "floors": 2, "rooms": 12})
            maze.run_gui()
            self.assertEqual([call.args[2] for call in editor.call_args_list], [[[("bedroom", None, 1)]], maze.initial_room_plan(12, 2)])

    def test_save_and_cancel_keep_plan_editor_open(self):
        GLib, Gtk = self.gui_modules()
        windows, states = [], []

        def respond(dialog):
            widgets = list(self.widgets(dialog.get_content_area()))
            title, seed = [w for w in widgets if isinstance(w, Gtk.Entry)][:2]
            structure = next(w for w in widgets if isinstance(w, Gtk.ComboBoxText))
            tree = next(w for w in widgets if isinstance(w, Gtk.TreeView))
            add = next(w for w in widgets if isinstance(w, Gtk.Button)
                       and w.get_tooltip_text() == maze.tr("Добавить этаж", "Add floor"))
            states.append((title.get_text(), seed.get_text(), structure.get_active_id(), len(tree.get_model())))
            step = len(states)
            if step == 1:
                model = tree.get_model()
                self.assertEqual(model.iter_n_children(model.get_iter_first()), 3)  # Bedroom, entrance and exit.
                title.set_text("Draft")
                add.clicked()
                return Gtk.ResponseType.CANCEL
            if step == 2:
                title.set_text("First")
                seed.set_text("73")
                structure.set_active_id("dungeon")
                add.clicked()
            elif step == 3:
                title.set_text("Other")  # Duplicate name, keep the previous save.
                seed.set_text("42")
                structure.set_active_id("castle")
            elif step == 4:
                return Gtk.ResponseType.CANCEL
            elif step == 5:
                title.set_text("Renamed")
            elif step == 6:
                seed.set_text("81")
            else:
                return Gtk.ResponseType.DELETE_EVENT
            return Gtk.ResponseType.ACCEPT

        def run():
            root, = windows
            try:
                create = next(w for w in self.widgets(root) if isinstance(w, Gtk.Button)
                              and w.get_tooltip_text() == maze.tr("Создать план", "Create plan"))
                create.clicked()
            finally:
                root.destroy()

        with TemporaryDirectory() as folder, \
                patch.object(GLib, "get_user_config_dir", return_value=folder), \
                patch.object(Gtk.Window, "show_all", lambda window: windows.append(window)), \
                patch.object(Gtk, "main", run), patch.object(Gtk, "main_quit"), \
                patch.object(Gtk.Dialog, "run", respond), \
                patch.object(Gtk.MessageDialog, "run", side_effect=[Gtk.ResponseType.OK, Gtk.ResponseType.NO]) as prompt:
            config = Path(folder) / "minotaurus"
            maze._save_config(config / "settings.json", {"manual": True})
            path = config / "room-plan.json"
            maze.save_room_plans(path, {"Other": maze.SavedRoomPlan([[]])}, "Other")
            maze.run_gui()
            self.assertEqual(prompt.call_count, 1)  # Only the initial choice of plan.
            self.assertEqual(len(states), 7)
            self.assertEqual(states[0], states[1])
            self.assertEqual(states[4], ("First", "73", "dungeon", 2))
            self.assertEqual(states[-1], ("Renamed", "81", "dungeon", 2))
            plans, selected = maze.load_room_plans(path)
            self.assertEqual((set(plans), selected), ({"Other", "Renamed"}, "Renamed"))
            self.assertEqual(plans[selected].seed, 81)
            self.assertEqual(plans[selected].floors.auto_yards, [])
            self.assertFalse(plans[selected].floors.treasury)

    def test_close_editor_keeps_edits_until_save_succeeds(self):
        _, Gtk = self.gui_modules()
        root = Gtk.Window()
        self.addCleanup(root.destroy)
        save = Mock(side_effect=[OSError("Disk full"), None])
        names = []

        def close(dialog):
            title = next(w for w in self.widgets(dialog.get_content_area()) if isinstance(w, Gtk.Entry))
            if not names:
                title.set_text("Draft")
            names.append(title.get_text())
            return Gtk.ResponseType.DELETE_EVENT

        choices = [Gtk.ResponseType.CANCEL, Gtk.ResponseType.DELETE_EVENT,
                   Gtk.ResponseType.ACCEPT, Gtk.ResponseType.ACCEPT]
        with patch.object(Gtk.Window, "show_all"), patch.object(Gtk.Dialog, "run", close), \
                patch.object(Gtk.MessageDialog, "run", side_effect=choices):
            maze.edit_room_plan(Gtk, root, maze.empty_room_plan(), "Original", "42", None, save,
                                import_plan=Mock(), export_plan=Mock())
        self.assertEqual(names, ["Draft"] * 4)
        self.assertEqual([call.args[0] for call in save.call_args_list], ["Draft", "Draft"])

    def test_close_editor_prompts_only_for_unsaved_plans_or_changes(self):
        _, Gtk = self.gui_modules()
        root = Gtk.Window()
        self.addCleanup(root.destroy)
        save = Mock()

        def edit(dialog):
            buttons = [w for w in self.widgets(dialog) if isinstance(w, Gtk.Button)]
            add = next(b for b in buttons if b.get_tooltip_text() == maze.tr("Добавить этаж", "Add floor"))
            add.clicked()
            if undo:
                label = maze.tr("Отменить действие", "Undo")
                next(b for b in buttons if b.get_accessible().get_name() == label).clicked()
            return Gtk.ResponseType.DELETE_EVENT

        for new_plan, undo, prompts in ((False, True, 0), (False, False, 1), (True, True, 1)):
            with self.subTest(new_plan=new_plan, undo=undo), patch.object(Gtk.Window, "show_all"), \
                    patch.object(Gtk.Dialog, "run", edit), \
                    patch.object(Gtk.MessageDialog, "run", return_value=Gtk.ResponseType.NO) as confirm:
                maze.edit_room_plan(Gtk, root, maze.empty_room_plan(), "Plan", "42", None, save,
                                    import_plan=Mock(), export_plan=Mock(), new_plan=new_plan)
                self.assertEqual(confirm.call_count, prompts)
        save.assert_not_called()

    def test_large_room_slider_values(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "settings.json"
            for floors, rooms in ((33, 103), (34, 106), (35, 109)):
                maze._save_config(path, {"floors": floors, "rooms": rooms})
                self.assertEqual(maze._load_gui_settings(path)["rooms"], rooms)

    def test_fill_depth_settings(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "settings.json"
            for value, depth in ((True, 1), (False, 0), (0, 0), (32, 32), (33, maze.FILL_TO_GROUND), (34, 0), (-1, 0)):
                maze._save_config(path, {"fill_under": value})
                self.assertEqual(maze._load_gui_settings(path)["fill_under"], depth)


    @patch.object(maze, "_confirm_action")
    def test_world_folder_confirmation(self, confirm):
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            confirm.return_value = False
            self.assertFalse(maze._confirm_world_folder(None, None, folder))
            self.assertIn(directory, confirm.call_args.args[3])
            confirm.return_value = True
            self.assertTrue(maze._confirm_world_folder(None, None, folder))
            confirm.reset_mock()
            (folder / "level.dat").touch()
            self.assertTrue(maze._confirm_world_folder(None, None, folder))
            confirm.assert_not_called()

    def test_round_trip(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "minotaurus" / "settings.json"
            settings = maze._load_gui_settings(path)
            self.assertTrue(settings["interior"])
            settings.update(interior=False, world="/tmp/Мир", manual=True, floors=5, rooms=60,
                            fill_under=17, roof_exit=True, highlights=[maze.MAZE_YARD2_FUNCTION_NAME])
            for key, (_, choices) in maze.APPEARANCE_FIELDS.items():
                settings[key] = list(choices)[-1]
            settings["plan_structures"] = {"План 1": "castle", "План 2": "dungeon"}
            settings["plan_preview"] = dict(inside=False, lighting=True, monsters=False,
                                            solution=True, highlights=["library", "bedroom"])
            for seed in ("", "-17"):
                settings["seed"] = seed
                maze._save_config(path, settings)
                self.assertEqual(maze._load_gui_settings(path), settings)

    def test_invalid_settings(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "settings.json"
            defaults = maze._load_gui_settings(path)
            path.write_text("{", encoding="utf-8")
            with patch("sys.stderr"):
                self.assertEqual(maze._load_gui_settings(path), defaults)
            maze._save_config(path, dict(floors=1, rooms=60, manual="false", seed="bad",
                                         world=None, wall=[], wood="unknown", roof_exit=True,
                                         plan_structures={"План": "unknown", "План 2": []},
                                         plan_preview=dict(inside="false", solution=1, highlights=[None])))
            self.assertEqual(maze._load_gui_settings(path), dict(defaults, floors=1, roof_exit=True))


class RoomPlanTests(unittest.TestCase):
    def test_bundled_plans_remain_separate_from_personal_plans(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "room-plan.json"
            directory = maze.PROJECT_DIR / "assets/plans"
            personal = maze.SavedRoomPlan([[]], seed=100)
            maze.save_room_plans(path, {"Example1": personal, "Example2": personal}, "Example2")
            plans, selected, demos = maze._load_plan_library(path, directory)
            self.assertEqual(selected, "Example2")
            self.assertTrue({"★ Example1", "★ Example2"} <= demos)
            self.assertEqual(plans["Example1"], personal)
            maze._save_plan_library(path, plans, "★ Example1", demos)
            self.assertEqual(set(maze.load_room_plans(path)[0]), {"Example1", "Example2"})
            self.assertEqual(maze._load_plan_library(path, directory)[1], "★ Example1")
            with self.assertRaises(ValueError):
                maze._single_plan(path)
            for invalid in ("{", '{"plans":{"bad":{"floors":[null]}}}', '{"plans":{}}'):
                path.write_text(invalid, encoding="utf-8")
                with self.assertRaises(ValueError):
                    maze._single_plan(path)

    def test_editable_floor_expands_independent_rooms_and_monsters(self):
        attacks = ["poison", "weakness"]
        rows = [("library", (5, 7), 2, [("witch", 2, attacks, "iron")]),
                ("kitchen", None, 1), ("kitchen", None, 1, [])]
        rooms = maze._editable_floor(rows)
        rooms[0].monsters[0].weapon.pop()
        rooms[0].size = (7, 7)
        rooms[1].monsters.pop()
        self.assertEqual(attacks, ["poison", "weakness"])
        result = [room.entry() for room in rooms]
        self.assertEqual(result, [
            ("library", (7, 7), 1, [("witch", 1, ["poison"], "iron"), ("witch", 1, attacks, "iron")]),
            ("library", (5, 7), 1, [("witch", 1, attacks, "iron")]),
            ("kitchen", None, 1), ("kitchen", None, 1),
        ])
        self.assertEqual(maze.plan_count([result]), 4)

    def test_editable_monster_adapts_to_room_and_kind(self):
        mob = maze._PlanMonster("skeleton", "bow", "none")
        mob.adapt(next(iter(maze.MAZE_COURTYARD_TYPES)))
        self.assertEqual(mob.entry(), ("skeleton", 1, "bow", "random"))
        mob.kind = "spider"
        mob.adapt("library")
        self.assertEqual(mob.entry(), ("spider", 1))


    def test_empty_living_room_and_armory(self):
        rng = random.Random(42)
        living = maze.roll_living_room_layout(rng, 10, 10)
        lines = maze.living_room_structure_commands("east", (0, 0), living, interior=False)
        self.assertNotRegex("\n".join(lines), "jukebox|hopper|chest|bookshelf|potted_")
        room = dict(type="armory", face="east", origin=(0, 0), armory=maze.roll_armory_layout(rng))
        armory = maze._room_build_commands(room, rng, interior=False)
        self.assertNotRegex("\n".join(armory), "oak_button|iron_door")
        for y in (0, 1):
            self.assertIn(f"setblock {maze.rel('east', 1, y, 0)} minecraft:air", armory)
        self.assertNotIn("minecraft:chest", "\n".join(armory))

    def test_yards_without_interior(self):
        for kind, size in [(maze.COURTYARD_FUNCTION_NAME, 9), (maze.MAZE_YARD4_FUNCTION_NAME, 13),
                           (maze.MAZE_YARD5_FUNCTION_NAME, 13)]:
            def ground(interior):
                return maze.courtyard_ground_commands(
                    "east", (0, 0), size, size, "left", random.Random(42), kind, interior=interior
                )
            plants = re.compile(r"minecraft:(short_grass|tall_grass|poppy|dandelion|cornflower|oxeye_daisy)")
            full = ground(True)
            self.assertTrue(any(map(plants.search, full)))
            bare = ground(False)
            self.assertFalse(any(map(plants.search, bare)))
            if kind != maze.MAZE_YARD5_FUNCTION_NAME:
                self.assertEqual(bare, [line for line in full if not plants.search(line)])

    def test_maze_without_interior(self):
        rows = [("bedroom", None, 1), ("kitchen", None, 1), ("pantry", (3, 3), 1)]
        with patch.object(maze, "_passes_per_floor", return_value=32), \
                patch.object(maze, "_maze_worker_count", return_value=1):
            built = maze._build_maze_variants(42, "east", None, room_plan=[rows])
        stats = {}
        furnished = maze.maze_functions(42, None, built, False)
        empty = maze.maze_functions(42, None, built, False, stats, interior=False)
        self.assertEqual(empty[maze.DEMAZE_FUNCTION_NAME], furnished[maze.DEMAZE_FUNCTION_NAME])
        self.assertTrue(all(not items for _, _, items in maze._chest_rows(stats)))
        for face, lines in empty[maze.FUNCTION_NAME][1].items():
            commands = "\n".join(lines)
            self.assertNotRegex(commands, r"minecraft:\w+_(door|button|pressure_plate)\[")
            self.assertIn("minecraft:iron_bars", commands)
            self.assertIn("minecraft:chest", "\n".join(furnished[maze.FUNCTION_NAME][1][face]))
            self.assertNotRegex(commands, r"minecraft:(chest|barrel|cobweb|\w+_bed\[)|summon ")


    @patch.object(maze, "_passes_per_floor", return_value=32)
    @patch.object(maze, "_maze_worker_count", return_value=1)
    def test_explicit_pantries(self, *_):
        for kitchens, pantries in ((1, 0), (1, 1), (2, 1), (2, 2)):
            rows = [("kitchen", None, kitchens)] + [("pantry", (3, 3), 1)] * pantries
            with self.subTest(rows=rows):
                rooms, total = maze._plan_maze_for_build(42, "east", None, room_plan=[rows])
                self.assertEqual(total, kitchens + pantries)
                self.assertEqual(total, maze.plan_count([rows]))
                doors = {r["doors"][0]["cell"] for r in rooms if r["type"] == "pantry"}
                self.assertEqual(len(doors), pantries)
                self.assertEqual(doors, {door["cell"] for r in rooms if r["type"] == "kitchen"
                                         for door in r["doors"][1:]})

    def test_pantry_needs_own_kitchen_on_same_floor(self):
        pantry = ("pantry", None, 1)
        kitchen = ("kitchen", None, 1)
        for plan in ([[pantry]], [[kitchen], [pantry]], [[kitchen, pantry, pantry]]):
            with self.subTest(plan=plan), self.assertRaisesRegex(ValueError, "кладовой"):
                maze.plan_count(plan)

    def test_saved_plan_round_trip(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "minotaurus" / "room-plan.json"
            self.assertEqual(maze.load_room_plans(path), ({}, None))
            plan = [[("library", (5, 7), 2), ("library", None, 1)], []]
            plans = {"Основной": maze.SavedRoomPlan(
                         plan, -123, color="blue", wall="spruce_planks",
                         floor_block="birch_planks", wood="cherry", stairs="sandstone"),
                     "Пустой": maze.SavedRoomPlan([[]], None),
                     "Ноль": maze.SavedRoomPlan([[]], 0)}
            maze.save_room_plans(path, plans, "Пустой")
            self.assertEqual(maze.load_room_plans(path), (plans, "Пустой"))
            maze.save_room_plans(path, {}, None)
            self.assertEqual(maze.load_room_plans(path), ({}, None))

    def test_saved_plan_expansion(self):
        floors = [[("library", (5, 7), 1), ("library", (5, 7), 1)], []]
        plans = {
            "Первый": maze.SavedRoomPlan(floors, expansion=[
                maze.FloorExpansion(False, [False, True]), maze.FloorExpansion()]),
            "Второй": maze.SavedRoomPlan(floors, expansion=[
                maze.FloorExpansion(True, [True, False]), maze.FloorExpansion(False)]),
        }
        with TemporaryDirectory() as folder:
            path = Path(folder) / "room-plan.json"
            maze.save_room_plans(path, plans, "Первый")
            self.assertEqual(maze.load_room_plans(path), (plans, "Первый"))

    def test_single_plan_migration(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "room-plan.json"
            path.write_text('[[["library", [5, 7], 2]], []]', encoding="utf-8")
            plans, selected = maze.load_room_plans(path)
            self.assertEqual(plans, {"План 1": maze.SavedRoomPlan([[("library", (5, 7), 2)], []], 42)})
            self.assertEqual(selected, "План 1")

    def test_legacy_plank_floor_keeps_wood(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "room-plan.json"
            path.write_text('{"plans":{"A":{"floors":[[]],"floor_block":"planks","wood":"cherry"}}}')
            plans, _ = maze.load_room_plans(path)
            self.assertEqual(plans["A"].floor_block, "cherry_planks")

    def test_named_plans_without_seeds(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "room-plan.json"
            path.write_text('{"plans":{"A":[[]],"B":[[]]},"selected":"B"}', encoding="utf-8")
            plans, selected = maze.load_room_plans(path)
            self.assertEqual(selected, "B")
            self.assertEqual([plan.seed_text for plan in plans.values()], ["42", "42"])

    def test_invalid_plan_appearance(self):
        for key in maze.APPEARANCE_FIELDS:
            with self.subTest(key=key), self.assertRaises(ValueError):
                maze.SavedRoomPlan([[]], **{key: "unknown"})

    def test_invalid_saved_plan(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "room-plan.json"
            for content in ('[', '[[["library", [5, 7], 4]]]'):
                path.write_text(content, encoding="utf-8")
                with self.assertRaises(ValueError):
                    maze.load_room_plans(path)

    def test_sizes_and_quantities_survive_repeated_placement(self):
        rows = [("library", (5, 7), 2), ("library", (11, 9), 1),
                ("barracks", (8, 13), 1), ("living_room", (10, 12), 1),
                ("warehouse", (9, 8), 1)]
        floor, = maze.planned_floors([rows], random.Random(1))
        expected = Counter({(kind, *size): count for kind, size, count in rows})
        for _ in range(2):
            rng = random.Random(9)
            for _attempt in range(20):
                rooms = maze._try_plan_maze(6, "east", rng, floor_types=floor)
                if rooms:
                    break
            self.assertIsNotNone(rooms)
            self.assertEqual(expected, Counter(
                (r["type"], r["width"], r["length"]) for r in rooms
                if r["type"] in maze.MAZE_ROOM_TYPES
            ))

    def test_floor_ends_are_included_in_plan(self):
        library = ("library", (7, 9), 1)
        plan = [[library], [library, ("warehouse", (9, 7), 1)], [library]]
        self.assertEqual(maze.plan_count(plan), 4)
        for floor, rows in zip(maze.planned_floors(plan, random.Random(4)), plan):
            self.assertEqual(Counter(k for k in (floor.entrance, floor.exit) if k),
                             Counter(k for k, _, _ in rows))
            self.assertEqual(floor.branches, (maze.STAIRCASE_FUNCTION_NAME,) * len(rows))

    def test_optional_rooms_do_not_affect_stairs(self):
        plan = [[], [("bedroom", None, 1)], [("library", None, 1)],
                [("warehouse", None, 1)], []]
        self.assertEqual(maze.plan_count(plan), 3)
        floors = maze.planned_floors(plan, random.Random(1))
        self.assertEqual([f.branches.count(maze.STAIRCASE_FUNCTION_NAME) for f in floors],
                         [1, 2, 2, 2, 1])
        self.assertEqual([f.entrance for f in floors], [None, None, "library", "warehouse", None])
        self.assertTrue(all(f.exit is None for f in floors))

    def test_manual_floor_without_supply_rooms(self):
        for rows in ([], [("bedroom", None, 1)]):
            with self.subTest(rows=rows), patch.object(maze, "_passes_per_floor", return_value=32), \
                    patch.object(maze, "_maze_worker_count", return_value=1):
                rooms, total = maze._plan_maze_for_build(42, "east", None, room_plan=[rows])
                self.assertEqual(total, len(rows))
                self.assertEqual([r["type"] for r in rooms if r["type"] in maze.MAZE_ROOM_TYPES],
                                 [kind for kind, _, _ in rows])

    def test_planned_courtyards(self):
        yard, fountain = maze.COURTYARD_FUNCTION_NAME, maze.COURTYARD5_FUNCTION_NAME
        rows = [(yard, (5, 9), 1), (fountain, (7, 7), 2), (fountain, (11, 11), 1)]
        floors = maze.planned_floors([[rows[0]], [], rows[1:]], random.Random(1))
        self.assertEqual([f.courtyards for f in floors], [(yard,), (), (fountain,) * 3])
        with patch.object(maze, "_passes_per_floor", return_value=32), \
                patch.object(maze, "_maze_worker_count", return_value=1):
            rooms, total = maze._plan_maze_for_build(42, "east", None, room_plan=[rows])
        self.assertEqual(total, 0)
        self.assertEqual(Counter((r["type"], tuple(sorted((r["width"], r["length"]))))
                                 for r in rooms if r["type"] in maze.MAZE_COURTYARD_TYPES),
                         Counter({(k, size): n for k, size, n in rows}))
        with self.assertRaises(ValueError):
            maze.plan_count([[(fountain, (7, 9), 1)]])

    def test_invalid_plans(self):
        library = ("library", None, 1)
        for plan in ([], [[("library", None, 4)]],
                     [[library, ("bedroom", (4, 4), 1)]], [[library, ("kitchen", None, 0)]]):
            with self.subTest(plan=plan), self.assertRaises(ValueError):
                maze.plan_count(plan)

    def test_manual_bedroom_counts(self):
        floors = maze.planned_floors([[], [("bedroom", None, 3)]], random.Random(42))
        self.assertEqual([floor.branches.count("bedroom") for floor in floors], [0, 3])

    def test_initial_plan_matches_sliders(self):
        for levels in range(1, maze.GUI_MAX_FLOORS + 1):
            for count in (maze.MAZE_MIN_ROOMS, maze.gui_room_limit(levels)):
                plan = maze.initial_room_plan(count, levels)
                self.assertEqual(len(plan), levels)
                for rows in plan:
                    self.assertEqual(sum(n for kind, _, n in rows if kind == "bedroom"), 1)
                self.assertEqual(maze.plan_count(plan), maze._total_rooms(count, levels))


class MaterialTests(unittest.TestCase):
    def test_trapdoor_wood(self):
        yard = maze.generate_courtyard_commands(42, "east", maze.MAZE_YARD5_FUNCTION_NAME)
        warehouse = maze.generate_warehouse_commands(42, "east")
        for wood in maze.WOOD_TYPES:
            with self.subTest(wood=wood):
                materials = maze._material_map("bricks", "birch_planks", wood)
                block = ("oak" if wood == "default" else wood) + "_trapdoor"
                self.assertIn(f"minecraft:{block}[facing=", maze._function_text(yard, materials))
                chest = maze._function_text(warehouse, materials)
                self.assertEqual(chest.count(f'id:"minecraft:{block}",count:1,'), 1)
                self.assertIn('"minecraft:can_place_on":{blocks:"#minecraft:leaves"}', chest)

                dungeon = maze._function_text(warehouse, materials, dungeon=True)
                self.assertNotIn("#minecraft:leaves", dungeon)
                for name in ("mushroom_stem", "red_mushroom_block", "brown_mushroom_block"):
                    self.assertIn(f'"minecraft:{name}"', dungeon)

    def test_stair_material(self):
        from preview.maze_preview import surface_blocks

        defaults = maze._material_map("bricks", "planks", "cherry")
        self.assertNotIn("oak_stairs", defaults)
        materials = maze._material_map("bricks", "planks", "cherry", "deepslate_bricks")
        for generate in (maze.generate_staircase_type1_commands,
                         maze.generate_staircase_type2_commands,
                         maze.generate_staircase_type3_commands):
            commands = maze._function_text(generate("east"), materials)
            self.assertIn("minecraft:deepslate_brick_stairs[facing=", commands)
            self.assertIn("minecraft:oak_planks", commands)
            blocks = surface_blocks(commands.splitlines(), "")
            self.assertIn("deepslate_brick_stairs", {b[-1] for b in blocks})
        self.assertEqual(materials["dark_oak_stairs"], "cherry_stairs")
        self.assertEqual(materials["stone_brick_stairs"], "brick_stairs")

    def test_roof_step_material_in_datapack(self):
        lower = maze._room_geometry("bedroom", "east", (0, 0))
        upper = maze._room_geometry("bedroom", "east", (5, 0))
        lower["y"], upper["y"] = 0, 2
        rng = random.Random(42)
        for room in (lower, upper):
            room.update(bed_color="blue", torches=1, chest_loot=maze.roll_chest_loot(rng),
                        armor_loot=maze.roll_armor_loot(rng))
        built = (2, {face: [lower, upper] for face in maze.DIR_ORDER})
        with TemporaryDirectory() as folder, patch.object(maze, "_build_maze_variants", return_value=built):
            maze.write_datapack(Path(folder), seed=42, wall="bricks", stairs="birch")
            functions = Path(folder) / "data" / maze.NAMESPACE / "function"
            build = (functions / "maze_east.mcfunction").read_text()
            remove = (functions / "demaze_east.mcfunction").read_text()
            self.assertIn("setblock ~5 ~6 ~0 minecraft:brick_stairs[facing=east", build)
            self.assertNotIn("minecraft:birch_stairs", build)
            self.assertIn("fill ~5 ~6 ~0 ~5 ~6 ~0 minecraft:air replace minecraft:brick_stairs", remove)

    def test_build_and_remove_materials(self):
        commands = [
            "fill ~ ~ ~ ~1 ~2 ~3 minecraft:stone_bricks",
            "execute positioned ~ ~7 ~ run fill ~ ~-1 ~ ~2 ~-1 ~2 minecraft:oak_planks",
            "setblock ~ ~ ~ minecraft:oak_door[half=lower]",
            "setblock ~ ~ ~ minecraft:stone_brick_stairs[half=top]",
            "fill ~ ~ ~ ~ ~ ~ minecraft:air replace minecraft:stone_brick_stairs",
            'setblock ~ ~ ~ minecraft:chest{Items:[{id:"minecraft:oak_planks"}]}',
        ]
        default = maze._material_map("stone_bricks", "planks", "default")
        self.assertEqual(maze._function_text(commands, default), "\n".join(commands) + "\n")
        materials = maze._material_map("bricks", "smooth_stone", "cherry")
        result = maze._function_text(commands, materials).splitlines()
        self.assertTrue(result[0].endswith("minecraft:bricks"))
        self.assertTrue(result[1].endswith("minecraft:smooth_stone"))
        self.assertTrue(result[2].endswith("minecraft:cherry_door[half=lower]"))
        self.assertTrue(result[3].endswith("minecraft:brick_stairs[half=top]"))
        self.assertTrue(result[4].endswith("replace minecraft:brick_stairs"))
        self.assertEqual(result[5], commands[5])

    def test_decor_does_not_override_wooden_structure(self):
        commands = [f"setblock ~ ~ ~ minecraft:{block}" for block in (
            "stone_bricks", "stone_brick_wall", "stone_brick_slab", "stone_brick_stairs",
            "oak_planks", "oak_stairs", "oak_door", "spruce_planks", "dark_oak_stairs",
        )]
        materials = maze._material_map("spruce_planks", "dark_oak_planks", "cherry")
        result = maze._function_text(commands, materials).splitlines()
        self.assertEqual([line.split(":")[-1] for line in result], [
            "spruce_planks", "spruce_fence", "spruce_slab", "spruce_stairs",
            "dark_oak_planks", "oak_stairs", "cherry_door", "cherry_planks", "cherry_stairs",
        ])

    def test_smooth_sandstone(self):
        for choices in (maze.WALL_BLOCKS, maze.FLOOR_BLOCKS):
            self.assertIn("smooth_sandstone", choices)
        materials = maze._material_map("smooth_sandstone", "smooth_sandstone", "default")
        self.assertEqual(materials["stone_bricks"], "smooth_sandstone")
        self.assertEqual(materials["oak_planks"], "smooth_sandstone")
        self.assertEqual(materials["stone_brick_wall"], "sandstone_wall")
        self.assertEqual(materials["stone_brick_stairs"], "smooth_sandstone_stairs")
        self.assertEqual(materials["stone_brick_slab"], "smooth_sandstone_slab")

    def test_wood_floor_and_stone_railing(self):
        materials = maze._material_map("stone", "dark_oak_planks", "cherry")
        self.assertEqual(materials["oak_planks"], "dark_oak_planks")
        self.assertEqual(materials["stone_brick_wall"], "cobblestone_wall")
        self.assertEqual(materials["stone_brick_stairs"], "stone_stairs")


class DecorColorTests(unittest.TestCase):
    def test_room_colors_leave_candles_unchanged(self):
        from preview import maze_preview

        for seed in (None, 5):  # При seed=5 у кровати стоят свечи.
            baseline = None
            for color in maze.BANNER_COLORS:
                bedroom = maze.generate_bedroom_commands(seed, color=color)
                barracks = maze.generate_barracks_commands(42, color=color)
                living = maze.generate_living_room_commands(42, flag_color=color)
                for commands in (bedroom, barracks):
                    beds = [cmd for cmd in commands if "_bed[" in cmd]
                    self.assertTrue(beds)
                    self.assertTrue(all(f"minecraft:{color}_bed[" in cmd for cmd in beds))
                self.assertEqual(sum(f'color:"{color}"' in cmd for cmd in living), 8)
                self.assertTrue(any(f"{color}_wall_banner[" in cmd for cmd in living))
                candles = [cmd for cmd in bedroom + living if "candle" in cmd]
                self.assertTrue(candles)
                if baseline is None:
                    baseline = candles
                self.assertEqual(candles, baseline)
                for suffix in ("_bed", "_wall_banner"):
                    self.assertEqual(maze_preview.block_color(color + suffix),
                                     maze_preview.DYE_COLORS[color])


class LibraryTests(unittest.TestCase):
    def test_level_bottles_by_area(self):
        sizes = (5, 7, 9, 11)
        areas = sorted({w * h for w, h in product(sizes, repeat=2)})
        rng = random.Random(42)
        for width, length in product(sizes, repeat=2):
            tier = areas.index(width * length)
            chest = maze.roll_library_layout(rng, width, length)["chest"]
            count = dict(chest["items"])["experience_bottle"]
            self.assertIn(count, range(tier + 1, tier + 4))
            nbt = maze.library_chest_nbt(chest)
            self.assertIn(f'id:"minecraft:potion",count:{count},', nbt)
            self.assertIn('"minecraft:custom_data":{minotaurus_level:1b}', nbt)
        for size, low in [(5, 1), (11, 10)]:
            counts = {dict(maze.roll_library_layout(rng, size, size)["chest"]["items"])
                      ["experience_bottle"] for _ in range(24)}
            self.assertEqual(counts, {low, low + 1, low + 2})

    def test_level_bottle_reward(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            room = maze._room_geometry("library", "east", (0, 0), 5, 5)
            room.update(y=0, library=maze.roll_library_layout(random.Random(42), 5, 5))
            built = (0, {face: [room] for face in maze.DIR_ORDER})
            with patch.object(maze, "_build_maze_variants", return_value=built):
                paths = maze.write_datapack(root, seed=42)
            data = root / "data/minotaurus"
            trigger = data / "advancement/library_level.json"
            reward = data / "function/library_level.mcfunction"
            self.assertIn(trigger, paths)
            self.assertIn(reward, paths)
            advancement = json.loads(trigger.read_text())
            drink = advancement["criteria"]["drink"]
            self.assertEqual(drink["trigger"], "minecraft:consume_item")
            item = drink["conditions"]["item"]
            self.assertEqual(item["items"], "minecraft:potion")
            self.assertEqual(item["predicates"]["minecraft:custom_data"], "{minotaurus_level:1b}")
            self.assertEqual(advancement["rewards"]["function"], "minotaurus:library_level")
            self.assertEqual(reward.read_text().splitlines(), [
                "advancement revoke @s only minotaurus:library_level",
                "experience add @s 1 levels",
            ])
            for name in ("maze_east", "library"):
                self.assertIn("minotaurus_level:1b", (data / f"function/{name}.mcfunction").read_text())

    def test_library_lecterns_and_ladder(self):
        rng = random.Random(12)
        offsets = {"east": (1, 0), "west": (-1, 0), "north": (0, -1), "south": (0, 1)}
        for width in (5, 7, 9, 11):
            for length in (5, 7, 9, 11):
                area = width * length
                for face in offsets:
                    layout = maze.roll_library_layout(rng, width, length)
                    self.assertEqual(len(layout["lecterns"]), 1 + (area >= 40) + (area >= 70))
                    for (x, z), (u, v) in combinations(layout["lecterns"], 2):
                        self.assertGreaterEqual((x - u) ** 2 + (z - v) ** 2,
                                                16 if area < 70 else 8)
                    cell, direction = layout["ladder"]
                    f, r = cell
                    df, dr = offsets[direction]
                    shelf = (f + df, r + dr)
                    self.assertIn(shelf, layout["shelf_cells"])
                    self.assertNotIn(shelf, {(c["f"], c["r"]) for c in layout["chiseled"]})
                    self.assertNotIn(cell, layout["lecterns"])
                    self.assertNotIn(cell, {(c["f"], c["r"]) for c in layout["candles"]})
                    self.assertNotIn(cell, {(x, z) for x, _, z in layout["cobwebs"]})
                    commands = maze.library_structure_commands(face, (0, 0), layout)
                    uphill = maze.rotate_facing(face, direction)
                    outward = maze.OPPOSITE_DIRECTIONS[uphill]
                    self.assertFalse(any("birch_stairs" in c for c in commands))
                    bottom = maze.rel(face, f, 0, r, (0, 0))
                    top = maze.rel(face, f, 3, r, (0, 0))
                    self.assertIn(f"fill {bottom} {top} minecraft:ladder[facing={outward}]", commands)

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

    def test_odd_library_sizes_and_old_plans(self):
        sides = (5, 7, 9, 11)
        self.assertEqual(set(maze.ROOM_SIZES["library"]), set(product(sides, repeat=2)))
        with self.assertRaises(ValueError):
            maze.plan_count([[("library", (6, 7), 1)]])
        with TemporaryDirectory() as folder:
            path = Path(folder) / "plans.json"
            path.write_text('[[["library",[6,8],1],["library",[10,7],1]]]')
            plans, name = maze.load_room_plans(path)
            self.assertEqual(plans[name].floors, [[("library", (5, 7), 1), ("library", (9, 7), 1)]])

    def test_center_and_enchanting_power(self):
        rng = random.Random(42)
        for width, length in maze.ROOM_SIZES["library"]:
            center = 2 + length // 2
            for face in maze.DIR_ORDER:
                layout = maze.roll_library_layout(rng, width, length)
                commands = maze.library_structure_commands(face, (0, 0), layout)
                pos = maze.rel(face, center, 0, 0, (0, 0))
                self.assertIn(f"setblock {pos} minecraft:enchanting_table", commands)
                obstacles = set(layout["shelf_cells"])
                obstacles.update(layout["lecterns"])
                obstacles.update((c["f"], c["r"]) for c in layout["candles"])
                obstacles.update([layout["ladder"][0], layout["chest"]["cell"],
                                  layout["cartography_table"]])
                self.assertTrue(all((f, 0) not in obstacles for f in range(2, center + 1)))
                power = 0
                for df, dr in product(range(-2, 3), repeat=2):
                    if max(abs(df), abs(dr)) != 2:
                        continue
                    f, r = center + df, dr
                    gap = (center + int(df / 2), int(dr / 2))
                    top = maze.rel(face, f, 3, r, (0, 0))
                    for base in (0, 1):
                        start = maze.rel(face, f, base, r, (0, 0))
                        if f"fill {start} {top} minecraft:bookshelf" not in commands:
                            continue
                        self.assertNotEqual(gap, layout["ladder"][0])
                        if base == 0:
                            self.assertNotIn(gap, obstacles)
                        self.assertFalse(any((s["f"], s["r"]) == (f, r) and s["y"] < 2
                                             for s in layout["chiseled"]))
                        power += 2 - base
                self.assertEqual(power, min(15, width * length * 15 // 99))
                self.assertEqual(power == 15, (width, length) in {(9, 11), (11, 9), (11, 11)})


class CorridorLightTests(unittest.TestCase):
    def test_traps_require_through_passage_and_dark_plate(self):
        room = maze._room_geometry("corridor_type1", "east", (0, 0), 6)
        room.update(y=-7, dungeon=True)
        room["doors"][0]["used"] = True
        for seeded in (True, False):
            def build():
                return "\n".join(maze._maze_room_commands([room], random.Random(42) if seeded else None))
            room["doors"][1]["used"] = False
            self.assertNotRegex(build(), "dispenser|pressure_plate|corridor_traps|minotaurus_trap_cover")
            room["doors"][1]["used"] = True
            self.assertIn("minecraft:dispenser", build())
            original = maze._room_build_commands
            def lit(*args, **kwargs):
                return original(*args, **kwargs) + ["setblock ~4 ~3 ~0 minecraft:lantern"]
            with patch.object(maze, "_room_build_commands", side_effect=lit):
                self.assertNotRegex(build(), "dispenser|pressure_plate|corridor_traps|minotaurus_trap_cover")

    def test_runtime_light_from_next_corridor(self):
        rooms = [maze._room_geometry("corridor_type1", "east", (x, 0), 3) for x in (0, 4)]
        for room in rooms:
            room.update(y=-7, dungeon=True)
            for door in room["doors"]:
                door["used"] = True
        commands = maze._maze_room_commands(rooms, None)
        plate = next(c for c in commands if c.endswith("setblock ~3 ~0 ~0 minecraft:oak_pressure_plate"))
        self.assertIn("unless block ~6 ~2 ~0 minecraft:wall_torch", plate)
        self.assertLess(max(i for i, c in enumerate(commands) if "corridor_light" in c),
                        commands.index(plate))

    def test_light_reaches_only_near_plate(self):
        plates = [f"setblock ~{x} ~0 ~0 minecraft:oak_pressure_plate" for x in (6, 7)]
        source = ["setblock ~0 ~0 ~0 minecraft:torch"]
        self.assertEqual(list(maze._dark_traps(source, [(0, plates)], set(), True)), plates[1:])
        wall = ["fill ~3 ~-3 ~-3 ~3 ~3 ~3 minecraft:stone"]
        self.assertEqual(list(maze._dark_traps(source + wall, [(0, plates)], set(), True)), plates)

    def test_dark_corridor_traps(self):
        for number in range(1, 6):
            room = dict(type=f"corridor_type{number}", face="east", origin=(0, 0), length=6, width=3, door_side="right")
            dark = maze._room_build_commands(room, random.Random(42))
            dispenser, = [c for c in dark if "minecraft:dispenser" in c]
            self.assertTrue(dispenser.startswith("setblock ~4 ~-1 ~0 minecraft:dispenser[facing=up]"))
            for slot in range(9):
                item = "tipped_arrow" if slot % 3 == 1 else "arrow"
                self.assertIn(f'id:"minecraft:{item}",count:64,Slot:{slot}b', dispenser)
            self.assertEqual(dispenser.count('"minecraft:potion_contents":{potion:"minecraft:poison"}'), 3)
            self.assertEqual(dispenser.count("minotaurus_trap:1b,flaming:1b"), 3)
            self.assertEqual(dispenser.count("minotaurus_trap:1b}}}"), 3)
            self.assertIn("setblock ~4 ~0 ~0 minecraft:oak_pressure_plate", dark)
            for rng, interior in ((random.Random(2), True), (random.Random(42), False), (None, False)):
                commands = maze._room_build_commands(room, rng, interior=interior)
                self.assertNotRegex("\n".join(commands), "dispenser|pressure_plate|minotaurus_trap_cover")

    def test_trap_counts_and_locks(self):
        for count in range(1, 6):
            rng = Mock()
            rng.randint.side_effect = [100, count]
            rng.choice.side_effect = lambda cells: cells[0]
            commands = maze.corridor_structure_commands("east", 3, rng=rng)
            dispensers = [c for c in commands if "minecraft:dispenser" in c]
            self.assertEqual(len(dispensers), count)
            cells = set()
            for command in dispensers:
                _, f, y, r, block = command.split()
                self.assertEqual(y, "~-1")
                self.assertIn(f, ("~2", "~3", "~4"))
                self.assertIn(r, ("~-1", "~0", "~1"))
                cells.add((f, r))
                self.assertIn(f"setblock {f} ~0 {r} minecraft:oak_pressure_plate", commands)
                self.assertIn("lock:{count:999}", block)
                self.assertEqual(block.count("minotaurus_trap:1b"), 9)
            self.assertEqual(len(cells), count)

    def test_trap_offsets(self):
        for length, count in product(range(3, 16), range(1, 6)):
            plates = maze.corridor_trap_positions(length)[:count]
            used = set()
            for plate in plates:
                targets = maze.trap_targets(length, plates, plate)
                self.assertIn(plate, targets)
                if count == 1:
                    self.assertEqual(len(targets), 5)
                self.assertTrue(used.isdisjoint(targets))
                used.update(targets)
                for f, r in targets:
                    self.assertTrue(2 <= f <= length + 1 and abs(r) <= 1)
                    self.assertEqual([p for p in plates if abs(f-p[0])+abs(r-p[1]) <= 1], [plate])

    def test_trap_arrow_damage_and_pickup(self):
        variants = {
            face: [maze._room_geometry("corridor_type1", face, (0, 0), length=3)]
            for face in maze.DIR_ORDER
        }
        with TemporaryDirectory() as folder, patch.object(
            maze, "_build_maze_variants", return_value=(0, variants)
        ):
            root = Path(folder)
            maze.write_datapack(root, seed=42)
            tick = root / "data/minecraft/tags/function/tick.json"
            self.assertIn("minotaurus:trap_arrows", json.loads(tick.read_text())["values"])
            function = (root / "data/minotaurus/function/trap_arrows.mcfunction").read_text()
            self.assertIn('item:{components:{"minecraft:custom_data":{minotaurus_trap:1b}}}', function)
            self.assertIn("pickup:1b", function)
            self.assertIn("at @s positioned ~-0.5 ~-0.5 ~-0.5 run function minotaurus:trap_arrow", function)
            shot = (root / "data/minotaurus/function/trap_arrow.mcfunction").read_text()
            player = "@p[gamemode=!creative,gamemode=!spectator,dx=0,dy=0,dz=0]"
            self.assertEqual(shot.splitlines(), [
                "data merge entity @s {pickup:0b}",
                'execute if data entity @s item.components."minecraft:custom_data"{flaming:1b} '
                'run data merge entity @s {Fire:100s}',
                f"execute unless entity {player} run return 0",
                f"execute at {player} run tp @s ~ ~2 ~",
                "data merge entity @s {Motion:[0.0d,-1.1d,0.0d]}",
            ])
            self.assertNotIn("minotaurus_trap", maze.chest_item_snbt("arrow", 64, 0))

    def test_trap_material_and_runtime_light(self):
        commands = maze.corridor_structure_commands("east", 5)
        self.assertTrue(any("random value 1..5 minotaurus:corridor_traps" in c for c in commands))
        for count in range(1, 6):
            active = [c for c in commands if f"unless data storage minotaurus:corridor_traps {{count:{count}}}" not in c]
            self.assertEqual(sum("minecraft:dispenser" in c and "{target:1}" in c for c in active), count)
            rolls = [c for c in active if f"if data storage minotaurus:corridor_traps {{count:{count}}}" in c]
            plates = maze.corridor_trap_positions(5)[:count]
            self.assertEqual(len(rolls), count)
            for roll, plate in zip(rolls, plates):
                size = len(maze.trap_targets(5, plates, plate))
                self.assertIn("target set value 1" if size == 1 else f"random value 1..{size} ", roll)
            self.assertNotIn("random value 1..1 minotaurus:corridor_traps", "\n".join(active))
            self.assertEqual(sum("minecraft:oak_pressure_plate" in c for c in active), count)
        for floor, plate in (("oak_planks", "oak"), ("dark_oak_planks", "dark_oak"),
                             ("stone_bricks", "stone")):
            materials = maze._material_map("stone_bricks", floor, "birch")
            text = maze._function_text(commands, materials)
            condition = ("execute if block ~2 ~2 ~0 minecraft:air "
                         "if block ~6 ~2 ~0 minecraft:air run setblock ")
            self.assertIn("if data storage minotaurus:corridor_traps {target:1} run setblock "
                          "~4 ~-1 ~0 minecraft:dispenser[facing=up]", text)
            self.assertIn(f'block_state:{{id:"minecraft:{floor}"}}', text)
            self.assertIn(condition + f"~4 ~0 ~0 minecraft:{plate}_pressure_plate", text)

    def test_torch_distribution(self):
        rng = Mock()
        rng.randint.side_effect = range(1, 101)
        counts = Counter(len(maze.corridor_torch_commands(rng, "a", "b"))
                         for _ in range(100))
        self.assertEqual(counts, {0: 70, 1: 26, 2: 4})
        runtime = maze.corridor_torch_commands(None, "a", "b")
        rolls = Counter(int(n) for line in runtime for n in re.findall(r"\{roll:(\d+)\}", line))
        self.assertEqual(Counter(rolls[i] for i in range(1, 101)), counts)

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


class ForgeTests(unittest.TestCase):
    def test_equipment_and_loot(self):
        for seed in range(100):
            layout = maze.roll_forge_layout(random.Random(seed))
            stations = layout["stations"]
            self.assertIn(len(stations), range(2, 6))
            self.assertEqual({block for _, block in stations}, {"water_cauldron", "grindstone"})
            for (anvil, accessory), _ in stations:
                f, r = anvil
                neighbors = [cell for (_, cell), _ in stations
                             if abs(cell[0] - f) + abs(cell[1] - r) == 1]
                self.assertEqual(neighbors, [accessory])
            self.assertIn(len(layout["furnaces"]), range(1, 5))
            chests = layout["chests"]
            crates = [(c["f"], c["r"]) for c in layout["crates"]]
            self.assertIn(len(crates), (1, 2))
            occupied = [(10, 3), (10, 2), (9, 2), *crates, *layout["furnaces"]]
            occupied.extend((c["f"], c["r"]) for c in chests)
            occupied.extend(cell for pair, _ in stations for cell in pair)
            self.assertEqual(len(occupied), len(set(occupied)))
            halves = Counter(c["half"] for c in chests)
            self.assertEqual(halves["left"], halves["right"])
            for half in ("single", "left"):
                self.assertIn(halves[half], range(1, 4))
            for chest in chests:
                for f, r in layout["furnaces"]:
                    self.assertGreater(max(abs(chest["f"] - f), abs(chest["r"] - r)), 1)
                allowed = maze.FORGE_METALS if chest["half"] == "single" else maze.FORGE_ORES
                self.assertTrue(all(item in allowed for item, _ in chest["items"]))
            for shelf in layout["shelves"]:
                items = {item for item, _ in shelf["items"]}
                self.assertTrue(items.intersection(maze.FORGE_TOOLS))
                self.assertTrue(items.intersection(maze.ARMORY_SWORDS + maze.ARMORY_SPEARS))
                self.assertFalse(items.intersection({"bow", "crossbow"}))

    def test_rotated_forge(self):
        origin = (13, -7)
        for face, seed in product(maze.DIR_ORDER, (2, 4, 19)):
            room = maze._room_geometry("forge", face, origin)
            self.assertEqual(len(room["interior"]), 81)
            self.assertEqual(len(room["doors"]), 1)
            room["forge"] = maze.roll_forge_layout(random.Random(seed), "blue")
            commands = maze._room_build_commands(room, None)
            p = lambda f, y, r: maze.rel(face, f, y, r, origin)
            self.assertIn(f"setblock {p(6, 0, 0)} minecraft:lava[level=0]", commands)
            self.assertEqual(sum("minecraft:lava" in c for c in commands), 1)
            self.assertIn(f"fill {p(5, 0, -1)} {p(7, 0, 1)} minecraft:smooth_stone", commands)
            self.assertIn(f"setblock {p(10, 0, 3)} minecraft:crafting_table", commands)
            self.assertIn(f"setblock {p(10, 2, 3)} minecraft:wall_torch[facing={maze.OPPOSITE_DIRECTIONS[face]}]", commands)
            self.assertIn(f"setblock {p(10, 0, 2)} minecraft:smithing_table", commands)
            self.assertIn(f"setblock {p(9, 0, 2)} minecraft:{maze.CHAIR_STAIRS}"
                          f"[half=bottom,facing={maze.OPPOSITE_DIRECTIONS[face]}]", commands)
            cushion, = [cmd for cmd in commands if "summon minecraft:cushion" in cmd]
            self.assertIn('color:"blue"', cushion)
            self.assertIn(maze.MAZE_ENTITY_TAG, cushion)
            for crate in room["forge"]["crates"]:
                for cmd in maze.crate_commands(p, crate):
                    self.assertIn(cmd, commands)
            materials = maze._material_map("bricks", "birch_planks", "default")
            build = maze._function_text(commands, materials)
            self.assertIn(f"fill {p(1, -2, -5)} {p(11, 5, 5)} minecraft:bricks", build)
            self.assertNotIn(f"fill {p(2, -1, -4)}", build)
            self.assertEqual(build.count("minecraft:brick_stairs["), 16 + 3 * 9)
            for offset in range(9):
                for r in (-5, 5):
                    self.assertIn(
                        f"setblock {p(2 + offset, 4, r)} minecraft:brick_stairs[half=top,facing={face}]",
                        build,
                    )
                self.assertIn(
                    f"setblock {p(11, 4, offset - 4)} minecraft:brick_stairs[half=top,facing={maze.RIGHT_DIRECTIONS[face]}]",
                    build,
                )
                self.assertNotIn(f"setblock {p(1, 4, offset - 4)} ", build)
            for y in (3, 4):
                self.assertNotIn(f"setblock {p(6, y, 0)} ", build)
                self.assertNotIn(f"fill {p(6, y, 0)} ", build)
            for df, dr in product(range(-1, 2), repeat=2):
                if not (df or dr):
                    continue
                upper = f"setblock {p(6 + df, 4, dr)} minecraft:brick_stairs["
                lower = f"setblock {p(6 + df, 3, dr)} minecraft:brick_stairs["
                stair, = [line for line in build.splitlines() if line.startswith(upper)]
                inward = stair.split("facing=")[1].split(",")[0]
                outward = maze.OPPOSITE_DIRECTIONS[inward]
                top_shape = "outer_right" if df and dr else "straight"
                bottom_shape = "inner_right" if df and dr else "straight"
                self.assertIn(f"half=bottom,shape={top_shape}", stair)
                self.assertIn(f"{lower}facing={outward},half=top,shape={bottom_shape}]", build)
            for cmd in commands:
                if "type=left" in cmd:
                    _, x, y, z, block = cmd.split()
                    facing = block.split("facing=")[1].split(",")[0]
                    dx, dz = maze.DIR_VECTORS[maze.RIGHT_DIRECTIONS[facing]]
                    other = f"setblock ~{int(x[1:])+dx} {y} ~{int(z[1:])+dz} minecraft:chest[facing={facing},type=right]"
                    self.assertTrue(any(c.startswith(other) for c in commands))


class LaboratoryTests(unittest.TestCase):
    def test_optional_lighting(self):
        sizes = set()
        for seed in range(30):
            crates = maze.roll_laboratory_crates(random.Random(seed))
            sizes.add(len(crates))
            commands = maze.laboratory_structure_commands("east", (0, 0), crates)
            for r, crate in crates.items():
                self.assertIn(f"setblock ~4 ~0 ~{r} minecraft:{crate['blocks'][0]}{crate['loot']}", commands)
                self.assertIn(f"setblock ~4 ~1 ~{r} minecraft:{crate['light']}", commands)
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
                self.assertIn("minecraft:water_cauldron[level=3]", text)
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
    def test_bedroom_and_armory_shields(self):
        shield = 'id:"minecraft:shield",count:1,'
        for seed in range(12):
            stats = {}
            bedroom = maze.generate_bedroom_commands(seed, "east", stats)
            self.assertEqual(sum(line.count(shield) for line in bedroom), 1)
            self.assertEqual(stats["bedroom"]["chest_items"]["shield"], 1)
            armory = maze.generate_armory_commands(seed, "east", stats)
            chests = [line for line in armory if "minecraft:chest[" in line]
            self.assertIn(len(chests) - 1, range(3, 6))
            for chest in chests:
                self.assertEqual(chest.count(shield), 0 if "minecraft:oak_button" in chest else 1)
            self.assertEqual(stats["armory"]["armory_chest_items"]["shield"], len(chests) - 1)

    def test_buttons_outside_locked_rooms(self):
        for doors in (0, 1, 3, 5):
            rng = random.Random(42)
            armories = [maze.roll_armory_layout(rng) for _ in range(doors)]
            chests = [{"items": []} for _ in range(3)]
            rooms = [{"type": "armory", "armory": layout} for layout in armories]
            rooms += [
                {"type": "library", "library": {"chest": chests[0]}},
                {"type": "warehouse", "warehouse": {"chests": [chests[1]]}},
                {"type": "kitchen", "kitchen": {"chests": [chests[2]]}},
            ]
            maze.distribute_door_buttons(rooms, rng)
            outside = [c["items"] for c in chests] + [
                layout["entrance_chest"] for layout in armories if "entrance_chest" in layout
            ]
            self.assertEqual(len(outside), max(3, doors))
            self.assertEqual([items for items in outside if items], [[("oak_button", 1)]] * doors)
            for layout in armories:
                for chest in layout["chests"]:
                    self.assertNotIn("oak_button", dict(chest["items"]))

    def test_adventure_button_matches_every_wall_material(self):
        rng = random.Random(42)
        layouts = {
            "library": maze.roll_library_layout(rng, 9, 9),
            "warehouse": maze.roll_warehouse_layout(rng, 9, 9),
            "kitchen": maze.roll_kitchen_layout(rng),
            "armory": maze.roll_armory_layout(rng),
        }
        for kind, layout in layouts.items():
            room = {"type": kind, kind: layout, "face": "east", "origin": (0, 0, 0)}
            rooms = [room]
            if kind != "armory":
                rooms.append({"type": "armory", "armory": {}})
            maze.distribute_door_buttons(rooms, rng)
            commands = maze._room_build_commands(room, rng)
            for wall in maze.WALL_BLOCKS:
                with self.subTest(room=kind, wall=wall):
                    materials = maze._material_map(wall, "sandstone", "birch")
                    text = maze._function_text(commands, materials)
                    self.assertEqual(text.count('id:"minecraft:oak_button"'), 1)
                    self.assertRegex(
                        text, r'minecraft:chest\[.*id:"minecraft:oak_button",count:1,Slot:\d+b,'
                        r'components:\{"minecraft:can_place_on":\{blocks:"minecraft:' + wall + '"}}',
                    )

    def test_adventure_button_and_standalone_armory(self):
        library = maze.library_chest_nbt({
            "books": 2, "enchantments": [], "items": [("oak_button", 1)],
        })
        self.assertIn(maze.BUTTON_WALL, library)
        for face in maze.DIR_ORDER:
            commands = maze.generate_armory_commands(42, face)
            materials = maze._material_map("spruce_planks", "planks", "cherry")
            text = maze._function_text(commands, materials)
            self.assertEqual(text.count('id:"minecraft:oak_button"'), 1)
            chest = next(line for line in text.splitlines() if 'id:"minecraft:oak_button"' in line)
            self.assertIn("setblock ~0 ~-1 ~0 minecraft:chest", chest)
            self.assertIn('"minecraft:can_place_on":{blocks:"minecraft:spruce_planks"}', chest)

    def test_no_netherite_weapons(self):
        for item in maze.CHEST_WEAPONS + maze.ARMORY_SWORDS + maze.ARMORY_SPEARS:
            self.assertFalse(item.startswith("netherite_"), item)

    def test_weapon_rarity_in_chests_and_on_shelves(self):
        rng = random.Random(42)
        chests = Counter(maze.roll_chest_loot(rng)[0] for _ in range(20000))
        shelves = Counter(
            item for _ in range(20000)
            for item, _ in maze.roll_armory_shelf_items(rng)
        )
        self.assertGreater(chests["bow"], chests["crossbow"])
        for counts, kind in ((chests, "sword"), (chests, "axe"),
                             (shelves, "sword"), (shelves, "spear")):
            materials = ["wooden", "golden", "stone", "iron", "diamond"]
            if kind == "spear":
                materials.insert(3, "copper")
            frequencies = [counts[f"{m}_{kind}"] for m in materials]
            with self.subTest(kind=kind, frequencies=frequencies):
                self.assertGreater(frequencies[-1], 0)
                for common, rare in zip(frequencies, frequencies[1:]):
                    self.assertGreater(common, rare)

    def test_rare_trident_on_separate_shelf(self):
        rng = random.Random(42)
        total = 0
        for _ in range(1000):
            layout = maze.roll_armory_layout(rng)
            for chest in layout["chests"]:
                self.assertNotIn("trident", dict(chest["items"]))
            found = [s for s in layout["shelves"] if ("trident", 1) in s["items"]]
            self.assertLessEqual(len(found), 1)
            for shelf in found:
                items = dict(shelf["items"])
                self.assertEqual(len(shelf["items"]), 3)
                self.assertTrue(items.keys() & set(maze.ARMORY_SWORDS))
                self.assertTrue(items.keys() & set(maze.ARMORY_SPEARS))
            total += len(found)
        self.assertIn(total, range(25, 76))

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
    def test_transparent_foundation_draw_order(self):
        try:
            from preview.maze_gl import Renderer
        except OSError:
            self.skipTest("OpenGL unavailable")
        renderer = Renderer.__new__(Renderer)
        renderer.exterior = None
        renderer.uploaded = [None] * 4
        solid = (0, 0, -2, 63, (1, 1, 0), 0)
        near = (0, 0, 1, 63, (1, 1, 1, 0.5), 0)
        far = (0, 0, -1, 63, (1, 1, 1, 0.5), 0)
        blocks = [near, solid, far]
        with patch("preview.maze_gl.gl") as gl, patch.object(renderer, "layer") as layer:
            renderer.draw_exterior(blocks, 1, 0, 0)
            self.assertEqual(layer.call_args_list[0].args, (0, [solid], 1))
            self.assertEqual(layer.call_args.args, (3, [far, near], 1))
            gl.glBlendFunc.assert_called_once_with(1, 0x0303)
            gl.glDepthMask.assert_called_with(1)
            renderer.draw_exterior(blocks, 1, 3.14159, 0)
            self.assertEqual(layer.call_args.args, (3, [near, far], 1))

    def test_transparent_foundation_exposes_opaque_faces(self):
        from preview.maze_preview import surface_blocks

        commands = ["fill ~-1 ~-1 ~-1 ~1 ~0 ~1 minecraft:stone",
                    "setblock ~2 ~-3 ~0 minecraft:bricks"]
        commands.extend(f'summon minecraft:marker ~{x} ~-2 ~{z} {{Tags:["minotaurus_foundation"]}}'
                        for x, z in product(range(-1, 2), repeat=2))
        faces = {face[:3]: face[3] for face in surface_blocks(commands, "")}
        self.assertEqual(faces[0, -1, 0], 32)  # Underside of a fully surrounded floor block
        self.assertTrue(faces[2, -3, 0] & 2)  # Wall facing the translucent column
        self.assertNotIn((0, -3, 0), faces)
        self.assertEqual(faces[0, -6, 0], 32)
        fixed = surface_blocks(["fill ~-1 ~-6 ~-1 ~1 ~0 ~1 minecraft:stone"], "")
        self.assertNotIn((0, -1, 0), [face[:3] for face in fixed])

    def test_foundation_fades_below_anchor(self):
        from preview.maze_preview import MazeView, surface_blocks

        room = dict(maze._room_geometry("bedroom", "east", (0, 0)), y=7)
        commands = maze._fill_under_commands([room], "minecraft:stone_bricks", fill_under=maze.FILL_TO_GROUND)
        commands.append("setblock ~20 ~-4 ~0 minecraft:stone")
        faces = surface_blocks(commands, "", wall="oak_planks")
        self.assertTrue(any(face[4] == "stone_brick_stairs" for face in faces))
        self.assertTrue(any(face[4] == "oak_planks" for face in faces))
        model, *_ = MazeView.prepare_blocks(json.loads(json.dumps(faces)))
        column = {y: color[3] if len(color) == 4 else 1
                  for x, y, z, _, color, _ in model if x == 3 and z == 1}
        self.assertEqual(min(column), -6)
        self.assertEqual(column[-1], 1)
        self.assertEqual(column[0], 1)
        self.assertTrue(all(column[y] > column[y-1] > 0 for y in range(-1, -6, -1)))
        self.assertEqual(len(next(block[4] for block in model if block[0] == 20)), 3)
        fixed = maze._fill_under_commands([room], "minecraft:stone_bricks", fill_under=10)
        self.assertTrue(all(len(face) == 5 for face in surface_blocks(fixed, "")))


    def test_treasury_chests_leave_wall_and_floor_lit(self):
        from preview.lighting import room_light
        from preview.maze_preview import block_map

        room = maze._room_geometry("treasury", "east", (0, 0))
        commands = maze.treasury_structure_commands("east", (0, 0), maze.roll_treasury_layout(random.Random(42)))
        sources = {}
        blocks = block_map(commands, sources=sources)
        levels = room_light(blocks, set(blocks), sources, room["footprint"], -3, 8)
        bare = {pos: m for pos, m in blocks.items() if not m.endswith("chest")}
        expected = room_light(bare, set(bare), sources, room["footprint"], -3, 8)
        chests = [pos for pos, m in blocks.items() if m.endswith("copper_chest")]
        self.assertEqual(len(chests), 16)
        for x, y, z in chests:
            wall = (x + (1 if x == 15 else -1), y, z) if x in (3, 15) else (x, y, z+z//6)
            for pos in (wall, (x, y-1, z)):
                self.assertGreater(levels.get(pos, 0), 0)
                self.assertEqual(levels[pos], expected[pos])

    def test_double_chest_lid_and_clasp_align_in_each_direction(self):
        from preview.interior import block_parts

        for face, (dx, dz) in maze.DIR_VECTORS.items():
            for material in ("chest", "waxed_weathered_copper_chest"):
                for side, sign in (("left", -1), ("right", 1)):
                    parts = list(block_parts(material, f"{material}[type={side},facing={face}]"))
                    # Offsets towards the other half, measured in sixteenths.
                    def inward(part):
                        return 16*sign*(part[0]*dz-part[2]*dx)

                    lid, = [p for p in parts if p[1] == 0.25 and p[-1] is None]
                    width = 1 + ((lid[3] >> (16 if dx else 6)) & 31)
                    self.assertEqual(inward(lid) + width/2, 8)
                    clasp, = [p for p in parts if p[1] == 1/16]
                    self.assertEqual(inward(clasp), 7.5)
                    self.assertEqual(16*(clasp[0]*dx+clasp[2]*dz), 7.5)

    def test_dungeon_plants_are_cutouts(self):
        from preview.maze_preview import MazeView, SPRITES, surface_blocks

        plants = [*maze.DUNGEON_PLANTS, "firefly_bush", "cave_vines",
                  "pointed_dripstone[vertical_direction=up]", "pointed_dripstone[vertical_direction=down]"]
        commands = [f"setblock ~{x} ~ ~ minecraft:{p}" for x, p in enumerate(plants)]
        commands.append("fill ~ ~-1 ~ ~9 ~-1 ~ minecraft:stone")
        blocks = surface_blocks(commands, "")
        self.assertTrue(all(mask & 16 for x, y, z, mask, _ in blocks if y == -1))
        model, *_ = MazeView.prepare_blocks(blocks)
        sprites = [SPRITES[tile] for *_, tile in model if tile in SPRITES]
        self.assertEqual(len(sprites), len(plants))
        self.assertTrue(all(set(data[3::4]) == {0, 255} for data in sprites))
        self.assertNotEqual(sprites[-1], sprites[-2])

    def test_cobweb_texture_and_light(self):
        from preview import resources
        from preview.maze_preview import MazeView, PLANT_IDS, plant_pixels

        with patch.object(resources, "pixels", return_value=()):
            web = plant_pixels("cobweb")
        self.assertEqual(len(web), 16*16*4)
        self.assertEqual(set(web[3::4]), {0, 255})
        self.assertGreater(web[3::4].count(0), 128)
        self.assertGreater(len({web[i:i+3] for i in range(0, len(web), 4) if web[i+3]}), 1)
        with patch.object(resources, "pixels", return_value=((10, 20, 30),) + (None,)*255) as pixels:
            self.assertEqual(plant_pixels("cobweb"), bytes((10, 20, 30, 255)) + bytes(255*4))
            pixels.assert_called_once_with("block/cobweb")

        section = MazeView.prepare_sections({0: {"bedroom": [
            (x, 3, 0, 31, light, "cobweb") for x, light in enumerate((0, 14))
        ]}})[0]
        dark, warm = section.lit[0]
        self.assertEqual(dark[:3], (0, 3, 0))
        self.assertEqual(dark[-1], PLANT_IDS["cobweb"])
        self.assertLess(dark[4][0], warm[4][0])
        self.assertGreater(warm[4][0], warm[4][2])

    def test_installed_preview_resources(self):
        from preview import resources
        from preview.interior import block_parts, frame_parts
        from preview.maze_preview import block_texture, CUTOUTS

        self.assertEqual(resources.VERSION, maze.MC_VERSION)
        if resources.archive() is None:
            self.skipTest("Local vanilla resources unavailable")
        self.assertIn(block_texture("glass"), CUTOUTS)
        for suffix in ("button", "shelf", "pressure_plate"):
            for wood in set(maze.WOOD_TYPES) - {"default"}:
                self.assertEqual(block_texture(wood+"_"+suffix), block_texture(wood+"_planks"))
        frames = {*maze.TREASURY_GEMS, *maze.LIVING_ROOM_TABLE_FOODS, "clock"}
        self.assertEqual(len({tuple(frame_parts("south", item)) for item in frames}), len(frames))
        tools = {*maze.WAREHOUSE_TOOLS, *maze.FORGE_TOOLS, *maze.PANTRY_MEATS,
                 *maze.ARMORY_SWORDS, *maze.ARMORY_SPEARS, "trident", "bow", "crossbow"}
        self.assertEqual(len({resources.runs("item/"+t, 5, 10) for t in tools}), len(tools))
        for name in ("blast_furnace", "furnace", "smoker"):
            parts = list(block_parts(name, name+"[facing=south]"))
            self.assertEqual(next(mask for *_, mask, tint in parts if tint == name), 4)

    def test_potted_flowers_have_distinct_models(self):
        from preview.maze_preview import MazeView, surface_blocks

        names = ["flower_pot"] + ["potted_" + name for name in maze.LIVING_ROOM_FLOWERS]
        commands = [f"setblock ~{i} ~ ~ minecraft:{name}" for i, name in enumerate(names)]
        blocks = surface_blocks(commands, "")
        models = {material: tuple(parts) for *_, parts, material in blocks}
        self.assertEqual(len(set(models.values())), len(names))
        for flower in names[1:]:
            self.assertTrue(any(y > 0 for x, y, z, mask, tint in models[flower]))
        self.assertTrue(all(y < 0 for x, y, z, mask, tint in models["flower_pot"]))
        model, *_ = MazeView.prepare_blocks(json.loads(json.dumps(blocks)))
        self.assertEqual(len(model), sum(map(len, models.values())))

    def test_mineral_textures(self):
        from preview.maze_preview import TEXELS, block_texture

        tiles = [TEXELS[block_texture(name)] for name in
                 ("iron_block", "gold_block", "diamond_block", "waxed_copper_block", "redstone_block")]
        self.assertEqual(len(set(tiles)), len(tiles))
        for tile in tiles:
            self.assertGreater(len(set(tile)), 3)
            self.assertTrue(all(0 < c <= 255 for pixel in tile for c in pixel))
        self.assertTrue(any(r != b for r, g, b in tiles[1]))

    def test_wall_torches_lean_out_and_floor_torch_is_vertical(self):
        import math
        from preview.interior import TILTED, torch_axes
        from preview.maze_preview import MazeView, surface_blocks

        for face, (dx, dz) in maze.DIR_VECTORS.items():
            blocks = surface_blocks([f"setblock ~ ~ ~ minecraft:wall_torch[facing={face}]"], "")
            model, *_ = MazeView.prepare_blocks(json.loads(json.dumps(blocks)))
            shaft = [b for b in model if b[3] & TILTED]
            self.assertTrue(shaft)
            for x, y, z, mask, *_ in shaft:
                self.assertLess(mask, 1 << 24)
                _, up, _ = torch_axes(mask & 3)
                self.assertAlmostEqual(up[1], math.cos(math.pi/8))
                self.assertAlmostEqual(up[0]*dx+up[2]*dz, math.sin(math.pi/8))
                self.assertAlmostEqual((x*dx+z*dz)*16 + 8, (y*16+8-3.5)*math.tan(math.pi/8))
        torch, *_ = MazeView.prepare_blocks(surface_blocks(["setblock ~ ~ ~ minecraft:torch"], ""))
        self.assertTrue(all(x == z == 0 and not mask & TILTED for x, _, z, mask, *_ in torch))

    def test_lantern_frame_glass_and_suspension(self):
        from preview.interior import EMISSIVE, lantern_parts

        for soul, hanging in product((False, True), repeat=2):
            parts = list(lantern_parts(soul, hanging))
            glass = [p for p in parts if p[3] & EMISSIVE]
            self.assertGreater(len({p[4] for p in glass}), 1)
            self.assertTrue(all((p[4][2] > p[4][0]) == soul for p in glass))
            self.assertTrue(all(not p[3] & EMISSIVE for p in parts if p[1] > 0))
            bounds = []
            for _, y, _, mask, _ in parts:
                half = (1 + ((mask >> 11) & 31)) / 2
                bounds.extend((y*16 + 8 - half, y*16 + 8 + half))
            self.assertEqual((min(bounds), max(bounds)), (1, 16) if hanging else (0, 12))

    def test_lighting_stops_at_walls_and_respects_replacements(self):
        from preview.lighting import emission, room_light
        from preview.maze_preview import block_map

        sources = {}
        blocks = block_map([
            "setblock ~ ~ ~ minecraft:torch",
            "setblock ~ ~ ~ minecraft:stone keep",
            "setblock ~3 ~ ~ minecraft:stone",
            "setblock ~4 ~ ~ minecraft:lantern",
            "setblock ~4 ~ ~ minecraft:air",
            "setblock ~5 ~ ~ minecraft:red_candle[lit=false]",
        ], sources=sources)
        self.assertEqual(sources, {(0, 0, 0): 14})
        cells = [(x, 0) for x in range(6)]
        levels = room_light(blocks, set(blocks), sources, cells, 0, 0)
        self.assertEqual([levels.get((x, 0, 0), 0) for x in range(6)], [14, 13, 12, 11, 0, 0])
        self.assertGreater(emission("candle", "candle[candles=4,lit=true]"),
                           emission("candle", "candle[candles=1,lit=true]"))
        self.assertEqual(emission("waxed_copper_bulb", "waxed_copper_bulb[lit=false]"), 0)

    def test_lighting_toggle_and_candle_color(self):
        from preview.interior import EMISSIVE
        from preview.maze_preview import MazeView, surface_blocks

        groups, inside = {}, {}
        commands = ["fill ~ ~-1 ~ ~6 ~-1 ~4 minecraft:stone_bricks",
                    "setblock ~1 ~ ~2 minecraft:black_candle[candles=2,lit=true]",
                    "setblock ~5 ~ ~2 minecraft:soul_lantern",
                    "setblock ~3 ~ ~3 minecraft:oak_stairs[facing=north]"]
        regions = [("bedroom", -2, 4, list(product(range(7), range(5))))]
        blocks = surface_blocks(commands, "", regions, groups, inside=inside)
        view = MazeView.__new__(MazeView)
        view.area = Mock()
        sections = view.prepare_sections(json.loads(json.dumps(inside)))
        view.set_prepared(view.prepare_blocks(blocks, groups), sections=sections)
        view.highlight(["bedroom"])
        exterior = view.blocks
        view.set_lighting(True)
        self.assertIs(view.blocks, exterior)
        view.set_inside(True)
        lit = view.blocks
        colors = {b[:3]: b[4] for b in lit}
        warm, cool = colors[1, -1, 2], colors[5, -1, 2]
        self.assertGreater(warm[0], warm[2])
        self.assertGreater(cool[2], cool[0])
        self.assertCountEqual(lit, view.selected)
        view.set_lighting(False)
        unlit = view.blocks
        self.assertNotEqual(lit, unlit)
        wax = [b[4] for b in unlit if round(b[0]) == 1 and round(b[1]) == 0 and not b[3] & EMISSIVE]
        self.assertEqual(wax, [(254/255, 235/255, 169/255)]*2)
        self.assertEqual([b for b in lit if b[3] & EMISSIVE], [b for b in unlit if b[3] & EMISSIVE])
        view.set_lighting(True)
        self.assertEqual(view.blocks, lit)
        view.set_inside(False)
        self.assertIs(view.blocks, exterior)
        view.set_inside(True)
        view.set_lighting(False)
        self.assertEqual(view.blocks, unlit)

    def test_room_selection_centers_rotation_without_changing_view(self):
        from preview.maze_preview import MazeView

        view = MazeView.__new__(MazeView)
        view.area = Mock()
        blocks = [(x, y, z, 63, "stone") for x, y, z in
                  [(2, 0, 4), (6, 4, 8), (3, 0, 5), (18, 8, 2), (60, 2, 20)]]
        view.set_blocks(blocks, groups={"library": blocks[:3], "bedroom": blocks[3:4]})
        view.yaw, view.pitch, view.zoom = 1.2, 0.3, 4
        view.highlight(["library"])
        self.assertEqual(view.pivot, (4, 2, 6))
        view.highlight(["library", "bedroom"])
        self.assertEqual(view.pivot, (10, 4, 5))
        self.assertEqual((view.yaw, view.pitch, view.zoom), (1.2, 0.3, 4))
        view.pivot = (0, 0, 0)
        view.reset()
        self.assertEqual(view.pivot, (10, 4, 5))
        view.highlight([])
        self.assertEqual(view.pivot, view.center)

    def test_fit_highlight_after_generation(self):
        from preview.maze_preview import MazeView

        view = MazeView.__new__(MazeView)
        view.area = Mock()
        blocks = [(x, y, 0, 63, "stone") for x, y in ((0, 0), (3, 5), (19, 1), (500, 0))]
        for kinds, span in ((["library"], 4), (["library", "bedroom"], 20)):
            view.set_blocks(blocks, groups={"library": blocks[:2], "bedroom": blocks[2:3]})
            view.yaw = view.pitch = 0
            view.highlight(kinds)
            view.fit_highlight()
            scale = view.scale(600, 300)
            self.assertAlmostEqual(scale, 0.92 * min(600/span, 300/6))
            view.zoom /= 2
            self.assertAlmostEqual(view.scale(600, 300), scale/2)
        view.highlight(["missing"])
        view.reset()
        view.fit_highlight()
        self.assertAlmostEqual(view.scale(600, 300), 0.92 * 300 / view.diameter)

    def test_stair_markers_follow_floor_direction(self):
        h = maze.FLOOR_HEIGHT
        for dungeon in (False, True):
            y = -2 * h if dungeon else 0
            stairs = [dict(type=kind, face="east", origin=(10 * i, 0), y=y + i * h, dungeon=dungeon)
                      for i, kind in enumerate(maze.SPIRAL_STAIRCASE_TYPES)]
            lower, upper = ("stair_exit", "stair_entrance") if dungeon else ("stair_entrance", "stair_exit")
            self.assertEqual(maze._stair_markers(stairs), {
                y: {lower: (1, y + 0.5, 0.5)},
                y + h: {upper: (1, y + h + 0.5, 0.5), lower: (11, y + h + 0.5, 0.5)},
                y + 2*h: {upper: (12.5, y + 2*h + 0.5, -1)},
            })

    def test_stair_labels_show_destination_and_stair_number(self):
        from preview.maze_preview import MazeView

        for step in (maze.FLOOR_HEIGHT, -maze.FLOOR_HEIGHT):
            view = MazeView.__new__(MazeView)
            view.floors = {2*step: {}, 0: {}, step: {}}
            view.update_sections = view.recenter = view.redraw = Mock()
            view.set_floor(step)
            cr = Mock()
            cr.text_extents.return_value = (0, 0, 120, 14, 120, 0)
            view.draw_marker(cr, "stair_exit", 250, 150, 500, 300)
            cr.show_text.assert_called_with(maze.tr("Выход на 1-й этаж", "Exit to floor 1"))
            view.draw_marker(cr, "stair_entrance:2", 250, 150, 500, 300)
            cr.show_text.assert_called_with(maze.tr("Выход на 3-й этаж · №2", "Exit to floor 3 · #2"))

    def test_editor_stair_labels_follow_solution_toggle(self):
        from preview.maze_preview import MazeView

        view = MazeView.__new__(MazeView)
        view.area = Mock()
        view.area.get_allocated_width.return_value = 600
        view.area.get_allocated_height.return_value = 400
        view.draw_marker = Mock()
        view.set_blocks([(0, 0, 0, 31, "stone")], {"stair_exit": (0, 0.5, 0), "stair_exit:2": (1, 0.5, 0)})
        for enabled in (False, True, False):
            view.show_solution = enabled
            view.draw_labels(view.area, Mock())
            self.assertEqual([call.args[1] for call in view.draw_marker.call_args_list],
                             ["stair_exit:1", "stair_exit:2"] if enabled else [])
            view.draw_marker.reset_mock()

    def test_floor_preview_replaces_global_exit_with_stair(self):
        from preview.maze_preview import MazeView

        view = MazeView.__new__(MazeView)
        view.area = Mock()
        view.area.get_allocated_width.return_value = 600
        view.area.get_allocated_height.return_value = 400
        view.draw_marker = Mock()
        model = view.prepare_blocks([(0, 0, 0, 31, "stone"), (4, 7, 4, 31, "stone")])
        markers = {"entrance": (1, 0.5, 1), "exit": (3, 7.5, 3)}
        view.set_prepared(model, markers, floors={0: {}, 7: {}},
                          stair_markers={"0": {"stair_entrance": (2, 0.5, 2)}})
        view.draw_labels(view.area, Mock())
        view.draw_marker.assert_not_called()
        view.set_floor(0)
        view.draw_labels(view.area, Mock())
        view.draw_marker.assert_not_called()
        view.show_solution = True
        for floor in (None, 0, None):
            view.set_floor(floor)
            view.draw_labels(view.area, Mock())
        calls = view.draw_marker.call_args_list
        self.assertEqual([call.args[1] for call in calls],
                         ["entrance", "exit", "entrance", "stair_entrance", "entrance", "exit"])
        self.assertNotEqual(calls[1].args[2:4], calls[3].args[2:4])
        self.assertEqual(calls[1].args[2:4], calls[5].args[2:4])

    def test_floor_focus_survives_cut_and_limits_room_highlight(self):
        from preview.maze_preview import MazeView, surface_blocks

        cells = list(product(range(5), repeat=2))
        groups, inside = {}, {}
        blocks = surface_blocks([
            "fill ~ ~-9 ~ ~4 ~4 ~4 minecraft:stone_bricks",
            "fill ~1 ~ ~1 ~3 ~3 ~3 minecraft:air",
            "fill ~1 ~-7 ~1 ~3 ~-4 ~3 minecraft:air",
        ], "", [("bedroom", -2, 4, cells), ("bedroom", -9, -3, cells)],
            groups, inside=inside, floor_ys=[0, -7])
        floors = {int(y): MazeView.prepare_sections(layers)
                  for y, layers in json.loads(json.dumps(inside)).items()}
        view = MazeView.__new__(MazeView)
        view.area = Mock()
        view.set_prepared(view.prepare_blocks(blocks, groups), floors=floors)
        view.zoom = 2
        view.set_floor(-7)
        self.assertEqual(view.pivot, (2, -6, 2))
        self.assertEqual(view.zoom, 2)
        view.set_floor(None)
        self.assertEqual(view.pivot, view.center)
        view.set_floor(-7)
        self.assertEqual([alpha for _, _, alpha in view.render_layers()], [0.06, 1])
        self.assertTrue(view.focus)
        self.assertLess(max(b[1] for b in view.focus), -2)
        view.set_inside(True)
        view.set_lighting(True)
        view.highlight(["missing"])
        self.assertEqual(view.pivot, (2, -6, 2))
        view.highlight([])
        self.assertEqual(view.pivot, (2, -6, 2))
        view.highlight(["bedroom"])
        for yaw in (0, 3):
            view.yaw = yaw
            view.redraw()
            self.assertEqual(view.pivot, (2, -6, 2))
            self.assertEqual([alpha for _, _, alpha in view.render_layers()], [0.06, 0.06, 1])
            self.assertLess(max(b[1] for b in view.selected), -2)
            self.assertGreaterEqual(min(b[1] for b in view.blocks), -2)
        view.set_floor(0)
        self.assertEqual(view.pivot, (2, 1, 2))
        self.assertGreaterEqual(min(b[1] for b in view.selected), -2)
        view.set_floor(None)
        self.assertEqual(view.pivot, (2, -2.5, 2))
        self.assertEqual([alpha for _, _, alpha in view.render_layers()], [0.06, 1])
        self.assertLess(min(b[1] for b in view.selected), -2)
        view.set_inside(False)
        self.assertEqual([alpha for _, _, alpha in view.render_layers()], [0.06, 1])
        view.highlight([])
        self.assertEqual([alpha for _, _, alpha in view.render_layers()], [1])

    def test_inside_follows_camera_and_preserves_highlight(self):
        import json
        import math
        from preview.maze_preview import MazeView, surface_blocks

        cells = [(x, z) for x in range(5) for z in range(5)]
        groups, inside = {}, {}
        blocks = surface_blocks([
            "fill ~ ~-2 ~ ~4 ~4 ~4 minecraft:stone_bricks",
            "fill ~1 ~ ~1 ~3 ~3 ~3 minecraft:air",
            "setblock ~2 ~ ~3 minecraft:chest",
            "setblock ~ ~5 ~ minecraft:stone_brick_slab",
        ], "", [("bedroom", -2, 4, cells)], groups, inside=inside)
        view = MazeView.__new__(MazeView)
        view.area = Mock()
        sections = MazeView.prepare_sections(json.loads(json.dumps(inside)))
        view.set_prepared(view.prepare_blocks(blocks, groups), sections=sections)
        view.highlight(["bedroom"])
        original = view.blocks, view.selected
        view.set_inside(True)

        def positions(yaw, pitch):
            view.yaw, view.pitch = yaw, pitch
            view.redraw()
            self.assertEqual([b[:4] for b in view.blocks], [b[:4] for b in view.selected])
            return {b[:3]: b[3] for b in view.blocks}

        above = positions(0, math.pi/4)
        self.assertNotIn((2, 2, 4), above)
        self.assertIn((2, 2, 0), above)
        diagonal = positions(math.pi/4, math.pi/4)
        self.assertIn((4, 2, 0), diagonal)
        self.assertIn((0, 2, 4), diagonal)
        self.assertNotIn((4, 2, 4), diagonal)
        self.assertTrue(above[2, 0, 3] & 4)
        self.assertEqual(max(y for x, y, z in above), 3)
        self.assertIn((2, -1, 2), above)
        below = positions(math.pi, -math.pi/4)
        self.assertIn((2, 2, 4), below)
        self.assertNotIn((2, 2, 0), below)
        self.assertIn((2, 4, 2), below)
        self.assertEqual(min(round(y) for x, y, z in below), 0)
        overhead = positions(math.pi/4, math.pi/2)
        self.assertNotIn((4, 2, 2), overhead)
        self.assertNotIn((2, 2, 4), overhead)
        self.assertTrue(overhead[4, 1, 2] & 16)
        self.assertTrue(overhead[2, 1, 4] & 16)
        self.assertIn((2, 0, 3), overhead)
        self.assertEqual(positions(0, math.pi/4), above)
        view.set_inside(False)
        self.assertEqual((view.blocks, view.selected), original)

    def test_top_inside_slice_opens_door_and_preserves_threshold(self):
        from preview.floor_view import FloorView
        from preview.maze_preview import surface_blocks

        cells = list(product(range(5), repeat=2))
        commands = ["fill ~ ~-9 ~ ~4 ~-3 ~4 stone_bricks",
                    "fill ~1 ~-7 ~1 ~3 ~-4 ~3 air",
                    "fill ~2 ~-7 ~ ~2 ~-6 ~ air",
                    "fill ~1 ~-7 ~4 ~2 ~-6 ~4 air",
                    "setblock ~2 ~-7 ~2 chest",
                    "fill ~4 ~-6 ~2 ~4 ~-5 ~2 iron_bars"]
        inside = {}
        blocks = surface_blocks(commands, "", [("warehouse", -9, -3, cells)], inside=inside)
        view = FloorView.__new__(FloorView)
        view.area = Mock()
        view.room_buttons = {}
        passages = {"warehouse": [(0, (2, -6.5, 0), (0, -1), "entrance"),
                                  (0, (1.5, -6.5, 4), (0, 1), "exit")]}
        view.set_prepared(view.prepare_blocks(blocks), sections=view.prepare_sections(inside), passages=passages)
        view.set_floor(0)
        view.set_inside(True)
        view.highlight(["warehouse"])
        view.top_view()
        for lit in (False, True):
            view.set_lighting(lit)
            self.assertEqual(view.focus, view.selected)
            floor = view.floors[0][32]
            original = {b[:3]: b[4] for b in (floor.lit[0] if lit else floor.blocks)}
            colors = {b[:3]: b[4] for b in view.focus}
            for pos in ((2, -8, 0), (1, -8, 4), (2, -8, 4)):
                self.assertTrue(all(c > base for c, base in zip(colors[pos], original[pos])))
            self.assertEqual(colors[1, -8, 1], original[1, -8, 1])
            faces = {b[:3]: b[3] for b in view.focus}
            self.assertEqual([y for x, y, z in faces if (x, z) == (2, 0) and faces[x, y, z] & 16], [-8])
            self.assertTrue(faces[1, -6, 0] & 16)
            self.assertNotIn((1, -5, 0), faces)
            window = [y for x, y, z in faces if round(x) == 4 and round(z) == 2 and y > -6.5]
            self.assertTrue(window)
            self.assertLess(max(window), -5.5)
            self.assertIn((2, -7, 2), faces)
        view.pitch -= 0.1
        view.redraw()
        self.assertEqual(next(b[4] for b in view.focus if b[:3] == (2, -8, 0)), original[2, -8, 0])
        self.assertIn((2, -5, 0), [b[:3] for b in view.focus])
        view.top_view()
        view.set_inside(False)
        self.assertIn((2, -3, 0), [b[:3] for b in view.focus])

    def test_fixed_marker_corner_with_screen_space_arrow(self):
        import math
        from preview.maze_preview import MazeView, project_marker, room_boxes

        cells = list(product(range(-5, 6), repeat=2))
        boxes = list(room_boxes([("warehouse", -2, 4, cells)], [0]))
        view = MazeView.__new__(MazeView)
        view.pivot = 1, 3, 0
        for view.yaw, view.pitch in ((0, math.pi/2), (0.6, 0.35), (-0.4, -0.5), (2.9, 0.08)):
            project = view.plane_projection(800, 600, 22)
            mid, _ = project(0, 0, 0.5)
            px, py, angle = project_marker("trapdoor:2", 3, 0.5, -4, boxes, project)
            self.assertEqual((px, py), project(3.5, -4.5, 0.5))
            _, _, cx, cy, joint = view.marker_geometry("trapdoor:2", px, py, 800, 600, 55, 42,
                                                       angle, [], [])
            self.assertTrue(55 <= cx <= 745 and 18 <= cy <= 582)
            self.assertLess(cy, py)
            self.assertAlmostEqual(abs(joint-px), py-cy)
            self.assertGreater((joint-px)*(px-mid), 0)

    def test_left_chest_and_entrance_mirror_right_stair_label(self):
        import math
        from preview.maze_preview import MazeView, project_marker, room_boxes

        view = MazeView.__new__(MazeView)
        view.yaw, view.pitch = 0, math.pi/2
        view.pivot = 0, 0, 0
        project = view.plane_projection(600, 400, 10)
        cells = list(product(range(-5, 6), repeat=2))
        for role, kind, x, z, side in (("trapdoor", "warehouse", -4, -2, -1),
                                      ("entrance", "corridor_type1", -5, 0, -1),
                                      ("stair_entrance", "corridor_type4", 5, 0, 1)):
            with self.subTest(role=role):
                boxes = list(room_boxes([(kind, -2, 4, cells)], [0]))
                px, py, angle = project_marker(role, x, 0.5, z, boxes, project)
                self.assertEqual((px, py), project(x+side/2, z-0.5, 0.5))
                _, _, cx, cy, joint = view.marker_geometry(role, px, py, 600, 400, 55, 42,
                                                           angle, [], [])
                self.assertLess(cy, py)
                self.assertGreater(side*(cx-px), 0)
                self.assertAlmostEqual(side*(joint-px), py-cy)

    def test_marker_chooses_nearest_outer_edge_across_room_gaps(self):
        import math
        from preview.maze_preview import label_position

        # The central room alone would allow a label in any direction.
        # Three more rooms beyond the gaps leave only one short diagonal.
        directions = list(product((-1, 1), repeat=2))
        for dx, dy in directions:
            with self.subTest(direction=(dx, dy)):
                rooms = [((1, 0, 370, 430), (0, 1, 270, 330))]
                for sx, sy in directions:
                    if (sx, sy) != (dx, dy):
                        u, v = 400+160*sx, 300+160*sy
                        rooms.append(((1, 0, u-30, u+30), (0, 1, v-30, v+30)))
                cx, cy, joint = label_position(400, 300, 800, 600, 40, 24, -math.pi/4, [], rooms)
                self.assertAlmostEqual(dx*(joint-400), dy*(cy-300))
                self.assertGreater(dy*(cy-300), 46)
                self.assertLess(dy*(cy-300), 100)

    def test_marker_prefers_unobstructed_side_when_edges_are_equally_close(self):
        import math
        from preview.maze_preview import label_position

        rooms = [((1, 0, 100, 500), (0, 1, 100, 300))]
        cx, cy, joint = label_position(300, 240, 600, 400, 40, 24, -math.pi/4, [(380, 320, 60)], rooms)
        self.assertLess(joint, 300)
        self.assertGreater(cy, 300+16)
        self.assertAlmostEqual(300-joint, cy-240)

    def test_marker_tries_another_diagonal_if_nearest_edge_is_off_screen(self):
        import math
        from preview.maze_preview import label_position

        rooms = [((1, 0, 100, 500), (0, 1, 10, 170))]
        cx, cy, joint = label_position(300, 60, 600, 400, 40, 24, -math.pi/4, [], rooms)
        self.assertGreater(cy, 170+16)
        self.assertAlmostEqual(abs(joint-300), cy-60)

    def test_marker_shared_border(self):
        import cairo
        import math
        from preview.maze_preview import MazeView

        view = MazeView.__new__(MazeView)
        surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 500, 300)
        cr = cairo.Context(surface)
        x, y, _ = view.draw_marker(cr, "entrance", 250, 220, 500, 300, angle=-math.pi/2)
        # The former white separator would cut across the green shaft at
        # the bottom of the label. Compare both sides and the join itself.
        pixels = surface.get_data()
        def pixel(row):
            offset = row*surface.get_stride() + round(x)*4
            return bytes(pixels[offset:offset+4])
        shaft = pixel(round(y)+18)
        self.assertNotEqual(shaft, bytes(4))
        for row in range(round(y)+10, round(y)+17):
            self.assertEqual(pixel(row), shaft)

    def test_marker_near_edge_can_join_the_end_of_the_label(self):
        import math
        from preview.floor_view import FloorView

        view = FloorView.__new__(FloorView)
        view.marker_hits = {}
        view.dragging = None
        view.marker_keys = {"entrance": (0, "entrance")}
        x, y, cx, cy, joint = view.marker_geometry("entrance", 465, 200, 500, 300, 75, 59, -math.pi/2, [], [])
        self.assertLessEqual(cx + 75, 500)
        self.assertAlmostEqual(joint, x)
        self.assertEqual(view.marker_at(joint, (y+cy)/2), (0, "entrance"))
        self.assertEqual(view.marker_at(cx, cy), (0, "entrance"))

    def test_marker_labels_avoid_rooms_on_the_selected_floor(self):
        import math
        from preview.maze_preview import MazeView, room_boxes

        view = MazeView.__new__(MazeView)
        view.area = Mock()
        view.area.get_allocated_width.return_value = 600
        view.area.get_allocated_height.return_value = 400
        view.scale = lambda *_: 20
        cells = list(product(range(-5, 6), repeat=2))
        regions = [("warehouse", -2, 4, cells),
                   ("library", 5, 11, list(product(range(-16, 17), range(-12, 13))))]
        model = view.prepare_blocks([(0, 0, 0, 31, "stone")])
        view.set_prepared(model, {"entrance": (0, 0.5, 5)}, floors={0: {}, 7: {}},
                          room_boxes=list(room_boxes(regions, [0, 7])), solution_chests=[(0, 0, -4)])
        view.show_solution = True
        view.floor_y = 0
        view.pitch = math.pi/2
        cr = Mock()
        cr.text_extents.return_value = (0, 0, 90, 14, 90, 0)
        for view.yaw in (0, math.pi/2):
            labels = []
            def record(*args):
                labels.append(MazeView.draw_marker(view, *args))
                return labels[-1]
            view.draw_marker = record
            view.draw_labels(view.area, cr)
            self.assertEqual(len(labels), 2)
            for x, y, margin in labels:
                self.assertTrue(margin <= x <= 600-margin and 18 <= y <= 382)
                self.assertTrue(abs(x-300) >= 110+margin or abs(y-200) >= 110+18)
                self.assertLess(math.hypot(x-300, y-200), 200)

    def test_interior_entities_and_highlights(self):
        from preview.interior import BOX, PAINTING_SIZES
        from preview.maze_preview import ABOVE_PLAN, MazeView, surface_blocks

        for variant, width, height in maze.BIG_PAINTINGS:
            self.assertEqual(PAINTING_SIZES[variant], (width, height))
        commands = maze.chair_commands("east", (-5, -5), 2, 1, "west", "red", None)
        commands += [
            'execute align xyz positioned ~-1.5 ~ ~-2.5 run summon minecraft:armor_stand ~ ~ ~ '
            + maze.armor_stand_nbt(maze.ARMOR_SETS[0], 15),
            'execute align xyz positioned ~-2.5 ~2.5 ~-4.96875 run summon minecraft:painting '
            '~ ~ ~ {facing:0b,variant:"minecraft:match"}',
            'execute align xyz positioned ~-3.5 ~1.03125 ~-3.5 run summon minecraft:item_frame '
            '~ ~ ~ {Facing:1b,Item:{id:"minecraft:bread",count:1}}',
            'execute align xyz positioned ~-2 ~ ~-2 run summon minecraft:block_display ~ ~ ~ '
            '{block_state:{id:"minecraft:waxed_copper_block"}}',
            'execute align xyz positioned ~-2 ~ ~-2 run summon minecraft:marker ~ ~ ~ {}',
        ]
        commands = ["execute positioned ~ ~7 ~ run " + c for c in commands]
        cells = list(product(range(-6, 0), repeat=2))
        groups, inside = {}, {}
        blocks = surface_blocks(commands, "", [("living_room", 5, 12, cells)], groups, inside=inside)
        positions = {m: (x, y, z) for x, y, z, _, m in blocks}
        self.assertEqual(positions["cushion"], positions[maze.CHAIR_STAIRS])
        self.assertEqual(positions["armor_stand"], (-2, 7, -3))
        self.assertEqual(positions["painting"], (-3, 9, -5))
        self.assertEqual(positions["item_frame"], (-4, 8, -4))
        self.assertEqual(positions["block_display"], (-2, 7, -2))
        self.assertNotIn("marker", positions)
        model, highlights, *_ = MazeView.prepare_blocks(*json.loads(json.dumps([blocks, groups])))
        self.assertCountEqual(model, highlights["living_room"])
        sections = MazeView.prepare_sections(json.loads(json.dumps(inside)))
        self.assertCountEqual([b for b in model if b[3] & BOX],
                              [b for section in sections.values() for b in section.blocks if b[3] & BOX])
        painting = [block for block in blocks if block[-1] == "painting"]
        self.assertCountEqual(sections[8 | ABOVE_PLAN].blocks, MazeView.prepare_blocks(painting)[0])

    def test_painting_miniatures(self):
        from preview.interior import entity_parts
        from preview import resources

        def painting(name):
            return list(entity_parts("painting", f'variant:"minecraft:{name}"', "south"))

        with patch.object(resources, "runs", return_value=()):
            fallback = painting("match")
            self.assertEqual(len(fallback), 4)
            self.assertTrue(all(p[-1] == (220, 220, 220) for p in fallback))
        if not resources.pixels("painting/kebab"):
            return
        sizes = [*maze.BIG_PAINTINGS, ("match", 2, 2)]
        sizes.extend((name, 1, h) for h, names in maze.PAINTING_VARIANTS_BY_HEIGHT.items() for name in names)
        for name, w, h in sizes:
            with self.subTest(name=name):
                parts = painting(name)
                self.assertGreater(len({p[-1] for p in parts}), 1)
                self.assertEqual(len({p[1] for p in parts}), 4*h)
                self.assertEqual(sum(1+((p[3] >> 6) & 31) for p in parts), 16*w*4*h)

    def test_wall_decor_follows_support_and_table_frame_stays(self):
        from preview.maze_preview import ABOVE_PLAN, surface_blocks

        commands = [
            'execute align xyz positioned ~1.03125 ~2.5 ~2.5 run summon minecraft:item_frame '
            '~ ~ ~ {Facing:5b,Item:{id:"minecraft:clock",count:1}}',
            'execute align xyz positioned ~2.5 ~1.03125 ~2.5 run summon minecraft:item_frame '
            '~ ~ ~ {Facing:1b,Item:{id:"minecraft:bread",count:1}}',
            'setblock ~1 ~ ~1 minecraft:oak_shelf[facing=east]',
            'setblock ~1 ~1 ~1 minecraft:red_wall_banner[facing=east]',
            'setblock ~3 ~1 ~2 minecraft:wall_torch[facing=west]',
            'setblock ~3 ~2 ~2 minecraft:wall_torch[facing=west]',
            'setblock ~3 ~2 ~2 minecraft:stone',
        ]
        inside = {}
        region = ("bedroom", -2, 4, list(product(range(5), repeat=2)))
        surface_blocks(commands, "", [region], inside=inside)
        names = {mask: sorted(b[-1] for b in layer["bedroom"]) for mask, layer in inside.items()}
        self.assertEqual(names, {0: ["item_frame"], ABOVE_PLAN: ["stone"], 1: ["wall_torch"],
                                 2: ["oak_shelf", "red_wall_banner"], ABOVE_PLAN | 2: ["item_frame"]})
        frame = next(b[3] for b in inside[ABOVE_PLAN | 2]["bedroom"] if b[-1] == "item_frame")
        self.assertGreater(len({p[-1] for p in frame}), 5)

    def test_inside_barracks_hides_ceiling_stairs(self):
        from preview.maze_preview import ABOVE_PLAN, surface_blocks

        inside = {}
        room = maze._room_geometry("barracks", "east", (0, 0), 13, 8)
        layout = maze.roll_barracks_layout(random.Random(3), 13)
        commands = maze.barracks_structure_commands("east", (0, 0), layout)
        surface_blocks(commands, "", [("barracks", -2, 5, room["footprint"])], inside=inside)
        self.assertEqual(sum(b[-1] == "stone_brick_stairs" for b in inside[16]["barracks"]),
                         2 * 13 + 2 * 6)
        self.assertIn("iron_chain", {b[-1] for b in inside[ABOVE_PLAN]["barracks"]})

    def test_inside_pantry_hides_ice_and_snow_ceiling(self):
        from preview.maze_preview import ABOVE_PLAN, surface_blocks

        inside = {}
        pantry = maze._room_geometry("pantry", "east", (0, 0))
        commands = maze.pantry_structure_commands("east", (0, 0), maze.roll_pantry_layout(random.Random(3)))
        surface_blocks(commands, "", [("pantry", -2, 4, pantry["footprint"])], inside=inside)
        def materials(mask):
            return {b[-1] for key, layer in inside.items() if key & ~ABOVE_PLAN == mask for b in layer["pantry"]}

        self.assertTrue({"stone_bricks", "snow_block"} <= materials(16))
        self.assertIn("snow_block", materials(32))
        self.assertTrue({"barrel", "chest", "soul_lantern"} <= materials(0))
        for mask in (1, 2, 4, 8):
            self.assertTrue({"stone_bricks", "packed_ice"} <= materials(mask))

    def test_fence_connections_and_highlight(self):
        from preview.maze_preview import BOX, MazeView, block_texture, block_color, surface_blocks

        commands = [
            "setblock ~-1 ~ ~ minecraft:stone_bricks",
            "setblock ~ ~ ~ minecraft:spruce_fence",
            "setblock ~1 ~ ~ minecraft:oak_fence",
            "setblock ~ ~ ~1 minecraft:short_grass",
            "setblock ~ ~ ~-1 minecraft:stone",
            "setblock ~ ~ ~-1 minecraft:air",
            "setblock ~3 ~ ~ minecraft:oak_fence",
            "setblock ~3 ~1 ~ minecraft:oak_leaves",
        ]
        groups, inside = {}, {}
        cells = list(product(range(-1, 5), range(-1, 2)))
        blocks = surface_blocks(commands, "", [("bridge_type1", -2, 4, cells)], groups, inside=inside)
        fences = {x: parts for x, _, _, parts, m in blocks if m.endswith("_fence")}
        self.assertEqual({x: len(parts) for x, parts in fences.items()}, {0: 5, 1: 3, 3: 1})
        self.assertEqual({p[0] for p in fences[0]}, {-5/16, 0, 5/16})
        self.assertEqual(block_color("spruce_fence"), block_color("spruce_planks"))
        model, highlights, *_ = MazeView.prepare_blocks(*json.loads(json.dumps([blocks, groups])))
        fence_tiles = [block_texture("spruce_planks")]*5 + [block_texture("oak_planks")]*4
        self.assertCountEqual([b[-1] for b in model if b[3] & BOX], fence_tiles)
        self.assertCountEqual([b[:4] for b in model], [b[:4] for b in highlights["bridge_type1"]])
        sections = MazeView.prepare_sections(json.loads(json.dumps(inside)))
        self.assertCountEqual([b[-1] for section in sections.values() for b in section.blocks
                               if b[3] & BOX], fence_tiles)

    def test_stone_railing_posts_at_ends_and_turns(self):
        from preview.maze_preview import surface_blocks

        blocks = surface_blocks([
            "fill ~ ~ ~ ~2 ~ ~ minecraft:stone_brick_wall",
            "fill ~2 ~ ~1 ~2 ~ ~2 minecraft:cobblestone_wall",
        ], "")
        parts = {(x, z): model for x, _, z, model, _ in blocks}
        self.assertEqual([len(parts[p]) for p in ((0, 0), (1, 0), (2, 0), (2, 1), (2, 2))],
                         [2, 1, 3, 1, 2])
        self.assertEqual({(p[0], p[2]) for p in parts[2, 0]}, {(0, 0), (-6/16, 0), (0, 6/16)})
        self.assertEqual(parts[1, 0][0][1], -1/16)
        self.assertNotEqual(parts[1, 0][0][3], parts[2, 1][0][3])

    def test_bars_doors_and_beacon_have_open_geometry(self):
        from preview.maze_preview import surface_blocks, MazeView
        from preview.interior import BOX

        for face in maze.DIR_ORDER:
            blocks = surface_blocks(maze.bedroom_structure_commands(face), "")
            bars = [b for b in blocks if b[-1] == "iron_bars"]
            self.assertEqual(len(bars), 2)
            model, *_ = MazeView.prepare_blocks(bars)
            axis = 0 if face in ("east", "west") else 2
            self.assertEqual(len({b[axis] for b in model}), 1)
            self.assertGreater(len({b[2-axis] for b in model}), 2)
        for material in ("iron_door", "oak_door", "beacon"):
            blocks = surface_blocks([f"setblock ~ ~ ~ minecraft:{material}[half=upper,facing=south]"
                                     if material != "beacon" else "setblock ~ ~ ~ minecraft:beacon"], "")
            model, *_ = MazeView.prepare_blocks(blocks)
            self.assertTrue(all(b[3] & BOX for b in model))
            self.assertGreater(len({b[4] for b in model}), 1)
            self.assertGreater(len(model), 5)

    def test_interior_models_respect_replacement_and_keep(self):
        from preview.maze_preview import MazeView, surface_blocks
        from preview.interior import BOX

        blocks = surface_blocks([
            "setblock ~ ~ ~ minecraft:flower_pot",
            "setblock ~ ~ ~ minecraft:stone",
            "setblock ~1 ~ ~ minecraft:red_candle[candles=3,lit=true]",
            "setblock ~1 ~ ~ minecraft:stone keep",
        ], "")
        model, *_ = MazeView.prepare_blocks(blocks)
        self.assertEqual(sum(bool(b[3] & BOX) for b in model), 6)
        self.assertEqual(len(model), 7)
        self.assertTrue(next(b[3] for b in model if b[0] == 0) & 1)

    def test_preview_lawn_and_plants(self):
        from preview.maze_preview import FLOWERS, MazeView, SPRITES, surface_blocks

        commands = ["fill ~ ~-1 ~ ~5 ~-1 ~ minecraft:grass_block",
                    "setblock ~ ~ ~ minecraft:short_grass",
                    "setblock ~1 ~ ~ minecraft:tall_grass[half=lower]",
                    "setblock ~1 ~1 ~ minecraft:tall_grass[half=upper]"]
        for x, flower in enumerate(("poppy", "dandelion", "cornflower", "oxeye_daisy"), 2):
            commands.append(f"setblock ~{x} ~ ~ minecraft:{flower}")
        groups = {}
        regions = [("courtyard_type1", -1, 1, [(x, 0) for x in range(6)])]
        blocks = surface_blocks(commands, "", regions, groups)
        self.assertEqual(sum(y == -1 and bool(mask & 16) for _, y, _, mask, _ in blocks), 6)
        model, highlights, _, _ = MazeView.prepare_blocks(blocks, groups)
        self.assertCountEqual(model, highlights["courtyard_type1"])
        plants = [block for block in model if block[-1] in SPRITES]
        self.assertEqual(len({block[-1] for block in plants}), 7)
        for _, _, _, _, _, tile in plants:
            self.assertEqual(set(SPRITES[tile][3::4]), {0, 255})
        for column, color in enumerate(FLOWERS.values(), 2):
            tile, = [tile for x, _, _, _, _, tile in plants if round(x) == column]
            self.assertIn(bytes((*color, 255)), SPRITES[tile])
        lower, upper = sorted((y, x, z) for x, y, z, *_ in plants if round(x) == 1)
        self.assertEqual(lower[1:], upper[1:])

    def test_room_zoom_and_pan_reset(self):
        from preview.maze_preview import MazeView, largest_room_diameter

        view = MazeView.__new__(MazeView)
        view.area = Mock()
        view.double_click = "double"
        regions = [("library", 0, 3, [(0, 0), (2, 11)]), ("bedroom", 1, 3, [(20, 20)])]
        diameter = largest_room_diameter(regions)
        self.assertEqual(diameter, 13)
        model = view.prepare_blocks([(0, 0, 0, 31, "stone"), (500, 0, 0, 31, "stone")])
        view.set_prepared(model, room_diameter=diameter)
        view.area.get_allocated_width.return_value = 500
        view.area.get_allocated_height.return_value = 300
        view.zoom = view.max_zoom / 1.15**6
        self.assertAlmostEqual(view.scale(500, 300) * diameter, 300 * 0.92)
        view.markers = {"exit": view.center}
        view.show_solution = True
        view.draw_marker = Mock()
        view.press(view.area, Mock(button=1, x=25, y=50))
        view.drag(view.area, Mock(x=10, y=80))
        view.draw_labels(view.area, Mock())
        u, v = view.draw_marker.call_args.args[2:4]
        self.assertAlmostEqual(u, 235)
        self.assertAlmostEqual(v, 180)
        self.assertEqual((view.yaw, view.pitch), view.default_angles)
        view.release(view.area, Mock(button=1))
        view.press(view.area, Mock(button=1, type="double"))
        self.assertEqual(view.pivot, view.center)
        self.assertEqual(view.zoom, 1)

    def test_axes_follow_rotation_center(self):
        from preview.maze_preview import MazeView

        view = MazeView.__new__(MazeView)
        view.area = Mock()
        view.area.get_allocated_width.return_value = 800
        view.area.get_allocated_height.return_value = 600
        view.set_blocks([(0, 0, 0, 31, "stone")])
        view.double_click = "double"
        view.yaw, view.pitch = 0.5, 0.7
        view.press(view.area, Mock(button=1, x=400, y=300))
        view.drag(view.area, Mock(x=424, y=288))
        view.release(view.area, Mock(button=1))
        self.assertNotEqual(view.pivot, view.center)
        view.markers = {"exit": view.pivot}
        view.show_solution = True
        view.draw_marker = Mock()
        view.press(view.area, Mock(button=3, x=400, y=250))
        view.drag(view.area, Mock(x=510, y=290))
        view.zoom = 2
        cr = Mock()
        view.draw_labels(view.area, cr)
        cr.translate.assert_called_once_with(400, 300)
        self.assertEqual(view.draw_marker.call_args.args[2:4], (400, 300))
        self.assertEqual(cr.line_to.call_count, 3)

    def test_red_brick_materials(self):
        from preview.maze_preview import BRICK_COLOR, BRICK_TEXELS, block_color, block_texture

        self.assertGreater(BRICK_COLOR[0], BRICK_COLOR[1] + 50)
        self.assertGreater(len({green-red for red, green, _ in BRICK_TEXELS}), 1)
        for material in ("bricks", "brick_stairs", "brick_slab", "brick_wall"):
            self.assertEqual(block_texture(material), block_texture("bricks"))
            self.assertNotEqual(block_texture(material), block_texture("stone_bricks"))
            red, green, blue = block_color(material)
            self.assertGreater(red, max(green, blue))

    def test_building_palette_at_both_zoom_levels(self):
        from preview.maze_preview import PLANK_COLORS, TEXTURES, block_color, block_texture

        self.assertTrue(set(maze.WOOD_TYPES) - {"default"} <= PLANK_COLORS.keys())
        for material, expected in (("stone_bricks", (122, 122, 122)),
                                   ("oak_planks", (162, 131, 79)),
                                   ("birch_planks", (192, 175, 121)),
                                   ("dark_oak_stairs", (67, 43, 20))):
            self.assertEqual(block_color(material), expected)
            tile = TEXTURES[block_texture(material)]
            self.assertAlmostEqual(sum(tile) / len(tile), 128, delta=0.5)

    def test_leaf_cutouts_and_hidden_faces(self):
        from preview.maze_preview import MazeView, TEXTURES, block_texture, surface_blocks

        gaps = {"oak": 84, "birch": 112, "spruce": 96, "jungle": 78, "acacia": 108, "dark_oak": 77}
        for wood in maze.LEAF_TYPES:
            self.assertEqual(TEXTURES[block_texture(wood + "_leaves")].count(0), gaps[wood])
        self.assertNotIn(0, TEXTURES[block_texture("moss_block")])

        groups = {}
        blocks = surface_blocks(["fill ~-1 ~-1 ~-1 ~1 ~1 ~1 minecraft:stone",
                                 "fill ~ ~1 ~ ~ ~2 ~ minecraft:oak_leaves[persistent=true]"],
                                "", [("courtyard_type1", 0, 2, [(0, 0)])], groups)
        self.assertIn((0, 0, 0, 16, "stone"), blocks)
        model, highlights, *_ = MazeView.prepare_blocks(blocks, groups)
        for layer in (model, highlights["courtyard_type1"]):
            self.assertEqual(sum(block[-1] == block_texture("oak_leaves") for block in layer), 2)

    def test_lichen_on_wall(self):
        from preview import resources
        from preview.interior import EMISSIVE
        from preview.maze_preview import CUTOUTS, MazeView, TEXELS, block_texture, surface_blocks

        pixels = resources.pixels("block/glow_lichen")
        tile = block_texture("glow_lichen")
        self.assertIn(tile, CUTOUTS)
        if pixels:
            self.assertEqual(TEXELS[tile], resources.normalized(pixels)[1])
        for side, front in (("north", 4), ("south", 8), ("east", 2), ("west", 1)):
            groups = {}
            blocks = surface_blocks([f"setblock ~ ~ ~ minecraft:glow_lichen[{side}=true]"],
                                    "", [(maze.MINOTAUR_YARD, 0, 0, [(0, 0)])], groups)
            model, selected, *_ = MazeView.prepare_blocks(blocks, groups)
            self.assertEqual(selected[maze.MINOTAUR_YARD], model)
            part, = model
            self.assertEqual(part[-1], tile)
            self.assertEqual(part[3] & 63, front)
            self.assertTrue(part[3] & EMISSIVE)

    def test_lichen_without_game_resources(self):
        from preview import resources
        from preview.maze_preview import game_tiles

        with patch.object(resources, "pixels", return_value=()):
            _, tiles, _, texels = game_tiles()
        tile = texels[tiles["glow_lichen"]]
        self.assertEqual(len(tile), 256)
        self.assertIn((0, 0, 0), tile)
        self.assertGreater(len(set(tile)), 3)
        self.assertEqual(tile[:16], tile[-16:])
        self.assertEqual(tile[::16], tile[15::16])

    def test_cairo_lichen_only_inside_at_low_zoom(self):
        try:
            import cairo
        except ImportError:
            self.skipTest("Cairo unavailable")
        from preview.interior import block_parts
        from preview.maze_preview import MazeView

        parts = list(block_parts("glow_lichen", "[north=true]"))
        view = MazeView.__new__(MazeView)
        view.area = Mock()
        view.area.get_allocated_width.return_value = view.area.get_allocated_height.return_value = 32
        sections = view.prepare_sections({0: {"yard": [(0, 0, 0, parts, 0, "glow_lichen")]}})
        view.set_prepared(view.prepare_blocks([(0, 0, -1, 4, "stone")]), sections=sections)
        view.yaw = view.pitch = 0
        view.set_inside(True)
        view.scale = lambda w, h: 8
        view.draw_labels = Mock()
        surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 32, 32)
        view.draw(view.area, cairo.Context(surface))
        pixels = surface.get_data().cast("I")
        center = {bool(pixels[y*32+x]) for y in range(12, 20) for x in range(12, 20)}
        self.assertEqual(center, {True, False})

    def test_decorated_pot_shape_and_textures(self):
        from preview.maze_preview import MazeView, TEXELS, block_texture, surface_blocks

        blocks = surface_blocks(['setblock ~ ~ ~ minecraft:decorated_pot{item:{id:"minecraft:gold_ingot"}}'], "")
        model, *_ = MazeView.prepare_blocks(json.loads(json.dumps(blocks)))
        def dimensions(part):
            return tuple(1 + ((part[3] >> shift) & 31) for shift in (6, 11, 16))

        body, shoulder, neck, rim = model
        self.assertEqual(dimensions(body), (14, 16, 14))
        self.assertEqual((body[3] & 63, shoulder[3] & 63), (15, 48))
        self.assertEqual(dimensions(neck), (6, 1, 6))
        self.assertEqual(dimensions(rim), (8, 3, 8))
        self.assertEqual((neck[1]*16+8, rim[1]*16+8), (16.5, 18.5))
        self.assertEqual(body[-1], block_texture("decorated_pot"))
        self.assertEqual(len({part[-1] for part in model}), 3)
        for *_, tile in model:
            self.assertGreater(len(set(TEXELS[tile])), 1)

    def test_decorated_pot_entity_uvs(self):
        from preview import resources
        from preview.maze_preview import _pot_tiles

        def pixels(name, width=16, height=16):
            channel = 1 if name.endswith("_side") else 2
            return tuple((x, y, channel) for y in range(height) for x in range(width))

        with patch.object(resources, "pixels", side_effect=pixels):
            tiles = _pot_tiles()
        self.assertEqual(tiles["decorated_pot"][1], (1, 0, 1))
        self.assertEqual(tiles["decorated_pot_base"][16+1], (0, 5, 2))
        self.assertEqual(tiles["decorated_pot_base"][14*16+14], (13, 18, 2))
        self.assertEqual(tiles["decorated_pot_neck"][5], (6, 20, 2))
        self.assertEqual(tiles["decorated_pot_neck"][16+4], (8, 21, 2))
        self.assertEqual(tiles["decorated_pot_neck"][11*16+4], (8, 31, 2))

    def test_cairo_leaf_transparency(self):
        try:
            import cairo
        except ImportError:
            self.skipTest("Cairo unavailable")
        from preview.maze_preview import block_texture, cairo_tile

        for detail in (0, 1):
            tile = cairo_tile(block_texture("oak_leaves"), (0.3, 0.4, 0.2), 1, detail)
            surface = tile.get_surface()
            pixels = surface.get_data().cast("I")
            self.assertEqual(sum(pixel == 0 for pixel in pixels), 84)

    def test_turf_has_low_contrast(self):
        from preview.maze_preview import MazeView, TEXTURES, block_texture

        turf = TEXTURES[block_texture("grass_block")]
        self.assertNotEqual(turf, TEXTURES[block_texture("oak_leaves")])
        self.assertLessEqual(max(turf) - min(turf), 8)
        model, *_ = MazeView.prepare_blocks([(x, 0, 0, 16, "grass_block") for x in range(13)])
        greens = [block[4][1] for block in model]
        self.assertLess(max(greens) / min(greens), 1.03)

    def test_preview_textures_follow_material_and_screen_scale(self):
        from preview.maze_preview import MazeView, TEXTURES, texture_detail

        materials = ["stone_bricks", "oak_planks", "stone", "oak_log", "oak_leaves"]
        blocks = [(x, 0, 0, 31, name) for x, name in enumerate(materials)]
        model, highlights, _, _ = MazeView.prepare_blocks(blocks, {"library": blocks[:1]})
        tiles = {TEXTURES[block[-1]] for block in model}
        self.assertEqual(len(tiles), len(materials))
        for tile in tiles:
            self.assertEqual(len(tile), 16 * 16)
            self.assertLess(min(tile), max(tile))
        self.assertEqual(highlights["library"], model[:1])
        self.assertEqual(texture_detail(5), 0)
        self.assertTrue(0 < texture_detail(16) < 1)
        self.assertEqual(texture_detail(32), 1)

    def test_cairo_zoom_reveals_brick_pattern(self):
        try:
            import cairo
        except ImportError:
            self.skipTest("Cairo unavailable")
        from preview.maze_preview import MazeView

        view = MazeView.__new__(MazeView)
        view.area = Mock()
        view.area.get_allocated_width.return_value = 128
        view.area.get_allocated_height.return_value = 128
        view.set_blocks([(0, 0, 0, 31, "stone_bricks")])
        view.draw_labels = Mock()  # Measure the block underneath the axes.
        view.diameter = 15
        view.yaw, view.pitch = 0, 0.04

        def center_colors(zoom):
            view.zoom = zoom
            surface = cairo.ImageSurface(cairo.FORMAT_RGB24, 128, 128)
            view.draw(view.area, cairo.Context(surface))
            surface.flush()
            pixels = surface.get_data().cast("I")
            return {pixels[y*128+x] for y in range(62, 66) for x in range(62, 66)}

        self.assertEqual(len(center_colors(1)), 1)
        self.assertGreater(len(center_colors(5)), 1)

    def test_roof_exit_marker_at_lower_door(self):
        stairs = maze._room_geometry("staircase_type3", "east", (0, 0))
        stairs.update(y=7, rise=-2)
        for enabled in (False, True):
            stairs["roof_exit"] = enabled
            stats = {}
            variants = {face: [stairs] for face in maze.DIR_ORDER}
            maze._maze_commands(42, "east", 0, stats, built=(0, variants))
            expected = {"roof_exit": (6, 5.5, 0)} if enabled else {}
            self.assertEqual(stats["maze"]["markers"], expected)

    def test_roof_exit_label_near_edge(self):
        from preview.maze_preview import MazeView

        cr = Mock()
        cr.text_extents.return_value = (0, 0, 120, 14, 120, 0)
        view = MazeView.__new__(MazeView)
        x, y, margin = view.draw_marker(cr, "roof_exit", 5, 5, 400, 300, [(60, 62, 40)])
        cr.show_text.assert_called_once_with("Выход на крышу")
        self.assertGreaterEqual(x, margin)
        self.assertGreaterEqual(abs(y - 62), 32)

    def test_gl_context_failure_requests_software_preview(self):
        from preview.maze_preview import MazeView

        view = MazeView.__new__(MazeView)
        view.gl_area = Mock()
        view.fallback = Mock()
        error = RuntimeError("no GL context")
        view.gl_area.get_error.return_value = error
        view.init_gl(view.gl_area)
        view.fallback.assert_called_once_with(error)
        self.assertIsNone(view.renderer)

    def test_gl_drag_redraws_geometry_and_labels(self):
        from preview.maze_preview import MazeView

        view = MazeView.__new__(MazeView)
        view.gl_area, view.labels = Mock(), Mock()
        view.origin = (3, 10, 10, 0, 0.6, 1)
        view.drag(view.gl_area, Mock(x=20, y=15))
        view.gl_area.queue_render.assert_called_once_with()
        view.labels.queue_draw.assert_called_once_with()

    def test_slab_layers_and_replacement(self):
        from preview.maze_preview import MazeView, surface_blocks

        blocks = surface_blocks([
            "fill ~ ~ ~ ~4 ~ ~ minecraft:stone_brick_slab[type=top]",
            "setblock ~1 ~ ~ minecraft:oak_slab",
            "setblock ~2 ~ ~ minecraft:oak_slab[type=double]",
            "setblock ~3 ~ ~ minecraft:stone",
            "setblock ~4 ~ ~ minecraft:air",
            "setblock ~ ~ ~ minecraft:stone keep",
        ], "")
        model, *_ = MazeView.prepare_blocks(blocks)
        self.assertCountEqual([(round(x), y) for x, y, *_ in model],
                              [(0, 0.25)]*4 + [(1, -0.25)]*4 + [(2, 0), (3, 0)])
        self.assertTrue(next(mask for x, _, _, mask, _ in blocks if x == 2) & 2)

    def test_stair_orientation_and_highlight(self):
        import json
        from preview.maze_preview import MazeView, surface_blocks

        for facing, fx, fz in (("north", 0, -1), ("south", 0, 1),
                               ("east", 1, 0), ("west", -1, 0)):
            for half in ("bottom", "top"):
                for shape, count in (("straight", 2), ("inner_right", 3), ("outer_left", 1)):
                    state = f"half={half},shape={shape},facing={facing}"
                    groups = {}
                    blocks = surface_blocks([f"setblock ~ ~ ~ minecraft:oak_stairs[{state}]"],
                                            "", [("library", 0, 0, [(0, 0)])], groups)
                    model, highlights, *_ = MazeView.prepare_blocks(*json.loads(json.dumps([blocks, groups])))
                    self.assertEqual([p[:4] for p in model], [p[:4] for p in highlights["library"]])
                    layer = 0.25 if half == "bottom" else -0.25
                    raised = [(x, z) for x, y, z, *_ in model if y == layer]
                    self.assertEqual(len(model), 4 + count)
                    self.assertEqual(len(raised), count)
                    self.assertEqual(sum(x*fx + z*fz > 0 for x, z in raised), min(2, count))
                    if shape == "outer_left":
                        self.assertEqual(raised, [((fx+fz)/4, (fz-fx)/4)])

    def test_vertical_rotation_and_underside(self):
        import math
        from preview.maze_preview import MazeView, surface_blocks

        blocks = surface_blocks(["fill ~ ~ ~ ~2 ~1 ~2 minecraft:stone_bricks"], "")
        masks = {(x, y, z): mask for x, y, z, mask, _ in blocks}
        self.assertEqual(masks[1, 0, 1], 32)
        self.assertEqual(masks[1, 1, 1], 16)
        view = MazeView.__new__(MazeView)
        view.area = Mock()
        view.area.get_allocated_width.return_value = 500
        view.area.get_allocated_height.return_value = 500
        view.set_blocks(blocks)
        view.press(view.area, Mock(button=3, x=250, y=250))
        for y, pitch in ((-100, -math.pi/2), (600, math.pi/2)):
            view.drag(view.area, Mock(x=250, y=y))
            self.assertAlmostEqual(view.pitch, pitch)
            cr = Mock()
            view.draw(view.area, cr)
            self.assertEqual(cr.fill_preserve.call_count, 9)

    def test_drag_moves_grabbed_edge_with_pointer(self):
        import math
        from preview.maze_preview import MazeView

        view = MazeView.__new__(MazeView)
        area = Mock()
        area.get_allocated_height.return_value = 600
        for start_y, z in [(250, -10), (350, 10)]:
            view.yaw, view.pitch, view.zoom = 0, 0.6, 1.5
            view.press(area, Mock(button=3, x=400, y=start_y))
            view.drag(area, Mock(x=420, y=start_y))
            first_x = -z * math.sin(view.yaw)
            self.assertGreater(first_x, 0)
            view.drag(area, Mock(x=440, y=600 - start_y))
            self.assertGreater(-z * math.sin(view.yaw), first_x)
            self.assertEqual(view.zoom, 1.5)
            view.release(area, Mock(button=3))
            self.assertIsNone(view.origin)

    def test_progress_through_commands_and_preview(self):
        from preview.maze_preview import MazeView, surface_blocks

        stages = []
        labels = []
        def report(percent, label):
            self.assertTrue(label)
            stages.append(percent)
            labels.append(label.split(" · ")[0])

        room = maze._room_geometry("corridor_type1", "east", (0, 0), 5)
        room["y"] = 0
        built = (0, {face: [room] for face in maze.DIR_ORDER})
        functions = maze.maze_functions(42, 0, built, False, stage=report)
        self.assertEqual(stages, [*range(73, 81), *range(82, 90)])
        self.assertEqual(labels, (
            ["Команды строительства"] * 4 + ["Команды удаления"] * 4
            + ["Оптимизация команд maze"] * 4 + ["Оптимизация команд demaze"] * 4
        ))
        commands = functions[maze.FUNCTION_NAME][1]["east"]
        groups = {}
        regions = [(room["type"], -2, 4, room["footprint"])]
        blocks = surface_blocks(commands, "", regions, groups, stage=report)
        model, highlights, _, _ = MazeView.prepare_blocks(blocks, groups, stage=report)
        self.assertEqual(stages[-4:], [94, 95, 98, 99])
        # Slabs and stairs generate multiple pieces in the same block.
        self.assertEqual({tuple(round(v) for v in part[:3]) for part in model},
                         {block[:3] for block in blocks})
        self.assertTrue(highlights[room["type"]])

    def test_initial_view_and_reset_face_entrance(self):
        import math
        from preview.maze_preview import MazeView

        view = MazeView.__new__(MazeView)
        view.area = Mock()
        markers = {"entrance": (1, 0.5, 0)}
        wall = [(-9, 10, z, 31, "stone") for z in range(-40, 41)]
        view.set_blocks([(1, 0, 0, 31, "stone")], markers)
        initial = view.yaw, view.pitch
        self.assertAlmostEqual(view.yaw, math.radians(-65))
        self.assertAlmostEqual(view.pitch, math.radians(15))
        view.yaw, view.pitch, view.zoom = 1, 0.1, 2
        view.reset()
        self.assertEqual((view.yaw, view.pitch), initial)
        self.assertEqual(view.zoom, 1)
        view.set_blocks(wall[40:], markers)
        self.assertLess(view.yaw, -math.pi / 2)
        view.set_blocks(wall[34:47], markers)
        offset = view.yaw + math.pi / 2
        self.assertGreater(9.5 * abs(math.tan(offset)), 6.5)
        self.assertLess(abs(offset), math.pi / 2)
        view.yaw = 0
        view.reset()
        self.assertAlmostEqual(view.yaw, -math.pi / 2 + offset)
        self.assertEqual(view.pitch, initial[1])
        view.set_blocks([(1, 0, 0, 31, "stone")], markers)
        self.assertEqual((view.yaw, view.pitch), initial)

    def test_entrance_in_foreground_for_mirrored_layouts(self):
        import math
        from preview.maze_preview import MazeView

        view = MazeView.__new__(MazeView)
        view.area = Mock()
        for side in (-1, 1):
            blocks = [(0, 0, 0, 31, "stone"), (4, 0, side * 40, 31, "stone")]
            view.set_blocks(blocks, {"entrance": (0, 0.5, 0)})
            cx, _, cz = view.center
            for _ in range(2):
                depth = -cx * math.sin(view.yaw) - cz * math.cos(view.yaw)
                self.assertGreater(depth, 10)
                self.assertAlmostEqual(view.pitch, math.radians(15))
                view.yaw = 0
                view.reset()

    def test_rotation_keeps_render_scale(self):
        from preview.maze_preview import MazeView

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
        from preview.maze_preview import surface_blocks

        groups = {}
        regions = [("library", 0, 0, [(0, 0)]), ("bedroom", 1, 1, [(0, 0)])]
        surface_blocks(["fill ~ ~ ~ ~1 ~1 ~ minecraft:stone_bricks"], "", regions, groups)
        self.assertEqual(groups["library"], [(0, 0, 0, 63, "stone_bricks")])
        self.assertEqual(groups["bedroom"], [(0, 1, 0, 63, "stone_bricks")])

    def test_floor_offsets_air_and_hidden_faces(self):
        from preview.maze_preview import surface_blocks

        blocks = surface_blocks([
            "east execute positioned ~ ~7 ~ run fill ~1 ~ ~ ~-1 ~ ~ minecraft:stone_bricks",
            "east setblock ~ ~7 ~ minecraft:air",
            "east setblock ~1 ~8 ~ minecraft:oak_planks",
            "west setblock ~ ~ ~ minecraft:stone_bricks",
        ], "east ")
        self.assertCountEqual(blocks, [
            (-1, 7, 0, 63, "stone_bricks"),
            (1, 7, 0, 47, "stone_bricks"),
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


class CorridorOpeningTests(unittest.TestCase):
    def test_ceiling_openings(self):
        origin = (7, -5)
        for face in maze.DIR_ORDER:
            def openings(commands):
                return {c for c in commands if "_stairs[" in c}

            def stair(f, r, direction):
                pos = maze.rel(face, f, 3, r, origin)
                return f"setblock {pos} minecraft:stone_brick_stairs[half=top,facing={direction}]"

            right = maze.RIGHT_DIRECTIONS[face]
            for side, walls in ((None, (-2, 2)), ("left", (2,)), ("right", (-2,))):
                for length in range(maze.CORRIDOR_MIN_LENGTH, maze.CORRIDOR_MAX_LENGTH + 1):
                    commands = maze.corridor_structure_commands(face, length, origin, side)
                    self.assertEqual(openings(commands), {
                        stair(f, r, face) for f in range(2, length + 2) for r in walls
                    })
            for size in maze.CORRIDOR2_SIZES:
                self.assertFalse(openings(maze.corridor_type2_structure_commands(face, origin, size)))
            for side, sign in (("left", -1), ("right", 1)):
                for length in maze.CORRIDOR4_LENGTHS:
                    commands = maze.corridor_type4_structure_commands(face, length, origin, side)
                    self.assertFalse(openings(commands))
                for width in (3, 5):
                    radius = width // 2
                    corner = 9 - width
                    commands = maze.corridor5_structure_commands(face, 8, origin, width, side)
                    self.assertEqual(openings(commands),
                        {stair(f, -sign * (radius + 1), face) for f in range(2, 10)}
                        | {stair(10, sign * r, right) for r in range(-radius, 8 - radius)}
                        | {stair(f, sign * (radius + 1), face) for f in range(2, corner + 1)}
                        | {stair(corner, sign * r, right) for r in range(radius + 2, 8 - radius)}
                    )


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
                openings = {cmd for cmd in commands if cmd.startswith("setblock ") and cmd.endswith(" minecraft:air")}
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
    def test_adventure_vase_breakers(self):
        component = '"minecraft:can_break":{blocks:"minecraft:decorated_pot"}'
        for item in (maze.WAREHOUSE_TOOLS + maze.FORGE_TOOLS + maze.CHEST_AXES
                     + maze.ARMORY_SWORDS + maze.ARMORY_SPEARS + ("trident", "arrow")):
            self.assertIn(component, maze.chest_item_snbt(item, 1, 0), item)
        for item in ("bow", "crossbow", "shield", "torch"):
            self.assertNotIn("can_break", maze.chest_item_snbt(item, 1, 0))
        for item in ("iron_axe", "iron_sword"):
            weapon = maze._monster_item("mainhand", item, random.Random(1), False)
            self.assertIn(component, weapon)
            self.assertIn("minecraft:enchantments", weapon)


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

    def test_no_traps_below_vases(self):
        for width, length, side in product(maze.CORRIDOR5_WIDTHS, maze.CORRIDOR5_LENGTHS, ("left", "right")):
            cells = maze.corridor5_vase_candidates(width, length, side)
            self.assertTrue(set(cells).isdisjoint(maze.corridor_trap_positions(length)))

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
                pots = [cmd.split()[-1] for cmd in commands if " minecraft:decorated_pot{" in cmd]
                self.assertEqual(len(pots), count)
                blocks.update(pots)
        for blocks in (corridor, warehouse):
            self.assertTrue(blocks)
            self.assertLessEqual(blocks, allowed)


class FloorTests(unittest.TestCase):
    def test_bedroom_branch_near_floor_entry(self):
        for level in (0, 1):
            with self.subTest(level=level):
                kinds = ("bedroom", "kitchen", "laboratory", "armory")
                floor = maze.FloorRooms(kinds + (maze.STAIRCASE_FUNCTION_NAME,) * level, level=level)
                rooms = maze._try_plan_maze(4, "east", random.Random(0), floor_types=floor)
                self.assertIsNotNone(rooms)
                end = next(i for i, room in enumerate(rooms)
                           if any(d["role"] == "exit" for d in room["doors"]))
                chain = rooms[:end + 1]
                entry = next(i for i, r in enumerate(chain) if r["type"] == "corridor_type4") if level else 0
                slots = [i for i, r in enumerate(chain) if r["type"] in ("corridor_type2", "corridor_type3")]
                nearest = min(slots, key=lambda i: abs(i - entry))
                parents = {d["cell"]: i for i, room in enumerate(rooms) for d in room["doors"][1:]}
                index = next(i for i, room in enumerate(rooms) if room["type"] == "bedroom")
                while index > end:
                    index = parents[rooms[index]["doors"][0]["cell"]]
                self.assertEqual(index, nearest)

    def test_seed_44_single_floor_30_rooms(self):
        rng = random.Random(44)
        color = rng.choice(maze.BANNER_COLORS)
        # Фиксируем состав дворов исходного плана, чтобы новые типы не меняли попытку №18.
        yards = (
            maze.COURTYARD_FUNCTION_NAME, maze.COURTYARD2_FUNCTION_NAME,
            maze.COURTYARD3_FUNCTION_NAME, maze.COURTYARD4_FUNCTION_NAME,
            maze.COURTYARD5_FUNCTION_NAME, maze.MAZE_YARD_FUNCTION_NAME,
            maze.MAZE_YARD2_FUNCTION_NAME, maze.MAZE_YARD3_FUNCTION_NAME,
            maze.MAZE_YARD_FUNCTION_NAME, maze.MAZE_YARD3_FUNCTION_NAME,
            maze.COURTYARD3_FUNCTION_NAME, maze.MAZE_YARD3_FUNCTION_NAME,
            maze.MAZE_YARD_FUNCTION_NAME,
        )
        # Сохраняем и исходные комнаты попытки №18, включая три спальни.
        branches = (
            "kitchen", "barracks", "bedroom", "armory", "kitchen", "bedroom",
            "warehouse", "library", "laboratory", "barracks", "barracks", "warehouse",
            "library", "library", "warehouse", "laboratory", "laboratory", "forge",
            "warehouse", "barracks", "armory", "living_room", "living_room", "armory",
            "laboratory", "bedroom", "living_room", "warehouse", "kitchen", "armory",
        )
        floor = maze.FloorRooms(branches, courtyards=yards)
        # В исходной попытке стороны двора типа 3 не превышали 22 блоков.
        options = maze.courtyard_options

        def original_options(kind):
            if kind == maze.MAZE_YARD3_FUNCTION_NAME:
                return list(product((10, 14, 18, 22), (10, 14, 18, 22), maze.COURTYARD_EXITS))
            return options(kind)

        with patch.object(maze, "courtyard_options", original_options):
            plan = maze._try_plan_maze(30, "east", random.Random(7991761439980855256), color, floor)
        self.assertIsNotNone(plan)
        rooms = Counter(r["type"] for r in plan if r["type"] in maze.MAZE_ROOM_TYPES)
        self.assertEqual(rooms, Counter(floor.branches))
        self.assertEqual(rooms["living_room"], 3)
        width, depth = maze._maze_bbox(plan)
        self.assertLessEqual(max(width, depth), 150)
        self.assertLessEqual(max(width, depth) / min(width, depth), 1.2)
        doors = [d for r in plan if r["type"] == maze.CORRIDOR4_FUNCTION_NAME
                 for d in r["doors"] if d.get("extra_cells")]
        self.assertCountEqual([d["used"] for d in doors], [True, True, True, False])

    def test_spiral_targets_around_first_floor(self):
        bounds = (-10, 10, 30, 30)
        for level, target in enumerate([(18, 20), (10, 28), (2, 20), (10, 12), (18, 20)]):
            self.assertEqual(maze._spiral_target(bounds, (18, 20), level), target)
        self.assertEqual(maze._spiral_target(bounds, (18, 20), -1), (10, 12))

    def test_stack_score_uses_aligned_shaft_and_total_area(self):
        down = dict(type=maze.STAIRCASE_FUNCTION_NAME, face="east", origin=(5, 5))
        up = dict(down, face="south", origin=(10, 10))
        def score(end):
            shaft = dict(down, origin=end, footprint={end})
            return maze._stack_score((0, 0, 20, 20), [down, shaft], down, up, (10, 20))
        self.assertEqual(score((15, 5)), (441, 441, 21))
        self.assertLess(score((15, 5)), score((-5, 5)))
        self.assertEqual(score((16, 5))[1], 462)

    def test_snake_turns_back_after_row_spacing(self):
        def direction(face, x, z):
            rooms = [dict(face=face, origin=(x, 0))]
            door = dict(dir=face, cell=(x, z))
            return maze._snake_direction(rooms, door, "east", "south", 80, 30)

        self.assertEqual(direction("east", 75, 0), "east")
        self.assertEqual(direction("east", 80, 0), "south")
        self.assertEqual(direction("south", 85, 20), "south")
        self.assertEqual(direction("south", 85, 30), "west")
        self.assertEqual(direction("west", 0, 30), "south")
        self.assertEqual(direction("south", -5, 30), "east")

    def test_retry_only_missing_floors_with_new_attempts(self):
        rng = random.Random(42)
        calls, progress = [], []
        retry = Mock(side_effect=[True, True])
        plans = [[{"type": "bedroom"}], [{"type": "library"}]]

        def search(count, face, rng, *, attempts, flag_color, progress, floor_types):
            calls.append((floor_types, rng.getrandbits(64)))
            progress(attempts, attempts)
            if floor_types == "first":
                return [plans[0]]
            return [plans[1]] if len(calls) == 4 else []

        def stack(candidates, transitions, stage):
            if not all(candidates):
                raise maze.FloorPlanningError()
            return [options[0] for options in candidates]

        with patch.object(maze, "_floor_candidates", side_effect=search), patch.object(
            maze, "_stack_floors", side_effect=stack
        ):
            result = maze._search_floor_plans(
                ["first", "second"], [], 8, "east", rng, None,
                lambda done, total: progress.append((done, total)), retry,
            )
        self.assertEqual(result, plans)
        self.assertEqual([level for level, seed in calls], ["first", "second", "second", "second"])
        self.assertEqual(len(set(seed for level, seed in calls)), 4)
        self.assertEqual(progress, [(500, 1000), (1000, 1000), (1500, 1500), (2000, 2000)])
        self.assertEqual(retry.call_count, 2)
        retry.assert_called_with([2], 500)

    def test_retry_after_incompatible_layout_keeps_old_candidates(self):
        old = [maze._room_geometry("bedroom", "east", (0, 0))]
        new = [maze._room_geometry("bedroom", "east", (1, 0))]
        retry = Mock(return_value=True)
        with patch.object(maze, "_floor_candidates", side_effect=[[old], [new]]), patch.object(
            maze, "_stack_floors", side_effect=[maze.FloorPlanningError(), [new]]
        ) as stack:
            maze._search_floor_plans([None], [], 8, "east", random.Random(1), None, None, retry)
        retry.assert_called_once_with([], 1000)
        self.assertEqual(stack.call_args.args[0], [[old, new]])

    def test_retry_roof_exit_continues_passes(self):
        progress, seeds = [], []
        retry = Mock(return_value=True)
        first, second = ([{}], 8), ([{}], 8)

        def search(distribution, transitions, count, face, rng, color, report, *args, **kwargs):
            seeds.append(rng.getrandbits(64))
            report(1000, 1000)
            return []

        with patch.object(maze, "_search_floor_plans", side_effect=search), patch.object(
            maze, "_finish_maze_plan", side_effect=[first, second]
        ), patch.object(maze, "_add_roof_exit", side_effect=[False, True]):
            result = maze._plan_maze_for_build(
                42, "east", 8, floors=2, retry=retry, roof_exit=True,
                progress=lambda done, total: progress.append((done, total)),
            )
        retry.assert_called_once_with(None, 1000)
        self.assertIs(result, second)
        self.assertNotEqual(*seeds)
        self.assertEqual(progress, [(1000, 1000), (2000, 2000)])

    def test_roof_exit_keeps_first_plan_if_retry_fails(self):
        first = ([{}], 8)
        retry = Mock(side_effect=[True, False])
        with patch.object(maze, "_search_floor_plans", side_effect=[[], maze.FloorPlanningError()]), \
                patch.object(maze, "_finish_maze_plan", return_value=first), \
                patch.object(maze, "_add_roof_exit", return_value=False):
            result = maze._plan_maze_for_build(42, "east", 8, floors=2, retry=retry, roof_exit=True)
        self.assertIs(result, first)
        self.assertEqual(retry.call_count, 2)
        retry.assert_called_with(None, 1000)

    def test_declined_retry_and_cli_do_not_repeat_search(self):
        for retry in (None, Mock(return_value=False)):
            with patch.object(maze, "_floor_candidates", return_value=[]) as search:
                with self.assertRaisesRegex(maze.FloorPlanningError, "план этажа 1"):
                    maze._plan_maze_for_build(42, "east", 8, floors=1, retry=retry)
                search.assert_called_once()

    def test_missing_floor_plan(self):
        for candidates, level in (([[]], 1), ([[[]], []], 2)):
            with self.assertRaisesRegex(RuntimeError, f"план этажа {level}"):
                maze._stack_floors(candidates, [])

    def test_incompatible_floor_plans(self):
        with self.assertRaisesRegex(RuntimeError, "совместить этажи"):
            maze._stack_floors([[[]], [[]]], [])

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

    def test_battlements_under_overhang(self):
        room = maze._room_geometry("bedroom", "east", (0, 0))
        upper = dict(room, y=2 * maze.FLOOR_HEIGHT)
        for rooms in ([room, upper], [upper, room]):
            commands = maze._roof_commands(rooms)
            self.assertCountEqual(
                commands,
                [cmd + " keep" for cmd in maze._roof_commands([room])]
                + maze._roof_commands([upper]),
            )
            self.assertCountEqual(
                [cmd.split()[1:4] for cmd in commands],
                [cmd.split()[1:4] for cmd in maze._roof_commands(rooms, remove=True)],
            )

        # Навес над соседней комнатой не скрывает открытый край первой.
        neighbor = maze._room_geometry("bedroom", "east", (5, 0))
        joined = maze._roof_commands([room, neighbor, upper])
        self.assertFalse(any(cmd.startswith("setblock ~6 ~5 ~0 ") for cmd in joined))
        overhang = maze._roof_commands([neighbor, upper])
        self.assertTrue(any(cmd.startswith("setblock ~6 ~5 ~0 ") for cmd in overhang))

    def test_courtyard_battlements(self):
        for kind in maze.MAZE_COURTYARD_TYPES:
            length, width, sides = maze.courtyard_options(kind)[0]
            yard = maze._room_geometry(kind, "east", (0, 0), length, width, sides)
            yard["y"] = maze.FLOOR_HEIGHT
            walls = yard["footprint"] - yard["interior"]
            for remove in (False, True):
                commands = maze._roof_commands([yard], remove=remove)
                self.assertCountEqual(
                    [cmd.split()[1:4] for cmd in commands],
                    [[f"~{x}", f"~{yard['y'] + 5}", f"~{z}"] for x, z in walls],
                )

    def test_bridge_battlements(self):
        for face in maze.DIR_ORDER:
            dx, dz = maze.DIR_VECTORS[face]
            bridge = maze._room_geometry(maze.BRIDGE_FUNCTION_NAME, face, (0, 0), 5)
            near = maze._room_geometry("bedroom", face, (-4 * dx, -4 * dz))
            far = maze._room_geometry("bedroom", face, (6 * dx, 6 * dz))
            expected = maze._roof_commands([near, far])
            for rooms in ([bridge, near, far], [near, far, bridge]):
                self.assertEqual(maze._roof_commands(rooms), expected)

    def test_roof_exit(self):
        corridor = dict(maze._room_geometry("corridor_type1", "east", (0, 0), 5), y=7)
        roof = maze._room_geometry("bedroom", "east", (0, 10))
        rooms = [corridor, roof]
        self.assertTrue(maze._add_roof_exit(rooms))
        stairs = rooms[-1]
        self.assertEqual((stairs["type"], stairs["rise"]), ("staircase_type3", -2))
        self.assertEqual(maze._vertical_bounds(stairs), (4, 11))
        self.assertTrue(all(d["used"] for d in stairs["doors"]))
        for face in maze.DIR_ORDER:
            rotated = maze._transform_placements(rooms, "east", face, (0, 0))
            stair = rotated[-1]
            commands = maze._room_build_commands(stair, random.Random(1))
            self.assertEqual(sum("oak_stairs" in c for c in commands), 2)
            self.assertFalse(any(c.split()[2] == "~-4" for c in commands))
            x, z = stair["doors"][1]["cell"]
            dx, dz = maze.DIR_VECTORS[stair["face"]]
            for remove in (False, True):
                blocks = {tuple(c.split()[1:4]) for c in maze._roof_commands(rotated, remove=remove)}
                for i in (1, 2):
                    self.assertNotIn((f"~{x+i*dx}", "~5", f"~{z+i*dz}"), blocks)

    def test_roof_exit_requires_clear_route(self):
        corridor = dict(maze._room_geometry("corridor_type1", "east", (0, 0), 5), y=7)
        roof = maze._room_geometry("bedroom", "east", (0, 10))
        obstacle = dict(maze._room_geometry("bedroom", "east", (0, 5)), y=7)
        for rooms in ([corridor], [corridor, dict(roof, y=1)], [corridor, roof, obstacle]):
            before = len(rooms)
            self.assertFalse(maze._add_roof_exit(rooms))
            self.assertEqual(len(rooms), before)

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

    def test_no_fill_under_short_stairs(self):
        for face in maze.DIR_ORDER:
            stairs = maze._room_geometry(maze.STAIRCASE3_FUNCTION_NAME, face, (8, -34), 4)
            for rise in (2, -2):
                room = dict(stairs, y=14, rise=rise)
                for material in ("minecraft:stone_bricks", "minecraft:air"):
                    self.assertEqual(maze._fill_under_commands([room], material), [])

    def test_bridge_span(self):
        from preview.maze_preview import surface_blocks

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

    def test_bridge_type2_span(self):
        self._check_wall_bridge(maze.BRIDGE2_FUNCTION_NAME, 3)

    def test_bridge_type3_span(self):
        self._check_wall_bridge(maze.BRIDGE3_FUNCTION_NAME, 5)

    def _check_wall_bridge(self, kind, width):
        from preview.maze_preview import block_map

        for face in maze.DIR_ORDER:
            for length in (5, 15):
                bridge = maze._room_geometry(kind, face, (0, 0), length)
                self.assertEqual(bridge["width"], width)
                self.assertEqual(len(bridge["interior"]), width * length)
                edge = width // 2
                bridge["y"] = 7
                commands = maze._maze_room_commands([bridge], None)
                fx, fz, rx, rz = maze.FACE_VECTORS[face]
                for wall, stem, railing in (
                    ("deepslate_bricks", "deepslate_brick", "deepslate_brick_wall"),
                    ("spruce_planks", "spruce", "spruce_fence"),
                ):
                    materials = maze._material_map(wall, "birch_planks", "cherry")
                    body = maze._function_text(commands, materials)
                    self.assertEqual(body.count(f"{stem}_slab[type=top]"), 2)
                    blocks = block_map(body.splitlines(), "")
                    for f in range(2, length + 2):
                        x, z = f * fx, f * fz
                        for r in range(-edge, edge + 1):
                            u, v = x + r * rx, z + r * rz
                            self.assertIn((u, v), bridge["interior"])
                            if abs(r) == edge:
                                self.assertEqual(blocks[u, 6, v], f"{stem}_slab")
                                self.assertEqual(blocks[u, 7, v], railing)
                            else:
                                self.assertEqual(blocks[u, 6, v], wall)
                                self.assertNotIn((u, 7, v), blocks)
                    self.assertEqual(
                        {pos for pos in blocks if pos[1] < 6},
                        {(f * fx, 5, f * fz) for f in (2, length + 1)},
                    )
                    for direction in (face, maze.OPPOSITE_DIRECTIONS[face]):
                        self.assertIn(f"{stem}_stairs[half=top,facing={direction}]", body)
                self.assertEqual(maze._fill_under_commands([bridge], "stone"), [])

    def test_ground_fill_splits_at_entrance_anchor(self):
        upper = dict(maze._room_geometry("bedroom", "east", (0, 0)), y=7)
        for block in ("minecraft:stone_bricks", "minecraft:air"):
            queue = []
            commands = maze._fill_under_commands([upper], block, fill_under=maze.FILL_TO_GROUND,
                                                 deferred=queue)
            fills = [cmd.split() for cmd in commands if cmd.startswith("fill ")]
            self.assertTrue(fills)
            self.assertTrue(all((cmd[2], cmd[5], cmd[7]) == ("~-1", "~4", block) for cmd in fills))
            self.assertFalse(any(cmd.startswith("execute ") for cmd in commands))
            fixed = {(x, int(cmd[3][1:])) for cmd in fills
                     for x in range(int(cmd[1][1:]), int(cmd[4][1:])+1)}
            starts = {tuple(int(v[1:]) for v in cmd.split()[2:5])
                      for cmd in queue if cmd.startswith("summon ")}
            self.assertEqual(starts, {(x, -2, z) for x, z in fixed})

    def test_ground_foundation_runs_after_castle(self):
        room = dict(maze._room_geometry("bedroom", "east", (0, 0)), y=0, bed_color="red")
        built = (1, {face: [room] for face in maze.DIR_ORDER})
        with TemporaryDirectory() as folder, patch.object(maze, "_build_maze_variants", return_value=built):
            root = Path(folder)
            maze.write_datapack(root, seed=137, fill_under=maze.FILL_TO_GROUND, interior=False)
            tick = json.loads((root / "data/minecraft/tags/function/tick.json").read_text())
            self.assertIn("minotaurus:foundation_tick", tick["values"])
            base = json.loads((root / "data/minotaurus/tags/block/foundation_base.json").read_text())
            self.assertIn("#minotaurus:foundation_replaceable", base["values"])
            self.assertIn("minecraft:grass_block", base["values"])
            self.assertIn("minecraft:sand", base["values"])
            self.assertNotIn("minecraft:chest", base["values"])
            functions = root / "data/minotaurus/function"
            for name in ("maze", "demaze"):
                lines = (functions / f"{name}_east.mcfunction").read_text().splitlines()
                first = next(i for i, line in enumerate(lines) if line.startswith("summon minecraft:marker "))
                self.assertTrue(any(line.startswith(("fill ", "setblock ")) for line in lines[:first]))
                self.assertTrue(all(line.startswith("summon minecraft:marker ") for line in lines[first:]))
                self.assertFalse(any("run function minotaurus:foundation" in line for line in lines))

    def test_ground_foundation(self):
        room = maze._room_geometry("bedroom", "east", (0, 0))
        build, remove = (
            maze._fill_under_commands([room], block, fill_under=maze.FILL_TO_GROUND)
            for block in ("minecraft:stone_bricks", "minecraft:air")
        )
        columns = [cmd for cmd in build if cmd.startswith("summon ")]
        self.assertIn('summon minecraft:marker ~3 ~-3 ~1 {Tags:["minotaurus_foundation"]}', columns)
        self.assertEqual([cmd.replace("_foundation", "_remove_foundation") for cmd in columns],
                         [cmd for cmd in remove if cmd.startswith("summon ")])
        self.assertTrue(all("~-385" not in cmd for cmd in build + remove))
        self.assertTrue({"air", "short_grass", "tall_grass", "snow", "water", "kelp",
                         "seagrass"}.issubset(maze.GROUND_BLOCKS))
        self.assertTrue({"grass_block", "stone", "sand", "gravel"}.isdisjoint(maze.GROUND_BLOCKS))
        for wall, slab in (("stone", "stone_slab"), ("oak_planks", "oak_slab")):
            functions = maze._ground_functions(wall)
            self.assertIn("#minotaurus:foundation_replaceable", functions["foundation"][1])
            self.assertIn(f"minecraft:{slab}[type=double]", functions["remove_foundation"][1])
            for name in ("foundation", "remove_foundation"):
                self.assertIn("@s[type=minecraft:marker", functions[name][0])
                self.assertIn("run return run kill @s", functions[name][1])
                material = f"minecraft:{slab}[type=double]"
                condition, block = (("#minotaurus:foundation_replaceable", material)
                                    if name == "foundation" else (material, "minecraft:air"))
                last = (f"fill ~ ~ ~ ~ ~-1 ~ {material} replace #minotaurus:foundation_base"
                        if name == "foundation" else "setblock ~ ~ ~ minecraft:air")
                self.assertEqual(functions[name][1:], [
                    f"execute unless block ~ ~ ~ {condition} run return run kill @s",
                    f"execute unless block ~ ~-1 ~ {condition} run return run {last}",
                    f"fill ~ ~ ~ ~ ~-1 ~ {block}",
                    "tp @s ~ ~-2 ~",
                ])
                self.assertTrue(any("limit=1024" in line and line.endswith(f"function minotaurus:{name}")
                                    for line in functions["foundation_tick"]))

    def test_fill_under_respects_lower_rooms_and_clearance(self):
        def room(kind, y, *xs):
            return dict(type=kind, y=y, footprint={(x, 0) for x in xs},
                        protected=set(), doors=[])

        lower = room("bedroom", 0, 0)
        lower["protected"].add((1, 0))
        yard = room(maze.COURTYARD_FUNCTION_NAME, 0, 2)
        upper = room("bedroom", 21, 0, 1, 2, 3, 4)
        self.assertEqual(maze._fill_under_commands([lower, yard], "stone"), [])
        self.assertEqual(maze._fill_under_commands([upper, lower, yard], "stone"), [])

    def assert_base(self, commands, footprint, low, high, material):
        xs, zs = zip(*footprint)
        inner = {(x, z) for x, z in footprint if min(xs) < x < max(xs) and min(zs) < z < max(zs)}
        corners = set(product((min(xs)+1, max(xs)-1), (min(zs)+1, max(zs)-1)))
        expected = inner - corners or inner
        filled = set()
        stairs = set()
        for cmd in commands:
            coords = list(map(int, re.findall(r"~(-?\d+)", cmd)))
            if cmd.startswith("setblock "):
                x, y, z = coords
                self.assertEqual(y, high)
                self.assertIn("minecraft:air" if material.endswith("air") else "stairs[half=top", cmd)
                stairs.add((x, z))
            else:
                x, a, z, u, b, w = coords
                self.assertEqual((a, b, w), (low, high, z))
                self.assertTrue(cmd.endswith(" " + material))
                filled.update((v, z) for v in range(x, u+1))
        self.assertEqual(filled, expected)
        self.assertTrue(stairs and stairs <= footprint - expected)
        self.assertTrue(corners - expected <= stairs)

    def test_covered_room_fills_up_without_battlements(self):
        room = maze._room_geometry("bedroom", "east", (0,0))
        upper = dict(room, y=14)
        for rooms in ([room, upper], [upper, room]):
            covered = set()
            build = maze._fill_under_commands(rooms, "stone", covered=covered)
            self.assertEqual(maze._roof_commands(rooms, covered=covered), maze._roof_commands([upper]))
            # Контуры совпадают, для внешнего ряда ступеней нет места.
            self.assertCountEqual(build, [
                f"fill ~1 ~5 ~{z} ~5 ~11 ~{z} stone" for z in range(-2, 3)
            ])
            self.assertEqual(maze._fill_under_commands(rooms, "minecraft:air"),
                             [c.rsplit(" ", 1)[0] + " minecraft:air" for c in build])
        partial = maze._room_geometry("bedroom", "east", (1,0))
        covered = set()
        maze._fill_under_commands([room, dict(partial,y=14)], "stone", covered=covered)
        self.assertFalse(covered)

    def test_rising_stairs_stop_before_upper_wall(self):
        lower = maze._room_geometry("bedroom", "east", (0, 0))
        upper = dict(type="library", y=14, doors=[], protected=set(),
                     footprint=set(product(range(0, 9), range(-5, 6))))
        # Окно в стороне от нижней комнаты отключает заполнение вниз.
        window = dict(type="bedroom", y=0, doors=[], protected={(8, 5)}, footprint={(9, 5)})
        rooms = [lower, upper, window]
        build = maze._fill_under_commands(rooms, "minecraft:stone_bricks")
        stairs = {tuple(map(int, re.findall(r"~(-?\d+)", c)))
                  for c in build if "stairs[half=top" in c}
        self.assertEqual(stairs, {(x, 11, z) for x in range(1, 7) for z in range(-3, 4)
                                  if (x, z) not in lower["footprint"]})
        self.assertIn("setblock ~6 ~11 ~0 minecraft:stone_brick_stairs[half=top,facing=west]", build)
        self.assertEqual(maze._fill_under_commands(rooms, "minecraft:air"),
                         [c.rsplit(" ", 1)[0] + " minecraft:air" for c in build])

    def test_seed_2_warehouse_under_minotaur_yard(self):
        # Пять этажей. Окно библиотеки мешает заполнению вниз под двором,
        # но оставляет свободным весь пролёт от склада на третьем этаже до пятого.
        yard = maze._room_geometry(maze.MINOTAUR_YARD, "north", (17, 29), 40, 40, "far")
        library = maze._room_geometry("library", "south", (21, -14), 5, 9)
        warehouse = maze._room_geometry("warehouse", "west", (11, -1), 7, 8)
        yard["y"] = 28
        library["y"] = warehouse["y"] = 14
        rooms = [yard, library, warehouse]
        covered = set()
        build = maze._fill_under_commands(rooms, "minecraft:stone_bricks", fill_under=32, covered=covered)
        self.assertTrue(all((cell, 18) in covered for cell in warehouse["footprint"]))
        self.assertIn("fill ~2 ~19 ~-5 ~10 ~25 ~-5 minecraft:stone_bricks", build)
        self.assertIn("setblock ~1 ~25 ~0 minecraft:stone_brick_stairs[half=top,facing=east]", build)
        self.assertNotIn("setblock ~2 ~19 ~0", "\n".join(maze._roof_commands(rooms, covered=covered)))

        # Защищённый участок непосредственно над складом исключает кладку вверх.
        library["protected"].add((10, 0))
        library["y"] = 21
        covered.clear()
        maze._fill_under_commands(rooms, "stone", fill_under=32, covered=covered)
        self.assertFalse(any((cell, 18) in covered for cell in warehouse["footprint"]))

    def test_fill_under_skips_only_room_near_window(self):
        def room(y, *cells):
            return dict(type="bedroom", y=y, footprint=set(cells), protected=set(), doors=[])

        lower = room(0, (0, 0))
        lower["protected"] = {(0, 0), (1, 0)}
        near = room(14, *product(range(2, 6), range(-2, 2)))
        far = room(14, *product(range(4), range(2, 6)))
        higher = room(28, *near["footprint"])
        placements = [near, far, lower, higher]
        for material in ("stone", "air"):
            commands = maze._fill_under_commands(placements, material)
            self.assert_base([c for c in commands if " ~11 " in c], far["footprint"], -2, 11, material)
            self.assertTrue(all(" ~11 " in c or " ~25 " in c for c in commands))
            self.assertIn(f"fill ~2 ~19 ~-2 ~5 ~25 ~-2 {material}", commands)

    def test_extend_entrance_through_fill(self):
        for count in (1, 3):
            start = maze._room_geometry("corridor_type1", "east", (0, 0), 5)
            start["doors"][0]["role"] = "entrance"
            upper = []
            for n in range(count):
                room = maze._room_geometry("corridor_type2", "west", (1 - 8*n, 0), 7)
                room["y"] = 7
                upper.append(room)
            with patch.object(maze, "_plan_maze_for_build", return_value=(upper + [start], 0)):
                _, plain = maze._build_maze_variants(42, "east", 0)
                built = maze._build_maze_variants(42, "east", 0, fill_under=True)
            self.assertEqual(len(plain["east"]), count + 1)
            for face, rooms in built[1].items():
                added = rooms[count+1:]
                self.assertEqual(len(added), 1 if count == 1 else 2)
                for previous, part in zip(rooms[count:], added):
                    self.assertTrue(maze.CORRIDOR_MIN_LENGTH <= part["length"] <= maze.CORRIDOR_MAX_LENGTH)
                    shared = part["doors"][0]
                    self.assertTrue(shared["used"])
                    self.assertTrue(any(d["cell"] == shared["cell"] and d["used"]
                                        for d in previous["doors"]))
                entry, = [d for r in rooms for d in r["doors"] if d["role"] == "entrance"]
                self.assertEqual(entry["cell"], maze.DIR_VECTORS[face])
                self.assertEqual(entry["dir"], maze.OPPOSITE_DIRECTIONS[face])
                clear = maze._exit_clear_cells(entry)
                self.assertTrue(all(clear.isdisjoint(r["footprint"]) for r in rooms))
            stats = {}
            functions = maze.maze_functions(42, 0, built, True, stats)
            self.assertEqual(stats["maze"]["markers"]["entrance"], (1, 0.5, 0))
            self.assertTrue(any(line.startswith("fill ~1 ~-2 ~-2 ") and line.endswith(" minecraft:air")
                                for line in functions["demaze"][1]["east"]))

    def test_extend_entrance_turns_around_ground_room(self):
        start = maze._room_geometry("corridor_type1", "east", (0, 0), 5)
        start["doors"][0]["role"] = "entrance"
        obstacle = maze._room_geometry("corridor_type1", "west", (-6, 0), 5)
        upper = maze._room_geometry("corridor_type2", "west", (1, 0), 5)
        upper["y"] = 7
        rooms = maze._extend_entrance([upper, start, obstacle], "east")
        self.assertEqual([r["type"] for r in rooms[3:]], ["corridor_type2", "corridor_type1"])
        self.assertTrue(all(r["footprint"].isdisjoint(rooms[2]["footprint"]) for r in rooms[3:]))
        self.assertEqual(rooms[-1]["doors"][1]["cell"], (1, 0))

    def test_entrance_does_not_stop_in_gap_between_supports(self):
        start = maze._room_geometry("corridor_type1", "east", (0, 0), 5)
        start["doors"][0]["role"] = "entrance"
        near = maze._room_geometry("corridor_type2", "west", (1, 0), 3)
        far = maze._room_geometry("corridor_type2", "west", (-14, 0), 3)
        near["y"] = far["y"] = 7
        rooms = maze._extend_entrance([start, near, far], "east")
        self.assertGreater(min(x for x, z in rooms[2]["footprint"]), 1)
        self.assertEqual(rooms[-1]["doors"][1]["role"], "entrance")

    def test_entrance_turns_twice_past_stairs_and_offset_fill(self):
        # Упрощённый план для seed 42, 18 этажей и 60 комнат.
        start = maze._room_geometry("corridor_type1", "east", (0, 0), 5)
        start["doors"][0]["role"] = "entrance"
        west = maze._room_geometry("corridor_type1", "west", (-4, 0), 9)
        north = maze._room_geometry("corridor_type1", "north", (-1, -10), 5)
        stairs = maze._room_geometry("staircase_type3", "west", (1, 3), 4)
        stairs.update(y=7, rise=-2)
        upper = maze._room_geometry("corridor_type2", "west", (-14, -5), 7)
        upper["y"] = 7
        original = [start, west, north, stairs, upper]
        rooms = maze._extend_entrance(original, "east")
        added = rooms[len(original):]
        self.assertEqual([r["type"] for r in added[:2]], ["corridor_type2", "corridor_type3"])
        entry, = [d for r in rooms for d in r["doors"] if d["role"] == "entrance"]
        self.assertEqual((entry["cell"], entry["dir"]), ((1, 0), "west"))
        self.assertTrue(all(x > 1 for x, z in rooms[4]["footprint"]))
        for part in added:
            self.assertTrue(part["interior"].isdisjoint(rooms[3]["footprint"]))
            self.assertTrue(part["footprint"].isdisjoint(rooms[1]["footprint"]))
            self.assertEqual(sum(d["used"] or d["role"] == "entrance" for d in part["doors"]), 2)

    def test_clear_entrance_needs_no_extension(self):
        start = maze._room_geometry("corridor_type1", "east", (0, 0), 5)
        start["doors"][0]["role"] = "entrance"
        upper = maze._room_geometry("corridor_type1", "west", (1, 0), 5)
        upper["y"] = 7
        rooms = [upper, start]
        self.assertIs(maze._extend_entrance(rooms, "east"), rooms)

    def test_fill_under_skips_narrow_strips(self):
        upper = dict(type="bedroom", y=14, protected=set(), doors=[],
                     footprint={(x, z) for x in range(4) for z in range(4)}
                               | {(4, 0), (4, 1), (4, 2), (0, 4), (5, 5)})
        lower = dict(type="bedroom", y=0, protected=set(), doors=[], footprint={(1, 1)})
        for material in ("stone", "air"):
            build = maze._fill_under_commands([upper, lower], material)
            self.assert_base(build, set(product(range(4),repeat=2)), 5, 11, material)

    def test_fill_under_skips_three_block_overhang_above_courtyard(self):
        # Сид 42, 18 этажей. Кузница выступает за край двора на 3 блока.
        yard = dict(type=maze.MAZE_YARD4_FUNCTION_NAME, y=0, doors=[], protected=set(),
                    footprint=set(product(range(30, 70), range(-61, -17))))
        forge = dict(type="forge", y=96, doors=[], protected=set(),
                     footprint=set(product(range(41, 52), range(-64, -53))))
        for material in ("stone", "air"):
            self.assertEqual(maze._fill_under_commands([yard, forge], material),
                             maze._fill_under_commands([yard], material))

    def test_fill_under_leaves_entire_gap_above_courtyard(self):
        for kind in maze.MAZE_COURTYARD_TYPES:
            def level(room_type, y):
                return dict(type=room_type, y=y, protected=set(), doors=[],
                            footprint=set(product(range(4), repeat=2)))

            rooms = [level(kind, 7), level("bedroom", 35), level("bedroom", 49)]
            build = maze._fill_under_commands(rooms, "stone")
            self.assert_base([c for c in build if " ~4 " in c], rooms[0]["footprint"], -2, 4, "stone")
            self.assertTrue(all(" ~4 " in c or " ~46 " in c for c in build))
            self.assertIn("fill ~0 ~40 ~0 ~3 ~46 ~0 stone", build)

    def test_square_yards_follow_fill_switch(self):
        for kind in (maze.COURTYARD3_FUNCTION_NAME, maze.COURTYARD5_FUNCTION_NAME):
            yard = maze._room_geometry(kind, "east", (0, 0), 10)
            yard["y"] = 14
            for enabled in (False, True):
                for material in ("stone", "air"):
                    commands = maze._fill_under_commands([yard], material, fill_under=enabled)
                    if not enabled:
                        self.assertEqual(commands, [])
                        continue
                    self.assert_base(commands, yard["footprint"], -2, 11, material)

    def test_square_yard_pillar_and_skirt_near_window(self):
        lower = dict(type="bedroom", footprint={(0, 0)}, protected={(1, 0)}, doors=[])
        for kind, size in ((maze.COURTYARD3_FUNCTION_NAME, 10), (maze.COURTYARD5_FUNCTION_NAME, 9)):
            yard = maze._room_geometry(kind, "east", (0, 0), size)
            yard["y"] = 14
            for enabled in (False, True):
                rooms = [lower, yard]
                build = maze._fill_under_commands(rooms, "minecraft:stone_bricks", fill_under=enabled)
                self.assertCountEqual([c for c in build if c.startswith("fill ")], [
                    f"fill ~5 ~-2 ~{z} ~7 ~11 ~{z} minecraft:stone_bricks" for z in (-1, 0, 1)
                ])
                stairs = [c for c in build if c.startswith("setblock ")]
                self.assertCountEqual([c.split(" minecraft:")[0] for c in stairs], [
                    f"setblock ~{6+x} ~11 ~{z}" for x in range(-2, 3) for z in range(-2, 3)
                    if max(abs(x), abs(z)) == 2
                ])
                self.assertTrue(all("stone_brick_stairs[half=top" in c for c in stairs))
                self.assertEqual(sum("outer_left" in c for c in stairs), 4)
                self.assertEqual(maze._fill_under_commands(rooms, "minecraft:air", fill_under=enabled),
                                 [c.rsplit(" ", 1)[0] + " minecraft:air" for c in build])

    def test_square_yard_skips_partial_pillar_and_skirt(self):
        # Сид 42, 18 этажей, 60 комнат. Коридор занимает край основания 3×3.
        yard = maze._room_geometry(maze.COURTYARD3_FUNCTION_NAME, "south", (-17, -27), 11)
        yard["y"] = 56
        corridor = maze._room_geometry("corridor_type4", "north", (-21, -18), 6)
        corridor["y"] = 49
        lower = dict(type="bedroom", footprint={(-10, -24)}, protected={(-11, -24)}, doors=[])
        for enabled in (False, True):
            for material in ("stone", "air"):
                commands = maze._fill_under_commands(
                    [yard, corridor, lower], material, fill_under=enabled)
                self.assertEqual(commands, [])

    def test_square_yard_pillar_respects_window_at_center(self):
        lower = dict(type="bedroom", footprint={(6, 1)}, protected={(6, 0)}, doors=[])
        yard = maze._room_geometry(maze.COURTYARD5_FUNCTION_NAME, "east", (0, 0), 9)
        yard["y"] = 14
        commands = maze._fill_under_commands([lower, yard], "stone")
        self.assertCountEqual([c for c in commands if c.startswith("fill ")], [
            f"fill ~5 ~5 ~{z} ~7 ~11 ~{z} stone" for z in (-1, 0, 1)
        ])

    def test_fill_depth_from_anchor(self):
        room = dict(type="bedroom", y=0, protected=set(), doors=[],
                    footprint={(x, z) for x in range(4) for z in range(4)})
        for material in ("stone", "air"):
            for depth in (0, 1, 2, 17, 32):
                build = maze._fill_under_commands([room], material, fill_under=depth)
                if depth <= 1:
                    self.assertFalse(build)
                else:
                    self.assert_base(build, room["footprint"], -1-depth, -3, material)

    def test_fill_under_build_and_remove(self):
        room = maze._room_geometry(maze.COURTYARD_FUNCTION_NAME, "east", (0, 0), 7, 5)
        room["y"] = maze.FLOOR_HEIGHT
        built = (0, {face: [room] for face in maze.DIR_ORDER})

        def added(generator):
            normal, _ = generator(42, "east", None, built=built)
            filled, _ = generator(42, "east", None, built=built, fill_under=True)
            return Counter(filled) - Counter(normal)

        blocks = added(maze._maze_commands)
        self.assertTrue(blocks)
        self.assertEqual(added(maze._demaze_commands), Counter(
            cmd.rsplit(" ", 1)[0] + " minecraft:air"
            for cmd in blocks.elements()
        ))

    def test_courtyard_path_material(self):
        for kind in maze.MAZE_COURTYARD_TYPES:
            seen = set()
            for seed in range(10):
                commands = maze.generate_courtyard_commands(seed, "east", kind)
                materials = {cmd.split()[-1] for cmd in commands if cmd.endswith(PATH_BLOCKS)}
                if kind == maze.MINOTAUR_YARD:
                    self.assertEqual(materials, set(PATH_BLOCKS))
                else:
                    self.assertEqual(len(materials), 0 if kind in (maze.MAZE_YARD3_FUNCTION_NAME, maze.MAZE_YARD5_FUNCTION_NAME) else 1)
                seen.update(materials)
            expected = {
                maze.MAZE_YARD3_FUNCTION_NAME: set(),
                maze.MAZE_YARD5_FUNCTION_NAME: set(),
                maze.MAZE_YARD4_FUNCTION_NAME: {"minecraft:dirt_path"},
                maze.TRAINING_HALL: {"minecraft:dirt_path"},
                maze.SHOOTING_RANGE: {"minecraft:dirt_path"},
            }.get(kind, set(PATH_BLOCKS))
            self.assertEqual(seen, expected)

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

    def test_hedge_tree(self):
        for rows, cols in product(range(3, 10), repeat=2):
            entrance = tuple(range((cols - 1) // 2, cols // 2 + 1))
            middle = range((rows - 1) // 2, rows // 2 + 1)
            exits = (tuple((rows - 1) * cols + j for j in entrance),
                     tuple(i * cols for i in middle),
                     tuple(i * cols + cols - 1 for i in middle))
            for exit_nodes in exits:
                with self.subTest(rows=rows, cols=cols, exit_nodes=exit_nodes):
                    main, thresholds, branches = maze._hedge_tree(rows, cols, entrance, exit_nodes, random.Random(42))
                    edges = main + thresholds + branches
                    self.assertEqual(len(edges), rows * cols - 1)
                    graph = [[] for _ in range(rows * cols)]
                    for a, b in edges:
                        self.assertEqual(abs(a // cols - b // cols) + abs(a % cols - b % cols), 1)
                        graph[a].append(b)
                        graph[b].append(a)
                    for door in (entrance, exit_nodes):
                        if len(door) == 2:
                            self.assertIn(door[1], graph[door[0]])
                    distance = dict.fromkeys(entrance, 0)
                    queue = list(entrance)
                    for v in queue:
                        for w in graph[v]:
                            if w not in distance:
                                distance[w] = distance[v] + 1
                                queue.append(w)
                    self.assertEqual(len(distance), rows * cols)
                    # Восстанавливаем правильный путь независимо от порядка рёбер.
                    v = min(exit_nodes, key=distance.get)
                    path = [v]
                    while distance[v]:
                        v = next(w for w in graph[v] if distance[w] == distance[v] - 1)
                        path.append(v)
                    size = rows * cols
                    off_path = set(range(size)) - set(path) - set(entrance) - set(exit_nodes)
                    self.assertGreaterEqual(len(off_path), max(2, round(size / 5)))
                    forks = sum(len(graph[v]) >= 3 for v in path[1:-1])
                    self.assertGreaterEqual(forks, max(1, size // 12))
                    self.assertTrue(any(len(graph[v]) == 1 for v in off_path))
                    if rows == cols:
                        # Максимальная длина при сохранении места под тупики.
                        expected = {3: 7, 4: 11, 5: 19, 6: 27, 7: 39, 8: 49, 9: 65}
                        self.assertEqual(len(path), expected[rows])

    def test_hedge_maze(self):
        from preview.maze_preview import surface_blocks

        kind = maze.MAZE_YARD_FUNCTION_NAME
        options = maze.courtyard_options(kind)
        sizes = range(5, 12, 2)
        self.assertEqual(set(options), set(product(sizes, sizes, ("far", "left", "right"))))
        varieties = set()
        for seed, (length, width, side) in enumerate(options):
            face = maze.DIR_ORDER[seed % 4]
            room = maze._room_geometry(kind, face, (0, 0), length, width, side)
            doors = {door["cell"] for door in room["doors"]}
            self.assertEqual(len(doors), 2)
            for door in room["doors"]:
                door["used"] = True
            commands = maze._maze_room_commands([room], random.Random(seed))
            paths, bushes = set(), set()
            leaves = set()
            for x, y, z, _, material in surface_blocks(commands, ""):
                if material.endswith("_leaves"):
                    self.assertEqual(y, 0)
                    bushes.add((x, z))
                    leaves.add(material)
                elif y == -1 and material in ("gravel", "dirt_path"):
                    paths.add((x, z))
            self.assertEqual(len(leaves), 1)
            varieties.update(leaves)
            self.assertEqual(paths - room["interior"], doors)
            self.assertEqual(bushes, room["interior"] - paths)
            edges = sum((x+1, z) in paths for x, z in paths) + sum((x, z+1) in paths for x, z in paths)
            self.assertEqual(edges, len(paths) - 1)
            pending = [doors.pop()]
            while pending:
                x, z = pending.pop()
                if (x, z) in paths:
                    paths.remove((x, z))
                    pending.extend(((x+1, z), (x-1, z), (x, z+1), (x, z-1)))
            self.assertFalse(paths)
        self.assertGreater(len(varieties), 1)

    def test_overgrown_jump_count(self):
        def corner(node):
            return 0, node * 5

        for length in range(3, 25):
            route = [(i, i + 1) for i in range(length)]
            branches = [(length, length + 1), (length + 1, length + 2)]
            for interior in (False, True):
                bushes, _, _ = maze._overgrown_bushes(
                    route, branches, corner, 3, 4, random.Random(length), interior)
                # Второй блок от центра узла попадает в заросли любой длины.
                centers = [bushes.get((1, i * 5 + 3), ()) for i, _ in route + branches]
                self.assertEqual(sum(0 in levels for levels in centers), 3 * (length // 3))
                self.assertEqual(sum(1 in levels and 0 not in levels for levels in centers),
                                 1 + int(interior))

    def test_overgrown_obstacle_shapes(self):
        depths = set()
        for seed in range(60):
            def corner(node):
                return (node // 3) * 5, (node % 3) * 5

            bushes, hatch, direction = maze._overgrown_bushes(
                [(0, 1), (1, 2)], [(4, 3)], corner, 3, 4, random.Random(seed), True)
            self.assertEqual(direction, "north")
            self.assertNotIn(hatch, bushes)
            self.assertEqual(hatch[0], 6)
            # У ответвления от (6, 6) до (6, 1) люк сразу за последним рядом.
            tunnel = sorted(r for (f, r), ys in bushes.items() if f == 6 and 0 not in ys)
            depths.add(len(tunnel))
            self.assertEqual(tunnel, list(range(hatch[1] + 1, hatch[1] + 1 + len(tunnel))))
            self.assertTrue(all(set(ys) == {1, 2, 3} for (f, r), ys in bushes.items() if f == 6))
            for start in (1, 6):
                profile = [len(bushes.get((1, start + i), ())) for i in range(1, 5)]
                filled = [h for h in profile if h]
                self.assertIn(filled, ([1], [1, 1], [1, 2, 1], [3], [3, 3], [3, 3, 3]))
        self.assertEqual(depths, {1, 2, 3})

    def test_overgrown_maze(self):
        kind = maze.MAZE_YARD5_FUNCTION_NAME
        walls = {(y, "leaf") for y in range(4)}
        crawl = walls - {(0, "leaf")}
        jump = {(0, "leaf")}
        high = {(0, "leaf"), (1, "leaf")}
        short = {(0, "short_grass")}
        tall = {(0, "tall_grass[half=lower]"), (1, "tall_grass[half=upper]")}
        for seed, option in enumerate(maze.courtyard_options(kind)):
            face = maze.DIR_ORDER[seed % 4]
            room = maze._room_geometry(kind, face, (0, 0), *option)
            start, end = [door["cell"] for door in room["doors"]]
            for interior in (False, True):
                commands = maze.courtyard_ground_commands(
                    face, (0, 0), *option, random.Random(seed), kind, interior=interior)
                columns = {cell: set() for cell in room["interior"]}
                hatches = []
                for cmd in commands[1:]:
                    x, y, z = (int(v[1:]) for v in cmd.split()[1:4])
                    if "oak_trapdoor" in cmd:
                        self.assertEqual(y, 1)
                        direction = re.search(r"facing=(\w+)", cmd)[1]
                        dx, dz = maze.DIR_VECTORS[direction]
                        hatches.append(((x, z), (x-dx, z-dz)))
                    elif y >= 0:
                        block = "leaf" if "_leaves" in cmd else cmd.split()[-1].removeprefix("minecraft:")
                        columns[x, z].add((y, block))
                ground = (short, tall) if interior else (set(),)
                heights = {start: 0, end: 0}
                for cell, column in columns.items():
                    self.assertIn(column, (walls, crawl, jump, high, *ground))
                    if column != walls:
                        heights[cell] = len(column) if column in (jump, high) else 0
                self.assertIn(jump, columns.values())
                if interior:
                    self.assertIn(tall, columns.values())
                    self.assertIn(short, columns.values())

                def reach(origin, allow_crawl):
                    seen = {origin}
                    queue = [origin]
                    for x, z in queue:
                        for cell in ((x+1, z), (x-1, z), (x, z+1), (x, z-1)):
                            if cell in seen or cell not in heights:
                                continue
                            # В лаз входим и выходим на уровне земли.
                            crawling = columns.get(cell) == crawl or columns.get((x, z)) == crawl
                            if crawling and not allow_crawl:
                                continue
                            if abs(heights[cell] - heights[x, z]) <= (0 if crawling else 1):
                                seen.add(cell)
                                queue.append(cell)
                    return seen

                reachable = reach(start, False)
                self.assertEqual(end in reachable, not interior)
                self.assertIn(end, reach(start, True))
                self.assertIn(start, reach(end, True))
                self.assertEqual(len(hatches), 1)
                hatch, opening = hatches[0]
                self.assertEqual(columns[opening], crawl)
                self.assertEqual(columns[hatch], short if interior else set())
                self.assertNotIn(hatch, reachable)
                self.assertIn(hatch, reach(start, True))

    def test_trapdoor_access(self):
        def room(kind, *cells):
            return dict(type=kind, floor_y=0, doors=[dict(cell=(x, 0), used=True) for x in cells])

        def supply(x):
            return dict(room("warehouse", x), warehouse={"chests": [
                {"items": [("oak_trapdoor", 1)]}, {"items": [("arrow", 3)]}]})

        yard = maze.MAZE_YARD5_FUNCTION_NAME
        plan = [room(yard, 1, 2), room("corridor_type2", 1, 3, 4), supply(3), supply(4)]
        self.assertEqual(maze.distribute_trapdoors(plan), [(1, "после")])
        plan.append(room(maze.STAIRCASE_FUNCTION_NAME, 2))

        def upper(r):
            return dict(r, floor_y=maze.FLOOR_HEIGHT)

        middle = upper(supply(6))
        corridor = upper(room("corridor_type4", 2, 6, 7))
        upstairs = [corridor, upper(room(yard, 7, 8)), upper(supply(8))]
        for _ in range(2):
            self.assertFalse(maze.distribute_trapdoors(plan + upstairs + [middle]))
            self.assertEqual([c["items"] for c in middle["warehouse"]["chests"]],
                             [[("oak_trapdoor", 1)], [("arrow", 3), ("oak_trapdoor", 1)]])
        plan[-1].update(type=maze.STAIRCASE2_FUNCTION_NAME, face="east", origin=(0, 1))
        corridor["doors"][0]["extra_cells"] = [(3, 0)]
        self.assertFalse(maze.distribute_trapdoors(plan + upstairs + [middle]))
        for kind in ("bedroom", "library", "kitchen", "pantry", "barracks", "forge",
                     "laboratory", "armory"):
            with self.subTest(kind=kind):
                self.assertEqual(maze.distribute_trapdoors(plan + upstairs + [upper(room(kind, 6))]),
                                 [(1, "после"), (2, "до")])
        # Когда есть склад до лестницы, дополнительный люк наверху не нужен.
        local = room("corridor_type2", 2, 9, 10)
        plan[-1]["doors"][0]["cell"] = (9, 0)
        store = upper(supply(6))
        self.assertFalse(maze.distribute_trapdoors(plan + [local, supply(10)] + upstairs + [store]))
        self.assertEqual(store["warehouse"]["chests"][1]["items"], [("arrow", 3)])

    def test_random_overgrown_yards_have_warehouses(self):
        yard = maze.MAZE_YARD5_FUNCTION_NAME
        for levels, seed, count in product((1, 2, 3, 5), (42, 1, 2, 3), (9, 25)):
            with self.subTest(levels=levels, seed=seed, count=count):
                original = maze._floor_rooms(count, levels, random.Random(seed))
                floors = maze._place_overgrown_yards(original)
                self.assertTrue(any(yard in f.courtyards for f in floors))
                self.assertEqual(sum(len(f.courtyards) for f in original),
                                 sum(len(f.courtyards) for f in floors))
                available = False
                for floor in map(maze._warehouse_positions, floors):
                    sections = set(floor.warehouse_sections)
                    if floor.entrance == "warehouse":
                        sections.add(0)
                    for section in range(floor.courtyards.count(yard)):
                        self.assertTrue(available or section in sections)
                        available = False
                    available |= (floor.exit == "warehouse" or
                                  floor.courtyards.count(yard) in sections or
                                  ("warehouse" in floor.branches and yard not in floor.courtyards))

    def test_warehouse_two_floors_before_yard(self):
        def room(kind, level, *cells):
            return dict(type=kind, floor_y=level * maze.FLOOR_HEIGHT,
                        doors=[dict(cell=(x, 0), used=True) for x in cells])

        for dungeon in (False, True):
            entry, last = (2, 0) if dungeon else (0, 2)
            chest = {"items": []}
            rooms = [dict(room("warehouse", entry, 1), warehouse={"chests": [chest]}),
                     room(maze.STAIRCASE_FUNCTION_NAME, min(entry, 1), 1),
                     room("corridor_type2", 1, 1, 2),
                     room(maze.STAIRCASE_FUNCTION_NAME, min(1, last), 2),
                     room(maze.MAZE_YARD5_FUNCTION_NAME, last, 2, 3)]
            self.assertEqual(maze.distribute_trapdoors(rooms, dungeon=dungeon), [(last + 1, "после")])
            self.assertEqual(chest["items"], [("oak_trapdoor", 1)])

    def test_return_trapdoor_in_treasury_across_stairs(self):
        def room(kind, level, *cells):
            return dict(type=kind, floor_y=level * maze.FLOOR_HEIGHT,
                        doors=[dict(cell=(x, 0), used=True) for x in cells])

        for dungeon in (False, True):
            level = int(dungeon)
            treasury = maze.roll_treasury_layout(random.Random(42))
            rooms = [room(maze.MAZE_YARD5_FUNCTION_NAME, level, 1, 2),
                     room(maze.STAIRCASE_FUNCTION_NAME, 0, 2),
                     dict(room("treasury", 1 - level, 2), treasury=treasury)]
            self.assertEqual(maze.distribute_trapdoors(rooms, dungeon=dungeon), [(level + 1, "до")])
            self.assertTrue(any(("oak_trapdoor", 1) in c["items"] for c in treasury["chests"]))

    def test_warehouse_before_overgrown_yard(self):
        yard = maze.MAZE_YARD5_FUNCTION_NAME
        first, last = maze.planned_floors([
            [("warehouse", (10, 10), 1), (yard, (28, 28), 1)],
            [("library", (7, 7), 1), ("warehouse", (7, 7), 1), (yard, (28, 28), 1)],
        ], random.Random(42))
        first, last = map(maze._warehouse_positions, (first, last))
        self.assertIsNone(first.exit)
        self.assertIn("warehouse", first.branches)
        self.assertEqual(last.entrance, "warehouse")
        self.assertIn("library", last.branches)
        for count in (1, 2):
            floor = maze._warehouse_positions(maze.FloorRooms(
                ("warehouse",) * count, courtyards=(yard,), treasury=True))
            rng = random.Random(42)
            for _ in range(50):
                rooms = maze._try_plan_maze(count, "east", rng, floor_types=floor)
                if rooms:
                    break
            self.assertTrue(rooms)
            for room in rooms:
                room["floor_y"] = 0
            treasury = maze.roll_treasury_layout(rng)
            next(r for r in rooms if r["type"] == "treasury")["treasury"] = treasury
            for _ in range(2):
                self.assertEqual(maze.distribute_trapdoors(rooms), [])
            text = "\n".join(maze.treasury_structure_commands("east", (0, 0), treasury))
            self.assertEqual(text.count('id:"minecraft:oak_trapdoor",count:1,'), int(count == 1))

    def test_treasury_trapdoor_only_for_last_return(self):
        def room(kind, *cells):
            return dict(type=kind, floor_y=0, doors=[dict(cell=(x, 0), used=True) for x in cells])

        layout = maze.roll_treasury_layout(random.Random(42), include_lever=True)
        guide = next(c for c in layout["chests"] if "guide" in c)
        layout["chests"].remove(guide)
        layout["chests"].insert(0, guide)
        old_slots = guide["slots"].copy()
        yard = maze.MAZE_YARD5_FUNCTION_NAME
        rooms = [room(yard, 1, 2), room(yard, 2, 3), dict(room("treasury", 3), treasury=layout)]
        self.assertCountEqual(maze.distribute_trapdoors(rooms), [(1, "до"), (1, "после"), (1, "до")])
        self.assertEqual(guide["items"][-1], ("oak_trapdoor", 1))
        self.assertEqual(guide["slots"][:-2] + guide["slots"][-1:], old_slots)
        self.assertNotIn(guide["slots"][-2], old_slots + [guide["guide_slot"]])

    def test_automatic_trapdoor_retry(self):
        first, second = ([{}], 9), ([{}], 9)
        for retry in (None, Mock()):
            with self.subTest(retry=retry), patch.object(maze, "_search_floor_plans", return_value=[]), \
                    patch.object(maze, "_finish_maze_plan", side_effect=[first, second]), \
                    patch.object(maze, "distribute_trapdoors", side_effect=[[(1, "до")], []]), \
                    patch("sys.stderr") as stderr:
                result = maze._plan_maze_for_build(42, "east", 9, floors=1, retry=retry)
                self.assertIs(result, second)
                stderr.write.assert_not_called()
                if retry is not None:
                    retry.assert_not_called()

    def test_failed_trapdoor_retry_keeps_first_plan(self):
        first = ([{}], 9)
        retry = Mock(return_value=False)
        with patch.object(maze, "_search_floor_plans", side_effect=[[], maze.FloorPlanningError()]), \
                patch.object(maze, "_finish_maze_plan", return_value=first), \
                patch.object(maze, "distribute_trapdoors", return_value=[(1, "до")]):
            result = maze._plan_maze_for_build(42, "east", 9, floors=1, retry=retry)
        self.assertIs(result, first)
        retry.assert_called_once()

    def test_retry_missing_trapdoor(self):
        retry = Mock(return_value=True)
        progress = []
        def search(distribution, transitions, count, face, rng, color, report, *args, **kwargs):
            report(1000, 1000)
            return [[]]
        with patch.object(maze, "_search_floor_plans", side_effect=search), patch.object(
            maze, "distribute_trapdoors", side_effect=[[(1, "после")], [(1, "до")], []]
        ), patch.object(maze, "_finish_maze_plan", return_value=([], 0)):
            maze._plan_maze_for_build(42, "east", 9, floors=1, retry=retry,
                                      progress=lambda n, total: progress.append((n, total)))
        self.assertEqual(progress, [(1000, 1000), (2000, 2000), (3000, 3000)])
        self.assertEqual(retry.call_count, 1)
        self.assertIn("до двора на этаже 1", retry.call_args.args[0])

    def test_hedge_maze_type4(self):
        kind = maze.MAZE_YARD4_FUNCTION_NAME
        sizes = (13, 18, 23, 28, 33, 38, 42)
        options = maze.courtyard_options(kind)
        self.assertEqual(set(options), set(product(sizes, sizes, maze.COURTYARD_EXITS)))
        for seed, option in enumerate(options):
            face = maze.DIR_ORDER[seed % 4]
            room = maze._room_geometry(kind, face, (0, 0), *option)
            doors = {door["cell"] for door in room["doors"]}
            commands = maze.courtyard_ground_commands(face, (0, 0), *option, random.Random(seed), kind)
            self.assertTrue(commands[0].endswith("minecraft:grass_block"))
            trail, bushes, plants = set(), set(), set()
            for cmd in commands[1:]:
                x, y, z = (int(v[1:]) for v in cmd.split()[1:4])
                if "_leaves" in cmd:
                    bushes.add((x, y, z))
                elif cmd.endswith("minecraft:dirt_path"):
                    self.assertEqual(y, -1)
                    trail.add((x, z))
                else:
                    plants.add((x, z))
            interior = room["interior"]
            self.assertEqual(trail - interior, doors)
            hedge = {(x, z) for x, y, z in bushes}
            self.assertTrue(hedge)
            self.assertEqual(bushes, {(x, y, z) for x, z in hedge for y in range(4)})
            # Каждый проход образован полосой дёрна по обе стороны от тропинки.
            passages = {(x+i, z+j) for x, z in trail & interior
                        for i, j in product((-1, 0, 1), repeat=2)} & interior
            self.assertEqual(hedge, interior - passages)
            self.assertTrue(plants <= passages - trail)
            x0, z0 = min(interior)
            x1, z1 = max(interior)
            self.assertTrue(hedge <= interior)
            x0 += 2 if x1 - x0 + 1 == 42 else 0
            z0 += 2 if z1 - z0 + 1 == 42 else 0
            for x, z in hedge:
                self.assertTrue((x-x0) % 5 >= 3 or (z-z0) % 5 >= 3)
            pending = [next(iter(doors))]
            while pending:
                x, z = pending.pop()
                if (x, z) in trail:
                    trail.remove((x, z))
                    pending.extend(((x+1, z), (x-1, z), (x, z+1), (x, z-1)))
            self.assertFalse(trail)

    def test_hedge_maze_type3(self):
        from preview.maze_preview import surface_blocks

        kind = maze.MAZE_YARD3_FUNCTION_NAME
        options = maze.courtyard_options(kind)
        sizes = (10, 14, 18, 22, 26, 30, 34)
        self.assertEqual(set(options), set(product(sizes, sizes, maze.COURTYARD_EXITS)))
        self.assertEqual(set(maze.ROOM_SIZES[kind]), {(w, l) for w in sizes for l in sizes if w <= l})
        plants = set()
        for seed, option in enumerate(options):
            face = maze.DIR_ORDER[seed % 4]
            room = maze._room_geometry(kind, face, (0, 0), *option)
            doors = {door["cell"] for door in room["doors"]}
            commands = maze.courtyard_ground_commands(face, (0, 0), *option, random.Random(seed), kind)
            ground = [cmd for cmd in commands if cmd.endswith("minecraft:grass_block")]
            lawn = {(x, z) for x, y, z, _, _ in surface_blocks(ground, "") if y == -1}
            self.assertEqual(lawn, room["interior"] | doors)
            bushes = set()
            for cmd in commands:
                if "_leaves" in cmd:
                    bushes.add(tuple(int(v[1:]) for v in cmd.split()[1:4]))
                elif cmd not in ground:
                    plants.add(cmd.split()[-1].removeprefix("minecraft:"))
            hedge = {(x, z) for x, y, z in bushes}
            self.assertTrue(hedge)
            self.assertEqual(bushes, {(x, y, z) for x, z in hedge for y in range(3)})
            paths = room["interior"] - hedge
            squares = [{(x+i, z+j) for i in range(2) for j in range(2)} for x, z in paths]
            self.assertEqual(paths, set().union(*(square for square in squares if square <= paths)))
            paths.update(doors)
            pending = [next(iter(doors))]
            while pending:
                x, z = pending.pop()
                if (x, z) in paths:
                    paths.remove((x, z))
                    pending.extend(((x+1, z), (x-1, z), (x, z+1), (x, z-1)))
            self.assertFalse(paths)
        self.assertIn("short_grass", plants)
        self.assertIn("poppy", plants)

    def test_hedge_maze_type2(self):
        low, high = maze.MAZE_YARD_FUNCTION_NAME, maze.MAZE_YARD2_FUNCTION_NAME
        self.assertEqual(maze.courtyard_options(low), maze.courtyard_options(high))
        for seed, options in enumerate(maze.courtyard_options(high)):
            def ground(kind):
                return maze.courtyard_ground_commands(
                    "east", (0, 0), *options, random.Random(seed), kind
                )

            expected = ground(low)
            upper = []
            for command in expected:
                if "_leaves" in command:
                    parts = command.split()
                    parts[2] = "~1"
                    upper.append(" ".join(parts))
            self.assertCountEqual(ground(high), expected + upper)

        rng = random.Random(42)
        varieties = set()
        for kind in (low, high) * 4:
            commands = maze.courtyard_ground_commands("east", (0, 0), 7, 7, "far", rng, kind)
            leaves = {cmd.split()[-1] for cmd in commands if "_leaves" in cmd}
            self.assertEqual(len(leaves), 1)
            varieties.update(leaves)
        self.assertGreater(len(varieties), 1)

    def test_shooting_range_lanterns(self):
        from preview.maze_preview import block_map

        for width, length in maze.ROOM_SIZES[maze.SHOOTING_RANGE]:
            for dungeon in (False, True):
                blocks = block_map(maze.courtyard_ground_commands(
                    "east", (0, 0), length, width, 1, random.Random(42),
                    maze.SHOOTING_RANGE, dungeon=dungeon))
                expected = {(length+1, 1, z) for z in range(0, width-2, 4)} if dungeon else set()
                self.assertEqual({pos for pos, block in blocks.items() if block == "lantern"}, expected)
                for x, y, z in expected:
                    self.assertEqual(blocks[x, y-1, z], "oak_fence")

    def test_shooting_range(self):
        from preview.maze_preview import block_map

        kind = maze.SHOOTING_RANGE
        self.assertEqual(maze.ROOM_SIZES[kind], [(11, 17), (15, 21), (19, 25), (23, 29)])
        for length, width, offset in maze.courtyard_options(kind):
            room = maze._room_geometry(kind, "east", (0, 0), length, width, offset)
            door, = room["doors"]
            door["used"] = True
            self.assertTrue(0 < offset < width - 1)
            lines = maze._maze_room_commands([room], random.Random(42))
            blocks = block_map(lines)
            self.assertEqual(blocks[1, 0, 0], "oak_door")
            self.assertEqual(blocks[2, 1, -1], "oak_shelf")
            self.assertEqual(blocks[2, 0, 1], "chest")
            self.assertEqual("\n".join(lines).count('"minecraft:bow"'), 3)
            self.assertIn('"minecraft:arrow"', "\n".join(lines))
            lanes = (width - 3) // 4
            self.assertEqual(list(blocks.values()).count("target"), lanes)
            for lane in range(lanes):
                center = 3 - offset + 4 * lane
                for x in range(3, length+1):
                    self.assertEqual(blocks[x, -1, center], "dirt_path")
                for z in range(center-1, center+2):
                    for y in range(3):
                        expected = "target" if y == 1 and z == center else "hay_block"
                        self.assertEqual(blocks[length+1, y, z], expected)
                for x in range(5, length+1):
                    for z in (center-2, center+2):
                        self.assertEqual(blocks[x, 0, z], "oak_fence")
                    for z in range(center-1, center+2):
                        self.assertNotIn((x, 0, z), blocks)

    def test_courtyard_type5(self):
        from preview.maze_preview import surface_blocks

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

    def test_living_room_bookcases(self):
        counts, flowers = set(), set()
        for seed in range(32):
            for width in maze.LIVING_ROOM_SIZES:
                for length in maze.LIVING_ROOM_SIZES:
                    layout = maze.roll_living_room_layout(random.Random(seed), width, length)
                    left, right = maze.living_room_r_extents(width)
                    far = length + 1
                    free = {(2, right - 1), (far, left), (far, right - 1)}
                    counts.add(len(layout["bookcases"]))
                    face = list(maze.RIGHT_DIRECTIONS)[seed % 4]
                    lines = maze.living_room_structure_commands(face, (0, 0), layout)
                    for case in layout["bookcases"]:
                        f, r, flower = case["f"], case["r"], case["flower"]
                        free.remove((f, r))
                        start = maze.rel(face, f, 0, r)
                        end = maze.rel(face, f, 2, r + 1)
                        self.assertIn(f"fill {start} {end} minecraft:bookshelf", lines)
                        flowers.add(flower)
                        if flower:
                            top = maze.rel(face, f, 3, r)
                            self.assertIn(f"setblock {top} minecraft:potted_{flower}", lines)
                    self.assertEqual(sum("minecraft:potted_" in line for line in lines),
                                     sum(bool(case["flower"]) for case in layout["bookcases"]))
        self.assertEqual(counts, {1, 2, 3})
        self.assertIn(None, flowers)
        self.assertGreater(len(flowers), 2)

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
                    f"minecraft:chest[facing={face},type=single]"
                    '{Items:[{id:"minecraft:' + disc + '",count:1,Slot:0b}]}',
                ]
                for height, block in enumerate(blocks):
                    pos = maze.rel(face, 2, height, left, origin)
                    self.assertIn(f"setblock {pos} {block}", commands)

    def test_shared_jukebox_across_floors(self):
        rooms = [
            dict(type="living_room", face="east", origin=(0, 0), y=y, doors=[],
                 living_room=maze.roll_living_room_layout(random.Random(y), 10, 10))
            for y in (0, 8, 16)
        ]
        lines = maze._maze_room_commands(rooms, random.Random(1))
        self.assertEqual(sum("minecraft:jukebox" in line for line in lines), 1)
        self.assertFalse(any("minecraft:lever[" in line for line in lines))
        self.assertEqual(sum("minecraft:music_disc_" in line for line in lines), 1)
        self.assertFalse(any("minecraft:hopper" in line for line in lines))
        self.assertIn("setblock ~2 ~0 ~-5 minecraft:jukebox", lines)

    def test_living_room_balcony_only_above_first_floor(self):
        for level in (0, 1):
            floor = maze.FloorRooms(("living_room",), level=level)
            rooms = maze._try_plan_maze(1, "east", random.Random(0), floor_types=floor)
            room = next(r for r in rooms if r["type"] == "living_room")
            layout = room["living_room"]
            self.assertEqual(layout["balcony"], "far" if level else None)
            self.assertEqual("far" in layout["windows"], level == 0)
            self.assertEqual(bool(room["balcony_cells"]), level > 0)

    def test_living_room_balcony(self):
        counts = set()
        single_side = set()
        walls = set()
        for seed in range(60):
            layout = maze.roll_living_room_layout(random.Random(seed), 10, 12)
            extra = layout["extra_door"]
            balcony = layout["balcony"]
            openings = layout["windows"] + ([balcony] if balcony else [])
            counts.add(len(openings))
            self.assertNotIn(extra, openings)
            self.assertEqual(len(set(openings)), len(openings))
            if "far" in openings:
                self.assertEqual(balcony, "far")
            elif len(openings) == 1:
                single_side.add(bool(balcony))
            if len(openings) > 1:
                self.assertIsNotNone(balcony)
            if not balcony:
                continue
            walls.add(balcony)
            for face in maze.DIR_ORDER:
                origin = (3, -7)
                room = maze._room_geometry("living_room", face, origin, living_layout=layout)
                self.assertEqual(len(room["doors"]), 1 + bool(extra))
                self.assertEqual(len(room["balcony_cells"]), 18)
                self.assertTrue(room["balcony_cells"] <= room["protected"] & room["footprint"])
                commands = maze.living_room_structure_commands(face, origin, layout)
                from preview.maze_preview import surface_blocks
                blocks = {(x, y, z): m for x, y, z, _, m in surface_blocks(commands, "")}
                self.assertEqual(sum(blocks.get((x, 0, z)) == "stone_brick_wall"
                                     for x, z in room["balcony_cells"]), 10)
                supported = {(x, z) for x, z in room["balcony_cells"]
                             if blocks.get((x, -2, z)) == "stone_brick_stairs"}
                self.assertEqual(len(supported), 2)
                for x, z in room["balcony_cells"]:
                    expected = "stone_bricks" if (x, z) in supported else "stone_brick_slab"
                    self.assertEqual(blocks[x, -1, z], expected)
                self.assertEqual(sum("stone_brick_slab[type=top]" in c for c in commands), 1)
                inward = maze.living_room_wall_facing(face, balcony)
                supports = [c for c in commands if "stone_brick_stairs" in c]
                self.assertEqual(len(supports), 2)
                self.assertTrue(all(c.endswith(f"[half=top,facing={inward}]") for c in supports))
                for f, r in maze.living_room_wall_centers(12, 10)[balcony]:
                    for y, half in enumerate(("lower", "upper")):
                        pos = maze.rel(face, f, y, r, origin)
                        prefix = f"setblock {pos} minecraft:oak_door[half={half},"
                        self.assertTrue(any(c.startswith(prefix) for c in commands))
        self.assertEqual(walls, set(maze.LIVING_ROOM_WALLS))
        self.assertEqual(counts, {1, 2, 3})
        self.assertEqual(single_side, {False, True})

    def test_no_fill_under_balcony(self):
        layout = dict(length=10, width=10, extra_door=None, windows=["left"], balcony="far")
        room = maze._room_geometry("living_room", "east", (0, 0), living_layout=layout)
        room.update(y=14, floor_y=14, living_room=layout)
        living, deck = maze._separate_balconies([room])
        self.assertEqual(deck["type"], "balcony_type1")
        self.assertEqual(deck["footprint"], room["balcony_cells"])
        self.assertTrue(living["footprint"].isdisjoint(deck["footprint"]))
        for material in ("minecraft:stone_bricks", "minecraft:air"):
            commands = maze._fill_under_commands([living, deck], material)
            self.assert_base(commands, living["footprint"], -2, 11, material)

    def test_fill_under_corridor_type2(self):
        for size in range(3, 8):
            room = maze._room_geometry("corridor_type2", "east", (3, -7), size)
            room["y"] = 7
            self.assertFalse(maze._fill_under_commands([room], "stone", fill_under=False))
            for material in ("minecraft:stone_bricks", "minecraft:air"):
                self.assert_base(maze._fill_under_commands([room], material), room["footprint"], -2, 4, material)

    def test_corridor_supports_at_both_ends(self):
        for number in range(1, 6):
            for face in maze.DIR_ORDER:
                for side in ("left", "right"):
                    corridor = maze._room_geometry(
                        f"corridor_type{number}", face, (3, -7),
                        3 if number == 2 else 8, width=5, turn_side=side)
                    corridor["y"] = 7
                    free = dict.fromkeys(corridor["footprint"], -2)
                    anchors = {}
                    for door in corridor["doors"][:2]:
                        dx, dz = maze.DIR_VECTORS[door["dir"]]
                        for x, z in door["wall"]:
                            anchors[x+dx, z+dz] = [(2, 2)]
                    args = ([corridor], {0: free}, {})
                    self.assertFalse(maze._diagonal_supports(*args, {}, False))
                    build = maze._diagonal_supports(*args, anchors, False)
                    remove = maze._diagonal_supports(*args, anchors, True)
                    self.assertEqual(remove, [c.rsplit(" ", 1)[0] + " minecraft:air" for c in build])
                    stairs = [c for c in build if "stairs" in c]
                    self.assertEqual(len({c.split(" minecraft:")[0] for c in stairs}), len(stairs))
                    for door in corridor["doors"][:2]:
                        end = [c for c in stairs if f"facing={door['dir']}]" in c]
                        self.assertEqual(len(end), 3 if number == 2 else 6)
                        for c in end:
                            x, y, z = map(int, re.findall(r"~(-?\d+)", c))
                            dx, dz = maze.DIR_VECTORS[door["dir"]]
                            self.assertIn(y, (2, 3, 4))
                            self.assertIn((x+(y-2)*dx, z+(y-2)*dz), door["wall"])

    def test_corridor_supports_with_and_without_fill(self):
        corridor = maze._room_geometry("corridor_type1", "east", (0, 0), 8)
        corridor["y"] = 7
        lower = dict(type="bedroom", y=0, doors=[], protected={(5, 3), (5, 2)},
                     footprint={(5, 3), (5, 4)})
        walls = dict(type="bedroom", y=0, doors=[], protected=set(),
                     footprint={(x, z) for x in (0, 11) for z in range(-2, 3)})
        fill = maze._fill_under_commands
        self.assertFalse(fill([corridor], "stone"))
        self.assertFalse(fill([corridor, lower], "stone"))
        for enabled in (False, True):
            for rooms in ([corridor, walls], [corridor, lower, walls]):
                build = fill(rooms, "minecraft:stone_bricks", fill_under=enabled)
                self.assertEqual(sum("stairs" in c for c in build), 12)
                self.assertEqual(len(build), 20)
                self.assertEqual(fill(rooms, "minecraft:air", fill_under=enabled),
                                 [c.rsplit(" ", 1)[0] + " minecraft:air" for c in build])

    def test_maze_and_demaze_supports_without_fill(self):
        upper = maze._room_geometry("corridor_type1", "east", (0, 0), 8)
        upper["y"] = 7
        lower = maze._room_geometry("corridor_type1", "east", (-6, 0), 4)
        lower["y"] = 0
        rooms = [upper, lower]
        built = (0, {face: rooms for face in maze.DIR_ORDER})
        for generator, material in ((maze._maze_commands, "minecraft:stone_bricks"),
                                    (maze._demaze_commands, "minecraft:air")):
            commands, _ = generator(42, "east", None, built=built)
            supports = maze._fill_under_commands(rooms, material, fill_under=False)
            self.assertTrue(supports)
            for support in supports:
                self.assertTrue(any(c.endswith(" run " + support) for c in commands), support)

    def test_no_fill_or_supports_at_bridge_threshold(self):
        for face in maze.DIR_ORDER:
            dx, dz = maze.DIR_VECTORS[face]
            corridor = maze._room_geometry("corridor_type1", face, (0, 0), 8)
            bridge = maze._room_geometry(maze.BRIDGE_FUNCTION_NAME, face, (9*dx, 9*dz), 5)
            corridor["y"] = bridge["y"] = 7
            # Нижние стены позволяют поставить подпорки у обоих торцов.
            walls = dict(type="bedroom", y=0, doors=[], protected=set(), footprint={
                (x + maze.DIR_VECTORS[d["dir"]][0], z + maze.DIR_VECTORS[d["dir"]][1])
                for d in corridor["doors"] for x, z in d["wall"]
            })
            for enabled in (False, True):
                rooms = [corridor, bridge, walls]
                build = maze._fill_under_commands(rooms, "stone", fill_under=enabled)
                self.assertEqual(len(build), 10)
                stairs = [cmd for cmd in build if "stairs" in cmd]
                self.assertEqual(len(stairs), 6)
                self.assertTrue(all(f"facing={maze.OPPOSITE_DIRECTIONS[face]}]" in cmd
                                    for cmd in stairs))
                self.assertEqual(maze._fill_under_commands(rooms, "air", fill_under=enabled),
                                 [c.rsplit(" ", 1)[0] + " minecraft:air" for c in build])

    def test_corridor_between_filled_rooms(self):
        corridor = maze._room_geometry("corridor_type1", "east", (0, 0), 8)
        rooms = [corridor, maze._room_geometry("bedroom", "west", (2, 0)),
                 maze._room_geometry("bedroom", "east", (9, 0))]
        for room in rooms:
            room["y"] = 7
        build = maze._fill_under_commands(rooms, "minecraft:stone_bricks")
        for x in (1, 10):
            self.assertTrue(any(c.startswith(f"setblock ~{x} ~2 ~0 ") and "stairs" in c for c in build))
        for cmd in build:
            if cmd.startswith("fill ") and " ~-2 " in cmd:
                left, _, _, right, _, _ = map(int, re.findall(r"~(-?\d+)", cmd))
                self.assertTrue(right <= 1 or left >= 10)
        self.assertFalse(maze._fill_under_commands(rooms, "stone", fill_under=False))

    def test_corridor_supports_start_at_edge_of_lower_room(self):
        corridor = maze._room_geometry("corridor_type4", "north", (43, -6), 10)
        corridor["y"] = 14
        library = maze._room_geometry("library", "east", (33, -19), 10, 9)
        library["y"] = 7
        build = maze._fill_under_commands([corridor, library], "minecraft:stone_bricks")
        for x in (41, 45):
            for d in range(3):
                self.assertIn(f"setblock ~{x} ~{9+d} ~{-13+d} "
                              "minecraft:stone_brick_stairs[half=top,facing=north]", build)

    def test_window_replaces_whole_room_fill_with_diagonal_supports(self):
        for direction in maze.DIR_ORDER:
            dx, dz, rx, rz = maze.FACE_VECTORS[direction]

            def cell(f, r):
                return (dx*f + rx*r, dz*f + rz*r)

            for length in (8, 9):
                # Окно нижней комнаты смотрит навстречу подпоркам.
                lower = dict(type="bedroom", y=0, doors=[],
                             footprint={cell(f, r) for f in (length, length+1)
                                        for r in range(7)},
                             protected={cell(length, 3), cell(length-1, 3)})
                upper = dict(type="living_room", y=7, protected=set(), doors=[],
                             face="east", footprint={cell(f, r) for f in range(length)
                                                     for r in range(7)})
                rooms = [upper, lower]
                build = maze._fill_under_commands(rooms, "minecraft:stone_bricks")
                remove = maze._fill_under_commands(rooms, "minecraft:air")
                self.assertEqual(remove, [c.rsplit(" ", 1)[0] + " minecraft:air" for c in build])
                expected = []
                for r in (1, 5):
                    for step, f in enumerate(range(length // 2, length)):
                        x, z = cell(f, r)
                        y = 4 - step
                        expected.append(f"setblock ~{x} ~{y} ~{z} "
                                        f"minecraft:stone_brick_stairs[half=top,facing={direction}]")
                        if step:
                            expected.append(f"fill ~{x} ~{y+1} ~{z} ~{x} ~4 ~{z} minecraft:stone_bricks")
                self.assertCountEqual(build, expected)
                # Сдвигаем подпорку за границу защищённой полосы.
                lower["protected"] = {cell(length, 1), cell(length-1, 1)}
                clipped = maze._fill_under_commands(rooms, "minecraft:stone_bricks")
                self.assertTrue(set(expected[len(expected)//2:]).issubset(clipped))
                starts = {tuple(map(int, re.findall(r"~(-?\d+)", c)))
                          for c in clipped if c.startswith("setblock") and c.split()[2] == "~4"}
                for r in (3, 5):
                    x, z = cell(length // 2, r)
                    self.assertIn((x, 4, z), starts)

    def test_seed_2_living_room_supports_reach_library(self):
        # Геометрия гостиной и библиотеки на двух соседних этажах.
        living = dict(type="living_room", face="east", y=14, doors=[], protected=set(),
                      footprint={(x, z) for x in range(46, 58) for z in range(-19, -5)})
        library = maze._room_geometry("library", "east", (33, -19), 10, 9)
        library["y"] = 7
        build = maze._fill_under_commands([living, library], "minecraft:stone_bricks")
        steps = [cmd for cmd in build if "stone_brick_stairs" in cmd and cmd.split()[2] != "~4"]
        self.assertEqual(len(steps), 12)
        for z in (-17, -14):
            self.assertIn(f"setblock ~46 ~6 ~{z} minecraft:stone_brick_stairs[half=top,facing=west]", steps)

    def test_support_requires_wall_or_actual_fill(self):
        upper = dict(type="bedroom", y=7, face="east", doors=[], protected=set(),
                     footprint={(x, z) for x in range(8) for z in range(7)})
        lower = dict(type="bedroom", y=0, doors=[], protected={(8, 3), (7, 3)},
                     footprint={(8, 3), (9, 3)})
        rooms = [upper, lower]
        self.assertEqual(maze._fill_under_commands(rooms, "minecraft:stone_bricks"), [])
        self.assertEqual(maze._fill_under_commands(rooms, "minecraft:air"), [])
        # Одиночный столбец отбрасывается и не служит опорой.
        neighbor = dict(type="bedroom", y=7, doors=[], protected=set(), footprint={(8, 1)})
        rooms.append(neighbor)
        self.assertEqual(maze._fill_under_commands(rooms, "minecraft:stone_bricks"), [])
        neighbor["footprint"].update(product(range(8, 12), range(-1, 2)))
        self.assertEqual(maze._fill_under_commands(rooms, "minecraft:stone_bricks"), [])
        neighbor["footprint"].update((x, -2) for x in range(8, 12))
        build = maze._fill_under_commands(rooms, "minecraft:stone_bricks")
        # После отступа от стен подпорка уже не достаёт до соседнего основания.
        self.assert_base(build, neighbor["footprint"], -2, 4, "minecraft:stone_bricks")
        self.assertEqual(maze._fill_under_commands(rooms, "minecraft:air"),
                         [c.rsplit(" ", 1)[0] + " minecraft:air" for c in build])
        # Отменённое заполнение соседа опорой не считается.
        neighbor["footprint"].add((8, 2))
        self.assertEqual(maze._fill_under_commands(rooms, "minecraft:stone_bricks"), [])

    def test_supports_can_rest_on_each_other(self):
        def room(start, direction):
            return dict(type="bedroom", face=direction, y=7,
                        footprint={(x, z) for x in range(start, start + 8) for z in range(3)})

        def build(rooms, anchors=None, remove=False):
            gaps = {i: dict.fromkeys(r["footprint"], -2) for i, r in enumerate(rooms)}
            votes = {i: Counter([r["face"]]) for i, r in enumerate(rooms)}
            return maze._diagonal_supports(rooms, gaps, votes, anchors or {}, remove)

        pair = [room(0, "east"), room(8, "west")]
        commands = build(pair)
        self.assertEqual(sum("stone_brick_stairs" in c for c in commands), 8)
        self.assertCountEqual(commands, build(pair[::-1]))
        self.assertEqual(build(pair, remove=True),
                         [c.rsplit(" ", 1)[0] + " minecraft:air" for c in commands])
        self.assertFalse(build(pair[:1]))
        self.assertFalse(build(pair[1:]))
        self.assertFalse(build([pair[0], room(9, "west")]))

        # Первая упирается в кладку над ступенью второй, вторая — в стену.
        other = dict(type="bedroom", face="south", y=8,
                     footprint={(x, z) for x in range(7, 10) for z in range(-9, 3)})
        chain = [dict(pair[0], y=8), other]
        self.assertFalse(build(chain))
        anchored = build(chain, {(8, 3): [(0, 0)]})
        self.assertEqual(sum("stone_brick_stairs" in c for c in anchored), 10)
        self.assertCountEqual(anchored, build(chain[::-1], {(8, 3): [(0, 0)]}))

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

    def test_bedroom_torch_preserves_stair_wall(self):
        from preview.maze_preview import surface_blocks

        # Сид 2, подъём от большого двора к спальне.
        stairs = maze.generate_staircase_type3_commands("west", (8, -34), 4, 2)
        bedroom = maze.bedroom_structure_commands("west", (3, -34))
        torch = next(cmd for cmd in bedroom if "wall_torch" in cmd)
        self.assertTrue(torch.endswith(" keep"))
        command = f"execute positioned ~ ~2 ~ run {torch}"

        def material_at_torch(commands):
            return next(block for x, y, z, _, block in surface_blocks(commands, "")
                        if (x, y, z) == (3, 3, -35))

        self.assertEqual(material_at_torch([command]), "wall_torch")
        self.assertEqual(material_at_torch(stairs + [command]), "stone_bricks")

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
                    self.assertEqual(kinds.count("bedroom"), 1)

    def test_rooms_scale_courtyards_and_bridges(self):
        for rooms, yards, bridges in (
            (9, 13, [0, 1, 1, 1, 1]),
            (12, 13, [0, 1, 1]),
            (13, 14, [0, 2, 1]),
            (17, 15, [0, 2, 2]),
            (17, 15, [0]),
        ):
            rng = random.Random(42)
            specs = maze._floor_rooms(rooms, len(bridges), rng)
            kinds = [kind for spec in specs for kind in spec.courtyards]
            self.assertEqual(len(kinds), yards)
            self.assertEqual(set(kinds), set(maze.MAZE_COURTYARD_TYPES))
            self.assertEqual([spec.bridges for spec in specs], bridges)
            if rooms == 17:
                for spec in specs:
                    for _ in range(100):
                        plan = maze._try_plan_maze(rooms, "east", rng, floor_types=spec)
                        if plan:
                            break
                    self.assertTrue(plan)
                    counts = Counter(room["type"] for room in plan)
                    self.assertEqual(sum(counts[k] for k in maze.MAZE_BRIDGE_TYPES), spec.bridges)
                    for kind in maze.MAZE_COURTYARD_TYPES:
                        self.assertEqual(counts[kind], spec.courtyards.count(kind))

    def test_rooms_at_corridor_ends(self):
        rng = random.Random(42)
        for total, floors in ((9, 2), (9, 3), (11, 3)):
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
                    if role == "exit" and level == floors - 1:
                        kind = "treasury"
                    self.assertEqual(door["used"], kind is not None)
                    if kind:
                        self.assertTrue(any(
                            r["type"] == kind and r["doors"][0]["cell"] == door["cell"]
                            for r in plan
                        ))

    def test_stairs_at_route_ends_with_living_room(self):
        for level, stairs in ((0, 1), (1, 2), (1, 1)):
            with self.subTest(level=level, stairs=stairs):
                kinds = ("living_room", "bedroom", "library", "kitchen")
                floor = maze.FloorRooms((maze.STAIRCASE_FUNCTION_NAME,) * stairs + kinds, level=level)
                rooms = maze._try_plan_maze(4, "east", random.Random(0), floor_types=floor)
                self.assertIsNotNone(rooms)
                end = next(i for i, r in enumerate(rooms) if any(d["role"] == "exit" for d in r["doors"]))
                openings = {
                    frozenset(maze._door_cells(d)): i
                    for i, r in enumerate(rooms) if r["type"] == maze.CORRIDOR4_FUNCTION_NAME
                    for d in r["doors"] if d.get("extra_cells")
                }
                shafts = [openings[frozenset(maze._door_cells(r["doors"][0]))]
                          for r in rooms if r["type"] == maze.STAIRCASE_FUNCTION_NAME]
                self.assertEqual(len(shafts), stairs)
                if level:
                    self.assertEqual(shafts[0], 1)
                if stairs > level:
                    self.assertEqual(shafts[-1], max(openings.values()))
                    self.assertGreaterEqual(shafts[-1], end - 3)

    def test_repeated_hedges_between_stairs(self):
        floor = maze.FloorRooms((maze.STAIRCASE_FUNCTION_NAME,) * 2, level=1,
                                courtyards=(maze.MAZE_YARD_FUNCTION_NAME,) * 5)
        rng = random.Random(42)
        for _ in range(100):
            rooms = maze._try_plan_maze(2, "east", rng, floor_types=floor)
            if rooms:
                break
        self.assertTrue(rooms)
        positions = {
            frozenset(maze._door_cells(d)): i
            for i, r in enumerate(rooms) if r["type"] == maze.CORRIDOR4_FUNCTION_NAME
            for d in r["doors"] if d["used"] and d.get("extra_cells")
        }
        down, up = [positions[frozenset(maze._door_cells(r["doors"][0]))]
                    for r in rooms if r["type"] == maze.STAIRCASE_FUNCTION_NAME]
        section = rooms[down + 1:up]
        self.assertEqual(sum(r["type"] in maze.HEDGE_MAZES for r in section), 5)

    def test_connections_and_room_counts_1(self):
        self._check_connections_and_room_counts(1)

    def test_connections_and_room_counts_2(self):
        self._check_connections_and_room_counts(2)

    def test_connections_and_room_counts_3(self):
        self._check_connections_and_room_counts(3)

    def test_connections_and_room_counts_4(self):
        self._check_connections_and_room_counts(4)

    def _check_connections_and_room_counts(self, floors):
        with patch.object(maze, "_maze_worker_count", return_value=1):
            total, variants = maze._build_maze_variants(40 + floors, "east", maze.MAZE_MIN_ROOMS, floors=floors)
        self.assertEqual(total, {1: 9, 2: 11, 3: 13, 4: 16}[floors])
        stats = {}
        maze._maze_commands(40 + floors, "east", maze.MAZE_MIN_ROOMS, stats, built=(total, variants))
        arrows = Counter()
        buttons = 0
        doors = 0
        for room in variants["east"]:
            if room["type"] in ("armory", "warehouse", "library", "kitchen", "treasury"):
                for cmd in maze._room_build_commands(room, random.Random(42)):
                    for count in re.findall(r'minecraft:arrow",count:(\d+)', cmd):
                        arrows[room["floor_y"]] += int(count)
                    doors += room["type"] == "armory" and "minecraft:iron_door[half=lower" in cmd
                    if 'id:"minecraft:oak_button"' in cmd:
                        self.assertIn("minecraft:chest[", cmd)
                        self.assertEqual(cmd.count('id:"minecraft:oak_button"'), 1)
                        self.assertIn('id:"minecraft:oak_button",count:1,', cmd)
                        self.assertIn(maze.BUTTON_WALL, cmd)
                        buttons += 1
        self.assertEqual(buttons, doors)
        self.assertEqual(stats["maze"]["treasury_count"], 1)
        self.assertEqual(stats["maze"]["treasury_items"]["nether_star"], 1)
        self.assertEqual(stats["maze"]["treasury_items"]["written_book"], 1)
        self.assertEqual(stats["maze"]["warehouse_items"]["lever"], 1)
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
                hall, = [r for r in rooms if r["type"] == "treasury"]
                for lower in rooms:
                    if lower["floor_y"] < hall["floor_y"] and lower["footprint"] & hall["footprint"]:
                        self.assertLessEqual(maze._vertical_bounds(lower)[1], maze._vertical_bounds(hall)[0])
                required = {*maze.MAZE_ROOM_TYPES, *maze.MAZE_CORRIDOR_ROOM_TYPES}
                if floors == 1:
                    self.assertFalse(any(r["type"] in maze.STAIRCASE_TYPES for r in rooms))
                    self.assertEqual({r["y"] for r in rooms}, {0})
                else:
                    required.add(maze.STAIRCASE3_FUNCTION_NAME)
                self.assertFalse(required.difference(r["type"] for r in rooms))
                bridges = [r for r in rooms if r["type"] in maze.MAZE_BRIDGE_TYPES]
                self.assertEqual(sorted(r["y"] for r in bridges),
                                 [i * maze.FLOOR_HEIGHT for i in range(1, floors)])
                for bridge in bridges:
                    self.assertTrue(5 <= bridge["length"] <= 15)
                    self.assertEqual(len(bridge["interior"]), bridge["width"] * bridge["length"])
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
                self.assertEqual(kinds["library"] + kinds["warehouse"], total - floors - (maze.MAZE_MIN_ROOMS - 3))
                for level in range(floors):
                    self.assertEqual(sum(r["type"] == "bedroom" and r["floor_y"] == level * maze.FLOOR_HEIGHT
                                         for r in rooms), 1)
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
                # Коридоры и дворы основной цепочки идут в порядке обхода.
                positions = {
                    (r["y"], frozenset(maze._door_cells(d))): i
                    for i, r in enumerate(rooms) if r["type"] == maze.CORRIDOR4_FUNCTION_NAME
                    for d in r["doors"] if d["used"] and d["extra_cells"]
                }
                expected = Counter()
                for room in rooms:
                    cells = frozenset(maze._door_cells(room["doors"][0]))
                    if room["type"] in ("living_room", *maze.SPIRAL_STAIRCASE_TYPES):
                        expected[room["y"], cells] += 1
                    if room["type"] in maze.SPIRAL_STAIRCASE_TYPES:
                        y = room["y"]
                        up = positions[y, cells]
                        self.assertTrue(all(i < up for i, r in enumerate(rooms)
                                            if r["y"] == y and r["type"] in maze.HEDGE_MAZES))
                        if room["type"] == maze.STAIRCASE2_FUNCTION_NAME:
                            x, z = room["origin"]
                            fx, fz, rx, rz = maze.FACE_VECTORS[room["face"]]
                            cells = frozenset(
                                (x + f * fx - rx, z + f * fz - rz) for f in (2, 3)
                            )
                        y += maze.FLOOR_HEIGHT
                        expected[y, cells] += 1
                        down = positions[y, cells]
                        self.assertTrue(all(i > down for i, r in enumerate(rooms)
                                            if r["y"] == y and r["type"] in maze.HEDGE_MAZES))
                self.assertEqual(openings, expected)


if __name__ == "__main__":
    unittest.main()
