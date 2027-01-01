import json

from Database.DatabaseManager import DatabaseManager

from Logic.Data.DataManager import Writer, Reader


class LogicSelectCharacterCommand(Reader):
    def __init__(self, client, player, data):
        super().__init__(data)
        self.client = client
        self.player = player

    def decode(self):
        print()
        self.brawlerData = self.readDataReferenceDouble()
        print(self.brawlerData)

    def process(self):
        self.db = DatabaseManager()
        self.database = self.db.getPlayerDocument(self.player.LowID)
        if self.database is None:
            return
        self.database['brawlerID'] = self.brawlerData[1]
        self.db.update_player_data(self.database, self.player.LowID)
