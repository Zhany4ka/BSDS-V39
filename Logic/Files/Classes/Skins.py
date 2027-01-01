from Logic.Files.CsvTable import data_rows


def _formatted_row(index, row):
    return [index] + [value for value in row if value != '']


def _character_names(name):
    """Return the character names that the given identifier refers to."""
    wanted = name.lower()
    names = set()
    for row in data_rows('characters.csv'):
        if len(row) > 3 and (row[0].lower() == wanted or row[3].lower() == wanted):
            names.add(row[0])
    return names


class Skins:
    @staticmethod
    def getSkinsID():
        """Return the row index of every enabled skin.

        Every CSV row keeps its position, including rows with an empty name:
        the client addresses skins by their row index, so skipped rows must
        not shift the ids of the following skins.
        """
        return [
            index
            for index, row in enumerate(data_rows('skins.csv'))
            if len(row) > 2 and row[2].lower() != 'true'
        ]

    @staticmethod
    def getBrawlerBySkin(skinID):
        """Return the character index that owns the given skin, or None."""
        skins = data_rows('skins.csv')
        if not 0 <= skinID < len(skins):
            return None
        confName = skins[skinID][1]
        confToCharacter = {
            row[0]: row[1]
            for row in data_rows('skin_confs.csv')
            if len(row) > 1
        }
        brawlerName = confToCharacter.get(confName)
        if not brawlerName:
            return None
        for index, row in enumerate(data_rows('characters.csv')):
            if row and row[0] == brawlerName:
                return index
        return None

    @staticmethod
    def getSkinInfoByID(id):
        """Return a formatted skin row with its index, or None."""
        skins = data_rows('skins.csv')
        if not 0 <= id < len(skins):
            return None
        return _formatted_row(id, skins[id])

    @staticmethod
    def getSkinsForBrawler(name):
        """Return formatted skin rows that belong to a character.

        ``name`` may be the character name (``ShotgunGirl``) or its item
        identifier (``shelly``); matching is case-insensitive.
        """
        names = _character_names(name)
        if not names:
            return []
        confToCharacter = {
            row[0]: row[1]
            for row in data_rows('skin_confs.csv')
            if len(row) > 1
        }
        result = []
        for index, row in enumerate(data_rows('skins.csv')):
            if len(row) <= 2 or row[2].lower() == 'true':
                continue
            if confToCharacter.get(row[1]) in names:
                result.append(_formatted_row(index, row))
        return result

    @staticmethod
    def getSkinInfoByName(name):
        """Return the formatted row of the first skin with the given name."""
        for index, row in enumerate(data_rows('skins.csv')):
            if row and row[0] == name:
                return _formatted_row(index, row)
        return None

    @staticmethod
    def getSkinsInfo():
        """Return every formatted skin row."""
        return [
            _formatted_row(index, row)
            for index, row in enumerate(data_rows('skins.csv'))
        ]
