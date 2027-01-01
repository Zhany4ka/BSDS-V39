import unittest

from Logic.Classes.LogicDailyData import LogicDailyData
from Logic.Client.PlayerManager import Players
from Logic.Data.DataManager import Reader, Writer


def encode_daily(player):
    writer = Writer(None)
    writer.player = player
    LogicDailyData.encode(writer)
    return writer.buffer


class LogicDailyDataTests(unittest.TestCase):
    def test_player_statistics_are_encoded_at_the_start(self):
        player = Players()
        player.trophies = 1234
        player.highestTrophies = 2000
        player.trophy_road_tier = 7
        player.experience = 45678
        player.thumbnails = 60
        player.nameColor = 9
        reader = Reader(encode_daily(player))
        self.assertEqual(reader.readVint(), 0)
        self.assertEqual(reader.readVint(), 0)
        self.assertEqual(reader.readVint(), 1234)
        self.assertEqual(reader.readVint(), 2000)
        self.assertEqual(reader.readVint(), 2000)
        self.assertEqual(reader.readVint(), 7)
        self.assertEqual(reader.readVint(), 45678)
        self.assertEqual(reader.readDataReference(), 28000060)
        self.assertEqual(reader.readDataReference(), 43000009)

    def test_selected_skins_array_skips_zero_entries(self):
        player = Players()
        player.selectedSkin = {0: 0, 1: 5, 2: 0, 3: 7}
        reader = Reader(encode_daily(player))
        for _ in range(7):
            reader.readVint()
        reader.readDataReference()
        reader.readDataReference()
        self.assertEqual(reader.readVint(), 0)  # trailing array
        self.assertEqual(reader.readVint(), 2)  # selected skins
        self.assertEqual(reader.readDataReference(), 29000005)
        self.assertEqual(reader.readDataReference(), 29000007)

    def test_daily_data_encodes_for_minimal_profile(self):
        player = Players()
        player.trophies = 0
        player.highestTrophies = 0
        player.experience = 0
        player.level = 0
        player.coins = 0
        player.gems = 0
        player.selectedSkin = {}
        player.allPins = []
        player.allThumbnailsReward = []
        self.assertGreater(len(encode_daily(player)), 100)

    def test_daily_data_encodes_for_default_profile(self):
        buffer = encode_daily(Players())
        self.assertGreater(len(buffer), 1000)

    def test_daily_data_is_deterministic_for_the_same_profile(self):
        player = Players()
        self.assertEqual(encode_daily(player), encode_daily(player))


if __name__ == "__main__":
    unittest.main()
