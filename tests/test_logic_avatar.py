import unittest

from Logic.Classes.LogicClientAvatar import LogicClientAvatar
from Logic.Client.PlayerManager import Players
from Logic.Data.DataManager import Reader, Writer


def encode_avatar(player):
    writer = Writer(None)
    writer.player = player
    LogicClientAvatar.encode(writer)
    return writer.buffer


class LogicClientAvatarTests(unittest.TestCase):
    def setUp(self):
        self.player = Players()
        self.player.HighID = 2
        self.player.LowID = 99
        self.player.Name = "Tester"
        self.player.coins = 555
        self.player.StarPoints = 77
        self.player.gems = 42
        self.player.level = 10
        self.reader = Reader(encode_avatar(self.player))

    def read_ids(self, count):
        return [self.reader.readDataReference() for _ in range(count)]

    def test_identity_and_name(self):
        self.assertEqual(self.reader.readVLong(), [2, 99])
        self.assertEqual(self.reader.readVLong(), [2, 99])
        self.assertEqual(self.reader.readVLong(), [2, 99])
        self.assertEqual(self.reader.readString(), "Tester")
        self.assertFalse(self.reader.readBoolean())
        self.assertEqual(self.reader.readString(), b"")

    def test_commodity_arrays(self):
        for _ in range(3):
            self.reader.readVLong()
        self.reader.readString()
        self.reader.readBoolean()
        self.reader.readString()
        self.assertEqual(self.reader.readVint(), 15)
        count = self.reader.readVint()
        self.assertEqual(count, 4 + len(self.player.allBrawlersUnlock))
        for _ in range(len(self.player.allBrawlersUnlock)):
            self.readDataReferenceAndValue()
        self.assertEqual(self.readDataReferenceAndValue(), (5000001, 1))
        self.assertEqual(self.readDataReferenceAndValue(), (5000008, 555))
        self.assertEqual(self.readDataReferenceAndValue(), (5000009, 3))
        self.assertEqual(self.readDataReferenceAndValue(), (5000010, 77))

    def readDataReferenceAndValue(self):
        reference = self.reader.readDataReference()
        value = self.reader.readVint()
        return reference, value

    def test_brawler_arrays_have_one_entry_per_brawler(self):
        for _ in range(3):
            self.reader.readVLong()
        self.reader.readString()
        self.reader.readBoolean()
        self.reader.readString()
        self.reader.readVint()
        for _ in range(self.reader.readVint()):
            self.reader.readDataReference()
            self.reader.readVint()
        brawler_count = len(self.player.allBrawlers)
        for expected_trophies in (1250, 1250):
            self.assertEqual(self.reader.readVint(), brawler_count)
            for _ in range(brawler_count):
                self.reader.readDataReference()
                self.assertEqual(self.reader.readVint(), expected_trophies)
        self.assertEqual(self.reader.readVint(), 0)  # unknown brawlers
        self.assertEqual(self.reader.readVint(), brawler_count)
        for _ in range(brawler_count):
            self.reader.readDataReference()
            self.assertEqual(self.reader.readVint(), 1410)
        self.assertEqual(self.reader.readVint(), brawler_count)
        for _ in range(brawler_count):
            self.reader.readDataReference()
            self.assertEqual(self.reader.readVint(), 8)

    def test_gems_and_level_are_encoded_after_all_arrays(self):
        for _ in range(3):
            self.reader.readVLong()
        self.reader.readString()
        self.reader.readBoolean()
        self.reader.readString()
        self.reader.readVint()
        for _ in range(self.reader.readVint()):
            self.reader.readDataReference()
            self.reader.readVint()
        brawler_count = len(self.player.allBrawlers)
        for _ in range(2):
            self.reader.readVint()
            for _ in range(brawler_count):
                self.reader.readDataReference()
                self.reader.readVint()
        self.reader.readVint()
        self.reader.readVint()
        for _ in range(brawler_count):
            self.reader.readDataReference()
            self.reader.readVint()
        self.reader.readVint()
        for _ in range(brawler_count):
            self.reader.readDataReference()
            self.reader.readVint()
        self.assertEqual(self.reader.readVint(), len(self.player.allStarpowers))
        for _ in range(len(self.player.allStarpowers)):
            self.reader.readDataReference()
            self.assertEqual(self.reader.readVint(), 1)
        self.assertEqual(self.reader.readVint(), len(self.player.brawlerState))
        for _ in range(len(self.player.brawlerState)):
            self.reader.readDataReference()
            self.assertEqual(self.reader.readVint(), 2)
        for _ in range(7):
            self.assertEqual(self.reader.readVint(), 0)
        self.assertEqual(self.reader.readVint(), 42)
        self.assertEqual(self.reader.readVint(), 42)
        self.assertEqual(self.reader.readVint(), 10)

    def test_avatar_encodes_for_empty_brawler_lists(self):
        player = Players()
        player.allBrawlers = []
        player.allBrawlersUnlock = []
        player.allStarpowers = []
        player.brawlerState = {}
        buffer = encode_avatar(player)
        self.assertGreater(len(buffer), 20)


if __name__ == "__main__":
    unittest.main()
