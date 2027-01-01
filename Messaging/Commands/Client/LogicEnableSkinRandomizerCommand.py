import json

from Logic.Files.Classes.Skins import Skins
from Database.DatabaseManager import DatabaseManager

from Logic.Data.DataManager import Writer, Reader


class LogicEnableSkinRandomizerCommand(Reader):
    def __init__(self, client, player, data):
        super().__init__(data)
        self.client = client
        self.player = player

    def decode(self):
        print()
        self.skinData = self.readDataReferenceDouble(False)
        print(self.skinData)
        self.state = self.readBoolean()
        print(self.state)

    def process(self):
        self.db = DatabaseManager()
        self.database = self.db.getPlayerDocument(self.player.LowID)
        if self.database is None:
            return
        if self.skinData != 0:
            brawlerID = Skins.getBrawlerBySkin(self.skinData[1])
            if brawlerID is None:
                return
            if self.state == True:
                self.database['brawlerState'][brawlerID] = 18
            else:
                self.database['brawlerState'][brawlerID] = 2
            self.database['selectedSkin'][brawlerID] = self.skinData[1]
        self.db.update_player_data(self.database, self.player.LowID)
