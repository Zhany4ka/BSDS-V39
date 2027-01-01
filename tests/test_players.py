import unittest

from Logic.Client.PlayerManager import Players


class PlayersInstanceIsolationTests(unittest.TestCase):
    def test_mutable_profile_state_is_not_shared(self):
        first = Players()
        second = Players()
        first.selectedSkin[0] = 42
        first.brawlerState[0] = 18
        first.brawlersTrophies[0] = 900
        first.friends.append("friend")
        first.room_id[0] = 7
        first.selectedRandomSkin.append(5)
        first.roomInfo["mapID"] = 3

        self.assertEqual(second.selectedSkin[0], 0)
        self.assertEqual(second.brawlerState[0], 2)
        self.assertEqual(second.brawlersTrophies[0], 1250)
        self.assertEqual(second.friends, [])
        self.assertEqual(second.room_id, [0, 0])
        self.assertEqual(second.selectedRandomSkin, [])
        self.assertEqual(second.roomInfo["mapID"], 0)

    def test_device_build_info_is_not_shared(self):
        first = Players()
        second = Players()
        first.device.major = 39
        self.assertEqual(second.device.major, 0)

    def test_scalar_profile_state_is_not_shared(self):
        first = Players()
        second = Players()
        first.Name = "First"
        first.trophies = 1
        first.LowID = 123
        self.assertEqual(second.Name, "Guest")
        self.assertEqual(second.trophies, 10000)
        self.assertEqual(second.LowID, 0)

    def test_default_profile_values(self):
        player = Players()
        self.assertEqual(player.trophies, 10000)
        self.assertEqual(player.highestTrophies, 10000)
        self.assertEqual(player.level, 500)
        self.assertEqual(player.starpowerID, 76)
        self.assertEqual(player.roomInfo, {"eventSlot": 0, "mapID": 0, "roomType": 0})

    def test_static_catalogs_are_available(self):
        self.assertEqual(len(Players.allBrawlers), 52)
        self.assertEqual(len(Players.allSkins), 427)
        self.assertIn(5, Players.allMaps)


class PlayersAccountTests(unittest.TestCase):
    def test_create_account_keeps_provided_credentials(self):
        player = Players()
        player.Name = "Tester"
        data = player.CreateAccount(7, 12345678, "token-value")
        self.assertEqual((player.HighID, player.LowID, player.Token), (7, 12345678, "token-value"))
        self.assertEqual(data["HighID"], 7)
        self.assertEqual(data["LowID"], 12345678)
        self.assertEqual(data["Token"], "token-value")
        self.assertEqual(data["name"], "Tester")

    def test_create_account_allocates_credentials_when_low_id_is_zero(self):
        player = Players()
        data = player.CreateAccount(0, 0, "")
        self.assertTrue(0 <= player.HighID <= 9)
        self.assertTrue(0 <= player.LowID < 10 ** 8)
        self.assertEqual(len(player.Token), 40)
        self.assertEqual(data["LowID"], player.LowID)
        self.assertEqual(data["Token"], player.Token)
        self.assertEqual(data["HighID"], player.HighID)

    def test_account_document_has_expected_fields(self):
        data = Players().CreateAccount(1, 2, "token")
        expected = {
            "HighID", "LowID", "Token", "name", "allianceID", "PlayerState",
            "LastOnline", "DoNotDisturb", "brawlerID", "skinID", "selectedSkin",
            "selectedRandomSkin", "brawlersTrophies", "brawlerState", "starpowerID",
            "playericon", "namecolor", "highestTrophies", "IsRegistred", "trophies",
            "experience", "level", "gems", "coins", "isBanned", "gameroomID",
            "roomInfo", "friend",
        }
        self.assertEqual(set(data), expected)

    def test_account_document_round_trips_through_json(self):
        import json

        data = Players().CreateAccount(1, 2, "token")
        restored = json.loads(json.dumps(data))
        self.assertEqual(restored["brawlerState"]["0"], 2)
        self.assertEqual(restored["roomInfo"]["mapID"], 0)


if __name__ == "__main__":
    unittest.main()
