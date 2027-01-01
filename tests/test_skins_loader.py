import unittest

from Logic.Files.Classes.Skins import Skins


class SkinsLoaderTests(unittest.TestCase):
    def test_skin_ids_are_unique_row_indices(self):
        ids = Skins.getSkinsID()
        self.assertEqual(len(ids), 427)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(ids[-1], 433)

    def test_rows_with_empty_names_keep_their_position(self):
        ids = Skins.getSkinsID()
        for expected in (344, 387, 394):
            self.assertIn(expected, ids)
        self.assertEqual([i for i in ids if 340 <= i <= 350], list(range(340, 351)))

    def test_disabled_skins_are_excluded(self):
        self.assertNotIn(129, Skins.getSkinsID())

    def test_get_brawler_by_skin(self):
        self.assertEqual(Skins.getBrawlerBySkin(0), 0)
        self.assertEqual(Skins.getBrawlerBySkin(1), 1)
        self.assertEqual(Skins.getBrawlerBySkin(10), 5)

    def test_get_brawler_by_unknown_skin_returns_none(self):
        self.assertIsNone(Skins.getBrawlerBySkin(99999))
        self.assertIsNone(Skins.getBrawlerBySkin(-1))

    def test_skin_info_by_id(self):
        info = Skins.getSkinInfoByID(0)
        self.assertEqual(info[0], 0)
        self.assertIn("BanditGirlDefault", info)
        self.assertNotIn("", info)

    def test_skin_info_by_unknown_id_returns_none(self):
        self.assertIsNone(Skins.getSkinInfoByID(99999))

    def test_skins_for_brawler_accepts_character_name(self):
        ids = [row[0] for row in Skins.getSkinsForBrawler("ShotgunGirl")]
        self.assertEqual(ids, [0, 29, 52, 122, 159, 195, 196, 320, 321, 322, 359])

    def test_skins_for_brawler_accepts_item_name(self):
        self.assertEqual(
            Skins.getSkinsForBrawler("shelly"),
            Skins.getSkinsForBrawler("ShotgunGirl"),
        )

    def test_skins_for_unknown_brawler_is_empty(self):
        self.assertEqual(Skins.getSkinsForBrawler("NoSuchCharacter"), [])

    def test_skin_info_by_name_matches_id_lookup(self):
        self.assertEqual(
            Skins.getSkinInfoByName("BanditGirlDefault"),
            Skins.getSkinInfoByID(0),
        )
        self.assertIsNone(Skins.getSkinInfoByName("NoSuchSkin"))

    def test_get_skins_info_covers_every_row(self):
        self.assertEqual(len(Skins.getSkinsInfo()), 434)
        self.assertEqual(Skins.getSkinsInfo()[0][0], 0)


if __name__ == "__main__":
    unittest.main()
