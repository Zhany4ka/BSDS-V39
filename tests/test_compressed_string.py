import unittest
import zlib

from Logic.Data.DataManager import Reader, Writer


class CompressedStringTests(unittest.TestCase):
    def round_trip(self, payload):
        writer = Writer(None)
        writer.writeCompressedString(payload)
        return Reader(writer.buffer).readCompressedString()

    def test_round_trip_text(self):
        self.assertEqual(self.round_trip(b"hello compressed world"), b"hello compressed world")

    def test_round_trip_empty_payload(self):
        self.assertEqual(self.round_trip(b""), b"")

    def test_round_trip_incompressible_bytes(self):
        payload = bytes(range(256)) * 4
        self.assertEqual(self.round_trip(payload), payload)

    def test_round_trip_large_repetitive_payload(self):
        payload = b"brawlstars" * 5000
        self.assertEqual(self.round_trip(payload), payload)

    def test_reader_continues_after_compressed_string(self):
        writer = Writer(None)
        writer.writeInt(7)
        writer.writeCompressedString(b"map data")
        writer.writeVint(-3)
        reader = Reader(writer.buffer)
        self.assertEqual(reader.readInt(), 7)
        self.assertEqual(reader.readCompressedString(), b"map data")
        self.assertEqual(reader.readVint(), -3)

    def test_invalid_compressed_length_is_rejected(self):
        writer = Writer(None)
        writer.writeInt(3)
        writer.writeIntLE(0)
        with self.assertRaises(ValueError):
            Reader(writer.buffer).readCompressedString()

    def test_truncated_compressed_payload_raises_eof_error(self):
        writer = Writer(None)
        writer.writeCompressedString(b"payload")
        truncated = writer.buffer[:-2]
        with self.assertRaises(EOFError):
            Reader(truncated).readCompressedString()

    def test_corrupted_zlib_payload_raises_zlib_error(self):
        writer = Writer(None)
        writer.writeCompressedString(b"payload")
        corrupted = bytearray(writer.buffer)
        corrupted[-1] ^= 0xFF
        with self.assertRaises(zlib.error):
            Reader(bytes(corrupted)).readCompressedString()

    def test_header_length_mismatch_is_detected(self):
        writer = Writer(None)
        writer.writeCompressedString(b"payload")
        corrupted = bytearray(writer.buffer)
        corrupted[4:8] = (len(b"payload") + 10).to_bytes(4, "little")
        with self.assertRaises(ValueError):
            Reader(bytes(corrupted)).readCompressedString()


if __name__ == "__main__":
    unittest.main()
