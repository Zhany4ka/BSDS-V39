import json
import os
import tempfile
import unittest

from Database.DatabaseManager import DatabaseManager
from Logic.Client.PlayerManager import Players


class DatabaseTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "test.sqlite")
        self.db = DatabaseManager(self.path)

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def make_account(self, low_id=12345678, token="token-value", name="Tester"):
        player = Players()
        player.Name = name
        data = player.CreateAccount(1, low_id, token)
        self.db.createAccount(low_id, token, data)
        return data


class DatabaseAccountTests(DatabaseTestCase):
    def test_created_account_is_listed(self):
        self.make_account()
        self.assertEqual(self.db.GetAllDb(12345678), [12345678])

    def test_account_can_be_fetched_by_low_id(self):
        self.make_account()
        rows = self.db.getPlayerWithLowID(12345678)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0], 12345678)
        self.assertEqual(rows[0][1], "token-value")
        self.assertEqual(json.loads(rows[0][2])["name"], "Tester")

    def test_account_can_be_fetched_by_token(self):
        self.make_account(token="lookup-token")
        rows = self.db.getPlayerDB("lookup-token")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0], 12345678)

    def test_unknown_low_id_returns_no_rows(self):
        self.assertEqual(self.db.getPlayerWithLowID(1), [])

    def test_update_replaces_stored_document(self):
        self.make_account()
        data = json.loads(self.db.getPlayerWithLowID(12345678)[0][2])
        data["name"] = "Renamed"
        data["trophies"] = 1234
        self.db.update_player_data(data, 12345678)
        reloaded = json.loads(self.db.getPlayerWithLowID(12345678)[0][2])
        self.assertEqual(reloaded["name"], "Renamed")
        self.assertEqual(reloaded["trophies"], 1234)


class DatabaseLoadTests(DatabaseTestCase):
    def test_load_account_restores_profile_fields(self):
        data = self.make_account()
        player = Players()
        self.assertTrue(self.db.LoadAccount(12345678, player))
        self.assertEqual(player.Name, "Tester")
        self.assertEqual(player.trophies, data["trophies"])
        self.assertEqual(player.brawlerState, data["brawlerState"])
        self.assertEqual(player.selectedSkin, data["selectedSkin"])

    def test_load_account_returns_false_for_missing_account(self):
        player = Players()
        self.assertFalse(self.db.LoadAccount(999, player))
        self.assertEqual(player.Name, "Guest")

    def test_load_account_rejects_malformed_json(self):
        with self.db.conn:
            self.db.cursor.execute(
                "INSERT INTO main (LowID, Token, Data) VALUES (?, ?, ?)",
                (55, "token", "not json"),
            )
        self.assertFalse(self.db.LoadAccount(55, Players()))

    def test_load_account_rejects_non_object_json(self):
        with self.db.conn:
            self.db.cursor.execute(
                "INSERT INTO main (LowID, Token, Data) VALUES (?, ?, ?)",
                (56, "token", "[1, 2, 3]"),
            )
        self.assertFalse(self.db.LoadAccount(56, Players()))

    def test_load_account_ignores_missing_optional_fields(self):
        with self.db.conn:
            self.db.cursor.execute(
                "INSERT INTO main (LowID, Token, Data) VALUES (?, ?, ?)",
                (57, "token", json.dumps({"name": "Partial"})),
            )
        player = Players()
        self.assertTrue(self.db.LoadAccount(57, player))
        self.assertEqual(player.Name, "Partial")
        self.assertEqual(player.level, 500)

    def test_unicode_names_round_trip_without_ascii_escaping(self):
        self.make_account(name="Игрок")
        raw = self.db.getPlayerWithLowID(12345678)[0][2]
        self.assertIn("Игрок", raw)
        player = Players()
        self.db.LoadAccount(12345678, player)
        self.assertEqual(player.Name, "Игрок")


class DatabaseSchemaTests(unittest.TestCase):
    def test_opening_same_database_twice_is_safe(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "twice.sqlite")
            first = DatabaseManager(path)
            first.close()
            second = DatabaseManager(path)
            self.assertEqual(second.GetAllDb(), [])
            second.close()


if __name__ == "__main__":
    unittest.main()
