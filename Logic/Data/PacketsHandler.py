from Messaging.LogicMessageFactory import identifiers, knownList
from Messaging.Packets.Server.Home.LobbyInfoMessage import LobbyInfoMessage
from Logic.Utility.Utils import Utils
from Logic.Settings.Configuration import Configuration


class PacketsHandler:
    @staticmethod
    def _recv_exact(sock, size):
        """Read exactly ``size`` bytes, or return None when the peer closed."""
        data = bytearray()
        while len(data) < size:
            chunk = sock.recv(size - len(data))
            if not chunk:
                return None
            data.extend(chunk)
        return bytes(data)

    def _log_header(self, packet_identifier, name, length, version, data):
        suffix = ''
        # Packet bodies can contain authentication material, so only include
        # the raw payload when the operator explicitly enabled payload logging.
        if Configuration.Print.get("Payloads", False):
            suffix = f", Data: {data}"
        print(f"---------------------------------------------------------------------------------------------")
        print(
            f"\033[93m[{Utils.GetTime(self)}] [SERVER] PacketID: {packet_identifier} "
            f"Name: {name} Length: {length} Version: {version}{suffix}"
        )

    def ReadHeader(self):
        packetInfo = self._recv_exact(self.client, 7)
        if packetInfo is None:
            raise ConnectionError("Client closed the connection.")
        packet_identifier = int.from_bytes(packetInfo[:2], 'big')
        length = int.from_bytes(packetInfo[2:5], 'big')
        version = int.from_bytes(packetInfo[5:7], 'big')
        data = self._recv_exact(self.client, length)
        if data is None:
            raise ConnectionError("Client closed the connection while sending packet data.")

        if packet_identifier in identifiers:
            message = identifiers[packet_identifier](self.client, self.player, data)
            packet_name = identifiers[packet_identifier].__name__
            self._log_header(packet_identifier, packet_name, length, version, data)
            message.decode()
            message.process()

        elif packet_identifier in knownList:
            self._log_header(packet_identifier, knownList[packet_identifier], length, version, data)
        else:
            self._log_header(packet_identifier, 'Unknown', length, version, data)

        LobbyInfoMessage(self.client, self.player).send(self.client)
