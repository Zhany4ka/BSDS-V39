import unittest

from Logic.Data.DataManager import Reader, Writer


def encode_vint(value):
    writer = Writer(None)
    writer.writeVint(value)
    return writer.buffer


class VintRoundTripTests(unittest.TestCase):
    def test_round_trip_positive_values(self):
        for value in (0, 1, 2, 3, 7, 127, 128, 255, 256, 16383, 16384, 2 ** 31 - 1):
            with self.subTest(value=value):
                self.assertEqual(Reader(encode_vint(value)).readVint(), value)

    def test_round_trip_negative_values(self):
        for value in (-1, -2, -3, -64, -127, -128, -256, -123456, -(2 ** 31)):
            with self.subTest(value=value):
                self.assertEqual(Reader(encode_vint(value)).readVint(), value)

    def test_zero_is_single_zero_byte(self):
        self.assertEqual(encode_vint(0), b"\x00")

    def test_minus_one_uses_zigzag_encoding(self):
        # zigzag(-1) == 1, which the rotated varint layout stores as 0x40.
        self.assertEqual(encode_vint(-1), b"\x40")

    def test_known_positive_encodings_are_unchanged(self):
        self.assertEqual(encode_vint(1), b"\x01")
        self.assertEqual(encode_vint(127), b"\xbf\x01")
        self.assertEqual(encode_vint(128), b"\x80\x02")
        self.assertEqual(encode_vint(2 ** 31 - 1), b"\xbf\xff\xff\xff\x0f")

    def test_values_outside_signed_32_bit_range_are_rejected(self):
        for value in (2 ** 31, -(2 ** 31) - 1, 2 ** 32 - 1):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    encode_vint(value)

    def test_consecutive_vints_are_decoded_in_order(self):
        writer = Writer(None)
        values = [5, -1, 0, 300, -300, 2 ** 31 - 1, -(2 ** 31)]
        for value in values:
            writer.writeVint(value)
        reader = Reader(writer.buffer)
        self.assertEqual([reader.readVint() for _ in values], values)


class VintMalformedInputTests(unittest.TestCase):
    def test_truncated_varint_raises_eof_error(self):
        with self.assertRaises(EOFError):
            Reader(b"").readVarint()

    def test_continuation_bit_without_payload_raises_eof_error(self):
        with self.assertRaises(EOFError):
            Reader(b"\xff").readVint()

    def test_varint_longer_than_five_bytes_is_rejected(self):
        with self.assertRaises(ValueError):
            Reader(b"\xff\xff\xff\xff\xff\xff").readVint()

    def test_five_byte_varint_is_still_accepted(self):
        self.assertEqual(Reader(encode_vint(2 ** 31 - 1)).readVint(), 2 ** 31 - 1)


if __name__ == "__main__":
    unittest.main()
