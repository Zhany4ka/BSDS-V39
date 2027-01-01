import io
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace

from Logic.Settings.Configuration import Configuration
from Logic.Settings.PrintHandler import PrintManager


class PrintManagerTests(unittest.TestCase):
    def make_manager(self):
        manager = PrintManager()
        manager.player = SimpleNamespace(HighID=1, LowID=2, Token="SUPER-SECRET-TOKEN")
        manager.Major = 39
        manager.Minor = 1
        manager.Build = 2
        manager.FingerprintSha = "fingerprint"
        manager.DeviceModel = "Model"
        manager.IsAndroid = True
        manager.DeviceLanguage = "en"
        manager.OSVersion = "14"
        manager.OpenUDID = "openudid"
        manager.AppVersion = "1.0"
        return manager

    def test_login_logging_does_not_print_the_session_token(self):
        previous = Configuration.Print["Login"]
        Configuration.Print["Login"] = True
        try:
            with redirect_stdout(io.StringIO()) as output:
                self.make_manager().printLogin()
        finally:
            Configuration.Print["Login"] = previous
        text = output.getvalue()
        self.assertNotIn("SUPER-SECRET-TOKEN", text)
        self.assertIn("HighID: 1", text)
        self.assertIn("LowID: 2", text)
        self.assertIn("Major: 39", text)

    def test_login_logging_is_silent_when_disabled(self):
        previous = Configuration.Print["Login"]
        Configuration.Print["Login"] = False
        try:
            with redirect_stdout(io.StringIO()) as output:
                self.make_manager().printLogin()
        finally:
            Configuration.Print["Login"] = previous
        self.assertEqual(output.getvalue(), "")

    def test_disabled_print_lists_disabled_categories(self):
        previous = Configuration.Print.copy()
        Configuration.Print.update({"DisabledPrint": True, "Login": False, "Analytics": False})
        try:
            with redirect_stdout(io.StringIO()) as output:
                PrintManager().printDisabledPrint()
        finally:
            Configuration.Print.clear()
            Configuration.Print.update(previous)
        text = output.getvalue()
        self.assertIn("Login printing is disabled in configuration.", text)
        self.assertIn("Analytics printing is disabled in configuration.", text)


if __name__ == "__main__":
    unittest.main()
