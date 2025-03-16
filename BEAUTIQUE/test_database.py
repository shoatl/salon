import unittest
from database import Database

class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.db = Database()

    def test_insert_user_valid(self):
        try:
            self.db.insert_user("test@example.com", "staff_user", "password123")
            self.assertTrue(True)  # If no exception is raised, the test passes
        except ValueError:
            self.fail("insert_user raised ValueError unexpectedly!")

    def test_insert_user_invalid(self):
        with self.assertRaises(ValueError):
            self.db.insert_user("test@example.com", "user", "password123")

if __name__ == '__main__':
    unittest.main()
