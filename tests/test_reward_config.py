import unittest

from Logic.Classes.LogicRewardConfig import LogicRewardConfig
from Logic.Data.DataManager import Reader, Writer


class LogicRewardConfigTests(unittest.TestCase):
    def test_decode_reads_condition_and_gem_offer_flags(self):
        writer = Writer(None)
        writer.writeBoolean(False)
        writer.writeBoolean(False)
        reader = Reader(writer.buffer)
        LogicRewardConfig.decode(reader)
        self.assertEqual(reader.read(1), b"")

    def test_decode_reads_embedded_blocks(self):
        writer = Writer(None)
        writer.writeBoolean(True)
        writer.writeVint(0)
        writer.writeVint(0)
        writer.writeBoolean(True)
        writer.writeVint(0)
        writer.writeVint(0)
        writer.writeVint(0)
        writer.writeVint(0)
        reader = Reader(writer.buffer)
        LogicRewardConfig.decode(reader)
        self.assertEqual(reader.read(1), b"")

    def test_encode_is_explicitly_unimplemented(self):
        with self.assertRaises(NotImplementedError):
            LogicRewardConfig.encode(Writer(None), None)


if __name__ == "__main__":
    unittest.main()
