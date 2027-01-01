import os
import tempfile
import unittest
from unittest import mock

import Messaging.Packets.Client.Authentication.LoginMessage as login_module
from Database.DatabaseManager import DatabaseManager
from Logic.Client.ClientsManager import ClientsManager
from Logic.Client.PlayerManager import Players
from Logic.Data.DataManager import Writer
from Messaging.Packets.Client.Authentication.LoginMessage import LoginMessage


def build_login(high_id, low_id, token, major=39, minor=1, build=2):
    writer = Writer(None)
    writer.writeInt(high_id)
    writer.writeInt(low_id)
    writer.writeString(token)
    writer.writeInt(major)
    writer.writeInt(minor)
    writer.writeInt(build)
    return writer.buffer


class LoginFlowTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = DatabaseManager(os.path.join(self.tmp.name, "login.sqlite"))
        self.player = Players()
        self.client = mock.Mock()
        patchers = [
            mock.patch.object(login_module, "DatabaseManager", return_value=self.db),
            mock.patch.object(login_module, "LoginOkMessage"),
            mock.patch.object(login_module, "OwnHomeDataMessage"),
            mock.patch.object(login_module, "MyAllianceMessage"),
        ]
        self.mocks = [patcher.start() for patcher in patchers]
        for patcher in patchers:
            self.addCleanup(patcher.stop)
        self.login_ok, self.home, self.alliance = self.mocks[1:]

    def tearDown(self):
        with ClientsManager._lock:
            ClientsManager.SocketsList["Sockets"].clear()
        self.db.close()
        self.tmp.cleanup()

    def make_message(self, payload):
        return LoginMessage(self.client, self.player, payload)


class LoginDecodeTests(LoginFlowTestCase):
    def test_decode_reads_credentials_and_device(self):
        message = self.make_message(build_login(3, 1234, "token", major=0, minor=4, build=5))
        message.decode()
        self.assertFalse(message.encrypted)
        self.assertEqual(self.player.HighID, 3)
        self.assertEqual(self.player.LowID, 1234)
        self.assertEqual(self.player.Token, "token")
        self.assertEqual(self.player.device.major, 39)
        self.assertEqual(self.player.device.minor, 4)
        self.assertEqual(self.player.device.build, 5)

    def test_truncated_payload_marks_message_as_encrypted(self):
        message = self.make_message(b"\x00\x00")
        message.decode()
        self.assertTrue(message.encrypted)


class LoginProcessTests(LoginFlowTestCase):
    def test_existing_account_is_loaded_and_socket_registered(self):
        existing = Players()
        existing.Name = "Stored"
        data = existing.CreateAccount(3, 1234, "token")
        self.db.createAccount(1234, "token", data)
        message = self.make_message(build_login(3, 1234, "token"))
        message.decode()
        message.process()
        self.assertEqual(self.player.Name, "Stored")
        self.assertIs(ClientsManager.GetSocket(1234), self.client)
        self.login_ok.assert_called_once_with(self.client, self.player)
        self.home.assert_called_once_with(self.client, self.player)
        self.alliance.assert_called_once_with(self.client, self.player)
        self.login_ok.return_value.send.assert_called_once_with(1234, 2)
        self.home.return_value.send.assert_called_once_with(1234)
        self.alliance.return_value.send.assert_called_once_with(1234)

    def test_unknown_account_is_created_with_client_credentials(self):
        message = self.make_message(build_login(3, 555, "fresh-token"))
        message.decode()
        message.process()
        rows = self.db.getPlayerWithLowID(555)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][1], "fresh-token")
        self.assertIs(ClientsManager.GetSocket(555), self.client)
        self.login_ok.assert_called_once_with(self.client, self.player)

    def test_zero_low_id_allocates_new_credentials(self):
        message = self.make_message(build_login(0, 0, ""))
        message.decode()
        message.process()
        self.assertNotEqual(self.player.LowID, 0)
        self.assertEqual(len(self.player.Token), 40)
        self.assertEqual(self.db.GetAllDb(), [self.player.LowID])

    def test_unsupported_version_does_not_send_login_packets(self):
        message = self.make_message(build_login(3, 1234, "token", major=40))
        message.decode()
        message.process()
        self.login_ok.assert_not_called()
        self.home.assert_not_called()
        self.assertIs(ClientsManager.GetSocket(1234), self.client)

    def test_encrypted_message_does_not_touch_the_database(self):
        message = self.make_message(b"\x00\x00")
        message.decode()
        message.process()
        self.assertEqual(self.db.GetAllDb(), [])
        self.assertIsNone(ClientsManager.GetSocket(0))


if __name__ == "__main__":
    unittest.main()
