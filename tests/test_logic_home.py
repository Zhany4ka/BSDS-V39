import unittest

from Logic.Classes.LogicClientHome import LogicClientHome
from Logic.Classes.LogicConfData import LogicConfData
from Logic.Classes.LogicDailyData import LogicDailyData
from Logic.Client.PlayerManager import Players
from Logic.Data.DataManager import Reader, Writer
from Logic.Settings.Configuration import Configuration


def encode_with(encoder, player):
    writer = Writer(None)
    writer.player = player
    encoder(writer)
    return writer.buffer


class LogicClientHomeTests(unittest.TestCase):
    def test_home_is_daily_and_conf_data_followed_by_identity(self):
        player = Players()
        player.HighID = 4
        player.LowID = 555
        buffer = encode_with(LogicClientHome.encode, player)
        daily = encode_with(LogicDailyData.encode, player)
        conf = encode_with(LogicConfData.encode, player)
        self.assertTrue(buffer.startswith(daily))
        self.assertEqual(buffer[len(daily):len(daily) + len(conf)], conf)
        reader = Reader(buffer[len(daily) + len(conf):])
        self.assertEqual(reader.readLong(), [4, 555])

    def test_home_appends_configured_inbox_notifications(self):
        buffer = encode_with(LogicClientHome.encode, Players())
        reader = Reader(buffer)
        # The notification count sits right after daily data, conf data and
        # the 8-byte player id; locate it by re-encoding the two sections.
        player = Players()
        daily = encode_with(LogicDailyData.encode, player)
        conf = encode_with(LogicConfData.encode, player)
        reader = Reader(buffer[len(daily) + len(conf) + 8:])
        self.assertEqual(reader.readVint(), len(Configuration.Inbox))

    def test_home_tail_contains_video_ad_flag(self):
        player = Players()
        daily = encode_with(LogicDailyData.encode, player)
        conf = encode_with(LogicConfData.encode, player)
        buffer = encode_with(LogicClientHome.encode, player)
        expected_tail = Writer(None)
        expected_tail.writeVint(-64)
        expected_tail.writeBoolean(False)
        expected_tail.writeVint(0)
        expected_tail.writeVint(0)
        self.assertTrue(buffer.endswith(expected_tail.buffer))

    def test_duplicate_inbox_entries_receive_distinct_indexes(self):
        player = Players()
        entry = {'ID': 81, 'Timer': 9999, 'ShowAtLaunch': False, 'Text': "Duplicate"}
        previous = Configuration.Inbox
        Configuration.Inbox = [entry, dict(entry)]
        try:
            buffer = encode_with(LogicClientHome.encode, player)
        finally:
            Configuration.Inbox = previous
        daily = encode_with(LogicDailyData.encode, player)
        conf = encode_with(LogicConfData.encode, player)
        tail = buffer[len(daily) + len(conf) + 8:]
        reader = Reader(tail)
        self.assertEqual(reader.readVint(), 2)
        indexes = []
        for _ in range(2):
            self.assertEqual(reader.readVint(), 81)
            indexes.append(reader.readInt())
            reader.readBoolean()
            reader.readInt()
            reader.readString()
            reader.readVint()  # FreeTextNotification payload
        self.assertEqual(indexes, [0, 1])

    def test_home_encodes_for_an_empty_inbox(self):
        player = Players()
        previous = Configuration.Inbox
        Configuration.Inbox = []
        try:
            buffer = encode_with(LogicClientHome.encode, player)
        finally:
            Configuration.Inbox = previous
        daily = encode_with(LogicDailyData.encode, player)
        conf = encode_with(LogicConfData.encode, player)
        self.assertEqual(buffer[len(daily) + len(conf) + 8:len(daily) + len(conf) + 9], b"\x00")


if __name__ == "__main__":
    unittest.main()
