from Logic.Files.CsvTable import data_rows


class Locations:
    @staticmethod
    def getAllMaps():
        """Return the row index of every enabled map location."""
        return [
            index
            for index, row in enumerate(data_rows('locations.csv'))
            if len(row) > 1 and row[1].lower() != 'true'
        ]
