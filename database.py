import decimal
from tkinter import messagebox
import mysql
import pymysql
from datetime import datetime
import tkinter as tk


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
                    date DATE,
                    time TIME
                )
            """)
            self.cursor.execute(""" 
                CREATE TABLE IF NOT EXISTS appointments (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    client VARCHAR(100),
                    service VARCHAR(100),
                    stylist VARCHAR(100)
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

    def add_booking(self, username, email, date, time_var):
        # Convert date from 'MM/DD/YYYY' to 'YYYY-MM-DD'
        date = datetime.strptime(date, '%m/%d/%Y').date()

        try:
            time_24 = datetime.strptime(time_var, '%I:%M %p').time()  # Convert to 24-hour format
            self.cursor.execute("INSERT INTO bookings (username, email, date, time) VALUES (%s, %s, %s, %s)", 
                                (username, email, date, time_24))
            self.connection.commit()  # Commit the transaction
        except Exception as e:
            print(f"Error adding booking: {e}")
        
    def get_appointments(self):
        self.cursor.execute("SELECT * FROM appointments")
        return self.cursor.fetchall()
    
    def insert_appointment(self, client_name, services, stylist):
        self.cursor.execute('''
            INSERT INTO appointments (client_name, services, stylist, date, time, specifications, total_price)
            VALUES (%s, %s, %s)
        ''', (client_name, services, stylist))
        self.conn.commit()
        


class Database1:
    def __init__(self):
        try:
            self.conn = mysql.connector.connect(
                host="localhost",
                user="root",
                password="1234567890",
                database="Salon_database"
            )
            # Create tables if they don't exist
            self.create_tables()
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"Could not connect to database: {err}")
    
    def get_cursor(self):
        """
        Creates and returns a new cursor for database operations
        """
        return self.conn.cursor(dictionary=True)
    
    def create_tables(self):
        """
        Create all necessary tables for the salon database
        """
        try:
            with self.get_cursor() as cursor:
                # Create bookings table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS bookings (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        username VARCHAR(100),
                        email VARCHAR(100),
                        date DATE,
                        time VARCHAR(20),
                        status VARCHAR(20) DEFAULT 'pending'
                    )
                """)
                
                # Create appointments table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS appointments (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        client_name VARCHAR(100),
                        services TEXT,
                        stylist VARCHAR(50),
                        date DATE,
                        time VARCHAR(20),
                        specifications TEXT,
                        total_price DECIMAL(10, 2),
                        payment_status VARCHAR(20) DEFAULT 'unpaid'
                    )
                """)
                
                # Create payments table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS payments (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        appointment_id INT NOT NULL,
                        payment_method VARCHAR(50) NOT NULL,
                        amount_paid DECIMAL(10, 2) NOT NULL,  
                        amount_received DECIMAL(10, 2) NOT NULL,
                        change_amount DECIMAL(10, 2) NOT NULL,
                        payment_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                        payment_status ENUM('paid', 'unpaid') DEFAULT 'unpaid',
                        FOREIGN KEY (appointment_id) REFERENCES appointments(id)
                    )
                """)
                
                # Create stylists table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS stylists (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        name VARCHAR(100),
                        status VARCHAR(20) DEFAULT 'available'
                    )
                """)
                
                # Insert some sample stylists if table is empty
                cursor.execute("SELECT COUNT(*) as count FROM stylists")
                if cursor.fetchone()['count'] == 0:
                    cursor.execute("""
                        INSERT INTO stylists (name) VALUES 
                        ('Stylist A'), 
                        ('Stylist B'), 
                        ('Stylist C'),
                        ('Stylist D'),
                        ('Stylist E')
                    """)
                
                # Commit changes
                self.conn.commit()
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"Error creating tables: {err}")

    def get_inquiries(self, date=None):
        """
        Retrieve pending inquiries, optionally filtered by date
        """
        with self.get_cursor() as cursor:
            query = "SELECT * FROM bookings WHERE status = 'pending'"
            if date:
                query += f" AND date = '{date}'"
            cursor.execute(query)
            return cursor.fetchall()
    
    def search_inquiries(self, search_term):
        """
        Search inquiries by username or email
        """
        with self.get_cursor() as cursor:
            query = f"""
                SELECT * FROM bookings 
                WHERE status = 'pending' AND 
                (username LIKE '%{search_term}%' OR email LIKE '%{search_term}%')
            """
            cursor.execute(query)
            return cursor.fetchall()
    
    def approve_inquiry(self, booking_id):
        """
        Approve a specific inquiry
        """
        with self.get_cursor() as cursor:
            query = "UPDATE bookings SET status = 'approved' WHERE id = %s"
            cursor.execute(query, (booking_id,))
            self.conn.commit()
    
    def remove_inquiry(self, booking_id):
        """
        Remove a specific inquiry
        """
        with self.get_cursor() as cursor:
            query = "DELETE FROM bookings WHERE id = %s"
            cursor.execute(query, (booking_id,))
            self.conn.commit()
    
    def get_booking_by_id(self, booking_id):
        """
        Retrieve a booking by its ID
        """
        with self.get_cursor() as cursor:
            query = "SELECT * FROM bookings WHERE id = %s"
            cursor.execute(query, (booking_id,))
            return cursor.fetchone()
    
    def add_appointment(self, client_name, services, stylist, date, time, specifications, total_price):
        """
        Add a new appointment to the database
        """
        with self.get_cursor() as cursor:
            query = """
                INSERT INTO appointments 
                (client_name, services, stylist, date, time, specifications, total_price) 
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            values = (client_name, services, stylist, date, time, specifications, total_price)
            cursor.execute(query, values)
            self.conn.commit()
            return cursor.lastrowid
    
    def get_appointments(self, date=None):
        """
        Retrieve unpaid appointments, optionally filtered by date
        """
        with self.get_cursor() as cursor:
            query = "SELECT * FROM appointments WHERE payment_status = 'unpaid'"
            if date:
                query += f" AND date = '{date}'"
            cursor.execute(query)
            return cursor.fetchall()
    
    def get_payments(self):
        """
        Retrieve all paid appointments
        """
        with self.get_cursor() as cursor:
            query = "SELECT * FROM appointments WHERE payment_status = 'paid'"
            cursor.execute(query)
            return cursor.fetchall()
        
    def process_payment(self, appointment_id, payment_method, amount_received, change_amount):
        """
        Process a payment for a specific appointment.
        
        Args:
            appointment_id (int): The ID of the appointment
            payment_method (str): The method of payment (Cash, Credit Card, etc.)
            amount_received (float): The total amount received from the customer
            change_amount (float): The change to be returned to the customer
        """
        try:
            with self.conn.cursor() as cursor:
                # First, get the total price and date of the appointment
                cursor.execute("SELECT total_price, date FROM appointments WHERE id = %s", (appointment_id,))
                result = cursor.fetchone()
                
                if not result:
                    raise ValueError(f"No appointment found with ID {appointment_id}")
                
                total_price, appointment_date = result
                
                # Insert payment record
                payment_query = """
                INSERT INTO payments 
                (appointment_id, payment_method, amount_paid, amount_received, change_amount, payment_date, payment_status) 
                VALUES (%s, %s, %s, %s, %s, %s, 'paid')
                """
                cursor.execute(payment_query, (
                    appointment_id, 
                    payment_method, 
                    total_price,  # Use this as amount_paid
                    amount_received, 
                    change_amount,
                    appointment_date  # Include the appointment date as payment_date
                ))
                
                # Update appointment payment status
                update_query = """
                UPDATE appointments 
                SET payment_status = 'paid' 
                WHERE id = %s
                """
                cursor.execute(update_query, (appointment_id,))
                
                # Commit the transaction
                self.conn.commit()
        
        except mysql.connector.Error as err:
            # Rollback in case of error
            self.conn.rollback()
            print(f"Database error: {err}")
            raise
        except Exception as e:
            # Rollback in case of any other error
            self.conn.rollback()
            print(f"Error processing payment: {e}")
            raise
        
    def update_payment_status(self, appointment_id, new_status):
        try:
            with self.conn.cursor() as cursor:
                query = "UPDATE payments SET payment_status = %s WHERE appointment_id = %s"
                cursor.execute(query, (new_status, appointment_id))
            self.conn.commit()
        except mysql.connector.Error as err:
            print(f"Error updating payment status: {err}")
            self.conn.rollback()
    
    def get_stylists(self):
        """
        Retrieve all stylists
        """
        with self.get_cursor() as cursor:
            query = "SELECT * FROM stylists"
            cursor.execute(query)
            return cursor.fetchall()
    
    def get_booked_slots(self, stylist, date):
        """
        Get booked time slots for a specific stylist and date
        """
        with self.get_cursor() as cursor:
            query = """
                SELECT time FROM appointments 
                WHERE stylist = %s AND date = %s
            """
            cursor.execute(query, (stylist, date))
            return [row['time'] for row in cursor.fetchall()]
    
    def get_payment_queue(self):
        """
        Retrieve unpaid appointments
        """
        with self.get_cursor() as cursor:
            query = "SELECT * FROM appointments WHERE payment_status = 'unpaid'"
            cursor.execute(query)
            return cursor.fetchall()

    def get_appointments_by_date(self, date):
        """
        Retrieve appointments for a specific date
        """
        with self.get_cursor() as cursor:
            query = "SELECT * FROM appointments WHERE date = %s"
            cursor.execute(query, (date,))
            return cursor.fetchall()

    def get_payment_by_appointment_id(self, appointment_id):
        """
        Retrieve payment details for a specific appointment
        """
        with self.get_cursor() as cursor:
            query = "SELECT * FROM payments WHERE appointment_id = %s"
            cursor.execute(query, (appointment_id,))
            return cursor.fetchone()
    
    def get_appointment_by_id(self, appointment_id):
        """
        Retrieve appointment details by ID
        """
        with self.get_cursor() as cursor:
            query = "SELECT * FROM appointments WHERE id = %s"
            cursor.execute(query, (appointment_id,))
            appointment = cursor.fetchone() 
            
            # Convert total_price to float if it's a Decimal
            if appointment and 'total_price' in appointment and isinstance(appointment['total_price'], decimal.Decimal):
                appointment['total_price'] = float(appointment['total_price'])
            
            return appointment
    
    

    def close(self):
        if self.conn:
            self.conn.close()
