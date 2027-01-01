import unittest

from Logic.Data.DataManager import Reader


class FixedWidthEofTests(unittest.TestCase):
    def assert_eof(self, data, method):
        with self.assertRaises(EOFError):
            getattr(Reader(data), method)()

    def test_read_byte_on_empty_stream(self):
        self.assert_eof(b"", "readByte")

    def test_read_boolean_on_empty_stream(self):
        self.assert_eof(b"", "readBoolean")

    def test_read_int8_on_empty_stream(self):
        self.assert_eof(b"", "readInt8")

    def test_read_int16_with_one_byte(self):
        self.assert_eof(b"\x01", "readInt16")

    def test_read_int24_with_two_bytes(self):
        self.assert_eof(b"\x01\x02", "readInt24")

    def test_read_int_with_three_bytes(self):
        self.assert_eof(b"\x01\x02\x03", "readInt")

    def test_read_int_le_with_three_bytes(self):
        self.assert_eof(b"\x01\x02\x03", "readIntLE")

    def test_read_long_with_seven_bytes(self):
        self.assert_eof(b"\x00" * 7, "readLong")

    def test_read_short_with_explicit_length(self):
        self.assert_eof(b"\x01", "readShort")

    def test_reader_consumes_exactly_the_requested_width(self):
        reader = Reader(b"\x00\x00\x00\x05\x06")
        self.assertEqual(reader.readInt(), 5)
        self.assertEqual(reader.readByte(), 6)


if __name__ == "__main__":
    unittest.main()
