# Testing

The repository ships a standard-library `unittest` suite. It needs no game
client, no network port and no third-party packages.

## Running the suite

From the repository root:

```powershell
python -m unittest discover -s tests -t .
```

Run one area while working on it:

```powershell
python -m unittest tests.test_vint tests.test_reader -q
```

The suite is verified with Python 3.14.6. `tests/test_compile.py` compiles every
Python source file with the running interpreter as a cheap syntax and
bytecode-compatibility check.

## Layout

| Test module | Area |
|-------------|------|
| `test_writer.py` | fixed-width integers, booleans, raw bytes, strings, references, compressed-string header |
| `test_vint.py` | varint/ZigZag round trips, negative values, range checks, malformed input |
| `test_reader.py` | fixed-width reads, unsigned reads after a stream offset, data references |
| `test_compressed_string.py` | compressed string round trips, trailing reads, corrupt headers |
| `test_string_bounds.py`, `test_reader_eof.py` | truncated and out-of-range reads |
| `test_globalid.py` | class/instance id split |
| `test_csv_table.py` | shared loader, header handling, working-directory independence |
| `test_characters_loader.py`, `test_cards_loader.py`, `test_skins_loader.py`, `test_pins_loader.py`, `test_other_loaders.py` | positional CSV ids and lookup helpers |
| `test_logic_daily.py`, `test_logic_conf.py`, `test_logic_avatar.py`, `test_logic_home.py` | home-data encoders and section composition |
| `test_notifications.py`, `test_starpoints.py`, `test_reward_config.py` | inbox encoding, factory validation, low-tier rewards, reward config decoding |
| `test_entry_encoders.py` | forced drops, score rows, condition/gem-offer/command blocks |
| `test_server_packets.py` | server packet framing for login, profile, battle-end and home replies |
| `test_packets_handler.py` | partial header reads, EOF, truncated bodies, payload logging policy |
| `test_login_flow.py` | login decode, account creation/loading, replies and unsupported versions |
| `test_commands.py` | persisted command handlers and decode-only commands |
| `test_players.py` | per-connection profile isolation and account documents |
| `test_database.py` | SQLite schema, CRUD, JSON loading, malformed documents, Unicode |
| `test_clients_manager.py` | socket registry API and concurrent updates |
| `test_core.py` | import safety, bind options, connection thread cleanup |
| `test_print_handler.py`, `test_utils.py` | log redaction, time and room-id helpers |
| `test_imports.py` | every module under `Logic`, `Database` and `Messaging` imports |
| `test_compile.py` | all Python sources compile under the running interpreter |

Most tests construct a `Players` instance, a `Writer(None)` and optionally a
fake socket or a temporary SQLite file. Tests that would touch the real
`player.sqlite` patch `DatabaseManager` with a temporary database; keep that
pattern for new tests so running the suite never creates runtime state in the
repository.

## What is not covered

- A real game client handshake or rendering of the produced packets.
- Encryption/session key handling (the server sends a fixed placeholder).
- Full end-to-end battle logic and most client commands.
- `Writer.send` socket delivery and the exact crypto placeholder position
  (`cryptoInfo` is process-global state; cover it explicitly if you change it).
- OS-level socket errors beyond `ConnectionError`/`OSError` in the server loop.

## Adding tests

- Keep tests deterministic. Patch `random` or avoid asserting generated values
  beyond their shape (for example token length, LowID range).
- Use `192.0.2.x` addresses for fake peers (documentation range) and synthetic
  player names only.
- When changing a wire format, add a round-trip test and, where possible, assert
  the exact bytes for at least one known value. The examples in
  [PROTOCOL.md](PROTOCOL.md) are covered by `test_vint.py` and `test_writer.py`.
- Run the whole suite before committing a fix. If a new test fails first,
  include the fix in the same commit or follow up immediately.
