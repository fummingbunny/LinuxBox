import unittest


class Example(unittest.TestCase):
    def test_message(self):
        import main

        self.assertEqual(main.message, "Hello from LinuxBox")
