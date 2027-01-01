import unittest

from Logic.Helpers.GlobalID import GlobalID


class GlobalIDTests(unittest.TestCase):
    def test_class_id_is_an_integer(self):
        self.assertIsInstance(GlobalID.getClassID(16000007), int)

    def test_class_id_of_reference(self):
        self.assertEqual(GlobalID.getClassID(16000007), 16)

    def test_instance_id_of_reference(self):
        self.assertEqual(GlobalID.getInstanceID(16000007), 7)

    def test_zero(self):
        self.assertEqual(GlobalID.getClassID(0), 0)
        self.assertEqual(GlobalID.getInstanceID(0), 0)

    def test_boundary_values(self):
        self.assertEqual(GlobalID.getClassID(999999), 0)
        self.assertEqual(GlobalID.getClassID(1000000), 1)
        self.assertEqual(GlobalID.getInstanceID(999999), 999999)
        self.assertEqual(GlobalID.getInstanceID(1000000), 0)

    def test_large_class_id(self):
        value = 533 * 1000000 + 123456
        self.assertEqual(GlobalID.getClassID(value), 533)
        self.assertEqual(GlobalID.getInstanceID(value), 123456)

    def test_methods_work_on_instance(self):
        helper = GlobalID()
        self.assertEqual(helper.getClassID(28000060), 28)
        self.assertEqual(helper.getInstanceID(28000060), 60)


if __name__ == "__main__":
    unittest.main()
