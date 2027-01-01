import threading


class ClientsManager:
    """Registry of live client sockets keyed by player LowID."""

    SocketsList = {"Sockets": {}}
    _lock = threading.RLock()

    @classmethod
    def AddSocket(cls, PlayerID, Sockets):
        with cls._lock:
            cls.SocketsList["Sockets"][PlayerID] = Sockets

    @classmethod
    def RemoveSocket(cls, PlayerID):
        """Remove a socket; return True when the player was registered."""
        with cls._lock:
            return cls.SocketsList["Sockets"].pop(PlayerID, None) is not None

    @classmethod
    def GetSocket(cls, PlayerID):
        with cls._lock:
            return cls.SocketsList["Sockets"].get(PlayerID)

    @classmethod
    def GetAll(cls):
        """Return a snapshot of the registered sockets."""
        with cls._lock:
            return dict(cls.SocketsList["Sockets"])

    @classmethod
    def GetCount(cls):
        with cls._lock:
            return len(cls.SocketsList["Sockets"])
