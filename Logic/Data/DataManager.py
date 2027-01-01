from io import BufferedReader, BytesIO
import socket

from Logic.Utility.Utils import Utils
from Logic.Client.ClientsManager import ClientsManager

import zlib

class cryptoInfo:
    cryptobytesPosition = -1
    changed = False

class Writer:
    def __init__(self, client, endian: str = 'big'):
        self.client = client
        self.endian = endian
        self.buffer = b''


    def writeIntLE(self, data, length=4):
        self.buffer += data.to_bytes(length, 'little')

    def writeInt8(self, data):
        self.writeInt(data, 1)

    def writeInt16(self, data):
        self.writeInt(data, 2)

    def writeInt24(self, data):
        self.writeInt(data, 3)

    def writeMultiBool(self, *args):
        boolean = 0
        i = 0
        for value in args:
            if value:
                boolean |= 1 << i
            i += 1
        self.writeByte(boolean)

    def writeInt(self, data: int, length: int = 4):
        if data > 0:
            self.buffer += data.to_bytes(length, 'big', signed=False)
        else:
            self.buffer += data.to_bytes(length, 'big', signed=True)

    def writeUInteger(self, data: int, length: int = 1):
        self.buffer += data.to_bytes(length, 'big', signed=False)

    def writeUInt8(self, integer: int):
        self.writeUInteger(integer)

    def writeLong(self, high, low):
        self.buffer += high.to_bytes(4, 'big') + low.to_bytes(4, 'big')

    def writeVLong(self, high, low):
        self.writeVint(high)
        self.writeVint(low)

    def writeArrayVint(self, vintArray: list):
        self.writeVint(len(vintArray))
        for i in vintArray:
            self.writeVint(i)

    def writeBoolean(self, *args):
        if len(args) == 1:
            self.writeUInt8(args[0])
        else:
            self.writeMultiBool(*args)

    def writeCompressedString(self, data: bytes):
        compressed = zlib.compress(data)
        self.writeInt(len(compressed) + 4)
        self.writeIntLE(len(data))
        self.buffer += compressed

    def writeHexa(self, data):
        if data:
            if data.startswith('0x'):
                data = data[2:]
            self.buffer += bytes.fromhex(''.join(data.split()).replace('-', ''))

    def writeVint(self, data, rotate: bool = True):
        final = b''
        if not -2147483648 <= data <= 2147483647:
            raise ValueError(f"VInt value out of signed 32-bit range: {data}")
        if data == 0:
            self.writeByte(0)
        else:
            # ZigZag maps signed values to unsigned ones so that small
            # negative numbers stay short on the wire.
            data = (data << 1) ^ (data >> 31)
            while data:
                b = data & 0x7f

                if data >= 0x80:
                    b |= 0x80
                if rotate:
                    rotate = False
                    lsb = b & 0x1
                    msb = (b & 0x80) >> 7
                    b >>= 1
                    b = b & ~0xC0
                    b = b | (msb << 7) | (lsb << 6)
                final += b.to_bytes(1, 'big')
                data >>= 7
        self.buffer += final

    def writeString(self, string = None):
        if string is None:
            self.writeInt((2 ** 32) - 1)
        else:
            if type(string) == bytes:
                encoded = string
            else:
                encoded = string.encode('utf-8')
            self.writeInt(len(encoded))
            self.buffer += encoded

    def writeStringReference(self, string: str = None):
        if string is None:
            encoded = b''
        elif isinstance(string, bytes):
            encoded = string
        else:
            encoded = string.encode('utf-8')
        self.writeInt16(0)
        self.writeVint(len(encoded))
        self.buffer += encoded

    def writeByte(self, data):
        if data > 255:
            self.buffer += data.to_bytes(2, 'big', signed=False)
        elif data > 127:
            self.buffer += data.to_bytes(1, 'big', signed=False)
        else:
            self.buffer += data.to_bytes(1, 'big', signed=True)

    def writeBytes(self, data):
        self.buffer += data

    def writeDataReference(self, x, y = 0):
        if x == 0:
            self.writeVint(0)
        else:
            self.writeVint(x)
            self.writeVint(y)

    def send(self, PlayerLowID, cryptoBytesEnd: int = 1):
        self.encode()
        packet = self.buffer
        self.buffer = self.id.to_bytes(2, 'big', signed=True)
        self.writeInt24(len(packet))
        if hasattr(self, 'version'):
            self.writeInt16(self.version)
        else:
            self.version = 0
            self.writeInt16(0)
        print(f"---------------------------------------------------------------------------------------------")
        print(f"\033[92m[{Utils.GetTime(self)}] [CLIENT] PacketID: {self.id} Name: {self.__class__.__name__} Length: {len(packet)} Version: {self.version}")
        crypto_bytes = b'\xff\xff\x00\x00\x00\x00\x00'
        if cryptoInfo.changed == False:
            cryptoInfo.cryptobytesPosition = cryptoBytesEnd
            cryptoInfo.changed = True

        if cryptoInfo.cryptobytesPosition == 0:
            crypto_bytes += self.buffer + packet
        elif cryptoInfo.cryptobytesPosition == 1:
            crypto_bytes = self.buffer + packet + crypto_bytes
        elif cryptoInfo.cryptobytesPosition == 2:
            crypto_bytes = self.buffer + packet

        try:
            if self.id == 23457:
                self.client.sendall(crypto_bytes)
                return
            ClientsManager.SocketsList["Sockets"][PlayerLowID].sendall(crypto_bytes)
        except KeyError:
            pass

class Reader(BufferedReader):
    def __init__(self, header_bytes):
        super().__init__(BytesIO(header_bytes))
        self.bytes_of_packets = header_bytes

    def _readExact(self, length):
        data = self.read(length)
        if len(data) != length:
            raise EOFError("Unexpected end of stream while reading fixed-width data.")
        return data

    def readByte(self):
        return int.from_bytes(self._readExact(1), "big")

    def readBytes(self, length):
        return self.read(length)

    def readBoolean(self):
        result = bool.from_bytes(bytes=self._readExact(1), byteorder='big', signed=False)
        if result == True:
            return True
        else:
            return False

    def readIntLE(self):
        return int.from_bytes(self._readExact(4), "little")

    def readInt(self):
        return int.from_bytes(self._readExact(4), "big")

    def readInt8(self):
        return int.from_bytes(self._readExact(1), "big")

    def readInt16(self):
        return int.from_bytes(self._readExact(2), "big")

    def readInt24(self):
        return int.from_bytes(self._readExact(3), "big")

    def readVint(self):
        n = self.readVarint(True)
        return (n >> 1) ^ (-(n & 1))

    def readVLong(self):
        ID = []
        ID.append(self.readVint())
        ID.append(self.readVint())
        return ID

    def readShort(self, length=2):
        return int.from_bytes(self._readExact(length), "big")

    def readLong(self):
        high = self.readInt()
        low = self.readInt()
        return [high, low]

    def readCompressedString(self):
        compressed_length = self.readInt()
        if compressed_length < 4:
            raise ValueError(f"Invalid compressed string length: {compressed_length}")
        uncompressed_length = self.readIntLE()
        compressed = self.readBytes(compressed_length - 4)
        if len(compressed) != compressed_length - 4:
            raise EOFError("Unexpected end of stream while reading a compressed string.")
        data = zlib.decompress(compressed)
        if len(data) != uncompressed_length:
            raise ValueError(
                f"Compressed string length mismatch: header says {uncompressed_length}, "
                f"payload has {len(data)} bytes."
            )
        return data

    def readStringReference(self):
        self.readInt16()
        length = self.readVint()
        data = self.read(length)
        if len(data) != length:
            raise EOFError("Unexpected end of stream while reading a string reference.")
        return data.decode('utf-8')

    def readUInt8(self):
        return self.readUInteger()

    def readUInteger(self, length: int = 1, endian: str = 'big'):
        data = self.read(length)
        if len(data) != length:
            raise EOFError("Unexpected end of stream while reading an unsigned integer.")
        return int.from_bytes(data, endian)

    def _readStringPayload(self, length):
        if length < 0:
            raise IndexError("String out of range.")
        data = self.read(length)
        if len(data) != length:
            raise IndexError("String out of range.")
        return data

    def readStringBot(self):
        length = self.readVint()
        if length in (-1, pow(2, 32) - 1):
            return b""
        return self._readStringPayload(length).decode('utf-8')

    def readString(self):
        length = self.readInt()
        if length == pow(2, 32) - 1:
            return b""
        return self._readStringPayload(length).decode('utf-8')

    def readDataReference(self):
        high = self.readVint()
        if not high:
            return 0
        low = self.readVint()
        return high * 1000000 + low

    def readDataReferenceDouble(self, retList = True):
        high = self.readVint()
        if retList == True and high == 0:
            return [0, 0]
        elif high == 0:
            return 0
        low = self.readVint()
        return [high, low]

    def readVarint(self, rotate: bool = True):
        result = 0
        shift = 0
        while True:
            raw = self.read(1)
            if not raw:
                raise EOFError("Unexpected end of stream while reading a varint.")
            byte = raw[0]
            if rotate and shift == 0:
                seventh = (byte & 0x40) >> 6  # save 7th bit
                msb = (byte & 0x80) >> 7  # save msb
                n = byte << 1  # rotate to the left
                n = n & ~0x181  # clear 8th and 1st bit and 9th if any
                byte = n | (msb << 7) | seventh  # insert msb and 6th back in
            result |= (byte & 0x7f) << shift
            shift += 7
            if not (byte & 0x80):
                break
            if shift >= 35:
                raise ValueError("Varint is longer than five bytes.")
        return result
