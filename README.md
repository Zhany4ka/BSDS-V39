# BSDS-V39

A fan-made, server-only Python emulator for the BSDS Brawl Stars server
lineage (client build series 39). It accepts a client TCP connection, performs
the login exchange, creates or loads a local account and serves the home data
(profile, brawlers, events, inbox notifications) in the wire format expected by
the version 39 client.

The server code is shared with the `BrawlStars35` repository in this account,
which adapts the same protocol code to the version 35 client. This repository
keeps its own history, license and community links; see
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the layout.

> This is an unofficial learning project. It is not affiliated with, endorsed
> by, or connected to Supercell. Run it only with clients and accounts you are
> allowed to test, and never expose it to the public internet.

## Status and limitations

- **Server only.** No game client, patcher or game assets beyond the CSV
  tables under `Logic/Files/assets` are included.
- **Partial protocol coverage.** Login, own-home data, keep-alive, profile,
  battle-end and a small set of client commands are implemented. Many message
  ids in `Messaging/LogicMessageFactory.py` are known by name only.
- **Simplified game state.** Trophies, brawler levels and rewards are mostly
  fixed values sent to the client; there is no battle simulation.
- **One SQLite file per deployment.** Accounts are JSON documents in
  `player.sqlite`; there is no account management UI and the session token is
  stored in plaintext. Treat the database as test data.
- **Automated tests do not use a game client.** They cover the codec, CSV
  tables, encoders, database, socket registry and packet framing. A full
  end-to-end run with a real client has not been automated or claimed here.

## Requirements

- Python 3.10 or newer (the suite was verified with Python 3.14.6).
- Standard library only (`socket`, `threading`, `sqlite3`, `json`, `csv`,
  `zlib`, `unittest`); no `pip install` step.
- A free TCP port, `9339` by default.

## Quick start

```powershell
python Core.py
```

The server listens on `0.0.0.0:9339` and prints connection and packet traces.
A compatible client pointed at that host and port is answered with
`LoginOkMessage`, `OwnHomeDataMessage` and `MyAllianceMessage` after a
successful login. To change the binding:

```python
from Core import Core

Core(host="127.0.0.1", port=9339).CoreInit()
```

Bind to `0.0.0.0` only on a trusted local network.

### Community links from the original README

- Discord: <https://discord.gg/mt4dUxXryh>
- Android client mirror: <https://www.mediafire.com/file/4lqxq2phdswikv1/com.projectbsds.v3999-rev1.apk/file>
- iOS client mirror: <https://mega.nz/file/9p9AHIhI#nzbAHRjy-eJhjlxAmbYSLVj6zvOg_OXPdgy46JI25ss>

These third-party links are kept for historical context; this repository does
not host or endorse the binaries behind them.

## Configuration

`Logic/Settings/Configuration.py`:

- `Print["Login"]` — logs client id and device details. The session token is
  deliberately not printed.
- `Print["Payloads"]` — when enabled, packet bodies are appended to the log.
  This can leak login tokens, so it defaults to `False`.
- `Print["Analytics"]` — opt-in analytics event logging.
- `Inbox` — notifications attached to home data. Every `ID` must be a class in
  `Logic/Notifications/NotificationFactory.py`; unknown or unimplemented ids
  raise at encode time. Entry-specific keys (`Text`, `Timer`, `SkinID`,
  `Tickets`, `Gems`, `Sender`, `EmoteID`, ...) must match the notification
  class.

The account store is `DatabaseManager(db_path="player.sqlite")`;
`player.sqlite` is ignored by git.

## Project layout

```
Core.py                       TCP listener and one thread per connection
Database/DatabaseManager.py   SQLite account store (JSON documents)
Logic/Client/                 per-connection player state, socket registry, device
Logic/Data/                   wire codec (Writer/Reader) and packet framing
Logic/Classes/                profile/event encoders sent inside home data
Logic/Files/                  CSV tables and loaders
Logic/Helpers/                wire helpers (data references, score rows)
Logic/Notifications/          notification encoders and factory
Logic/Settings/               configuration and logging helpers
Messaging/                    message/command factories, packets and handlers
tests/                        stdlib unittest suite
docs/                         protocol, architecture and testing notes
```

## Request handling in brief

1. `Core` accepts a socket and starts a `ConnectionThread` with its own
   `Players` and `Device` instances.
2. `PacketsHandler.ReadHeader` reads the 7-byte header and body with an
   exact-read loop, so fragmented TCP reads are reassembled. EOF or a truncated
   body raises `ConnectionError` and closes only that connection.
3. The packet id is resolved through `LogicMessageFactory.py`. Handled
   messages are decoded and processed; others are logged by known name or as
   `Unknown`.
4. Reply classes derive from `Writer`, serialize their body in `encode()` and
   frame it with id, length and version in `send()`.

More detail: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and
[docs/PROTOCOL.md](docs/PROTOCOL.md).

## Data tables

CSV rows under `Logic/Files/assets/csv_logic` map to client ids by their
position after the two header rows. Empty-name rows still occupy an index, and
`Skins`/`Pins` count them accordingly. Cards are matched by `MetaType`
(`0` unlock, `4` star power, `5` gadget). Loaders resolve the assets directory
relative to `Logic/Files/CsvTable.py`, so the working directory does not
matter.

## Testing

```powershell
python -m unittest discover -s tests -t .
```

Verified with Python 3.14.6: 253 tests, all passing. The suite is documented in
[docs/TESTING.md](docs/TESTING.md). No CI workflow is shipped; run the command
above before pushing.

## Troubleshooting

- **CSV load error** — ensure `Logic/Files/CsvTable.py` and the assets folder
  are present; loaders no longer depend on the launch directory.
- **Unsupported version** — a login with a build other than major `39` is
  logged and ignored. This server targets the 39.x protocol generation.
- **No reply after login** — inspect the metadata log; turn on `Payloads` only
  temporarily on a local test setup because it exposes credentials.
- **`database is locked`** — another process holds `player.sqlite`; stop it or
  configure a different path.
- **Handler appears to do nothing** — many command handlers under
  `Messaging/Commands/Client` are decode-only stubs; see
  [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## License

See [LICENSE](LICENSE) (Apache License 2.0). Original BSDS scaffold and
community links belong to their respective authors; keep the license intact.
