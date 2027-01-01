import unittest
from types import SimpleNamespace

from Logic.Classes.LogicCommand import LogicCommand
from Logic.Classes.LogicCondition import LogicCondition
from Logic.Classes.LogicGemOffer import LogicGemOffer
from Logic.Classes.LogicServerCommand import LogicServerCommand
from Logic.Data.DataManager import Reader, Writer
from Logic.Entry.ScoreEntry import ScoreEntry
from Logic.Helpers.ChronosFileEntry import ChronosFileEntry
from Logic.Helpers.ChronosTextEntry import ChronosTextEntry
from Logic.Helpers.ForcedDrops import ForcedDrops
from Logic.Helpers.PlayerDisplayData import PlayerDisplayData


class ForcedDropsTests(unittest.TestCase):
    def test_drop_configuration_layout(self):
        writer = Writer(None)
        ForcedDrops.encode(writer)
        self.assertEqual(writer.buffer, b"\x00\x00\x05\x00\x00\x00\x00\x00")


class ScoreEntryTests(unittest.TestCase):
    def test_score_entry_writes_brawler_global_id_and_three_values(self):
        writer = Writer(None)
        ScoreEntry.encode(writer, [3, 1500, 20, 350])
        expected = Writer(None)
        expected.writeVint(16000003)
        expected.writeVint(1500)
        expected.writeVint(20)
        expected.writeVint(350)
        self.assertEqual(writer.buffer, expected.buffer)

    def test_score_entry_round_trips_with_decode(self):
        writer = Writer(None)
        ScoreEntry.encode(writer, [3, 1500, 20, 350])
        reader = Reader(writer.buffer)
        reader.readVint()
        self.assertEqual([reader.readVint() for _ in range(3)], [1500, 20, 350])


class ChronosEntryTests(unittest.TestCase):
    def test_text_entry_round_trip(self):
        writer = Writer(None)
        ChronosTextEntry.encode(writer)
        reader = Reader(writer.buffer)
        self.assertEqual(reader.readInt(), 0)
        self.assertEqual(reader.readString(), "BSDS is catly hacc")
        reader2 = Reader(writer.buffer)
        ChronosTextEntry.decode(reader2)

    def test_file_entry_contains_two_strings(self):
        writer = Writer(None)
        ChronosFileEntry.encode(writer)
        reader = Reader(writer.buffer)
        first = reader.readString()
        second = reader.readString()
        self.assertIsInstance(first, str)
        self.assertIsInstance(second, str)
        self.assertEqual(reader.read(1), b"")


class PlayerDisplayDataTests(unittest.TestCase):
    def test_sender_display_data_layout(self):
        info = (0, {"Sender": {"Name": "Tester", "Thumbnail": 60, "NameColor": 9}})
        writer = Writer(None)
        PlayerDisplayData.encode(writer, info)
        reader = Reader(writer.buffer)
        self.assertEqual(reader.readString(), "Tester")
        self.assertEqual(reader.readVint(), 100)
        self.assertEqual(reader.readVint(), 28000060)
        self.assertEqual(reader.readVint(), 43000009)
        self.assertEqual(reader.readVint(), -1)


class SimpleLogicBlockTests(unittest.TestCase):
    def test_condition_encodes_two_zero_vints(self):
        writer = Writer(None)
        LogicCondition.encode(writer)
        self.assertEqual(writer.buffer, b"\x00\x00")

    def test_gem_offer_encodes_two_zero_vints(self):
        writer = Writer(None)
        LogicGemOffer.encode(writer)
        self.assertEqual(writer.buffer, b"\x00\x00")

    def test_command_encodes_type_ids_and_player_vlong(self):
        writer = Writer(None)
        writer.player = SimpleNamespace(HighID=2, LowID=99)
        LogicCommand.encode(writer)
        reader = Reader(writer.buffer)
        self.assertEqual(reader.readVint(), 0)
        self.assertEqual(reader.readVint(), 0)
        self.assertEqual(reader.readVLong(), [2, 99])

    def test_server_command_wraps_command(self):
        writer = Writer(None)
        writer.player = SimpleNamespace(HighID=2, LowID=99)
        LogicServerCommand.encode(writer)
        reader = Reader(writer.buffer)
        self.assertEqual(reader.readVint(), 0)
        self.assertEqual(reader.readVint(), 0)
        self.assertEqual(reader.readVint(), 0)
        self.assertEqual(reader.readVLong(), [2, 99])


if __name__ == "__main__":
    unittest.main()
