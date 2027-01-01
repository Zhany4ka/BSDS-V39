import unittest

from Logic.Files.Classes.Cards import Cards


class CardsLoaderTests(unittest.TestCase):
    def test_starpower_ids_skip_disabled_and_locked_cards(self):
        ids = Cards.getStarpowersID()
        self.assertEqual(len(ids), 104)
        self.assertEqual(ids[:5], [76, 77, 78, 79, 80])
        self.assertEqual(ids[-3:], [422, 431, 432])
        self.assertEqual(len(ids), len(set(ids)))

    def test_unlock_card_ids(self):
        ids = Cards.getBrawlersUnlockID()
        self.assertEqual(len(ids), 52)
        self.assertEqual(ids[:5], [0, 4, 8, 12, 16])
        self.assertEqual(ids[-3:], [410, 417, 427])

    def test_starpower_lookup_for_shelly(self):
        self.assertEqual(Cards.get_spg_by_brawlerID(0, 4), 76)

    def test_gadget_lookup_for_shelly(self):
        self.assertEqual(Cards.get_spg_by_brawlerID(0, 5), 255)

    def test_lookup_accepts_string_meta_type(self):
        self.assertEqual(Cards.get_spg_by_brawlerID(0, '4'), 76)

    def test_disabled_card_is_not_returned(self):
        # ShotgunGirl_unique_3 (index 162) is disabled and locked.
        self.assertNotIn(162, Cards.get_unlocked_spg(0))

    def test_unlocked_cards_for_shelly_include_starpowers_and_gadgets(self):
        self.assertEqual(Cards.get_unlocked_spg(0), [76, 135, 255, 288])

    def test_unknown_brawler_returns_none_or_empty_list(self):
        self.assertIsNone(Cards.get_spg_by_brawlerID(9999, 4))
        self.assertEqual(Cards.get_unlocked_spg(9999), [])

    def test_unknown_card_type_returns_none(self):
        self.assertIsNone(Cards.get_spg_by_brawlerID(0, 7))


if __name__ == "__main__":
    unittest.main()
