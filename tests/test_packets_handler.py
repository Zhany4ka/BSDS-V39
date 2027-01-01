import io
import unittest
from contextlib import redirect_stdout
from unittest import mock

from Logic.Client.PlayerManager import Players
from Logic.Data.PacketsHandler import PacketsHandler
from Logic.Settings.Configuration import Configuration
from Messaging.Packets.Client.Authentication.LoginMessage import LoginMessage


def build_header(packet_id, payload=b"", version=1):
    return (
        packet_id.to_bytes(2, "big")
        + len(payload).to_bytes(3, "big")
        + version.to_bytes(2, "big")
        + payload
    )


class FakeSocket:
    def __init__(self, chunks):
        self.chunks = list(chunks)
        self.sent = []
        self.closed = False

    def recv(self, size):
        if not self.chunks:
            return b""
        chunk = self.chunks[0]
        if len(chunk) > size:
            self.chunks[0] = chunk[size:]
            return chunk[:size]
        self.chunks.pop(0)
        return chunk

    def sendall(self, data):
        self.sent.append(bytes(data))

    def close(self):
        self.closed = True


class PacketsHandlerTests(unittest.TestCase):
    def make_handler(self, chunks):
        handler = PacketsHandler()
        handler.client = FakeSocket(chunks)
        handler.player = Players()
        handler.player.device.major = 39
        return handler

    def test_eof_raises_connection_error(self):
        handler = self.make_handler([])
        with self.assertRaises(ConnectionError):
            handler.ReadHeader()

    def test_fragmented_header_is_reassembled(self):
        packet = build_header(60000, b"\xaa\xbb", version=3)
        handler = self.make_handler([packet[:2], packet[2:5], packet[5:]])
        with redirect_stdout(io.StringIO()) as output:
            handler.ReadHeader()
        self.assertIn("Name: Unknown Length: 2 Version: 3", output.getvalue())
        self.assertTrue(handler.client.sent)

    def test_known_unhandled_packet_is_reported_by_name(self):
        handler = self.make_handler([build_header(10100, b"\x00")])
        with redirect_stdout(io.StringIO()) as output:
            handler.ReadHeader()
        self.assertIn("Name: ClientHelloMessage", output.getvalue())

    def test_truncated_payload_raises_connection_error(self):
        header = build_header(10100, b"")
        header = header[:2] + (4).to_bytes(3, "big") + header[5:]
        handler = self.make_handler([header, b"ab"])
        with self.assertRaises(ConnectionError):
            handler.ReadHeader()

    def test_packet_payload_is_not_logged_by_default(self):
        self.assertFalse(Configuration.Print.get("Payloads", False))
        payload = b"SUPERSECRETTOKEN"
        handler = self.make_handler([build_header(60001, payload)])
        with redirect_stdout(io.StringIO()) as output:
            handler.ReadHeader()
        self.assertNotIn("SUPERSECRETTOKEN", output.getvalue())
        self.assertNotIn("Data:", output.getvalue())

    def test_payload_can_be_logged_when_explicitly_enabled(self):
        payload = b"\xde\xad"
        handler = self.make_handler([build_header(60002, payload)])
        previous = Configuration.Print.get("Payloads", False)
        Configuration.Print["Payloads"] = True
        try:
            with redirect_stdout(io.StringIO()) as output:
                handler.ReadHeader()
        finally:
            Configuration.Print["Payloads"] = previous
        self.assertIn("Data: b'\\xde\\xad'", output.getvalue())

    def test_login_payload_is_not_logged_before_decoding(self):
        payload = b"SUPERSECRETTOKEN"
        handler = self.make_handler([build_header(10101, payload)])
        with mock.patch.object(LoginMessage, "decode", side_effect=RuntimeError("stop")):
            with redirect_stdout(io.StringIO()) as output:
                with self.assertRaises(RuntimeError):
                    handler.ReadHeader()
        self.assertNotIn("SUPERSECRETTOKEN", output.getvalue())

    def test_keep_alive_packet_is_decoded_and_acknowledged(self):
        handler = self.make_handler([build_header(10108, b"")])
        with redirect_stdout(io.StringIO()) as output:
            handler.ReadHeader()
        self.assertIn("Name: KeepAliveMessage", output.getvalue())
        self.assertTrue(handler.client.sent)

    def test_single_byte_fragments_are_supported(self):
        packet = build_header(60003, b"\x01\x02\x03")
        handler = self.make_handler([bytes([byte]) for byte in packet])
        with redirect_stdout(io.StringIO()) as output:
            handler.ReadHeader()
        self.assertIn("Name: Unknown Length: 3", output.getvalue())


if __name__ == "__main__":
    unittest.main()
