import unittest

from Logic.Files.Classes.Pins import Pins


class PinsLoaderTests(unittest.TestCase):
    def test_pin_ids_are_unique(self):
        ids = Pins.getPinsID()
        self.assertEqual(len(ids), 595)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(ids[0], 0)
        self.assertEqual(ids[-1], 594)

    def test_empty_name_row_keeps_its_index(self):
        ids = Pins.getPinsID()
        self.assertIn(337, ids)
        self.assertEqual([i for i in ids if 334 <= i <= 340], list(range(334, 341)))

    def test_rows_follow_data_row_order(self):
        self.assertEqual(Pins.getPinsID(), sorted(Pins.getPinsID()))


if __name__ == "__main__":
    unittest.main()
