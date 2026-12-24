import unittest
from unittest.mock import patch

import check_mazes as check


class CommandChecks(unittest.TestCase):
    def inspect(self, command, y=64):
        lines = check.maze._inline_yaw_commands(
            {face: [command] for face in check.maze.DIR_ORDER}
        )
        return check.inspect_function(lines, y)

    def test_fill_inclusive(self):
        info = self.inspect("fill ~31 ~31 ~31 ~ ~ ~ minecraft:air")
        self.assertEqual(info["max_fill"], 32768)
        self.assertEqual(info["errors"], [])
        info = self.inspect("fill ~32 ~31 ~31 ~ ~ ~ minecraft:air")
        self.assertIn("fill", info["errors"][0])

    def test_nested_y(self):
        cmd = "execute positioned ~ ~-2 ~ run setblock ~ ~-2 ~ minecraft:stone"
        self.assertEqual(self.inspect(cmd, -60)["y"], [-64, -64])
        self.assertIn("Y=-65", self.inspect(cmd, -61)["errors"][0])

    def test_directions_and_limit(self):
        lines = check.maze._inline_yaw_commands({
            face: ["setblock ~ ~ ~ minecraft:stone"] for face in check.maze.DIR_ORDER
        })
        result = check.inspect_function(lines, 64)
        self.assertEqual(set(result["costs"].values()), {1 + 4*3 + 1})
        self.assertIn("65536", check.inspect_function(lines * 5100, 64)["errors"][0])

    def test_merge_webs_wall_and_volume(self):
        for size in [(2, 1, 1), (2, 3, 1), (2, 3, 4)]:
            w, h, d = size
            lines = [f"setblock ~{x} ~{y} ~{z} minecraft:cobweb"
                     for z in range(d) for y in range(h) for x in range(w)]
            self.assertEqual(check.maze._merge_blocks(lines), [
                f"fill ~0 ~0 ~0 ~{w-1} ~{h-1} ~{d-1} minecraft:cobweb"
            ])

    def test_merge_keeps_gaps_order_and_limit(self):
        lines = [
            "setblock ~0 ~0 ~0 minecraft:cobweb",
            "setblock ~2 ~0 ~0 minecraft:cobweb",
            "setblock ~2 ~1 ~1 minecraft:cobweb",
            "setblock ~2 ~2 ~1 minecraft:cobweb keep",
            "setblock ~2 ~2 ~1 minecraft:air",
            "fill ~0 ~0 ~0 ~31 ~31 ~31 minecraft:stone_bricks",
            "fill ~32 ~0 ~0 ~32 ~31 ~31 minecraft:stone_bricks",
        ]
        self.assertEqual(check.maze._merge_blocks(lines), lines)

    def test_inline_height_preserves_nbt(self):
        block = 'minecraft:chest{CustomName:"test ~2 run test"}'
        lines = ["execute positioned ~ ~7 ~ run fill ~2 ~-1 ~3 ~4 ~ ~5 minecraft:air",
                 f"execute positioned ~ ~-2 ~ run setblock ~1 ~2 ~3 {block}"]
        self.assertEqual(check.maze._merge_blocks(lines), [
            "fill ~2 ~6 ~3 ~4 ~7 ~5 minecraft:air", f"setblock ~1 ~0 ~3 {block}"
        ])

    def test_dispatch_cost_includes_only_selected_body(self):
        bodies = {}
        variants = {face: ["setblock ~ ~ ~ minecraft:stone"] * (i+1)
                    for i, face in enumerate(check.maze.DIR_ORDER)}
        entry = check.maze._direction_commands("maze", variants, bodies)
        result = check.inspect_function(entry, 64, bodies, "maze")
        self.assertEqual(result["errors"], [])
        for face, lines in variants.items():
            self.assertEqual(result["costs"][face], 1 + 4*3 + 1 + 1 + len(lines))
        with self.assertRaises(ValueError):
            check.inspect_function(entry[:-1], 64, bodies, "maze")

    def test_limit_is_per_function_and_inclusive(self):
        costs = {"maze": {"east": 65536}, "demaze": {"west": 65536}}
        self.assertEqual(check.maze.operation_summary(costs)[1], "")
        costs["demaze"]["north"] = 65537
        summary, warning = check.maze.operation_summary(costs)
        self.assertIn("65537", summary)
        self.assertIn("для demaze", warning)

    def test_unseeded_nested_commands(self):
        lines = check.maze._inline_yaw_commands({
            face: ["execute positioned ~ ~7 ~ run execute if data storage minotaurus:room "
                   "{clock:1} run execute align xyz positioned ~ ~ ~ run summon minecraft:item_frame"]
            for face in check.maze.DIR_ORDER
        })
        lines.extend(["# ignored", "kill @e[tag=test]"])
        self.assertEqual(set(check.maze.operation_counts(lines).values()), {1 + 4*7 + 1 + 1})

    def test_gui_room_limits(self):
        self.assertEqual([check.maze.gui_room_limit(f) for f in (1, 2, 3, 4, 5, 6, 7, 35)],
                         [30, 30, 45, 60, 75, 90, 100, 100])
        for floors in range(1, check.maze.GUI_MAX_FLOORS + 1):
            rooms = check.maze.gui_room_limit(floors)
            self.assertEqual(check.maze._total_rooms(rooms, floors), rooms)
            self.assertLess(check.maze.estimate_operations(
                floors, rooms, seeded=True, fill_under=True
            ), check.maze.COMMAND_LIMIT)

    def test_forecast(self):
        def estimate(floors, rooms, seeded=True, fill_under=False):
            return check.maze.estimate_operations(
                floors, rooms, seeded=seeded, fill_under=fill_under
            )

        self.assertLess(estimate(3, 8), check.maze.COMMAND_LIMIT)
        self.assertGreater(estimate(3, 30), estimate(3, 8))
        self.assertLess(estimate(35, 30), check.maze.COMMAND_LIMIT)
        self.assertGreater(estimate(3, 8, seeded=False), estimate(3, 8))
        self.assertGreater(estimate(3, 8, fill_under=True), estimate(3, 8))

    def test_interior_forecast(self):
        estimate = check.maze.estimate_operations
        for seeded in (True, False):
            for fill_under in (True, False):
                options = dict(seeded=seeded, fill_under=fill_under)
                full = estimate(3, 18, **options)
                self.assertEqual(full, estimate(3, 18, interior=True, **options))
                self.assertLess(estimate(3, 18, interior=False, **options), full)

        # Без интерьера игра всё ещё выбирает факелы в коридорах.
        self.assertGreater(
            estimate(3, 18, seeded=False, fill_under=False, interior=False),
            estimate(3, 18, seeded=True, fill_under=False, interior=False),
        )

    def test_generation_confirmation(self):
        with patch.object(check.maze, "_confirm_action", return_value=False) as confirm:
            self.assertTrue(check.maze._confirm_generation(None, None, 65536))
            confirm.assert_not_called()
            self.assertFalse(check.maze._confirm_generation(None, None, 65537))
            confirm.assert_called_once()
            confirm.return_value = True
            self.assertTrue(check.maze._confirm_generation(None, None, 65537))

    def test_ranges(self):
        self.assertEqual(list(check.interval("1-3")), [1, 2, 3])
        self.assertEqual(list(check.interval("30")), [30])
        with self.assertRaises(check.argparse.ArgumentTypeError):
            check.interval("3-1")
