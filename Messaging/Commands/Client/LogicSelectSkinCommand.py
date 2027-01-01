import json

from Logic.Files.Classes.Skins import Skins
from Database.DatabaseManager import DatabaseManager

from Logic.Data.DataManager import Writer, Reader


class LogicSelectSkinCommand(Reader):
    def __init__(self, client, player, data):
        super().__init__(data)
        self.client = client
        self.player = player

    def decode(self):
        print()
        self.skinData = self.readDataReferenceDouble(False)
        print(self.skinData)
        print(self.readBoolean())
        self.randomSkinData = self.readDataReferenceDouble(False)
        print(self.randomSkinData)

    def process(self):
        self.db = DatabaseManager()
        self.database = self.db.getPlayerDocument(self.player.LowID)
        if self.database is None:
            return
        if self.skinData != 0:
            brawlerID = Skins.getBrawlerBySkin(self.skinData[1])
            if brawlerID is None:
                return
            self.database['skinID'] = self.skinData[1]
            self.database['selectedSkin'][brawlerID] = self.skinData[1]
        elif self.randomSkinData != 0:
            self.database['selectedRandomSkin'].append(self.randomSkinData[1])
        self.db.update_player_data(self.database, self.player.LowID)
