from unittest.mock import patch
import unittest
from collections import Counter

import minotaurus as maze


class FloorTests(unittest.TestCase):
    def test_connections_and_room_counts(self):
        for floors in (2, 3, 4):
            with patch.object(maze, "_maze_worker_count", return_value=1):
                _, variants = maze._build_maze_variants(42, "east", 7, floors=floors)
            for face, rooms in variants.items():
                with self.subTest(floors=floors, face=face):
                    layouts = set()
                    for level in range(floors):
                        corridors = [
                            r for r in rooms if r["y"] == level * 6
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
                    self.assertCountEqual(
                        [r["type"] for r in rooms if r["type"] in maze.MAZE_ROOM_TYPES],
                        maze.MAZE_ROOM_TYPES,
                    )
                    counts = Counter(
                        r["y"] for r in rooms if r["type"] in maze.MAZE_ROOM_TYPES
                    )
                    self.assertEqual(counts, Counter(6 * (i % floors) for i in range(7)))
                    roles = sorted(
                        (d["role"], r["y"]) for r in rooms for d in r["doors"] if d["role"]
                    )
                    self.assertEqual(roles, [("entrance", 0), ("exit", 6 * (floors - 1))])
                    stairs = [r for r in rooms if r["type"] == maze.STAIRCASE_FUNCTION_NAME]
                    heights = [r["y"] for r in rooms]
                    self.assertEqual(heights, sorted(heights, reverse=True))
                    self.assertCountEqual([r["y"] for r in stairs], range(0, 6 * (floors - 1), 6))
                    openings = Counter(
                        (r["y"], frozenset(maze._door_cells(d)))
                        for r in rooms if r["type"] == maze.CORRIDOR4_FUNCTION_NAME
                        for d in r["doors"] if d["used"] and d["extra_cells"]
                    )
                    expected = Counter()
                    for room in rooms:
                        cells = frozenset(maze._door_cells(room["doors"][0]))
                        if room["type"] in ("living_room", maze.STAIRCASE_FUNCTION_NAME):
                            expected[room["y"], cells] += 1
                        if room["type"] == maze.STAIRCASE_FUNCTION_NAME:
                            expected[room["y"] + 6, cells] += 1
                    self.assertEqual(openings, expected)


if __name__ == "__main__":
    unittest.main()
