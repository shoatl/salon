import pymysql
from datetime import datetime


class Database:
    def __init__(self, host="localhost", user="root", password="1234567890", db_name="Salon_database"):
        self.connection = None
        self.cursor = None
        self.connect(host, user, password, db_name)

    def create_db_connection():
        try:
            connection = pymysql.connect(host="localhost", user="root", password="1234567890", db="Salon_database")
            return connection
        except pymysql.MySQLError as e:
            print(f"Error connecting to the database: {e}")
            return None

    def connect(self, host, user, password, db_name):
        try:
            self.connection = pymysql.connect(host=host, user=user, password=password)
            self.cursor = self.connection.cursor()
            self.cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
            self.cursor.execute(f"USE {db_name}")
            self.cursor.execute(""" 
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    email VARCHAR(50) UNIQUE,
                    username VARCHAR(100) UNIQUE,
                    password VARCHAR(100)
                )
            """)
            self.cursor.execute(""" 
                CREATE TABLE IF NOT EXISTS staff (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    email VARCHAR(50) UNIQUE,
                    username VARCHAR(100) UNIQUE,
                    password VARCHAR(100)
                )
            """)
            self.cursor.execute(""" 
                CREATE TABLE IF NOT EXISTS admin (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    email VARCHAR(50) UNIQUE,
                    username VARCHAR(100) UNIQUE,
                    password VARCHAR(100)
                )
            """)
            self.cursor.execute(""" 
                CREATE TABLE IF NOT EXISTS employees (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    email VARCHAR(50) UNIQUE,
                    username VARCHAR(100) UNIQUE,
                    password VARCHAR(100)
                )
            """)
            self.cursor.execute(""" 
                CREATE TABLE IF NOT EXISTS bookings (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(100),
                    email VARCHAR(50),
                    phone VARCHAR(15),  -- New column for phone number
                    date DATE,
                    time TIME
                )
            """)
            self.cursor.execute(""" 
                CREATE TABLE IF NOT EXISTS appointments (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    client VARCHAR(100),
                    service VARCHAR(100),
                    stylist VARCHAR(100),
                    time TIME,
                    date DATE              
                )
            """)

        except Exception as e:
            print(f"Database connection error: {e}. Please check your database credentials and ensure the database server is running.")

    def is_email_exists(self, email):
        self.cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        return self.cursor.fetchone() is not None

    def insert_user(self, email, username, password):
        try:
            if email.endswith(".staff"):
                self.cursor.execute("INSERT INTO staff (email, username, password) VALUES (%s, %s, %s)", 
                                    (email, username, password))
            elif email.endswith(".admin"):
                self.cursor.execute("INSERT INTO admin (email, username, password) VALUES (%s, %s, %s)", 
                                    (email, username, password))
            elif email.endswith(".employee"):
                self.cursor.execute("INSERT INTO employees (email, username, password) VALUES (%s, %s, %s)", 
                                    (email, username, password))
            elif email.endswith(".com"):
                self.cursor.execute("INSERT INTO users (email, username, password) VALUES (%s, %s, %s)", 
                                    (email, username, password))

            self.connection.commit()
        except pymysql.IntegrityError:
            print("Error: User with this email already exists.")
        except Exception as e:
            print(f"Error inserting user: {e}")

    def update_password(self, username_or_email, new_password):
        """Update the password for a user identified by username or email."""
        try:
            self.cursor.execute("UPDATE users SET password = %s WHERE username = %s OR email = %s", 
                                (new_password, username_or_email, username_or_email))
            self.connection.commit()
        except Exception as e:
            print(f"Error updating password: {e}")

    def validate_user(self, username_or_email, password):
        self.cursor.execute("SELECT password FROM users WHERE username = %s OR email = %s", 
                            (username_or_email, username_or_email))
        user = self.cursor.fetchone()
        if user and password == user[0]:
            return True, "User"

        self.cursor.execute("SELECT password FROM employees WHERE username = %s OR email = %s", 
                            (username_or_email, username_or_email))
        employee = self.cursor.fetchone()
        if employee and password == employee[0]:
            return True, "Employee"

        self.cursor.execute("SELECT password FROM staff WHERE username = %s OR email = %s", 
                            (username_or_email, username_or_email))
        staff = self.cursor.fetchone()
        if staff and password == staff[0]:
            return True, "Staff"

        self.cursor.execute("SELECT password FROM admin WHERE username = %s OR email = %s", 
                            (username_or_email, username_or_email))
        admin = self.cursor.fetchone()
        if admin and password == admin[0]:
            return True, "Admin"

        return False, None

    def add_booking(self, username, email, phone, date, time_var):
        # Convert date from 'MM/DD/YYYY' to 'YYYY-MM-DD'
        date = datetime.strptime(date, '%m/%d/%Y').date()

        try:
            time_24 = datetime.strptime(time_var, '%I:%M %p').time()  # Convert to 24-hour format
            self.cursor.execute("INSERT INTO bookings (username, email, phone, date, time) VALUES (%s, %s, %s, %s, %s)", 
                                (username, email, phone, date, time_24))
            self.connection.commit()  # Commit the transaction
        except Exception as e:
            print(f"Error adding booking: {e}")
        
    def appointments(self):
        self.cursor.execute("SELECT * FROM appointments")
        return self.cursor.fetchall()
