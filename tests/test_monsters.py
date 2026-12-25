import random
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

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

    def test_room_rules(self):
        for kind in (*maze.MAZE_ROOM_TYPES, *maze.MAZE_COURTYARD_TYPES, "pantry"):
            with self.subTest(kind=kind):
                if kind == "bedroom":
                    self.assertIsNone(maze._default_monster(kind, random.Random(42)))
                    self.assertFalse(self.commands(kind))
                    continue
                allowed = {
                    "living_room": {"zombie_villager"}, "barracks": {"zombie_villager"},
                    "warehouse": {"spider", "cave_spider"}, "library": {"cave_spider"},
                }.get(kind, {"husk", "skeleton"} if kind in maze.MAZE_COURTYARD_TYPES else {"skeleton", "zombie"})
                if kind in maze.HEDGE_MAZES:
                    allowed = {"cave_spider"} if kind in (maze.MAZE_YARD_FUNCTION_NAME, maze.MAZE_YARD2_FUNCTION_NAME) else {"spider"}
                seen = set()
                for seed in range(20):
                    command, = self.commands(kind, seed)
                    mob = command.split()[1].removeprefix("minecraft:")
                    seen.add(mob)
                    self.assertIn(maze.MONSTER_TAG, command)
                    self.assertNotIn("netherite", command)
                    self.assertEqual("mainhand:" in command, "spider" not in mob)
                    self.assertEqual("equipment:" in command, "spider" not in mob)
                self.assertEqual(seen, allowed)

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

    def test_hedge_spiders(self):
        for kind in maze.HEDGE_MAZES:
            for interior in (False, True):
                with self.subTest(kind=kind, interior=interior):
                    option = maze.courtyard_options(kind)[0]
                    room = maze._room_geometry(kind, "east", (0, 0), *option)
                    commands = maze._maze_room_commands([room], random.Random(42), interior=interior)
                    spider, = maze._monster_commands([room], commands, 42, "east", interior=interior)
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
        narrow, = self.commands("warehouse", extra=["setblock ~0 ~7 ~0 minecraft:chest"])
        self.assertIn("minecraft:cave_spider", narrow)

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
        for face in maze.DIR_ORDER:
            variant = maze._transform_placements(rooms, "east", face, (0, 0))
            commands = maze._maze_variant_commands(variant, 42, face, 3, interior=False, monsters=True)
            inside = [line.split() for line in commands if line.startswith("summon ")]
            self.assertEqual([tokens[1] for tokens in inside],
                             ["minecraft:skeleton", "minecraft:skeleton", "minecraft:zombie"] * 2)
            self.assertEqual(len({tuple(tokens[2:5]) for tokens in inside}), 6)

    def test_reserve_space_for_each_monster(self):
        room = {"type": "warehouse", "interior": {(x, z) for x in range(3) for z in range(3)},
                "monsters": [("spider", 2), ("cave_spider", 10)]}
        lines = maze._monster_commands([room], ["fill ~0 ~-1 ~0 ~2 ~-1 ~2 minecraft:oak_planks"],
                                       42, "east", interior=False)
        self.assertEqual(len(lines), 6)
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
            table = "skeleton" if mob == "skeleton" else "monster"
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
