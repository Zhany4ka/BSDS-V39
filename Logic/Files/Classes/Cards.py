from Logic.Files.CsvTable import data_rows

# MetaType column of cards.csv.
UNLOCK_META_TYPE = '0'
STAR_POWER_META_TYPE = '4'
GADGET_META_TYPE = '5'


def _is_available(row):
    """A card is available when it is neither disabled nor locked."""
    return row[4].lower() != 'true' and row[5].lower() != 'true'


class Cards:
    @staticmethod
    def getStarpowersID():
        """Return the card index of every star power that is available."""
        cards = []
        for index, row in enumerate(data_rows('cards.csv')):
            if len(row) > 7 and row[7] == STAR_POWER_META_TYPE and _is_available(row):
                cards.append(index)
        return cards

    @staticmethod
    def getBrawlersUnlockID():
        """Return the card index of every character unlock card."""
        cards = []
        for index, row in enumerate(data_rows('cards.csv')):
            if len(row) > 7 and row[7] == UNLOCK_META_TYPE and _is_available(row):
                cards.append(index)
        return cards

    @staticmethod
    def _getBrawlerName(brawlerID):
        characters = data_rows('characters.csv')
        if not 0 <= brawlerID < len(characters):
            return None
        return characters[brawlerID][0]

    @staticmethod
    def get_spg_by_brawlerID(brawlerID, type):
        """Return the first available star power (4) or gadget (5) of a brawler."""
        type = str(type)
        if type not in (STAR_POWER_META_TYPE, GADGET_META_TYPE):
            return None
        name = Cards._getBrawlerName(brawlerID)
        if not name:
            return None
        for index, row in enumerate(data_rows('cards.csv')):
            if len(row) > 7 and row[3] == name and row[7] == type and _is_available(row):
                return index
        return None

    @staticmethod
    def get_unlocked_spg(brawlerID):
        """Return every available star power and gadget card of a brawler."""
        name = Cards._getBrawlerName(brawlerID)
        if not name:
            return []
        ids = []
        for index, row in enumerate(data_rows('cards.csv')):
            if (
                len(row) > 7
                and row[3] == name
                and row[7] in (STAR_POWER_META_TYPE, GADGET_META_TYPE)
                and _is_available(row)
            ):
                ids.append(index)
        return ids
