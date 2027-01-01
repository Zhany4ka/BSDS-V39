# Protocol notes

These notes describe the wire format as implemented by `Logic/Data/DataManager.py`
and exercised by `tests/`. They were reconstructed from the code and from
round-trip tests; they are **not** an official specification of the Brawl
Stars BSDS v39 protocol.

## Packet framing

Every message on the TCP stream uses a 7-byte header followed by the body:

| Offset | Size | Field |
|--------|------|-------|
| 0 | 2 | message id, big-endian |
| 2 | 3 | body length, big-endian |
| 5 | 2 | protocol version, big-endian |

`PacketsHandler.ReadHeader` reads the header with an exact-read loop, so a
header that arrives in several TCP segments (even one byte at a time) is
reassembled before it is parsed. A peer that closes the connection before the
header or the body is complete raises `ConnectionError`, which ends the
connection thread cleanly. Previously a short header was parsed as a valid
packet and an EOF loop kept answering the closed socket.

`Writer.send` emits the same header for replies. Immediately before the reply
it prepends or appends a seven-byte crypto placeholder
(`ff ff 00 00 00 00 00`), selected by the historical `cryptoBytesEnd` argument:

- `0` — placeholder, then header and body
- `1` (default) — header and body, then placeholder
- `2` — header and body only

The position is remembered in `cryptoInfo.cryptobytesPosition` after the first
send. `LobbyInfoMessage` (id `23457`) is always written to `self.client`
directly; other replies are looked up by player id in `ClientsManager`.

## Integers and booleans

- `writeInt` / `readInt`: 32-bit big-endian. Positive values are written
  unsigned, non-positive values signed, so `-2` is `ff ff ff fe`.
- `writeIntLE` / `readIntLE`: 32-bit little-endian (used inside compressed
  string headers).
- `writeInt8/16/24`, `writeUInteger`, `writeUInt8`: fixed-width integers.
  Unsigned reads consume from the current stream position and convert with
  `int.from_bytes`; the old implementation always read from the start of the
  packet.
- `writeLong`: two 32-bit big-endian words (high, low). `writeVLong`: two
  varints.
- `writeBoolean(*args)`: one argument is written as one byte; several
  arguments are packed into one byte, one bit per argument (`writeMultiBool`).
  The old code passed the tuple as a single value, so multi-boolean replies
  always contained bit 0 only.

All fixed-width reads now raise `EOFError` when the stream ends early. Silently
treating a missing field as zero hid truncated packets, including malformed
plaintext login payloads.

## Varints

`writeVint` writes a signed 32-bit value using ZigZag followed by 7-bit groups,
least significant group first. The first byte is rotated: its least significant
bit moves to bit 6 and its continuation bit stays at bit 7. `readVint` reverses
the rotation on the first byte and applies the inverse ZigZag.

Examples:

| Value | Bytes |
|-------|-------|
| `0` | `00` |
| `1` | `01` |
| `127` | `bf 01` |
| `128` | `80 02` |
| `-1` | `40` |
| `2147483647` | `bf ff ff ff 0f` |

The previous encoder handled negative values by feeding `2**32 + value` back
through the positive branch. `-1` decoded as `-4294967296`, so every negative
vint in a reply was wrong. The current encoder applies the ZigZag formula to
both signs, rejects values outside the signed 32-bit range, and the decoder
raises `ValueError` for varints longer than five bytes and `EOFError` for a
truncated varint.

## Strings

- `writeString(value)`: 32-bit big-endian byte length followed by UTF-8 bytes.
  `None` (or no argument) writes the `0xFFFFFFFF` null marker. `bytes` are
  written as-is.
- `readString()`: returns `""` for the empty string and `b""` for the null
  marker (a historical asymmetry kept for compatibility). A length that runs
  past the end of the packet, or a negative length, raises `IndexError`
  instead of silently returning a short buffer.
- `readStringBot()` is the same idea with a varint length; `-1` is the null
  marker.
- `writeStringReference(value)`: a zero `int16` followed by a varint byte
  length and UTF-8 bytes. `None` is encoded as an empty reference and `bytes`
  are accepted. `readStringReference()` mirrors that layout.
- `writeCompressedString(data)`: `int32(len(zlib) + 4)`, `int32LE(len(data))`,
  then the zlib stream. `readCompressedString()` now reads the compressed
  length from the first field. The old decoder used the uncompressed length to
  read compressed bytes and failed on every real payload. The decoder also
  rejects a declared length below the 4-byte header, a short compressed body
  (`EOFError`) and a decompressed size that differs from the header
  (`ValueError`).

## Data references

A data reference points at a row in a client CSV table:

- `writeDataReference(class_id, instance_id)` writes a single `0` varint when
  `class_id` is zero, otherwise two varints.
- `readDataReference()` returns `class_id * 1_000_000 + instance_id`, or `0`
  for the single-varint form. The old decoder always consumed a second varint,
  eating the first field of the next structure for zero references.
- `readDataReferenceDouble(ret_list=True)` returns `[class_id, instance_id]`
  for a present reference and either `[0, 0]` or `0` (depending on `ret_list`)
  for the zero form. Command handlers that test `value != 0` pass
  `ret_list=False`; with the list form `[0, 0] != 0` is always true.

`GlobalID.getClassID(globalId)` and `getInstanceID(globalId)` split
`class_id * 1_000_000 + instance_id` with integer division. The old formula
returned a float in Python.

## CSV tables as ids

Client-facing ids for brawlers, skins, pins, maps and cards are row indexes
after skipping the two header rows in `Logic/Files/assets/csv_logic/*.csv`.
Rows whose name column is empty still occupy an index. Counting only named
rows shifted every later id; `Skins` and `Pins` therefore count every data row.
Cards are resolved by the `MetaType` column (unlock `0`, star power `4`, gadget
`5`), not by `DynamicRarityStartSeason`.

## Known gaps

- No encryption or real session key exchange is implemented; the crypto header
  is a fixed placeholder.
- The message table in `Messaging/LogicMessageFactory.py` lists many known
  names, but only a handful of client messages have handlers.
- Command handlers under `Messaging/Commands/Client` mostly decode fields and
  do not model game rules.
