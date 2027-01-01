import unittest

from Logic.Files.Classes.Characters import Characters


class CharactersLoaderTests(unittest.TestCase):
    def test_brawler_ids_are_row_indices(self):
        ids = Characters.getBrawlersID()
        self.assertEqual(len(ids), 52)
        self.assertEqual(ids[:4], [0, 1, 2, 3])
        self.assertEqual(ids[-3:], [51, 52, 53])
        self.assertEqual(len(ids), len(set(ids)))

    def test_known_brawler_indices_are_present(self):
        ids = Characters.getBrawlersID()
        for expected in (0, 11, 26, 53):
            self.assertIn(expected, ids)

    def test_brawler_list_is_returned_fresh_each_call(self):
        first = Characters.getBrawlersID()
        first.append(9999)
        self.assertNotIn(9999, Characters.getBrawlersID())


if __name__ == "__main__":
    unittest.main()
