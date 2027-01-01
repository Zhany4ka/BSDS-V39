import os
import tempfile
import unittest
from unittest import mock

import Messaging.Commands.Client.LogicEnableSkinRandomizerCommand as enable_module
import Messaging.Commands.Client.LogicSelectCharacterCommand as select_character_module
import Messaging.Commands.Client.LogicSelectSkinCommand as select_skin_module
import Messaging.Commands.Server.LogicChangeAvatarNameCommand as change_name_module
from Database.DatabaseManager import DatabaseManager
from Logic.Client.PlayerManager import Players
from Logic.Data.DataManager import Reader, Writer
from Messaging.Commands.Client.LogicClearShopTickersCommand import LogicClearShopTickersCommand
from Messaging.Commands.Client.LogicGatchaCommand import LogicGatchaCommand
from Messaging.Commands.Client.LogicHeroSeenCommand import LogicHeroSeenCommand
from Messaging.Commands.Client.LogicPurchaseHeroLvlUpMaterialCommand import LogicPurchaseHeroLvlUpMaterialCommand
from Messaging.Commands.Client.LogicSelectEmoteCommand import LogicSelectEmoteCommand
from Messaging.Commands.Client.LogicSelectStarPowerCommand import LogicSelectStarPowerCommand
from Messaging.Commands.Server.LogicChangeAvatarNameCommand import LogicChangeAvatarNameCommand


class CommandTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = DatabaseManager(os.path.join(self.tmp.name, "commands.sqlite"))
        self.player = Players()
        self.player.LowID = 1234
        self.player.Token = "token"
        data = self.player.CreateAccount(1, 1234, "token")
        self.db.createAccount(1234, "token", data)

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def document(self):
        return self.db.getPlayerDocument(1234)


class SelectCharacterCommandTests(CommandTestCase):
    def test_selecting_a_brawler_updates_the_account(self):
        data = Writer(None)
        data.writeVint(16)
        data.writeVint(5)
        command = select_character_module.LogicSelectCharacterCommand(None, self.player, data.buffer)
        command.decode()
        with mock.patch.object(select_character_module, "DatabaseManager", return_value=self.db):
            command.process()
        self.assertEqual(self.document()["brawlerID"], 5)

    def test_missing_account_is_ignored(self):
        self.player.LowID = 999
        data = Writer(None)
        data.writeVint(16)
        data.writeVint(5)
        command = select_character_module.LogicSelectCharacterCommand(None, self.player, data.buffer)
        command.decode()
        with mock.patch.object(select_character_module, "DatabaseManager", return_value=self.db):
            command.process()
        self.assertEqual(self.db.GetAllDb(), [1234])


class SelectSkinCommandTests(CommandTestCase):
    def test_selecting_skin_updates_skin_id_and_selection(self):
        data = Writer(None)
        data.writeVint(29)
        data.writeVint(0)
        data.writeBoolean(False)
        data.writeVint(0)
        command = select_skin_module.LogicSelectSkinCommand(None, self.player, data.buffer)
        command.decode()
        with mock.patch.object(select_skin_module, "DatabaseManager", return_value=self.db):
            command.process()
        document = self.document()
        self.assertEqual(document["skinID"], 0)
        self.assertEqual(document["selectedSkin"]["0"], 0)

    def test_random_skin_is_appended(self):
        self.player.CreateAccount(1, 1234, "token")
        data = Writer(None)
        data.writeVint(0)
        data.writeBoolean(False)
        data.writeVint(29)
        data.writeVint(2)
        command = select_skin_module.LogicSelectSkinCommand(None, self.player, data.buffer)
        command.decode()
        with mock.patch.object(select_skin_module, "DatabaseManager", return_value=self.db):
            command.process()
        self.assertEqual(self.document()["selectedRandomSkin"], [2])

    def test_missing_account_is_ignored(self):
        self.player.LowID = 999
        data = Writer(None)
        data.writeVint(29)
        data.writeVint(0)
        data.writeBoolean(False)
        data.writeVint(0)
        command = select_skin_module.LogicSelectSkinCommand(None, self.player, data.buffer)
        command.decode()
        with mock.patch.object(select_skin_module, "DatabaseManager", return_value=self.db):
            command.process()
        self.assertEqual(self.db.GetAllDb(), [1234])


class EnableSkinRandomizerCommandTests(CommandTestCase):
    def make_command(self, skin_id, state):
        data = Writer(None)
        data.writeVint(29)
        data.writeVint(skin_id)
        data.writeBoolean(state)
        command = enable_module.LogicEnableSkinRandomizerCommand(None, self.player, data.buffer)
        command.decode()
        return command

    def test_enabling_sets_randomizer_state(self):
        command = self.make_command(1, True)
        with mock.patch.object(enable_module, "DatabaseManager", return_value=self.db):
            command.process()
        document = self.document()
        self.assertEqual(document["brawlerState"]["1"], 18)
        self.assertEqual(document["selectedSkin"]["1"], 1)

    def test_disabling_restores_default_state(self):
        command = self.make_command(1, False)
        with mock.patch.object(enable_module, "DatabaseManager", return_value=self.db):
            command.process()
        self.assertEqual(self.document()["brawlerState"]["1"], 2)

    def test_unknown_skin_does_not_touch_the_account(self):
        command = self.make_command(999999, True)
        before = self.document()
        with mock.patch.object(enable_module, "DatabaseManager", return_value=self.db):
            command.process()
        self.assertEqual(self.document()["brawlerState"], before["brawlerState"])


class ChangeAvatarNameCommandTests(CommandTestCase):
    def test_name_change_is_persisted_and_acknowledged(self):
        self.player.Name = "Renamed"
        with mock.patch.object(change_name_module, "DatabaseManager", return_value=self.db):
            command = LogicChangeAvatarNameCommand(None, self.player)
            command.encode()
        document = self.document()
        self.assertEqual(document["name"], "Renamed")
        self.assertTrue(document["IsRegistred"])
        reader = Reader(command.buffer)
        self.assertEqual(reader.readVint(), 201)
        self.assertEqual(reader.readString(), "Renamed")

    def test_missing_account_still_acknowledges_the_packet(self):
        self.player.LowID = 999
        self.player.Name = "Renamed"
        with mock.patch.object(change_name_module, "DatabaseManager", return_value=self.db):
            command = LogicChangeAvatarNameCommand(None, self.player)
            command.encode()
        self.assertEqual(Reader(command.buffer).readVint(), 201)
        self.assertEqual(self.db.GetAllDb(), [1234])


class DecodeOnlyCommandTests(unittest.TestCase):
    def decode(self, command_cls, build):
        data = Writer(None)
        build(data)
        command = command_cls(None, Players(), data.buffer)
        command.decode()
        command.process()

    def test_simple_commands_decode_their_payloads(self):
        self.decode(LogicGatchaCommand, lambda writer: writer.writeVint(0))
        self.decode(
            LogicClearShopTickersCommand,
            lambda writer: [writer.writeVint(0) for _ in range(4)],
        )
        self.decode(LogicPurchaseHeroLvlUpMaterialCommand, lambda writer: writer.writeVint(0))

    def test_hero_seen_decodes_data_reference_and_int(self):
        self.decode(LogicHeroSeenCommand, lambda writer: (writer.writeVint(16), writer.writeVint(2), writer.writeInt(5)))

    def test_select_emote_decodes_reference_and_vint(self):
        self.decode(LogicSelectEmoteCommand, lambda writer: (writer.writeVint(52), writer.writeVint(3), writer.writeVint(1)))

    def test_select_starpower_decodes_reference(self):
        self.decode(LogicSelectStarPowerCommand, lambda writer: (writer.writeVint(23), writer.writeVint(76)))


if __name__ == "__main__":
    unittest.main()
