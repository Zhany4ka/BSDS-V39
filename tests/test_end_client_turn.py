import io
import unittest
from contextlib import redirect_stdout

from Logic.Client.PlayerManager import Players
from Logic.Data.DataManager import Writer
from Messaging.Packets.Client.Game.EndClientTurnMessage import EndClientTurnMessage


def build_turn(command_ids):
    writer = Writer(None)
    writer.writeBoolean(False)
    writer.writeVint(0)
    writer.writeVint(0)
    writer.writeVint(len(command_ids))
    for command_id in command_ids:
        writer.writeVint(command_id)
        writer.writeVint(0)
        writer.writeVint(0)
        writer.writeVint(0)
        writer.writeVint(0)
    return writer.buffer


class EndClientTurnTests(unittest.TestCase):
    def test_supported_command_is_decoded_and_reported(self):
        message = EndClientTurnMessage(None, Players(), build_turn([511]))
        with redirect_stdout(io.StringIO()):
            message.decode()
        self.assertEqual(message.commmandID, [511])
        with redirect_stdout(io.StringIO()) as output:
            message.process()
        self.assertIn("Received command: 511: LogicHelpOpenedCommand", output.getvalue())

    def test_unknown_command_is_reported_without_failing(self):
        message = EndClientTurnMessage(None, Players(), build_turn([9999]))
        with redirect_stdout(io.StringIO()):
            message.decode()
        with redirect_stdout(io.StringIO()) as output:
            message.process()
        self.assertIn("Received unknown command with id: 9999", output.getvalue())

    def test_turn_without_commands_is_accepted(self):
        message = EndClientTurnMessage(None, Players(), build_turn([]))
        with redirect_stdout(io.StringIO()):
            message.decode()
        self.assertEqual(message.commmandID, [])
        self.assertEqual(message.process(), None)

    def test_several_commands_are_collected_in_order(self):
        message = EndClientTurnMessage(None, Players(), build_turn([511, 9999, 541]))
        with redirect_stdout(io.StringIO()):
            message.decode()
        self.assertEqual(message.commmandID, [511, 9999, 541])

    def test_truncated_turn_raises_eof_error(self):
        data = build_turn([511])
        message = EndClientTurnMessage(None, Players(), data[:-3])
        with self.assertRaises(EOFError):
            with redirect_stdout(io.StringIO()):
                message.decode()


if __name__ == "__main__":
    unittest.main()
