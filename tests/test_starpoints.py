import unittest
from types import SimpleNamespace

from Logic.Data.DataManager import Reader, Writer
from Logic.Notifications.NotificationFactory import NotificationFactory


def encode_entry(trophies):
    writer = Writer(None)
    writer.player = SimpleNamespace(brawlersTrophies=dict(trophies))
    info = (0, {'ID': 79, 'Timer': 10, 'ShowAtLaunch': False, 'Text': 'Season rewards'})
    NotificationFactory.encode(writer, info)
    reader = Reader(writer.buffer)
    assert reader.readVint() == 79
    reader.readInt()
    reader.readBoolean()
    reader.readInt()
    reader.readString()
    count = reader.readVint()
    entries = []
    for _ in range(count):
        entries.append((reader.readVint(), reader.readVint(), reader.readVint(), reader.readVint()))
    return entries


class StarPointsNotificationTests(unittest.TestCase):
    def test_brawlers_below_first_tier_encode_zero_rewards(self):
        entries = encode_entry({0: 0, 1: 500})
        self.assertEqual(entries, [(16000000, 0, 0, 0), (16000001, 500, 0, 0)])

    def test_first_tier_progress(self):
        self.assertEqual(encode_entry({2: 501}), [(16000002, 501, 1, 20)])

    def test_middle_tier_progress(self):
        self.assertEqual(encode_entry({4: 1250}), [(16000004, 1250, 190, 300)])

    def test_top_tier_progress(self):
        self.assertEqual(encode_entry({3: 1500}), [(16000003, 1500, 350, 350)])

    def test_all_brawlers_are_encoded(self):
        entries = encode_entry({0: 0, 1: 600, 2: 1250, 3: 1500})
        self.assertEqual(len(entries), 4)
        self.assertEqual([entry[0] for entry in entries], [16000000, 16000001, 16000002, 16000003])


if __name__ == "__main__":
    unittest.main()
