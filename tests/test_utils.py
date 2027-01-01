import re
import unittest

from Logic.Utility.Utils import Utils


class UtilsTests(unittest.TestCase):
    def test_time_has_hh_mm_ss_format(self):
        self.assertRegex(Utils().GetTime(), r"^\d{2}:\d{2}:\d{2}$")

    def test_room_id_is_a_pair_of_integers(self):
        room_id = Utils().GetRoomID()
        self.assertIsInstance(room_id, list)
        self.assertEqual(len(room_id), 2)
        self.assertTrue(all(isinstance(part, int) for part in room_id))

    def test_room_id_components_are_in_range(self):
        for _ in range(20):
            high, low = Utils().GetRoomID()
            self.assertGreaterEqual(high, 0)
            self.assertLessEqual(high, 9)
            self.assertGreaterEqual(low, 0)
            self.assertLess(low, 10 ** 8)

    def test_room_id_changes_between_calls(self):
        ids = {tuple(Utils().GetRoomID()) for _ in range(20)}
        self.assertGreater(len(ids), 1)


if __name__ == "__main__":
    unittest.main()
