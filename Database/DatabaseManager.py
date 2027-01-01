import json
import sqlite3

# Fields stored inside the JSON document and the player attribute they belong to.
PLAYER_DOCUMENT_FIELDS = {
    'name': 'Name',
    'IsRegistred': 'isRegistred',
    'level': 'level',
    'DoNotDisturb': 'doNotDisturb',
    'friend': 'friends',
    'highestTrophies': 'highestTrophies',
    'brawlerID': 'brawlerID',
    'skinID': 'skinID',
    'selectedSkin': 'selectedSkin',
    'brawlerState': 'brawlerState',
    'brawlersTrophies': 'brawlersTrophies',
    'selectedRandomSkin': 'selectedRandomSkin',
    'starpowerID': 'starpowerID',
    'playericon': 'thumbnails',
    'namecolor': 'nameColor',
    'trophies': 'trophies',
    'experience': 'experience',
    'gameroomID': 'room_id',
    'roomInfo': 'roomInfo',
    'allianceID': 'alliance_id',
    'isBanned': 'isBanned',
    'gems': 'gems',
    'coins': 'coins',
}


class DatabaseManager():
    def __init__(self, db_path="player.sqlite"):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.cursor.execute("CREATE TABLE IF NOT EXISTS main (LowID integer, Token text, Data json)")
        self.conn.commit()

    def createAccount(self, lowID, token, data):
        with self.conn:
            self.cursor.execute(
                "INSERT INTO main (LowID, Token, Data) VALUES (?, ?, ?)",
                (lowID, token, json.dumps(data, ensure_ascii=False)),
            )

    def GetAllDb(self, low_id=None):
        self.cursor.execute("SELECT LowID FROM main")
        self.playersId = [row[0] for row in self.cursor.fetchall()]
        return self.playersId

    def getPlayerWithLowID(self, low):
        self.cursor.execute("SELECT LowID, Token, Data FROM main WHERE LowID=?", (low,))
        return self.cursor.fetchall()

    def LoadAccount(self, low, player):
        """Load a stored account into ``player``.

        Returns True when the account was found and decoded, False when no
        row exists or its JSON document is unreadable.
        """
        document = self.getPlayerDocument(low)
        if document is None:
            return False
        for key, attribute in PLAYER_DOCUMENT_FIELDS.items():
            if key in document:
                setattr(player, attribute, document[key])
        # JSON object keys are always strings, while the in-memory profile
        # models these maps with integer brawler ids.
        for attribute in ('selectedSkin', 'brawlerState', 'brawlersTrophies'):
            value = getattr(player, attribute, None)
            if isinstance(value, dict):
                try:
                    setattr(player, attribute, {int(key): item for key, item in value.items()})
                except (TypeError, ValueError):
                    pass
        return True

    def getPlayerDocument(self, low):
        """Return the parsed JSON document of an account, or None."""
        rows = self.getPlayerWithLowID(low)
        if not rows:
            return None
        try:
            document = json.loads(rows[0][2])
        except (TypeError, ValueError):
            return None
        return document if isinstance(document, dict) else None

    def update_player_data(self, data, lowID):
        with self.conn:
            self.cursor.execute(
                "UPDATE main SET Data=? WHERE LowID=?",
                (json.dumps(data, ensure_ascii=False), lowID),
            )

    def getPlayerDB(self, token):
        self.cursor.execute("SELECT LowID, Token, Data FROM main WHERE Token=?", (token,))
        return self.cursor.fetchall()

    def close(self):
        self.conn.close()
