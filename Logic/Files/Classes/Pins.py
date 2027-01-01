from Logic.Files.CsvTable import data_rows


class Pins:
    @staticmethod
    def getPinsID():
        """Return the row index of every enabled emote/pin.

        Rows with an empty name still occupy an index, so every row is
        counted regardless of its name.
        """
        return [
            index
            for index, row in enumerate(data_rows('emotes.csv'))
            if len(row) > 1 and row[1].lower() != 'true'
        ]
