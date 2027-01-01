import unittest

from Logic.Classes.LogicConfData import LogicConfData
from Logic.Client.PlayerManager import Players
from Logic.Data.DataManager import Reader, Writer

EVENT_SLOT_IDS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 20, 21, 22, 23, 24]
UPGRADE_COSTS = [20, 35, 75, 140, 290, 480, 800, 1250]


def encode_conf(player):
    writer = Writer(None)
    writer.player = player
    LogicConfData.encode(writer)
    return writer.buffer


def read_event(reader):
    reader.readVint()
    reader.readVint()
    reader.readVint()
    reader.readVint()
    reader.readVint()
    map_reference = reader.readDataReference()
    reader.readVint()
    reader.readVint()
    reader.readString()
    for _ in range(6):
        reader.readVint()
    reader.readBoolean()
    reader.readVint()
    reader.readBoolean()
    reader.readVint()
    reader.readVint()
    reader.readVint()
    reader.readVint()
    reader.readBoolean()
    return map_reference


class LogicConfDataTests(unittest.TestCase):
    def test_event_slot_ids_and_event_count(self):
        player = Players()
        reader = Reader(encode_conf(player))
        self.assertEqual(reader.readVint(), 0)
        self.assertEqual(reader.readVint(), 22)
        self.assertEqual([reader.readVint() for _ in range(22)], EVENT_SLOT_IDS)
        self.assertEqual(reader.readVint(), len(player.allMaps))

    def test_each_event_references_its_map(self):
        player = Players()
        reader = Reader(encode_conf(player))
        reader.readVint()
        reader.readVint()
        for _ in range(22):
            reader.readVint()
        count = reader.readVint()
        references = [read_event(reader) for _ in range(count)]
        self.assertEqual(references, [15000000 + map_id for map_id in player.allMaps])

    def test_upgrade_costs_follow_the_event_list(self):
        reader = Reader(encode_conf(Players()))
        reader.readVint()
        reader.readVint()
        for _ in range(22):
            reader.readVint()
        for _ in range(reader.readVint()):
            read_event(reader)
        self.assertEqual(reader.readVint(), 0)  # coming up events
        self.assertEqual(reader.readVint(), len(UPGRADE_COSTS))
        self.assertEqual([reader.readVint() for _ in range(len(UPGRADE_COSTS))], UPGRADE_COSTS)

    def test_shop_coin_prices_and_amounts(self):
        reader = Reader(encode_conf(Players()))
        reader.readVint()
        reader.readVint()
        for _ in range(22):
            reader.readVint()
        for _ in range(reader.readVint()):
            read_event(reader)
        reader.readVint()
        for _ in range(reader.readVint()):
            reader.readVint()
        self.assertEqual(reader.readVint(), 4)  # prices
        self.assertEqual([reader.readVint() for _ in range(4)], [20, 50, 140, 280])
        self.assertEqual(reader.readVint(), 4)  # amounts
        self.assertEqual([reader.readVint() for _ in range(4)], [150, 400, 1200, 2600])
        self.assertTrue(reader.readBoolean())

    def test_conf_data_encodes_with_no_maps(self):
        player = Players()
        player.allMaps = []
        buffer = encode_conf(player)
        reader = Reader(buffer)
        self.assertEqual(reader.readVint(), 0)
        self.assertEqual(reader.readVint(), 22)
        for _ in range(22):
            reader.readVint()
        self.assertEqual(reader.readVint(), 0)
        self.assertEqual(reader.readVint(), 0)


if __name__ == "__main__":
    unittest.main()
