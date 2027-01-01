import threading
import unittest

from Logic.Client.ClientsManager import ClientsManager


class ClientsManagerTests(unittest.TestCase):
    def setUp(self):
        with ClientsManager._lock:
            ClientsManager.SocketsList["Sockets"].clear()

    def tearDown(self):
        with ClientsManager._lock:
            ClientsManager.SocketsList["Sockets"].clear()

    def test_add_get_and_count(self):
        socket = object()
        ClientsManager.AddSocket(42, socket)
        self.assertIs(ClientsManager.GetSocket(42), socket)
        self.assertEqual(ClientsManager.GetCount(), 1)

    def test_remove_registered_socket_returns_true(self):
        socket = object()
        ClientsManager.AddSocket(42, socket)
        self.assertTrue(ClientsManager.RemoveSocket(42))
        self.assertIsNone(ClientsManager.GetSocket(42))
        self.assertEqual(ClientsManager.GetCount(), 0)

    def test_remove_missing_socket_returns_false(self):
        self.assertFalse(ClientsManager.RemoveSocket(999))

    def test_get_socket_returns_none_for_unknown_player(self):
        self.assertIsNone(ClientsManager.GetSocket(999))

    def test_add_replaces_existing_socket(self):
        first, second = object(), object()
        ClientsManager.AddSocket(7, first)
        ClientsManager.AddSocket(7, second)
        self.assertIs(ClientsManager.GetSocket(7), second)
        self.assertEqual(ClientsManager.GetCount(), 1)

    def test_get_all_returns_a_snapshot(self):
        ClientsManager.AddSocket(1, object())
        snapshot = ClientsManager.GetAll()
        snapshot[2] = object()
        self.assertEqual(ClientsManager.GetCount(), 1)

    def test_concurrent_registration_keeps_every_socket(self):
        def register(worker):
            for offset in range(25):
                ClientsManager.AddSocket((worker, offset), object())

        threads = [threading.Thread(target=register, args=(worker,)) for worker in range(4)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual(ClientsManager.GetCount(), 100)

    def test_concurrent_add_and_remove(self):
        for index in range(50):
            ClientsManager.AddSocket(index, object())

        def worker(index):
            ClientsManager.RemoveSocket(index)

        threads = [threading.Thread(target=worker, args=(index,)) for index in range(50)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual(ClientsManager.GetCount(), 0)


if __name__ == "__main__":
    unittest.main()
