import unittest

from Logic.Files.Classes.Locations import Locations
from Logic.Files.Classes.PlayerThumbnails import PlayerThumbnails


class PlayerThumbnailsLoaderTests(unittest.TestCase):
    def test_reward_thumbnail_ids(self):
        self.assertEqual(
            PlayerThumbnails.getThumbnailsID(),
            [60, 61, 63, 64, 69, 70, 72, 73, 76, 77],
        )


class LocationsLoaderTests(unittest.TestCase):
    def test_enabled_map_ids_are_unique_row_indices(self):
        maps = Locations.getAllMaps()
        self.assertEqual(len(maps), 92)
        self.assertEqual(len(maps), len(set(maps)))
        self.assertEqual(maps[:5], [5, 7, 8, 9, 10])
        self.assertEqual(maps[-3:], [455, 456, 457])

    def test_maps_are_ordered(self):
        maps = Locations.getAllMaps()
        self.assertEqual(maps, sorted(maps))


if __name__ == "__main__":
    unittest.main()
