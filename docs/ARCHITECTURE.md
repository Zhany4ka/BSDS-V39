# Architecture

## Request flow

```
client TCP socket
      │
      ▼
Core.CoreInit ── accept ──► ConnectionThread (own Players instance, own socket)
                                │
                                ▼
                     PacketsHandler.ReadHeader
                       ├─ exact read of 7-byte header
                       ├─ exact read of body
                       ├─ Messaging/LogicMessageFactory.identifiers[id]
                       ├─ message.decode()   (Reader subclass over the body)
                       ├─ message.process()  (writes replies through Writer.send)
                       └─ LobbyInfoMessage.send(client)
```

- `Core.CoreInit` binds the configured host/port, enables `SO_REUSEADDR` and
  starts one daemon-less thread per client. The old module started the listener
  at import time and called `exit(0)` inside a worker on disconnect; the new
  version is import-safe and closes only the connection that failed.
- `ConnectionThread` owns a `Players` instance and a `Device` instance. All
  mutable profile state (brawler maps, room info, token, device build) is
  created in `Players.__init__`; the catalog lists (`allBrawlers`, `allSkins`,
  ...) stay as shared read-only class attributes.
- `PacketsHandler` logs message metadata. Raw bodies are only appended to the
  log when `Configuration.Print["Payloads"]` is explicitly enabled, because
  login bodies contain the session token. The connection ends on EOF or a
  truncated body instead of looping.
- `Writer.send` serializes the body, prepends the header, applies the crypto
  placeholder and writes to the registered socket. The packet id, length and
  version are part of the `Writer` subclasses.

## Messages

`Messaging/LogicMessageFactory.py` maps client packet ids to handler classes
(`identifiers`) and id-to-name metadata for packets that are recognized but not
implemented (`knownList`). Handler classes live under
`Messaging/Packets/Client/...`; each overrides `decode()` and `process()`.
Server replies live under `Messaging/Packets/Server/...` and override
`encode()`; the base class is `Writer`.

Connection crypto is not implemented. Replies carry a fixed seven-byte
placeholder; see [PROTOCOL.md](PROTOCOL.md).

## Login and account storage

`LoginMessage.decode` reads `HighID`, `LowID`, token and the client build
(`major`, `minor`, `build`). A payload that cannot be read marks the message as
encrypted and `process` does nothing. Otherwise `process`:

1. opens `DatabaseManager` (SQLite, table `main (LowID, Token, Data)`),
2. loads an existing account into the player or creates a new document with
   `Players.CreateAccount`,
3. registers the socket in `ClientsManager` under the player LowID,
4. for `device.major == 39` sends `LoginOkMessage`, `OwnHomeDataMessage` and
   `MyAllianceMessage`.

`DatabaseManager` uses `CREATE TABLE IF NOT EXISTS`, explicit column lists,
parameterized SQL, UTF-8 JSON (`ensure_ascii=False`), `with self.conn`
transactions and a `getPlayerDocument` helper. `LoadAccount` restores the
fields in `PLAYER_DOCUMENT_FIELDS` and converts JSON string keys of the brawler
maps back to integers so they match the in-memory model. Missing or malformed
documents return `False`; the player then keeps its defaults. The default
database path is `player.sqlite`; pass another path to isolate tests or
deployments.

## Home data

`OwnHomeDataMessage.encode` writes two zero varints, then:

1. `LogicClientHome.encode`
   - `LogicDailyData.encode`: trophies, experience, thumbnails, selected skins,
     brawl pass state, vanity items, ...
   - `LogicConfData.encode`: event slots, active events, upgrade costs, shop
     prices, timed int values, ...
   - player identity, inbox notifications through `NotificationFactory`, and
     trailing flags.
2. `LogicClientAvatar.encode`: identity, commodities (coins, Star Points),
   brawler arrays (trophies, power points, power level), star powers, seen
   state, gems and level.

`OwnHomeDataMessage.encode` reloads the account from SQLite before encoding so
that changes made by commands are visible on the next home request.

Encoders are plain methods that receive a `Writer` as `self` and read
`self.player`. This makes them unit-testable with a `Writer(None)` and a
`Players` instance, without a socket or the real database (see
`tests/test_logic_*.py`).

## Notifications

`Logic/Settings/Configuration.py` lists the inbox entries. Each entry's `ID`
must exist in `NotificationFactory.notificationId` and map to a class, not to a
string name. `NotificationFactory.encode` validates both before writing the id
and calling the class's `encode`, so a misconfigured inbox raises
`NotImplementedError` and leaves the output empty. The common header
(`BaseNotification`) writes the notification index, an inverted "show at
launch" flag, a timer and the text. `DailyData` and `ConfData` append the
remaining payload.

The inbox position is encoded with `enumerate`, so two entries with identical
content still receive different indexes. `StarPointsNotification` now emits
zero rewards for brawlers below the first trophy tier instead of indexing a
two-element list.

## Commands

`EndClientTurnMessage.decode` reads a command count and dispatches each command
id through `Messaging/LogicCommandManager.commandIdentifiers`. Known command
classes decode the rest of the turn and may update the account.

Only a few commands persist state:

- `LogicSelectCharacterCommand` — selected brawler
- `LogicSelectSkinCommand` — selected/random skin
- `LogicEnableSkinRandomizerCommand` — randomizer flag per brawler
- `LogicChangeAvatarNameCommand` (server side) — stores the new name

Commands now fetch the account document through `getPlayerDocument` and return
without writing when it is missing, and validate the skin-to-brawler lookup
before updating a map. The optional data references used by the skin commands
are decoded as scalars (`readDataReferenceDouble(False)`) so the zero form can
be distinguished from a present reference; previously the random-skin branch
was unreachable.

The remaining command modules are decode-only: they parse the payload and print
it. Their `process` methods are empty. That is intentional scaffolding, not a
finished game-rule implementation.

## Data layer

- `Logic/Files/CsvTable.py` resolves `assets/csv_logic` relative to the module
  and reads all rows; `data_rows` skips the two header rows.
- `Characters`, `Cards`, `Skins`, `Pins`, `PlayerThumbnails`, `Locations`
  expose the old static helpers with behavior-preserving row indexing, except
  for the documented id-shift fixes in `Skins` and `Pins` and the `MetaType`
  fix in `Cards`.
- `Skins.getBrawlerBySkin` maps a skin row through `skin_confs.csv` to a
  character row. `getSkinsForBrawler` accepts a character name
  (`ShotgunGirl`) or an item name (`shelly`).

## Concurrency and lifecycle

- `ClientsManager` guards its socket map with an `RLock` and exposes
  `AddSocket`, `RemoveSocket`, `GetSocket`, `GetAll` (snapshot) and `GetCount`.
- `ConnectionThread` removes its player's socket on disconnect and on unexpected
  exceptions, logs the traceback once, and closes the socket.
- `Writer.send` still reads `ClientsManager.SocketsList` directly; the map is
  only mutated under the registry lock, which is sufficient for the current
  single-dictionary lookup pattern.
- `cryptoInfo` is process-global by design of the original protocol code. Tests
  that exercise `send` should reset its class attributes if they depend on the
  placeholder position.

## Known limitations / next steps

- Replace fixed profile values with real persisted game state and battle flow.
- Implement missing packet handlers listed in `knownList`.
- Add an authentication story beyond the static account token (the token is
  stored in plaintext and should be treated as a local test credential).
- Add a configurable logging facility instead of `print`.
- No CI workflow is shipped; run the unittest command locally (see
  [TESTING.md](TESTING.md)).
