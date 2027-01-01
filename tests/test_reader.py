import unittest

from Logic.Data.DataManager import Reader, Writer


class ReaderFixedWidthTests(unittest.TestCase):
    def test_read_integer_sizes(self):
        reader = Reader(b"\x01\x02\x03\x04\x05\x06\x07\x08\x09\x0a")
        self.assertEqual(reader.readByte(), 0x01)
        self.assertEqual(reader.readInt8(), 0x02)
        self.assertEqual(reader.readInt16(), 0x0304)
        self.assertEqual(reader.readInt24(), 0x050607)
        self.assertEqual(reader.readInt8(), 0x08)
        self.assertEqual(reader.readInt16(), 0x090a)

    def test_read_int_and_le(self):
        reader = Reader(b"\x12\x34\x56\x78\x78\x56\x34\x12")
        self.assertEqual(reader.readInt(), 0x12345678)
        self.assertEqual(reader.readIntLE(), 0x12345678)

    def test_read_long_uses_high_low_order(self):
        reader = Reader(b"\x00\x00\x00\x01\x00\x00\x00\x02")
        self.assertEqual(reader.readLong(), [1, 2])

    def test_read_boolean_uses_low_bit(self):
        reader = Reader(b"\x00\x01\x02")
        self.assertEqual(reader.readBoolean(), False)
        self.assertEqual(reader.readBoolean(), True)
        self.assertEqual(reader.readBoolean(), True)

    def test_read_short_with_explicit_length(self):
        reader = Reader(b"\x01\x02\x03")
        self.assertEqual(reader.readShort(3), 0x010203)


class ReaderStringTests(unittest.TestCase):
    def test_read_string_round_trips_utf8(self):
        writer = Writer(None)
        writer.writeString("привет")
        self.assertEqual(Reader(writer.buffer).readString(), "привет")

    def test_null_string_marker_returns_empty_bytes(self):
        self.assertEqual(Reader(b"\xff\xff\xff\xff").readString(), b"")

    def test_empty_string_returns_empty_str(self):
        self.assertEqual(Reader(b"\x00\x00\x00\x00").readString(), "")

    def test_read_string_bot(self):
        writer = Writer(None)
        writer.writeVint(5)
        writer.writeBytes(b"hello")
        self.assertEqual(Reader(writer.buffer).readStringBot(), "hello")

    def test_read_string_reference(self):
        self.assertEqual(Reader(b"\x00\x00\x03abc").readStringReference(), "abc")


class ReaderUnsignedIntegerTests(unittest.TestCase):
    def test_read_uinteger_continues_from_current_position(self):
        reader = Reader(b"\xaa\xbb\x12\x34")
        self.assertEqual(reader.readInt16(), 0xaabb)
        self.assertEqual(reader.readUInteger(2), 0x1234)

    def test_read_uint8_after_other_reads(self):
        reader = Reader(b"\x01\x02\x03\x04\xff")
        reader.readInt()
        self.assertEqual(reader.readUInt8(), 0xff)

    def test_read_uinteger_little_endian(self):
        self.assertEqual(Reader(b"\x34\x12").readUInteger(2, "little"), 0x1234)

    def test_read_uinteger_truncated_raises_eof_error(self):
        with self.assertRaises(EOFError):
            Reader(b"\x01").readUInteger(2)


class ReaderDataReferenceTests(unittest.TestCase):
    def encode_pair(self, high, low):
        writer = Writer(None)
        writer.writeVint(high)
        writer.writeVint(low)
        return writer.buffer

    def test_read_data_reference_combines_high_and_low(self):
        reader = Reader(self.encode_pair(16, 7))
        self.assertEqual(reader.readDataReference(), 16000007)

    def test_read_data_reference_zero(self):
        self.assertEqual(Reader(b"\x00").readDataReference(), 0)

    def test_read_data_reference_double_returns_pair(self):
        self.assertEqual(Reader(self.encode_pair(29, 3)).readDataReferenceDouble(), [29, 3])

    def test_read_data_reference_double_zero_defaults_to_pair(self):
        self.assertEqual(Reader(b"\x00").readDataReferenceDouble(), [0, 0])

    def test_read_data_reference_double_zero_can_return_scalar(self):
        self.assertEqual(Reader(b"\x00").readDataReferenceDouble(False), 0)

    def test_read_vlong_returns_two_vints(self):
        writer = Writer(None)
        writer.writeVLong(3, 100)
        self.assertEqual(Reader(writer.buffer).readVLong(), [3, 100])


if __name__ == "__main__":
    unittest.main()
