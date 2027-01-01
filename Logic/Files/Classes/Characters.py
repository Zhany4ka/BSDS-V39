from Logic.Files.CsvTable import data_rows


class Characters:
    @staticmethod
    def getBrawlersID():
        """Return the CSV row index of every playable hero."""
        BrawlersID = []
        for index, row in enumerate(data_rows('characters.csv')):
            if len(row) <= 23:
                continue
            if row[23] == 'Hero' and row[1].lower() != 'true' and row[2].lower() != 'true' and row[0] != "MechaDudeBig":
                BrawlersID.append(index)
        return BrawlersID
