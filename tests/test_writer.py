import unittest
import zlib

from Logic.Data.DataManager import Writer


class WriterIntegerTests(unittest.TestCase):
    def setUp(self):
        self.writer = Writer(None)

    def test_write_int8(self):
        self.writer.writeInt8(5)
        self.writer.writeInt8(-1)
        self.assertEqual(self.writer.buffer, b"\x05\xff")

    def test_write_int16_and_int24(self):
        self.writer.writeInt16(0x0102)
        self.writer.writeInt24(0x010203)
        self.assertEqual(self.writer.buffer, b"\x01\x02\x01\x02\x03")

    def test_write_int_is_big_endian(self):
        self.writer.writeInt(0x12345678)
        self.writer.writeInt(-2)
        self.assertEqual(self.writer.buffer, b"\x12\x34\x56\x78\xff\xff\xff\xfe")

    def test_write_int_le(self):
        self.writer.writeIntLE(0x12345678)
        self.assertEqual(self.writer.buffer, b"\x78\x56\x34\x12")

    def test_write_uinteger(self):
        self.writer.writeUInteger(0x1234, 2)
        self.writer.writeUInt8(255)
        self.assertEqual(self.writer.buffer, b"\x12\x34\xff")

    def test_write_long(self):
        self.writer.writeLong(1, 2)
        self.assertEqual(self.writer.buffer, b"\x00\x00\x00\x01\x00\x00\x00\x02")

    def test_write_vlong(self):
        self.writer.writeVLong(0, 5)
        self.assertEqual(self.writer.buffer, b"\x00\x05")


class WriterBooleanTests(unittest.TestCase):
    def setUp(self):
        self.writer = Writer(None)

    def test_write_boolean_single(self):
        self.writer.writeBoolean(True)
        self.writer.writeBoolean(False)
        self.assertEqual(self.writer.buffer, b"\x01\x00")

    def test_write_boolean_multiple(self):
        self.writer.writeBoolean(True, False, True)
        self.assertEqual(self.writer.buffer, b"\x05")

    def test_write_multi_bool_sets_one_bit_per_argument(self):
        self.writer.writeMultiBool(False, True, False, True, False, True, False, True)
        self.assertEqual(self.writer.buffer, b"\xaa")


class WriterStringTests(unittest.TestCase):
    def setUp(self):
        self.writer = Writer(None)

    def test_write_string_utf8(self):
        self.writer.writeString("abc")
        self.assertEqual(self.writer.buffer, b"\x00\x00\x00\x03abc")

    def test_write_string_bytes(self):
        self.writer.writeString(b"\x00\xff")
        self.assertEqual(self.writer.buffer, b"\x00\x00\x00\x02\x00\xff")

    def test_write_string_none_uses_null_marker(self):
        self.writer.writeString()
        self.assertEqual(self.writer.buffer, b"\xff\xff\xff\xff")

    def test_write_string_reference(self):
        self.writer.writeStringReference("abc")
        self.assertEqual(self.writer.buffer, b"\x00\x00\x03abc")

    def test_write_string_reference_none_writes_empty_reference(self):
        self.writer.writeStringReference(None)
        self.assertEqual(self.writer.buffer, b"\x00\x00\x00")

    def test_write_string_reference_accepts_bytes(self):
        self.writer.writeStringReference(b"\x00\xff")
        self.assertEqual(self.writer.buffer, b"\x00\x00\x02\x00\xff")

    def test_write_bytes_appends_raw_data(self):
        self.writer.writeBytes(b"\xde\xad")
        self.writer.writeBytes(b"\xbe\xef")
        self.assertEqual(self.writer.buffer, b"\xde\xad\xbe\xef")


class WriterReferenceTests(unittest.TestCase):
    def setUp(self):
        self.writer = Writer(None)

    def test_write_data_reference_zero(self):
        self.writer.writeDataReference(0, 123)
        self.assertEqual(self.writer.buffer, b"\x00")

    def test_write_data_reference_pair(self):
        expected = Writer(None)
        expected.writeVint(16)
        expected.writeVint(7)
        self.writer.writeDataReference(16, 7)
        self.assertEqual(self.writer.buffer, expected.buffer)

    def test_write_array_vint(self):
        expected = Writer(None)
        expected.writeVint(3)
        for value in (1, 2, 3):
            expected.writeVint(value)
        self.writer.writeArrayVint([1, 2, 3])
        self.assertEqual(self.writer.buffer, expected.buffer)

    def test_hexa_accepts_prefix_dashes_and_spaces(self):
        self.writer.writeHexa("0x01 02-ff")
        self.assertEqual(self.writer.buffer, b"\x01\x02\xff")

    def test_hexa_ignores_empty_input(self):
        self.writer.writeHexa(None)
        self.writer.writeHexa("")
        self.assertEqual(self.writer.buffer, b"")


class WriterCompressedStringTests(unittest.TestCase):
    def test_write_compressed_string_header(self):
        writer = Writer(None)
        payload = b"hello compressed world"
        writer.writeCompressedString(payload)
        compressed_length = int.from_bytes(writer.buffer[:4], "big")
        uncompressed_length = int.from_bytes(writer.buffer[4:8], "little")
        compressed = writer.buffer[8:]
        self.assertEqual(uncompressed_length, len(payload))
        self.assertEqual(compressed_length, len(compressed) + 4)
        self.assertEqual(zlib.decompress(compressed), payload)


if __name__ == "__main__":
    unittest.main()
