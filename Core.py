import socket
import threading
import traceback

from Logic.Client.ClientsManager import ClientsManager
from Logic.Data.PacketsHandler import PacketsHandler
from Logic.Client.PlayerManager import Players


class Core:
    def __init__(self, host='0.0.0.0', port=9339):
        self.host = host
        self.port = port
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    def CoreInit(self):
        self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server.bind((self.host, self.port))
        print("Socket binded!")
        self.server.listen()
        while True:
            client, address = self.server.accept()
            print(f'Got new connection with address: {address[0]}')
            ConnectionThread(client, address).start()

    def close(self):
        self.server.close()


class ConnectionThread(threading.Thread):
    def __init__(self, client, address):
        super().__init__()
        self.address = address
        self.client = client
        self.player = Players()

    def run(self):
        try:
            while True:
                # Reading and processing packet
                PacketsHandler.ReadHeader(self)

        except ConnectionError:
            print(f"Client with ip: {self.address[0]} disconnected!")
            self._close_client()
        except Exception:
            print(f"Unexpected error while serving {self.address[0]}:")
            print(traceback.format_exc())
            self._close_client()

    def _close_client(self):
        ClientsManager.RemoveSocket(self.player.LowID)
        try:
            self.client.close()
        except OSError:
            pass


if __name__ == '__main__':
    Core().CoreInit()
