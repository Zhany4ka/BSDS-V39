import json

from Database.DatabaseManager import DatabaseManager

from Logic.Data.DataManager import Writer


class LogicChangeAvatarNameCommand(Writer):
    def __init__(self, client, player):
        super().__init__(client)
        self.id = 24111
        self.client = client
        self.player = player

    def encode(self):
        self.db = DatabaseManager()
        self.database = self.db.getPlayerDocument(self.player.LowID)
        if self.database is not None:
            self.database['name'] = self.player.Name
            self.database['IsRegistred'] = True
            self.db.update_player_data(self.database, self.player.LowID)

        self.writeVint(201)
        self.writeString(self.player.Name)
        self.writeVint(0)

        self.writeVint(1)

        self.writeVint(2)
        self.writeVint(3)

        self.writeVint(4)
        self.writeVint(5)
