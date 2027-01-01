import importlib
import io
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]


class CoreImportTests(unittest.TestCase):
    def test_importing_core_does_not_start_the_server(self):
        env = dict(os.environ)
        env["PYTHONPATH"] = str(REPO_ROOT)
        result = subprocess.run(
            [sys.executable, "-c", "import Core; print(Core.Core.__name__)"],
            cwd=str(REPO_ROOT),
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "Core")


class FakeSocket:
    def __init__(self, accept_error=None):
        self.calls = []
        self.accept_error = accept_error

    def setsockopt(self, *args):
        self.calls.append(("setsockopt", args))

    def bind(self, address):
        self.calls.append(("bind", address))

    def listen(self):
        self.calls.append(("listen",))

    def accept(self):
        if self.accept_error:
            raise self.accept_error
        while True:
            import time
            time.sleep(1)


class CoreInitTests(unittest.TestCase):
    def setUp(self):
        self.module = importlib.import_module("Core")

    def test_core_init_binds_configured_address_and_reuses_socket(self):
        core = self.module.Core(host="127.0.0.1", port=9444)
        fake = FakeSocket(accept_error=KeyboardInterrupt)
        core.server = fake
        with self.assertRaises(KeyboardInterrupt):
            core.CoreInit()
        self.assertIn(("setsockopt", (self.module.socket.SOL_SOCKET, self.module.socket.SO_REUSEADDR, 1)), fake.calls)
        self.assertIn(("bind", ("127.0.0.1", 9444)), fake.calls)
        self.assertIn(("listen",), fake.calls)

    def test_core_init_starts_a_connection_thread_per_client(self):
        core = self.module.Core(host="127.0.0.1", port=9444)
        fake = FakeSocket(accept_error=KeyboardInterrupt)
        core.server = fake
        with mock.patch.object(self.module, "ConnectionThread") as thread_cls:
            with mock.patch.object(fake, "accept", side_effect=[("client", ("192.0.2.5", 5000)), KeyboardInterrupt]):
                with self.assertRaises(KeyboardInterrupt):
                    core.CoreInit()
        thread_cls.assert_called_once_with("client", ("192.0.2.5", 5000))
        thread_cls.return_value.start.assert_called_once_with()

    def test_connection_threads_do_not_share_player_state(self):
        first = self.module.ConnectionThread("first", ("192.0.2.5", 1))
        second = self.module.ConnectionThread("second", ("192.0.2.6", 2))
        self.assertIsNot(first.player, second.player)
        self.assertIsNot(first.player.selectedSkin, second.player.selectedSkin)


class FakeClient:
    def __init__(self):
        self.closed = False

    def close(self):
        self.closed = True


class ConnectionThreadTests(unittest.TestCase):
    def setUp(self):
        self.module = importlib.import_module("Core")
        self.module.ClientsManager.AddSocket(0, FakeClient())

    def tearDown(self):
        self.module.ClientsManager.RemoveSocket(0)

    def test_disconnect_closes_socket_and_unregisters_player(self):
        thread = self.module.ConnectionThread(FakeClient(), ("192.0.2.5", 5000))
        with mock.patch.object(
            self.module.PacketsHandler,
            "ReadHeader",
            side_effect=ConnectionError,
        ):
            with redirect_stdout(io.StringIO()) as output:
                thread.run()
        self.assertTrue(thread.client.closed)
        self.assertNotIn(0, self.module.ClientsManager.SocketsList["Sockets"])
        self.assertIn("disconnected", output.getvalue())

    def test_unexpected_error_is_logged_and_socket_closed(self):
        thread = self.module.ConnectionThread(FakeClient(), ("192.0.2.5", 5000))
        with mock.patch.object(
            self.module.PacketsHandler,
            "ReadHeader",
            side_effect=ValueError("boom"),
        ):
            with redirect_stdout(io.StringIO()) as output:
                thread.run()
        self.assertTrue(thread.client.closed)
        self.assertIn("Unexpected error", output.getvalue())


if __name__ == "__main__":
    unittest.main()
