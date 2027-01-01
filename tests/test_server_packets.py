import unittest
from types import SimpleNamespace
from unittest import mock

import Messaging.Packets.Server.Home.OwnHomeDataMessage as own_home_module
from Logic.Classes.LogicClientAvatar import LogicClientAvatar
from Logic.Classes.LogicClientHome import LogicClientHome
from Logic.Client.PlayerManager import Players
from Logic.Data.DataManager import Reader, Writer
from Messaging.Packets.Server.Alliance.MyAllianceMessage import MyAllianceMessage
from Messaging.Packets.Server.Authentication.LoginFailedMessage import LoginFailedMessage
from Messaging.Packets.Server.Authentication.LoginOkMessage import LoginOkMessage
from Messaging.Packets.Server.Battle.BattleEndMessage import BattleEndMessage
from Messaging.Packets.Server.Home.LobbyInfoMessage import LobbyInfoMessage
from Messaging.Packets.Server.Home.OwnHomeDataMessage import OwnHomeDataMessage
from Messaging.Packets.Server.Home.PlayerProfileMessage import PlayerProfileMessage
from Messaging.Packets.Server.Socket.KeepAliveServerMessage import KeepAliveServerMessage


class ServerPacketTests(unittest.TestCase):
    def setUp(self):
        self.player = Players()
        self.player.HighID = 2
        self.player.LowID = 99
        self.player.Name = "Tester"
        self.player.Token = "test-token"
        self.player.device.major = 39
        self.player.device.minor = 1
        self.player.device.build = 2

    def test_login_ok_starts_with_identity_and_token(self):
        message = LoginOkMessage(None, self.player)
        message.encode()
        self.assertEqual(message.id, 20104)
        reader = Reader(message.buffer)
        self.assertEqual(reader.readLong(), [2, 99])
        self.assertEqual(reader.readLong(), [2, 99])
        self.assertEqual(reader.readString(), "test-token")
        self.assertEqual(reader.readString(), b"")
        self.assertEqual(reader.readString(), b"")
        self.assertEqual(reader.readInt(), 39)
        self.assertEqual(reader.readInt(), 110)
        self.assertEqual(reader.readInt(), 1)
        self.assertEqual(reader.readString(), "prod")

    def test_login_failed_starts_with_error_code(self):
        message = LoginFailedMessage(None, self.player)
        message.encode()
        reader = Reader(message.buffer)
        self.assertEqual(message.id, 20103)
        self.assertEqual(reader.readInt(), 1)
        self.assertEqual(reader.readString(), b"")

    def test_my_alliance_encodes_empty_alliance(self):
        message = MyAllianceMessage(None, self.player)
        message.encode()
        self.assertEqual(message.buffer, b"\x00\x00")

    def test_keep_alive_server_message_has_empty_body(self):
        message = KeepAliveServerMessage(None, self.player)
        message.encode()
        self.assertEqual(message.buffer, b"")
        self.assertEqual(message.id, 20108)

    def test_lobby_info_contains_client_count_and_version(self):
        message = LobbyInfoMessage(None, self.player)
        message.encode()
        reader = Reader(message.buffer)
        self.assertIsInstance(reader.readVint(), int)
        info = reader.readString()
        self.assertIn("Version: 39.2.1", info)
        self.assertEqual(reader.readVint(), 0)

    def test_player_profile_starts_with_requested_player_id(self):
        entry = SimpleNamespace(playerID=[2, 99])
        message = PlayerProfileMessage(None, self.player, entry)
        message.encode()
        reader = Reader(message.buffer)
        self.assertEqual(reader.readVLong(), [2, 99])
        self.assertEqual(reader.readVint(), 0)
        self.assertEqual(reader.readVint(), len(self.player.allBrawlers))

    def test_battle_end_starts_with_battle_identity(self):
        players = {
            "0": {
                "IsPlayer": True,
                "Unknown": 0,
                "BrawlerID": [16, 0],
                "SkinID": [29, 1],
                "Name": "Tester",
            }
        }
        message = BattleEndMessage(None, self.player, players, [])
        message.encode()
        reader = Reader(message.buffer)
        self.assertEqual(message.id, 23456)
        self.assertEqual(reader.readLong(), [0, 1])
        self.assertEqual(reader.readLong(), [0, 1])
        self.assertEqual(reader.readVint(), 1)
        self.assertEqual(reader.readVint(), 0)
        self.assertEqual(reader.readVint(), 0)
        self.assertEqual(reader.readVint(), 1250)

    def test_own_home_data_encodes_home_sections_after_two_flags(self):
        message = OwnHomeDataMessage(None, self.player)
        with mock.patch.object(own_home_module, "DatabaseManager") as database_cls:
            database_cls.return_value.LoadAccount.return_value = False
            message.encode()
        expected = Writer(None)
        expected.player = self.player
        LogicClientHome.encode(expected)
        LogicClientAvatar.encode(expected)
        reader = Reader(message.buffer)
        self.assertEqual(reader.readVint(), 0)
        self.assertEqual(reader.readVint(), 0)
        self.assertEqual(message.buffer[2:], expected.buffer)
        self.assertEqual(message.id, 24101)


if __name__ == "__main__":
    unittest.main()
