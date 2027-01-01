import unittest
from types import SimpleNamespace

from Logic.Data.DataManager import Reader, Writer
from Logic.Notifications.NotificationFactory import NotificationFactory, notificationId
from Logic.Settings.Configuration import Configuration


class InboxConfigurationTests(unittest.TestCase):
    def test_every_configured_inbox_entry_has_an_implementation(self):
        for entry in Configuration.Inbox:
            with self.subTest(notification_id=entry['ID']):
                self.assertIn(entry['ID'], notificationId)
                self.assertNotIsInstance(notificationId[entry['ID']], str)

    def test_inbox_entries_have_required_common_fields(self):
        for entry in Configuration.Inbox:
            with self.subTest(notification_id=entry['ID']):
                self.assertIsInstance(entry['ID'], int)
                self.assertIsInstance(entry['Timer'], int)
                self.assertIsInstance(entry['Text'], str)
                self.assertIsInstance(entry['ShowAtLaunch'], bool)


class NotificationFactoryTests(unittest.TestCase):
    def setUp(self):
        self.writer = Writer(None)

    def test_unknown_notification_raises_without_writing(self):
        with self.assertRaises(NotImplementedError):
            NotificationFactory.encode(self, (0, {'ID': 9999, 'ShowAtLaunch': False, 'Timer': 0, 'Text': ''}))
        self.assertEqual(self.writer.buffer, b"")

    def test_declared_but_unimplemented_notification_raises_without_writing(self):
        with self.assertRaises(NotImplementedError):
            NotificationFactory.encode(self, (0, {'ID': 2, 'ShowAtLaunch': False, 'Timer': 0, 'Text': ''}))
        self.assertEqual(self.writer.buffer, b"")

    def test_configured_notifications_encode_id_and_base_header(self):
        for index, entry in enumerate(Configuration.Inbox):
            with self.subTest(notification_id=entry['ID']):
                writer = Writer(None)
                writer.player = SimpleNamespace(brawlersTrophies={0: 1250})
                NotificationFactory.encode(writer, (index, entry))
                reader = Reader(writer.buffer)
                self.assertEqual(reader.readVint(), entry['ID'])
                self.assertEqual(reader.readInt(), index)
                self.assertEqual(reader.readBoolean(), entry['ShowAtLaunch'] != True)
                self.assertEqual(reader.readInt(), entry['Timer'])
                self.assertEqual(reader.readString(), entry['Text'])

    def test_band_notification_encodes_sender_display_data(self):
        entry = next(e for e in Configuration.Inbox if e['ID'] == 82)
        writer = Writer(None)
        writer.player = SimpleNamespace(brawlersTrophies={0: 1250})
        NotificationFactory.encode(writer, (0, entry))
        self.assertGreater(len(writer.buffer), 8)
        self.assertIn(entry['Sender']['Name'].encode('utf-8'), writer.buffer)


if __name__ == "__main__":
    unittest.main()
