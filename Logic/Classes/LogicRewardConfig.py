from Logic.Classes.LogicCondition import LogicCondition
from Logic.Classes.LogicGemOffer import LogicGemOffer
from Logic.Data.DataManager import Writer
from Logic.Data.DataManager import Reader


class LogicRewardConfig:
    def decode(self: Reader):
        if self.readBoolean() == True:
            LogicCondition.decode(self)
        if self.readBoolean() == True:
            LogicGemOffer.decode(self)

    def encode(self: Writer, info):
        # Serialising reward configs is not implemented yet. Fail loudly
        # instead of calling the Reader-side helpers on a Writer.
        raise NotImplementedError("LogicRewardConfig encoding is not implemented yet.")
