from datetime import datetime
import tkinter as tk
from tkinter import ttk
import customtkinter
from tkinter import messagebox
import pymysql
from PIL import ImageTk, Image
import re
from tkcalendar import DateEntry
import win32print
import win32ui


class Database:
    def __init__(self, host="localhost", user="root", password="1234567890", db_name="Salon_database"):
        self.connection = None
        self.cursor = None
        self.connect(host, user, password, db_name)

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
                CREATE TABLE IF NOT EXISTS bookings (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(100),
                    email VARCHAR(50),
                    datetime_combined DATETIME
                )
            """)
        except Exception as e:
            print(f"Database connection error: {e}")

    def user_exists(self, username_or_email):
        self.cursor.execute("SELECT * FROM users WHERE username = %s OR email = %s", 
                            (username_or_email, username_or_email))
        return self.cursor.fetchone() is not None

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
            else:
                self.cursor.execute("INSERT INTO users (email, username, password) VALUES (%s, %s, %s)", 
                                    (email, username, password))
            self.connection.commit()
        except pymysql.IntegrityError:
            print("Error: User with this email or username already exists.")
        except Exception as e:
            print(f"Error inserting user: {e}")

    def validate_user(self, username_or_email, password):
        self.cursor.execute("SELECT password FROM users WHERE username = %s OR email = %s", 
                            (username_or_email, username_or_email))
        user = self.cursor.fetchone()
        if user and password == user[0]:
            return True, "Regular User"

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

    def add_booking(self, username, email, datetime_combined):
        try:
            self.cursor.execute("INSERT INTO bookings (username, email, datetime_combined) VALUES (%s, %s, %s)", 
                                (username, email, datetime_combined))
            self.connection.commit()
        except Exception as e:
            print(f"Error adding booking: {e}")

    def close(self):
        if self.connection:
            self.connection.close()


class LoginForm:
    def __init__(self, salonApp):
        self.salonApp = salonApp
        customtkinter.set_appearance_mode("dark")
        customtkinter.set_default_color_theme("dark-blue")

        self.salonApp.geometry("900x600")
        self.salonApp.title("Salonistar")
        self.login_attempts = 0

        self.background_img = ImageTk.PhotoImage(Image.open("Bg.jpg"), Image.LANCZOS)
        bg = customtkinter.CTkLabel(master=self.salonApp, image=self.background_img)
        bg.pack(fill=tk.BOTH, expand=True)

        frame_login = customtkinter.CTkFrame(master=self.salonApp, width=320, height=360, corner_radius=15)
        frame_login.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        customtkinter.CTkLabel(master=frame_login, text="LOG-IN TO YOUR ACCOUNT", font=('Georgia', 20)).place(x=25, y=45)

        self.entry1 = customtkinter.CTkEntry(master=frame_login, width=220, placeholder_text="Username or Email")
        self.entry1.place(x=50, y=110)

        self.entry2 = customtkinter.CTkEntry(master=frame_login, width=220, placeholder_text="Password", show="*")
        self.entry2.place(x=50, y=165)

        self.buttonlogin = customtkinter.CTkButton(
            master=frame_login,
            width=220,
            text='Login',
            text_color='black',
            corner_radius=6,
            fg_color='#FFE6C9',
            hover_color="#A4A4A4",
            command=self.check_button
        )
        self.buttonlogin.place(x=50, y=240)

        self.l2 = customtkinter.CTkLabel(master=frame_login, text="Forget Password", font=('arial', 12))
        self.l2.place(x=165, y=195)
        self.l2.bind("<Button-1>", lambda event: self.open_forgot_password())

        self.l3 = customtkinter.CTkLabel(master=frame_login, text="Sign Up", font=('arial', 12), cursor="hand2")
        self.l3.place(x=50, y=195)
        self.l3.bind("<Button-1>", lambda event: self.open_signup())

    def check_button(self):
        """Validate username and password."""
        username_or_email = self.entry1.get()  
        password = self.entry2.get() 

        if username_or_email == "" or password == "":
            messagebox.showerror("Error", "All fields are required", parent=self.salonApp)
            return

        db = Database()
        is_valid, role = db.validate_user(username_or_email, password)
        if is_valid:
            messagebox.showinfo("Success", "Login successful", parent=self.salonApp)
            self.button_function(role)
        else:
            self.login_attempts += 1
            if self.login_attempts >= 5:
                self.buttonlogin.configure(state="disabled")
                messagebox.showerror("Error", "Too many failed attempts. Login disabled.", parent=self.salonApp)
            else:
                remaining_attempts = 5 - self.login_attempts
                messagebox.showerror("Error", f"Invalid username or password. {remaining_attempts} attempts remaining.", parent=self.salonApp)

    def button_function(self, role):
        self.salonApp.destroy()
        if role == "Staff":
            StaffWindow(tk.Tk())
        elif role == "Admin":
            AdminWindow().main()
        else:
            WelcomeWindow().main()

    def open_signup(self):
        self.salonApp.destroy()
        SignUp()
    
    def open_forgot_password(self):
        self.salonApp.destroy()
        PasswordWindow(tk.Tk())


class PasswordWindow:
    def __init__(self, parent):
        self.parent = parent
        self.parent.geometry("500x300")
        self.parent.title("Forgot Password")
        self.parent.resizable(False, False)

        self.background_img = Image.open("Bg.jpg").resize((500, 300), Image.LANCZOS)
        self.background_photo = ImageTk.PhotoImage(self.background_img)

        bg = customtkinter.CTkLabel(master=self.parent, image=self.background_photo)
        bg.pack(fill=tk.BOTH, expand=True)

        frame_login = customtkinter.CTkFrame(master=self.parent, width=320, height=360)
        frame_login.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        customtkinter.CTkLabel(master=frame_login, text="Enter your email to reset password", font=('arial', 16)).pack(pady=20)

        self.email_entry = customtkinter.CTkEntry(master=frame_login, width=280, placeholder_text="Email Address")
        self.email_entry.pack(pady=10)

        submit_button = customtkinter.CTkButton(
            master=frame_login,
            text="Submit",
            text_color='black',
             fg_color= "#704264", hover_color="#17140f", corner_radius=80,
            command=self.submit_forgot_password
        )
        submit_button.pack(pady=10)

    def submit_forgot_password(self):
        email = self.email_entry.get()
        if not email:
            messagebox.showerror("Error", "Email field cannot be empty.")
            return
        
        if not self.is_valid_email(email):
            messagebox.showerror("Error", "Invalid email address.")
            return

        messagebox.showinfo("Password Reset", "A password reset link has been sent to your email.")
        self.parent.destroy()
        root = customtkinter.CTk()
        LoginForm(root)
        root.mainloop()

    def is_valid_email(self, email):
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None


class SignUp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.geometry("900x600")
        self.title("Sign Up")
        self.db = Database()

        self.background_img = ImageTk.PhotoImage(Image.open("Bg.jpg"), Image.LANCZOS)
        bg = customtkinter.CTkLabel(master=self, image=self.background_img)
        bg.pack(fill=tk.BOTH, expand=True)

        frame_signup = customtkinter.CTkFrame(master=self, width=320, height=520, corner_radius=15)
        frame_signup.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        customtkinter.CTkLabel(master=frame_signup, text="CREATE YOUR ACCOUNT", font=('Georgia', 20)).place(x=43,y=45)

        self.email_entry = customtkinter.CTkEntry(master=frame_signup, width=220, placeholder_text="Email Address")
        self.email_entry.place(x=50, y=110)

        self.username_entry = customtkinter.CTkEntry(master=frame_signup, width=220, placeholder_text="Username")
        self.username_entry.place(x=50, y=165)

        self.password_entry = customtkinter.CTkEntry(master=frame_signup, width=220, placeholder_text="Password", show="*")
        self.password_entry.place(x=50, y=220)

        self.confirm_password_entry = customtkinter.CTkEntry(master=frame_signup, width=220, placeholder_text="Confirm Password", show="*")
        self.confirm_password_entry.place(x=50, y=275)

        button_signup = customtkinter.CTkButton(
            master=frame_signup,
            width=220,
            text='Sign Up',
            text_color='black',
            fg_color= "#704264", hover_color="#17140f",
            command=self.submit_signup
        )
        button_signup.place(x=50, y=340)

        self.mainloop()

    def submit_signup(self):
        email = self.email_entry.get()
        username = self.username_entry.get()
        password = self.password_entry.get()
        confirm_password = self.confirm_password_entry.get()

        if email == "" or username == "" or password == "" or confirm_password == "":
            messagebox.showerror("Error", "All fields are required.")
            return
        
        if not self.is_valid_email(email):
            messagebox.showerror("Error", "Invalid email address.")
            return

        if password != confirm_password:
            messagebox.showerror("Error", "Passwords do not match.")
            return

        if self.db.user_exists(username):
            messagebox.showerror("Error", "Username already exists.")
            return
        
        if self.db.is_email_exists(email):
            messagebox.showerror("Error", "Email already exists.")
            return  
        
        if len(password) < 8:
            messagebox.showerror("Error", "Password must be at least 8 characters.")
            return
        
        self.db.insert_user(email, username, password)  # Store plain text password
        messagebox.showinfo("Success", "Account created successfully!")
        self.destroy()
        root = customtkinter.CTk()
        LoginForm(root)
        root.mainloop()

    def is_valid_email(self, email):
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None


class WelcomeWindow:
    def main(self):
        self.root = customtkinter.CTk()
        customtkinter.set_appearance_mode("dark")
        
        self.root.title("Beoutique")
        self.root.geometry("800x600")
        self.root.configure(bg="brown")
        self.root.iconbitmap("Beauty Beoutique.ico")
        
        bg_color = "#704264"

        # Load and keep a reference to the image
        self.img = Image.open("Beauty Beoutique.ico")
        self.img = customtkinter.CTkImage(self.img)

        header_label = customtkinter.CTkLabel(self.root, fg_color=bg_color, text="")
        header_label.pack(side="top", fill="x", pady=(0)) 
        header_label.configure(height=50)
        header = customtkinter.CTkLabel(self.root, fg_color=bg_color, text_color="white", compound="left", text="BEAUTIQUE", font=("Lucida Handwriting", 30), image=self.img)
        header.place(x=20, y=0)

        button_frame = customtkinter.CTkFrame(self.root, fg_color=bg_color)
        button_frame.pack(fill="x", pady=(0))
        button_frame.place(x=400, y=10)

        # Navigation buttons with commands
        self.create_navigation_buttons(button_frame)

        frame_pic = customtkinter.CTkFrame(self.root, fg_color=bg_color, width=330, height=400)
        frame_pic.pack()
        frame_pic.place(x=940, y=90)
        self.my_image = customtkinter.CTkImage(light_image=Image.open('pic1.png'),
                                          dark_image=Image.open('pic1.png'),
                                          size=(310, 380))
        my_label = customtkinter.CTkLabel(self.root, text="", image=self.my_image)
        my_label.place(x=950, y=100)

        self.create_headers()

        button_Book_Now = customtkinter.CTkButton(self.root, text="BOOK NOW", 
                                                  font=("serif san", 23, "bold"), fg_color=bg_color, hover_color="#17140f", corner_radius=80, command=self.create_booking_form)
        button_Book_Now.pack()
        button_Book_Now.place(x=340, y=430)

        self.create_footer(bg_color)

        self.root.mainloop()

    def create_navigation_buttons(self, parent):
        buttons = [
            ("Homepage", self.show_homepage),
            ("Offers", self.show_offers),
            ("Gallery", self.show_gallery),
            ("About Us", self.show_about_us),
        ]
        for text, command in buttons:
            button = customtkinter.CTkButton(parent, text=text, 
                                              font=("serif san", 12), fg_color="#704264", hover_color="#17140f", corner_radius=50, border_width=0, command=command)
            button.pack(side="right", padx=10)

    def create_headers(self):
        header = customtkinter.CTkLabel(self.root, fg_color=self.root.configure(bg="Black"), text_color="white", text="FINE HANDS FOR \nSTUNNING BEAUTY", font=("Arial Black", 60))
        header.place(x=100, y=150)
        header1 = customtkinter.CTkLabel(self.root, fg_color=self.root.configure(bg="Black"), text_color="white", text="Hair Styling and Haircut, Facial Treatments \nManicure & Pedicure", font=("Helvetica", 18))
        header1.place(x=250, y=350)

    def create_footer(self, bg_color):
        footer = tk.Frame(self.root, bg=bg_color, pady=10)
        footer.pack(fill="x", side="bottom")
        tk.Label(footer, text="© 2025 Beauty Salon. All rights reserved.", bg=bg_color, fg="white", font=("Arial", 10)).pack()

        contact = tk.Frame(self.root, bg="White", pady=1)
        contact.pack(fill="x", side="bottom")
        contact.configure(height=140)

        add = customtkinter.CTkLabel(self.root, text="123 Beauty St, Glamour City", font=("serif san", 12, "bold"), text_color="#17140f", fg_color="white", compound="top", image=customtkinter.CTkImage(Image.open('place.png'), size=(50, 50)))
        add.pack()
        add.place(x=100, y=580)
        add = customtkinter.CTkLabel(self.root, text="Email: info@beautysalon.com \nPhone: (63) 958-7890", font=("serif san", 12, "bold"), text_color="#17140f", fg_color="white", compound="top", image=customtkinter.CTkImage(Image.open('communicate.png'), size=(50, 50)))
        add.pack()
        add.place(x=1100, y=570)
        add = customtkinter.CTkLabel(self.root, text="SERVICE BEYOND\nEXPECTATION", font=("Arial Black", 40, "bold"), text_color="#17140f", fg_color="white")
        add.pack()
        add.place(x=460, y=545)

    def create_booking_form(self):
        self.data = customtkinter.CTkToplevel()
        self.data.title("Beoutique")
        self.data.geometry("300x340")

        frame_booknow = customtkinter.CTkFrame(master=self.data, width=400, height=390, border_color="brown")
        frame_booknow.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        self.username_entry = customtkinter.CTkEntry(master=frame_booknow, width=280, placeholder_text="Username")
        self.username_entry.pack(pady=10)

        self.email_entry = customtkinter.CTkEntry(master=frame_booknow, width=280, placeholder_text="Email Address")
        self.email_entry.pack(pady=10)

        date_label = customtkinter.CTkLabel(frame_booknow, text="Select Date:")
        date_label.pack(pady=5)

        self.date_entry = DateEntry(frame_booknow, date_pattern="yyyy-mm-dd")
        self.date_entry.pack(pady=10)

        time_label = customtkinter.CTkLabel(frame_booknow, text="Select Time (HH:MM):")
        time_label.pack(pady=5)

        self.time_var = tk.StringVar(value="08:00")
        time_combobox = ttk.Combobox(frame_booknow, textvariable=self.time_var)
        time_options = [f"{hour:02d}:{minute:02d}" for hour in range(8, 21) for minute in range(0, 60, 60)]
        time_combobox['values'] = time_options
        time_combobox.pack(pady=5)

        confirm_button = customtkinter.CTkButton(frame_booknow, text="Confirm Booking", command=self.confirm_booking)
        confirm_button.pack(pady=20)

    def confirm_booking(self):
        username = self.username_entry.get()
        email = self.email_entry.get()
        date = self.date_entry.get()
        time = self.time_var.get()
        datetime_combined = f"{date} {time}"

        if username and email and date and time:
            # Store the booking request in the database
            db = Database()
            db.add_booking(username, email, datetime_combined)
            db.close()

            # Clear the input fields
            self.username_entry.delete(0, tk.END)
            self.email_entry.delete(0, tk.END)
            self.date_entry.set_date(datetime.now())  # Reset to current date
            self.time_var.set("08:00")  # Reset to default time

            messagebox.showinfo("Success", "Booking confirmed successfully!")
        else:
            messagebox.showerror("Input Error", "Please fill in all fields.")

    def show_homepage(self):
        print("Homepage displayed.")

    def show_offers(self):
        print("Offers displayed.")

    def show_gallery(self):
        print("Gallery displayed.")

    def show_about_us(self):
        print("About Us displayed.")


class StaffWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Salon Staff Window")
        self.root.geometry("800x600")
        self.sections = {}

        # Service prices
        self.service_prices = {
            "Haircut": 30,
            "Makeup": 50,
            "Facial Treatment": 40,
            "Manicure": 25,
            "Hair Color": 60,
            "Foot Spa": 35
        }

        header = tk.Frame(root, bg="#6A4C93", height=50)
        header.pack(fill=tk.X)
        title = tk.Label(header, text="Salon Staff Window", fg="white", bg="#6A4C93", font=("Arial", 20, "bold"))
        title.pack(pady=10)

        nav = tk.Frame(root, bg="#6A4C93")
        nav.pack(fill=tk.X)

        self.create_button(nav, "Request List", lambda: self.show_section("request_list"))
        self.create_button(nav, "Appointment List", lambda: self.show_section("appointment_list"))
        self.create_button(nav, "Ticketing System", lambda: self.show_section("ticketing_system"))
        
        self.create_request_list()
        self.create_appointment_list()
        self.create_ticketing_system()
        self.show_section("request_list")

    def create_button(self, parent, text, command):
        button = tk.Button(parent, text=text, command=command, bg='#A17BCA', fg='white', font=('Arial', 12, 'bold'))
        button.pack(side=tk.LEFT, padx=5, pady=5)
        return button

    def show_section(self, section):
        for sec in self.sections.values():
            sec.pack_forget()
        self.sections[section].pack(expand=True, fill=tk.BOTH)

    def create_request_list(self):
        frame = tk.Frame(self.root)
        label = tk.Label(frame, text="Request List", font=("Arial", 16, "bold"))
        label.pack(pady=10)

        self.request_list_tree = ttk.Treeview(frame, columns=("Username", "Email", "Date & Time"), show="headings")
        for col in ("Username", "Email", "Date & Time"):
            self.request_list_tree.heading(col, text=col)
        self.request_list_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        edit_button = customtkinter.CTkButton(frame, text="Edit", fg_color= "#704264", hover_color="#17140f", corner_radius=80, command=self.edit_request)
        edit_button.pack(pady=5)

        remove_button = customtkinter.CTkButton(frame, text="Remove", fg_color= "#704264", hover_color="#17140f", corner_radius=80, command=self.remove_request)
        remove_button .pack(pady=5)

        self.sections["request_list"] = frame

    def create_appointment_list(self):
        frame = tk.Frame(self.root)
        label = tk.Label(frame, text="Appointment List", font=("Arial", 16, "bold"))
        label.pack(pady=10)

        self.appointment_list_tree = ttk.Treeview(frame, columns=("Username", "Email", "Date & Time", "Service", "Total Price"), show="headings")
        for col in ("Username", "Email", "Date & Time", "Service", "Total Price"):
            self.appointment_list_tree.heading(col, text=col)
        self.appointment_list_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        send_ticket_button = customtkinter.CTkButton(frame, text="Send to Ticketing System",  fg_color= "#704264", hover_color="#17140f", corner_radius=80, command=self.send_to_ticketing_system)
        send_ticket_button.pack(pady=5)

        self.sections["appointment_list"] = frame

    def send_to_ticketing_system(self):
        selected_item = self.appointment_list_tree.selection()
        if not selected_item:
            messagebox.showerror("Selection Error", "Please select an appointment to send to the ticketing system.")
            return
        
        appointment_details = self.appointment_list_tree.item(selected_item, "values")
        ticket_description = f"Appointment for {appointment_details[0]} on {appointment_details[2]} for services: {appointment_details[3]}"
        
        self.ticket_listbox.insert(tk.END, ticket_description)
        self.appointment_list_tree.delete(selected_item)
        
        messagebox.showinfo("Success", "Appointment details sent to ticketing system and removed from the appointment list.")

    def create_ticketing_system(self):
        frame = tk.Frame(self.root)
        label = tk.Label(frame, text="Ticketing System", font=("Arial", 16, "bold"))
        label.pack(pady=10)

        self.ticket_listbox = tk.Listbox(frame)
        self.ticket_listbox.pack(pady=10, fill=tk.BOTH)

        payment_button = customtkinter.CTkButton(frame, text="Process Payment",  fg_color= "#704264", hover_color="#17140f", corner_radius=80, command=self.process_payment)
        payment_button.pack(pady=5)

        self.sections["ticketing_system"] = frame

    def add_request(self, username, email, datetime_combined):
        self.request_list_tree.insert("", "end", values=(username, email, datetime_combined))
        db = Database()
        db.add_booking(username, email, datetime_combined)
        db.close()

    def edit_request(self):
        selected_item = self.request_list_tree.selection()
        if not selected_item:
            messagebox.showerror("Selection Error", "Please select a booking to edit.")
            return
        
        edit_window = tk.Toplevel()
        edit_window.title("Edit Booking")
        edit_window.geometry("400x550")  # Increased height for additional fields
        edit_window.configure(bg="#f0f0f0")  # Light gray background

        # Title Label
        title_label = tk.Label(edit_window, text="Edit Booking", font=("Arial", 18, "bold"), bg="#f0f0f0")
        title_label.pack(pady=10)

        # Frame for services
        service_frame = tk.Frame(edit_window, bg="#f0f0f0")
        service_frame.pack(pady=10)

        tk.Label(service_frame, text="Select services:", bg="#f0f0f0").pack(pady=5)
        
        service_vars = {service: tk.IntVar() for service in self.service_prices.keys()}
        for service, price in self.service_prices.items():
            tk.Checkbutton(service_frame, text=f"{service} - ${price}", variable=service_vars[service], bg="#f0f0f0").pack(anchor='w')

        # Preferred Stylist Selection
        stylist_frame = tk.Frame(edit_window, bg="#f0f0f0")
        stylist_frame.pack(pady=10)

        tk.Label(stylist_frame, text="Preferred Stylist:", bg="#f0f0f0").pack(pady=5)
        stylist_var = tk.StringVar(value="A")  # Default value
        tk.Radiobutton(stylist_frame, text="A", variable=stylist_var, value="A", bg="#f0f0f0").pack(anchor='w')
        tk.Radiobutton(stylist_frame, text="B", variable=stylist_var, value="B", bg="#f0f0f0").pack(anchor='w')
        tk.Radiobutton(stylist_frame, text="C", variable=stylist_var, value="C", bg="#f0f0f0").pack(anchor='w')

        # Specifications Entry
        specifications_frame = tk.Frame(edit_window, bg="#f0f0f0")
        specifications_frame.pack(pady=10)

        tk.Label(specifications_frame, text="Specifications:", bg="#f0f0f0").pack(pady=5)
        specifications_entry = tk.Entry(specifications_frame, width=30)
        specifications_entry.pack(pady=5)

        def submit_edit():
            selected_services = [service for service, var in service_vars.items() if var.get()]
            if selected_services:
                total_price = sum(self.service_prices[service] for service in selected_services)
                stylist = stylist_var.get()
                specifications = specifications_entry.get()
                specifications_str = specifications if specifications else "None"
                
                # Update the appointment list tree with the new values
                self.appointment_list_tree.insert("", "end", values=self.request_list_tree.item(selected_item, "values") + (", ".join(selected_services), f"${total_price}", stylist, specifications_str))
                self.request_list_tree.delete(selected_item)  # Remove the old entry
                edit_window.destroy()  # Close the edit window
            else:
                messagebox.showerror("Selection Error", "Please select at least one service.")

        # Submit Button
        submit_button = tk.Button(edit_window, text="Submit", command=submit_edit, bg="#6A4C93", fg="white", font=("Arial", 12, "bold"))
        submit_button.pack(pady=20)

    def remove_request(self):
        selected_item = self.request_list_tree.selection()
        if not selected_item:
            messagebox.showerror("Selection Error", "Please select a booking to remove.")
            return
        self.request_list_tree.delete(selected_item)

    def process_payment(self):
        selected_ticket_index = self.ticket_listbox.curselection()
        if not selected_ticket_index:
            messagebox.showerror("Selection Error", "Please select a ticket to process payment.")
            return
        
        ticket_description = self.ticket_listbox.get(selected_ticket_index)
        
        appointment_details = ticket_description.split(" for services: ")
        if len(appointment_details) < 2:
            messagebox.showerror("Error", "Invalid ticket format.")
            return
        
        services = appointment_details[1].split(", ")
        total_price = sum(self.service_prices[service] for service in services if service in self.service_prices)

        self.show_receipt_window(appointment_details[0], services, total_price)

    def show_receipt_window(self, customer_name, services, total_price):
        receipt_window = tk.Toplevel(self.root)
        receipt_window.title("Payment Receipt")
        receipt_window.geometry
        ("500x450")
        receipt_window.configure(bg="#f0f0f0")  # Light gray background

        # Main frame for the receipt
        main_frame = tk.Frame(receipt_window, bg="#ffffff", padx=20, pady=20, relief=tk.RAISED, borderwidth=2)
        main_frame.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        receipt_label = tk.Label(main_frame, text="Receipt", font=("Arial", 20, "bold"), bg="#ffffff")
        receipt_label.pack(pady=10)

        customer_label = tk.Label(main_frame, text=f"Customer: {customer_name}", font=("Arial", 14), bg="#ffffff")
        customer_label.pack(pady=5)

        services_label = tk.Label(main_frame, text="Services:", font=("Arial", 14), bg="#ffffff")
        services_label.pack(pady=5)

        services_frame = tk.Frame(main_frame, bg="#ffffff")
        services_frame.pack(pady=5)

        for service in services:
            service_label = tk.Label(services_frame, text=f"- {service} - ${self.service_prices[service]}", bg="#ffffff")
            service_label.pack(anchor='w')

        total_label = tk.Label(main_frame, text=f"Total Price: ${total_price}", font=("Arial", 16, "bold"), bg="#ffffff")
        total_label.pack(pady=10)

        payment_status_label = tk.Label(main_frame, text="Payment Status: Successful", font=("Arial", 12), bg="#ffffff")
        payment_status_label.pack(pady=5)

        # Print button
        print_button = tk.Button(main_frame, text="Print", command=lambda: self.print_receipt(customer_name, services, total_price), bg="#6A4C93", fg="white", font=("Arial", 12, "bold"))
        print_button.pack(pady=5)

        close_button = tk.Button(main_frame, text="Close", command=receipt_window.destroy, bg="#6A4C93", fg="white", font=("Arial", 12, "bold"))
        close_button.pack(pady=10)

    def print_receipt(self, customer_name, services, total_price):
        # Create a string for the receipt
        receipt_content = f"Receipt\n\nCustomer: {customer_name}\n\nServices:\n"
        for service in services:
            receipt_content += f"- {service} - ${self.service_prices[service]}\n"
        receipt_content += f"\nTotal Price: ${total_price}\nPayment Status: Successful"

        # Print the receipt
        printer_name = win32print.GetDefaultPrinter()
        hdc = win32ui.CreateDC("WINSPOOL", printer_name, None)
        hdc.StartDoc("Receipt")
        hdc.StartPage()

        # Draw the receipt content
        hdc.TextOut(100, 100, receipt_content)

        hdc.EndPage()
        hdc.EndDoc()
        hdc.DeleteDC()





class AdminWindow:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Admin Dashboard")
        self.window.geometry("800x600")
        self.setup_ui()

    def setup_ui(self):
        tk.Label(self.window, text="Welcome to the Admin Dashboard", font=("Arial", 24)).pack(pady=20)
        # Add more admin-specific functionality here

        tk.Button(self.window, text="Logout", command=self.logout).pack(pady=20)

    def logout(self):
        self.window.destroy()
        root = customtkinter.CTk()
        LoginForm(root)
        root.mainloop()


if __name__ == "__main__":
    root = customtkinter.CTk()
    login_form = LoginForm(root)
    root.mainloop()