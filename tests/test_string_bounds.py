import unittest

from Logic.Data.DataManager import Reader, Writer


class FixedStringBoundsTests(unittest.TestCase):
    def test_truncated_string_raises_index_error(self):
        with self.assertRaises(IndexError):
            Reader(b"\x00\x00\x00\x0aabc").readString()

    def test_huge_length_raises_index_error_instead_of_allocating(self):
        with self.assertRaises(IndexError):
            Reader(b"\x7f\xff\xff\xffabc").readString()

    def test_negative_length_raises_index_error(self):
        with self.assertRaises(IndexError):
            Reader(b"\xff\xff\xff\xfeabc").readString()

    def test_length_beyond_stream_end_raises_index_error(self):
        with self.assertRaises(IndexError):
            Reader(b"\x00\x00\x00\x05ab").readString()


class ShortStringBoundsTests(unittest.TestCase):
    def test_truncated_short_string_raises_index_error(self):
        writer = Writer(None)
        writer.writeVint(10)
        writer.writeBytes(b"abc")
        with self.assertRaises(IndexError):
            Reader(writer.buffer).readStringBot()

    def test_null_short_string_returns_empty_bytes(self):
        writer = Writer(None)
        writer.writeVint(-1)
        self.assertEqual(Reader(writer.buffer).readStringBot(), b"")

    def test_negative_short_string_length_raises_index_error(self):
        writer = Writer(None)
        writer.writeVint(-2)
        with self.assertRaises(IndexError):
            Reader(writer.buffer).readStringBot()


if __name__ == "__main__":
    unittest.main()
