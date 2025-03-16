import pymysql
from database import Database

def test_add_booking():
    db = Database()
    username = "test_user"
    email = "test_user@example.com"
    date = "03/16/2025"  # MM/DD/YYYY format
    time_var = "10:00:00"  # Example time

    try:
        db.add_booking(username, email, date, time_var)
        print("Booking added successfully.")
    except Exception as e:
        print(f"Failed to add booking: {e}")

if __name__ == "__main__":
    test_add_booking()
