class GlobalID:
    """Split Supercell global ids into a class id and an instance id."""

    CLASS_ID_FACTOR = 1000000

    @staticmethod
    def getClassID(globalId):
        return globalId // GlobalID.CLASS_ID_FACTOR

    @staticmethod
    def getInstanceID(globalId):
        return globalId % GlobalID.CLASS_ID_FACTOR
