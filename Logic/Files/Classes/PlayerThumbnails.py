from Logic.Files.CsvTable import data_rows


class PlayerThumbnails:
    @staticmethod
    def getThumbnailsID():
        """Return the row index of every thumbnail marked as a reward."""
        return [
            index
            for index, row in enumerate(data_rows('player_thumbnails.csv'))
            if len(row) > 8 and row[8].lower() == 'true'
        ]
