from Logic.Data.DataManager import Writer
from Logic.Data.DataManager import Reader


class LogicGemOffer:
    def decode(self: Reader):
        self.readVint()
        self.readVint()
        self.readDataReference()
        self.readVint()

    def encode(self: Writer):
        self.writeVint(0)
        self.writeVint(0)