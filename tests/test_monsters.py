import json
import random
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import minotaurus as maze


class MonsterTests(unittest.TestCase):
    def commands(self, kind, seed=42, extra=()):
        room = {"type": kind, "y": 7, "interior": {(x, z) for x in range(2) for z in range(2)}}
        commands = ["fill ~0 ~6 ~0 ~1 ~6 ~1 minecraft:oak_planks", *extra]
        return maze._monster_commands([room], commands, seed, "east", interior=False)

    def test_settings(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "settings.json"
            settings = maze._load_gui_settings(path)
            self.assertFalse(settings["monsters"])
            maze._save_config(path, dict(settings, monsters=True))
            self.assertTrue(maze._load_gui_settings(path)["monsters"])

    def test_difficulty_settings(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "settings.json"
            for value in ("easy", "normal", "hard", "unknown", []):
                maze._save_config(path, {"difficulty": value})
                expected = value if isinstance(value, str) and value in maze.DIFFICULTIES else "normal"
                self.assertEqual(maze._load_gui_settings(path)["difficulty"], expected)

    def test_easy_overrides_manual_traits(self):
        room = {"type": "library", "y": 7, "interior": {(0, 0)},
                "monsters": [("zombie", 1, "none", "none", "guard")]}
        lines = maze._monster_commands([room], ["setblock ~0 ~6 ~0 minecraft:stone"], 42,
                                      "east", interior=False, difficulty="easy")
        self.assertIn("minotaurus_trait_lazy", lines[0])
        self.assertIn('follow_range",base:8.0d', lines[0])
        self.assertIn("-0.4 add_multiplied_base", lines[1])

    def test_hard_gear(self):
        for mob in maze.MONSTER_LABELS.keys() - maze.UNARMED_MONSTERS:
            counts = set()
            for seed in range(20):
                nbt = maze._monster_nbt(mob, random.Random(seed), "none", "none", difficulty="hard")
                self.assertTrue(any(all(item in nbt for item in maze.MONSTER_ARMOR[material])
                                    for material in ("iron", "diamond")))
                counts.add(nbt.count("minecraft:enchantments"))
                if mob == "pillager":
                    self.assertIn("minecraft:crossbow", nbt)
                elif mob not in maze.CASTER_ATTACKS:
                    self.assertRegex(nbt, r"minecraft:(iron|diamond)_(axe|sword)")
            self.assertEqual(counts, {2, 3})

    def test_boss_difficulty(self):
        for mode, hp in (("easy", 200), ("normal", 200), ("hard", 400)):
            lines = maze.generate_courtyard_commands(42, "east", maze.MINOTAUR_YARD,
                                                     monsters=True, difficulty=mode)
            boss = next(line for line in lines if "minotaurus_boss" in line)
            self.assertIn(f"Health:{hp}.0f", boss)
            self.assertIn(f'max_health",base:{hp}.0d', boss)
            functions = maze._boss_functions(False, mode)
            self.assertIn(f"max {hp}", " ".join(functions["boss_create"][0]))
            update = " ".join(functions["boss_update"][0])
            if mode == "easy":
                self.assertIn("minotaurus_trait_lazy", boss)
                self.assertNotIn("boss_rage", update)
                self.assertNotIn("boss_rage", functions)
            else:
                self.assertIn(f"matches ..{hp * 500}", update)

    def test_shooting_range_archers(self):
        counts = set()
        for seed in range(20):
            lines = maze.generate_courtyard_commands(seed, "east", maze.SHOOTING_RANGE, monsters=True)
            mobs = [line for line in lines if line.startswith("summon minecraft:skeleton ")]
            counts.add(len(mobs))
            for line in mobs:
                self.assertIn("summon minecraft:skeleton ", line)
                self.assertIn('mainhand:{id:"minecraft:bow"', line)
                self.assertIn("unbreakable", line)
        self.assertEqual(counts, {3, 4, 5})

    def test_fountain(self):
        from preview.maze_preview import block_map

        kind = maze.COURTYARD5_FUNCTION_NAME
        for size, count in enumerate((1, 1, 2, 2, 3, 3, 4, 4, 5), 7):
            for face, dungeon in (("east", False), ("north", True)):
                options = (size, size, ("far", "left", "right"))
                with patch.object(maze, "courtyard_options", return_value=[options]):
                    lines = maze.generate_courtyard_commands(42, face, kind, dungeon=dungeon, monsters=True)
                blocks = block_map(lines)
                mobs = [line for line in lines if line.startswith("summon minecraft:drowned ")]
                self.assertEqual(len(mobs), count)
                cells = set()
                for line in mobs:
                    x, y, z = (float(v[1:]) for v in line.split()[2:5])
                    self.assertEqual(y, 0)
                    x, z = x - .5, z - .5
                    self.assertEqual(blocks[x, -1, z], "soul_sand" if size <= 8 else "sea_lantern")
                    self.assertIn(blocks.get((x, 0, z)), (None, "water"))
                    self.assertIn("unbreakable", line)
                    cells.add((x, z))
                self.assertEqual(len(cells), count)

    def test_training_hall(self):
        from preview.maze_preview import block_map

        dummies, torches, skeletons = set(), set(), set()
        for dungeon in (False, True):
            for seed in range(20):
                lines = maze.generate_courtyard_commands(
                    seed, "east", maze.TRAINING_HALL, dungeon=dungeon, monsters=True)
                blocks = block_map(lines)
                stands = [(x, z) for (x, y, z), b in blocks.items() if b == "carved_pumpkin"]
                dummies.add(len(stands))
                for x, z in stands:
                    self.assertEqual(blocks[x, 1, z], "hay_block")
                    front = 2 if z > 0 else -2
                    for i in range(x-1, x+2):
                        self.assertEqual(blocks[i, -1, front], "gravel" if dungeon else "dirt_path")
                        self.assertNotIn((i, 0, front), blocks)
                lights = list(blocks.values()).count("wall_torch")
                if dungeon:
                    torches.add(lights)
                else:
                    self.assertEqual(lights, 0)
                mobs = [line for line in lines if line.startswith("summon minecraft:skeleton ")]
                skeletons.add(len(mobs))
                for line in mobs:
                    self.assertRegex(line, r'mainhand:{id:"minecraft:[a-z]+_sword"')
        self.assertEqual(dummies, {3, 4, 5})
        self.assertEqual(torches, {1, 2})
        self.assertEqual(skeletons, {2, 3, 4, 5})

    def test_room_rules(self):
        for kind in (*maze.MAZE_ROOM_TYPES, *maze.MAZE_COURTYARD_TYPES, "pantry"):
            with self.subTest(kind=kind):
                if kind in (maze.SHOOTING_RANGE, maze.TRAINING_HALL, maze.COURTYARD5_FUNCTION_NAME):
                    continue  # Проверены отдельно.
                if kind == "bedroom":
                    self.assertIsNone(maze._default_monster(kind, random.Random(42)))
                    self.assertFalse(self.commands(kind))
                    continue
                allowed = {
                    maze.MINOTAUR_YARD: {"ravager"},
                    "laboratory": {"witch"},
                    "pantry": {"stray"},
                    "forge": {"zombie_villager"}, "living_room": {"zombie_villager"}, "barracks": {"zombie_villager"},
                    "warehouse": {"spider", "cave_spider"}, "library": {"cave_spider"},
                }.get(kind, {"husk", "skeleton"} if kind in maze.MAZE_COURTYARD_TYPES else {"skeleton", "zombie"})
                if kind in maze.HEDGE_MAZES:
                    allowed = {"cave_spider"} if kind in (maze.MAZE_YARD_FUNCTION_NAME, maze.MAZE_YARD2_FUNCTION_NAME) else {"spider"}
                seen = set()
                for seed in range(20):
                    command = next(line for line in self.commands(kind, seed) if line.startswith("summon "))
                    mob = command.split()[1].removeprefix("minecraft:")
                    seen.add(mob)
                    if mob == "stray":
                        self.assertIn('mainhand:{id:"minecraft:bow"', command)
                    self.assertIn(maze.MONSTER_TAG, command)
                    self.assertNotIn("netherite", command)
                    self.assertEqual("mainhand:" in command, mob not in maze.UNARMED_MONSTERS | maze.CASTER_ATTACKS.keys())
                    self.assertEqual("equipment:" in command, mob not in maze.UNARMED_MONSTERS)
                self.assertEqual(seen, allowed)

    def test_pantry_monster_plan(self):
        room = {"type": "pantry", "interior": {(0, 0), (1, 0)}}
        floor = ["fill ~0 ~-1 ~0 ~1 ~-1 ~0 minecraft:stone"]
        for groups, expected in (([], "stray"), ([("zombie", 1)], "zombie")):
            maze._assign_monsters([room], [("pantry", None, 1, groups)])
            lines = maze._monster_commands([room], floor, 42, "east", interior=False)
            self.assertEqual([line.split()[1] for line in lines], [f"minecraft:{expected}"])

    def test_room_population(self):
        rng = random.Random(42)
        for length in maze.BARRACKS_LENGTHS:
            room = maze._room_geometry("barracks", "east", (0, 0), length, 8)
            room["barracks"] = maze.roll_barracks_layout(rng, length)
            beds = room["barracks"]["beds"]
            for bed in beds:
                armor = [item for item, _ in bed["items"]
                         if item.endswith(("_helmet", "_chestplate", "_leggings", "_boots"))]
                self.assertTrue(armor)
                self.assertTrue(all(item.startswith(("leather_", "chainmail_")) for item in armor))
            commands = maze._maze_room_commands([room], rng)
            mobs = maze._monster_commands([room], commands, 42, "east", interior=True)
            self.assertEqual(sum(m.startswith("summon minecraft:zombie_villager ") for m in mobs),
                             len(beds) // 2)
        for width in maze.LIBRARY_SIZES:
            for length in maze.LIBRARY_SIZES:
                room = maze._room_geometry("library", "east", (0, 0), length, width)
                room["library"] = maze.roll_library_layout(rng, width, length)
                commands = maze._maze_room_commands([room], rng)
                mobs = maze._monster_commands([room], commands, 42, "east", interior=True)
                self.assertEqual(sum(m.startswith("summon minecraft:cave_spider ") for m in mobs),
                                 (width * length + 24) // 25)

    def test_room_equipment(self):
        counts = set()
        for seed in range(20):
            guests = self.commands("living_room", seed)
            counts.add(len(guests))
            for line in guests:
                self.assertIn("summon minecraft:zombie_villager ", line)
                self.assertIn("diamond_sword", line)
                for item in maze.MONSTER_ARMOR["golden"]:
                    self.assertIn(item, line)
            for kind in ("armory", "forge", "warehouse"):
                line, init = self.commands(kind, seed)
                self.assertIn("home_radius:6", line)
                self.assertIn("guard_init", init)
                if kind == "warehouse":
                    continue
                material = "diamond" if "diamond_helmet" in line else "iron"
                for item in maze.MONSTER_ARMOR[material]:
                    self.assertIn(item, line)
                weapon = "axe" if kind == "forge" else "sword"
                self.assertIn(f"{material}_{weapon}", line)
        self.assertEqual(counts, {1, 2, 3})

    def test_traits_plan(self):
        for mob in maze.MONSTER_LABELS:
            for trait in maze.TRAITS:
                monster = maze._PlanMonster(mob, trait=trait)
                monster.adapt("library")
                row = ("library", None, 1, [monster.entry()])
                room, = maze._editable_floor(json.loads(json.dumps([row])))
                self.assertEqual(room.entry(), row)
        with self.assertRaises(ValueError):
            maze._plan_row(("library", None, 1, [("zombie", 1, "none", "none", "bad")]))
        room = {"type": "armory", "interior": {(0, 0)}, "monsters": [("skeleton", 1, "bow", "none", "normal")]}
        floor = ["setblock ~ ~-1 ~ minecraft:stone"]
        line, = maze._monster_commands([room], floor, 1, "east", interior=False)
        self.assertNotIn("home_radius", line)
        self.assertNotIn("follow_range", line)
        room.update(type="library", monsters=[("skeleton", 1)])
        line, = maze._monster_commands([room], floor, 1, "east", interior=False)
        self.assertIn('minecraft:follow_range",base:48.0d', line)
        self.assertIn("Зоркий", maze._monster_tooltip("skeleton", line))

    def test_dead_end_zombie(self):
        for kind in ("corridor_type1", "corridor_type2"):
            room = maze._room_geometry(kind, "east", (0, 0), 5)
            room["doors"][0]["used"] = True
            commands = maze._maze_room_commands([room], random.Random(1), interior=True)
            zombie, speed = maze._monster_commands([room], commands, 1, "east", interior=True)
            self.assertTrue(zombie.startswith("summon minecraft:zombie "))
            self.assertIn('minecraft:follow_range",base:8.0d', zombie)
            self.assertIn("-0.4 add_multiplied_base", speed)
            room["doors"][1]["role"] = "exit"
            self.assertFalse(maze._monster_commands([room], commands, 1, "east", interior=True))
            room["doors"][1].update(role=None, used=True)
            self.assertFalse(maze._monster_commands([room], commands, 1, "east", interior=True))

    def test_minotaur_yard_only_spawns_boss(self):
        kind = maze.MINOTAUR_YARD
        room = maze._room_geometry(kind, "east", (0, 0), 40, 40, "left")
        standalone = maze.generate_courtyard_commands(42, "east", kind, monsters=True)
        maze_lines = maze._maze_variant_commands([room], 42, "east", 0, monsters=True)
        for lines in (standalone, maze_lines):
            boss, = [line for line in lines if maze.MONSTER_TAG in line and "summon minecraft:" in line]
            self.assertIn("summon minecraft:ravager ", boss)
            self.assertIn(maze.BOSS_TAG, boss)

    def test_yard_spider_density(self):
        for size in (10, 11, 20, 25):
            room = {"type": maze.COURTYARD_FUNCTION_NAME,
                    "interior": {(x, z) for x in range(size) for z in range(size)}}
            floor = [f"fill ~0 ~-1 ~0 ~{size-1} ~-1 ~{size-1} minecraft:stone"]
            lines = maze._monster_commands([room], floor, 42, "east", interior=False)
            spiders = [line for line in lines if line.startswith("summon minecraft:spider ")]
            self.assertEqual(len(spiders), (size * size + 99) // 100)
            self.assertEqual(sum("trait_swift" in line for line in spiders), len(spiders) // 3)
            self.assertEqual(sum("0.4 add_multiplied_base" in line for line in lines), len(spiders) // 3)
            room["monsters"] = [("spider", 1, "random", "random", "steady")]
            line, = maze._monster_commands([room], floor, 42, "east", interior=False)
            self.assertIn("knockback_resistance", line)

    def test_courtyard_skeleton_armor(self):
        for kind in (*maze.MAZE_COURTYARD_TYPES, "library"):
            room = {"type": kind, "interior": {(0, 0)}, "monsters": [("skeleton", 1)]}
            for seed in range(20):
                line, = maze._monster_commands([room], ["setblock ~ ~-1 ~ minecraft:stone"],
                                               seed, "east", interior=False)
                if kind == "library":
                    self.assertNotIn("unbreakable", line)
                    continue
                self.assertRegex(line, r'head:\{id:"minecraft:\w+_helmet",count:1,components:\{"minecraft:unbreakable":\{\}')
                for slot in ("chest", "legs", "feet"):
                    self.assertIn(slot + ":", line)
                self.assertEqual(line.count("unbreakable"), 1)
                self.assertNotIn("netherite", line)

    def test_spider_aggression_datapack(self):
        variants = {face: [maze._room_geometry("corridor_type1", face, (0, 0), length=3)]
                    for face in maze.DIR_ORDER}
        with TemporaryDirectory() as folder, patch.object(
            maze, "_build_maze_variants", return_value=(0, variants)
        ):
            root = Path(folder)
            tick = root / "data/minecraft/tags/function/tick.json"
            functions = root / "data/minotaurus/function"
            maze.write_datapack(root, seed=42, monsters=True)
            self.assertIn("minotaurus:spiders", json.loads(tick.read_text())["values"])
            guard = (functions / "guard_init.mcfunction").read_text()
            for i in range(3):
                self.assertIn(f"home_pos[{i}] int 1 run data get entity @s Pos[{i}] 1", guard)
            self.assertNotIn("minotaurus:guard_init", json.loads(tick.read_text())["values"])
            controller = (functions / "spiders.mcfunction").read_text()
            for mob in ("spider", "cave_spider"):
                self.assertIn(f"type=minecraft:{mob},tag={maze.MONSTER_TAG}", controller)
            target = (functions / "spider_target.mcfunction").read_text()
            self.assertIn("execute on target run return 0", target)
            self.assertIn("damage @s 0 minecraft:generic by @p[gamemode=!creative,gamemode=!spectator", target)
            maze.write_datapack(root, seed=42, monsters=False)
            self.assertNotIn("minotaurus:spiders", json.loads(tick.read_text())["values"])

    def test_hedge_spiders(self):
        for kind in maze.HEDGE_MAZES:
            for interior in (False, True):
                with self.subTest(kind=kind, interior=interior):
                    option = maze.courtyard_options(kind)[0]
                    room = maze._room_geometry(kind, "east", (0, 0), *option)
                    commands = maze._maze_room_commands([room], random.Random(42), interior=interior)
                    lines = maze._monster_commands([room], commands, 42, "east", interior=interior)
                    spiders = [line for line in lines if line.startswith("summon ")]
                    self.assertEqual(len(spiders), (len(room["interior"]) + 99) // 100)
                    spider = spiders[0]
                    if maze.HEDGE_MAZES[kind][0] == 1:
                        self.assertTrue(spider.startswith("summon minecraft:cave_spider "))
                        self.assertEqual(spider.split()[3], "~0")
                    else:
                        self.assertTrue(spider.startswith("summon minecraft:spider "))

    def test_clearance_and_roof(self):
        furniture = "fill ~0 ~7 ~0 ~1 ~8 ~1 minecraft:bookshelf"
        roof = "fill ~0 ~11 ~0 ~1 ~11 ~1 minecraft:stone_bricks"
        self.assertFalse(self.commands("bedroom", extra=[furniture]))
        spider, = self.commands("bedroom", extra=[furniture, roof])
        self.assertIn("run summon minecraft:spider ~1 ~12 ~1 ", spider)
        self.assertFalse(self.commands("bedroom", extra=[
            furniture, roof, "setblock ~0 ~16 ~0 minecraft:stone_bricks"]))
        narrow, init = self.commands("warehouse", extra=["setblock ~0 ~7 ~0 minecraft:chest"])
        self.assertIn("minecraft:cave_spider", narrow)
        self.assertIn("guard_init", init)

    def test_maze_switch_and_cleanup(self):
        variants = {}
        for face in maze.DIR_ORDER:
            room = maze._room_geometry("bedroom", face, (0, 0))
            room.update(y=0, bed_color="red", torches=1, chest_loot=maze.roll_chest_loot(random.Random(1)),
                        armor_loot=maze.roll_armor_loot(random.Random(2)))
            variants[face] = [room]
        for interior in (False, True):
            args = (42, 1, (1, variants), False)
            normal = maze.maze_functions(*args, interior=interior)
            enabled = maze.maze_functions(*args, interior=interior, monsters=True)
            self.assertNotIn(maze.MONSTER_TAG, str(normal))
            self.assertIn(maze.MONSTER_TAG, str(enabled["demaze"][0]))
            for face, lines in enabled["maze"][1].items():
                self.assertEqual(normal["maze"][1][face], lines[:-1])
                self.assertIn("run summon minecraft:spider ", lines[-1])

    def test_plan_round_trip(self):
        plan = [[("library", (5, 7), 2, [("zombie", 2), ("skeleton", 1)]),
                 ("library", None, 1, []), ("bedroom", None, 1)]]
        with TemporaryDirectory() as folder:
            path = Path(folder) / "room-plan.json"
            plans = {"План": maze.SavedRoomPlan(plan)}
            maze.save_room_plans(path, plans, "План")
            self.assertEqual(maze.load_room_plans(path), (plans, "План"))
        self.assertEqual(maze.plan_count(plan), 4)
        for group in [("creeper", 1), ("zombie", 0), ("spider", True)]:
            with self.assertRaises(ValueError):
                maze.plan_count([[("bedroom", None, 1, [group])]])

    def test_legacy_bedroom_monsters(self):
        rows = [("bedroom", None, 1, [("zombie", 1)])]
        self.assertEqual(maze.plan_count([rows]), 1)
        room = {"type": "bedroom", "interior": {(0, 0)}}
        maze._assign_monsters([room], rows)
        self.assertEqual(maze._monster_commands([room], ["setblock ~ ~-1 ~ minecraft:oak_planks"],
                                                42, "east", interior=False), [])

    def test_plan_monsters_per_room(self):
        rows = [("library", None, 2, [("skeleton", 2), ("zombie", 1)]),
                ("library", None, 1, [])]
        rooms = [maze._room_geometry("library", "east", (0, z), 5, 5) for z in (0, 10, 20)]
        for room in rooms:
            room.update(y=0, library=maze.roll_library_layout(random.Random(1), 5, 5))
        maze._assign_monsters(rooms, rows)
        self.assertIsNone(rooms[2]["monsters"])
        for face in maze.DIR_ORDER:
            variant = maze._transform_placements(rooms, "east", face, (0, 0))
            commands = maze._maze_variant_commands(variant, 42, face, 3, interior=False, monsters=True)
            inside = [line.split() for line in commands if line.startswith("summon ")]
            self.assertEqual([tokens[1] for tokens in inside[:6]],
                             ["minecraft:skeleton", "minecraft:skeleton", "minecraft:zombie"] * 2)
            self.assertEqual(len(inside), 7)
            self.assertEqual(len({tuple(tokens[2:5]) for tokens in inside}), 7)

    def test_reserve_space_for_each_monster(self):
        room = {"type": "warehouse", "interior": {(x, z) for x in range(3) for z in range(3)},
                "monsters": [("spider", 2), ("cave_spider", 10)]}
        lines = maze._monster_commands([room], ["fill ~0 ~-1 ~0 ~2 ~-1 ~2 minecraft:oak_planks"],
                                       42, "east", interior=False)
        self.assertEqual(sum(line.startswith("summon ") for line in lines), 6)
        self.assertEqual(sum("minecraft:spider " in line for line in lines), 1)

    def test_loot_equipment_and_gems(self):
        tables = maze._monster_loot_tables()
        weapon, armor, gems = tables["monster"]["pools"]
        self.assertEqual(gems["rolls"], 1)
        self.assertEqual([(e["name"], e["weight"]) for e in gems["entries"]], [
            ("minecraft:gold_nugget", 40), ("minecraft:lapis_lazuli", 25),
            ("minecraft:gold_ingot", 20), ("minecraft:emerald", 10), ("minecraft:diamond", 5),
        ])
        for pool, slots in ((weapon, "weapon.mainhand"), (armor, "armor.*")):
            entry, = pool["entries"]
            self.assertEqual(entry["type"], "minecraft:slots")
            self.assertEqual(entry["slot_source"]["slots"], slots)
            clear, *rules = entry["modifier"]
            self.assertIn("!minecraft:unbreakable", clear["components"])
            for rule in rules:
                maximum = rule["item_filter"]["components"]["minecraft:max_damage"]
                damage = rule["on_pass"]["damage"]
                for limit in ("min", "max"):
                    remaining = maximum - int((1 - damage[limit]) * maximum)
                    self.assertGreaterEqual(remaining / maximum, .02)
                    self.assertLessEqual(remaining / maximum, .10)
        common, arrows = tables["skeleton"]["pools"]
        self.assertEqual(common["entries"][0]["value"], "minotaurus:monster")
        arrow, = arrows["entries"]
        self.assertEqual(arrow["name"], "minecraft:arrow")
        quantity, permission = arrow["modifier"]
        self.assertEqual(permission, {
            "type": "minecraft:set_components",
            "components": {"minecraft:can_break": {"blocks": "minecraft:decorated_pot"}},
        })
        self.assertEqual(quantity["type"], "minecraft:set_count")
        self.assertEqual(quantity["count"], {"type": "minecraft:uniform", "min": 1, "max": 9})

    def test_monster_loot_and_enchantments(self):
        for mob in maze.MONSTER_LABELS:
            nbt = maze._monster_nbt(mob, random.Random(42))
            table = "skeleton" if mob in ("skeleton", "stray") else "monster"
            self.assertIn(f'DeathLootTable:"minotaurus:{table}"', nbt)
            if mob not in maze.UNARMED_MONSTERS:
                self.assertEqual(nbt.count(":0.0f"), nbt.count("count:1"))
        for slot, item, enchantment in (("head", "iron_helmet", "protection"),
                                        ("mainhand", "bow", "power"),
                                        ("mainhand", "diamond_axe", "sharpness")):
            items = [maze._monster_item(slot, item, random.Random(seed), False) for seed in range(50)]
            self.assertTrue(any(f'"minecraft:{enchantment}"' in nbt for nbt in items))
            self.assertTrue(any("enchantments" not in nbt for nbt in items))

    def test_planned_equipment(self):
        groups = [("skeleton", 2, "bow", "diamond"), ("zombie", 1, "iron_axe", "none"),
                  ("husk", 1, "none", "chainmail"), ("zombie_villager", 1, "none", "none")]
        plan = [[("library", (5, 7), 1, groups)]]
        with TemporaryDirectory() as folder:
            path = Path(folder) / "room-plan.json"
            maze.save_room_plans(path, {"Тест": maze.SavedRoomPlan(plan)}, "Тест")
            plans, name = maze.load_room_plans(path)
            self.assertEqual(plans[name].floors, plan)
        room = {"type": "library", "interior": {(x, z) for x in range(5) for z in range(7)}}
        maze._assign_monsters([room], plans[name].floors[0])
        lines = maze._monster_commands([room], ["fill ~ ~-1 ~ ~4 ~-1 ~6 minecraft:oak_planks"],
                                       42, "east", interior=False)
        self.assertEqual(len(lines), 5)
        for line in lines[:2]:
            self.assertIn('mainhand:{id:"minecraft:bow"', line)
            self.assertEqual(line.count("minecraft:diamond_"), 4)
            self.assertEqual(line.count(":0.0f"), 5)
        self.assertIn("minecraft:iron_axe", lines[2])
        self.assertEqual(lines[2].count("count:1"), 1)
        self.assertNotIn("mainhand", lines[3])
        self.assertEqual(lines[3].count("minecraft:chainmail_"), 4)
        self.assertNotIn("count:1", lines[4])

    def test_equipment_restrictions(self):
        for mob, weapon, armor in (("spider", "iron_sword", "iron"), ("husk", "bow", "random"),
                                   ("zombie", "netherite_axe", "none"),
                                   ("zombie", "random", "netherite"), ("skeleton", "bow", "none")):
            with self.subTest(mob=mob, weapon=weapon), self.assertRaises(ValueError):
                maze.plan_count([[(maze.COURTYARD_FUNCTION_NAME, None, 1, [(mob, 1, weapon, armor)])]])
        line = maze._monster_nbt("skeleton", random.Random(42), "bow", "iron", courtyard=True)
        self.assertIn("minecraft:iron_helmet", line)
        self.assertIn("minecraft:unbreakable", line)

    def test_pillagers_only_in_manual_plan(self):
        for kind in (*maze.MAZE_ROOM_TYPES, *maze.MAZE_COURTYARD_TYPES, "pantry"):
            for seed in range(20):
                if kind not in (maze.MINOTAUR_YARD, "laboratory"):
                    self.assertNotIn(maze._default_monster(kind, random.Random(seed)), maze.RAIDER_LABELS)
        plan = [[("library", (5, 7), 1, [("pillager", 2, "crossbow", "iron")])]]
        self.assertEqual(maze.plan_count(plan), 1)
        room = {"type": "library", "interior": {(0, 0), (1, 0)}}
        maze._assign_monsters([room], plan[0])
        lines = maze._monster_commands([room], ["fill ~ ~-1 ~ ~1 ~-1 ~ minecraft:oak_planks"],
                                       42, "east", interior=False)
        self.assertEqual(len(lines), 2)
        for line in lines:
            self.assertIn("summon minecraft:pillager ", line)
            self.assertIn("minecraft:crossbow", line)
            self.assertIn("minecraft:iron_helmet", line)
            self.assertIn('DeathLootTable:"minotaurus:monster"', line)
        self.assertIn("minecraft:crossbow", maze._monster_nbt("pillager", random.Random(1)))
        rules = maze._monster_loot_tables()["monster"]["pools"][0]["entries"][0]["modifier"][1:]
        self.assertIn(465, [rule["item_filter"]["components"]["minecraft:max_damage"] for rule in rules])

    def test_manual_raid_wave_types(self):
        mobs = ("pillager", "vindicator", "evoker", "witch", "ravager")
        self.assertEqual(set(maze.RAIDER_LABELS), set(mobs))
        rows = [("library", (7, 7), 1, [(mob, 1) for mob in mobs])]
        self.assertEqual(maze.plan_count([rows]), 1)
        room = {"type": "library", "interior": {(x, z) for x in range(7) for z in range(7)}}
        maze._assign_monsters([room], rows)
        lines = maze._monster_commands([room], ["fill ~ ~-1 ~ ~6 ~-1 ~6 minecraft:oak_planks"],
                                       42, "east", interior=False)
        self.assertEqual(len(lines), len(mobs))
        for mob, line in zip(mobs, lines):
            self.assertIn(f"summon minecraft:{mob} ", line)
            self.assertIn("PatrolLeader:0b", line)
            self.assertIn("CanJoinRaid:0b", line)
            self.assertNotIn("banner", line)
        self.assertIn("minecraft:iron_axe", lines[1])
        for line in lines[2:]:
            self.assertNotIn("mainhand", line)
        self.assertNotIn("equipment:", lines[-1])

    def test_ravager_clearance(self):
        room = {"type": "library", "interior": {(0, 0), (0, 1), (1, 0), (1, 1)},
                "monsters": [("ravager", 1), ("witch", 1)]}
        floor = ["fill ~ ~-1 ~ ~1 ~-1 ~1 minecraft:stone"]
        line, = maze._monster_commands([room], floor, 42, "east", interior=False)
        self.assertIn("minecraft:ravager ~1 ~0 ~1", line)
        line, = maze._monster_commands([room], floor + ["setblock ~ ~2 ~ minecraft:stone"],
                                       42, "east", interior=False)
        self.assertIn("minecraft:witch", line)

    def test_selected_attacks(self):
        groups = [(mob, 1, attack, "iron") for mob, options in maze.CASTER_ATTACKS.items()
                  for attack in options]
        plan = [[("library", (7, 7), 1, groups)]]
        with TemporaryDirectory() as folder:
            path = Path(folder) / "room-plan.json"
            maze.save_room_plans(path, {"Атаки": maze.SavedRoomPlan(plan)}, "Атаки")
            plans, name = maze.load_room_plans(path)
            self.assertEqual(plans[name].floors, plan)
        functions = maze._attack_functions(plan)
        tick = "\n".join(functions["attacks"][0])
        for mob, _, attack, armor in groups:
            nbt = maze._monster_nbt(mob, random.Random(42), attack, armor)
            self.assertNotIn("mainhand", nbt)
            self.assertIn("iron_helmet", nbt)
            if attack == "none":
                self.assertNotIn(maze.ATTACK_TAG, nbt)
                continue
            self.assertIn(maze.ATTACK_TAG + attack, nbt)
            check = functions["origin_" + attack][0][0]
            self.assertIn("on origin", check)
            self.assertIn("type=minecraft:" + mob, check)
            self.assertIn("tag=" + maze.ATTACK_TAG + attack, check)
            if mob == "witch":
                self.assertIn(f'potion:"minecraft:{attack}"', functions["potion_" + attack][0][0])
        self.assertIn("type=minecraft:vex] if function minotaurus:origin_evoker_fangs run kill @s", tick)
        self.assertIn("type=minecraft:evoker_fangs] if function minotaurus:origin_vex run kill @s", tick)
        legacy = [("witch", 1, "none", "iron"), ("evoker", 1)]
        self.assertEqual(maze._attack_functions([[("library", None, 1, legacy)]]), {})
        with self.assertRaises(ValueError):
            maze.plan_count([[("library", None, 1, [("evoker", 1, "harming", "random")])]])

    def test_multiple_attacks(self):
        groups = [("witch", 2, ["poison", "harming"], "iron"),
                  ("witch", 1, ["weakness", "slowness"], "random"),
                  ("evoker", 1, ["vex", "evoker_fangs"], "none")]
        plan = [[("library", (7, 7), 1, groups)]]
        with TemporaryDirectory() as folder:
            path = Path(folder) / "room-plan.json"
            maze.save_room_plans(path, {"Наборы": maze.SavedRoomPlan(plan)}, "Наборы")
            plans, name = maze.load_room_plans(path)
            self.assertEqual(plans[name].floors, plan)
        functions = maze._attack_functions(plan)
        tick = functions["attacks"][0]
        self.assertEqual(len(tick), 2)
        for mob, _, attacks, armor in groups[:2]:
            key = "_".join(reversed(attacks))
            nbt = maze._monster_nbt(mob, random.Random(1), attacks, armor)
            self.assertIn(maze.ATTACK_TAG + key, nbt)
            self.assertNotIn("mainhand", nbt)
            self.assertIn("tag=" + maze.ATTACK_TAG + key, functions["origin_" + key][0][0])
            self.assertTrue(any("tag=!minotaurus_potion_set" in line and "potion_" + key in line
                                for line in tick))
            roll, first, second, mark = functions["potion_" + key][0]
            self.assertIn("random value 1..2", roll)
            self.assertIn("{roll:1}", first)
            self.assertIn("{roll:2}", second)
            self.assertIn(f'potion:"minecraft:{attacks[1]}"', first)
            self.assertIn(f'potion:"minecraft:{attacks[0]}"', second)
            self.assertEqual(mark, "tag @s add minotaurus_potion_set")
        self.assertEqual(maze._attack_functions([[("library", None, 1, groups[2:])]]), {})

    def test_invalid_attack_sets(self):
        for choices in ([], ["none", "poison"], ["poison", "poison"], ["poison", "vex"]):
            with self.subTest(choices=choices), self.assertRaises(ValueError):
                maze.plan_count([[("library", None, 1, [("witch", 1, choices, "none")])]])
