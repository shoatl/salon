from datetime import datetime
import tkinter as tk
from tkinter import ttk
import customtkinter
from tkinter import messagebox
import pymysql
from PIL import ImageTk, Image
import re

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
        except Exception as e:
            print(f"Database connection error: {e}")

    def user_exists(self, username_or_email):
        self.cursor.execute("SELECT * FROM users WHERE username = %s OR email = %s", 
                            (username_or_email, username_or_email))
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
            StaffWindow()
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
            fg_color='#FFE6C9',
            hover_color="#A4A4A4",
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
        self.root.mainloop()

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
            corner_radius=6,
            fg_color='#FFE6C9',
            hover_color="#A4A4A4",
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
            messagebox.showerror(" Error", "Passwords do not match.")
            return

        if self.db.user_exists(username):
            messagebox.showerror("Error", "Username already exists.")
            return
        
        if self.db.user_exists(email):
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



import tkinter as tk 
from PIL import Image, ImageTk
import customtkinter
from tkcalendar import DateEntry
from tkinter import ttk

class WelcomeWindow:
    def main(self):
        self.root = customtkinter.CTk()
        customtkinter.set_appearance_mode("dark")
        
        self.root.title("Beoutique")
        self.root.geometry("800x600")
        self.root.configure(bg="brown")
        self.root.iconbitmap("Beauty Beoutique.ico")
        self.data = None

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
                                                  font=("serif san", 23, "bold"), fg_color=bg_color, hover_color="#17140f", corner_radius=80, command=self.Book_Now)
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

    def Book_Now(self):
        if self.data is None or not self.data.winfo_exists():
            self.data = customtkinter.CTkToplevel()
            customtkinter.set_appearance_mode("dark")
            self.data.title("Beoutique")
            self.data.geometry("500x800")
            self.data.configure(bg="brown")
            self.data.iconbitmap("Beauty Beoutique.ico")
            self.background_img = ImageTk.PhotoImage(Image.open("Bg.png"), Image.LANCZOS)
            bg = customtkinter.CTkLabel(master=self.data, image=self.background_img)
            bg.pack(fill=tk.BOTH, expand=True)
            
        else:
            self.data.focus()

        self.create_booking_form()

    def create_booking_form(self):
        frame_booknow = customtkinter.CTkFrame(master=self.data, width=400, height=390, border_color="brown")
        frame_booknow.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        self.username_entry = customtkinter.CTkEntry(master=frame_booknow, width=280, placeholder_text="Username")
        self.username_entry.pack(pady=10)

        self.email_entry = customtkinter.CTkEntry(master=frame_booknow, width=280, placeholder_text="Email Address")
        self.email_entry.pack(pady=10)

        # Add Date Picker
        date_label = customtkinter.CTkLabel(frame_booknow, text="Select Date:")
        date_label.pack(pady=5)

        self.date_entry = DateEntry(frame_booknow, date_pattern="yyyy-mm-dd")
        self.date_entry.pack(pady=10)

        # Add Time Picker
        time_label = customtkinter.CTkLabel(frame_booknow, text="Select Time (HH:MM):")
        time_label.pack(pady=5)

        # Create a combined time selection
        self.time_var = tk.StringVar(value="08:00")  # Default to 8:00 AM
        time_combobox = ttk.Combobox(frame_booknow, textvariable=self.time_var)
        
        # Generate time options from 08:00 to 20:00
        time_options = [f"{hour:02d}:{minute:02d}" for hour in range(8, 21) for minute in range(0, 60, 60)]
        time_combobox['values'] = time_options
        time_combobox.pack(pady=5)

        self.create_service_checkboxes(frame_booknow)
        self.create_product_checkboxes(frame_booknow)

        button_submit_entry = customtkinter.CTkButton(frame_booknow, text="Submit", command=self.submit)
        button_submit_entry.pack(padx=5)

    def create_service_checkboxes(self, parent_frame):
        frame_offers_entry = customtkinter.CTkScrollableFrame(master=parent_frame, orientation="horizontal", width=280, height=150, label_text="SERVICES:")
        frame_offers_entry.pack()

        services = [
            ("Haircut", "Makeup_Hair_Brown_haired_452405.png"),
            ("Facial Treatment", "facial treatment.png"),
            ("Manicure", "deluxe-manicure.png"),
            ("Hair Color", "Hair colors.png"),
            ("Foot Spa", "FOOT SPA.png")
        ]

        self.checkboxes = {}
        for service_name, image_path in services:
            self.create_checkbox(frame_offers_entry, service_name, image_path)

    def create_product_checkboxes(self, parent_frame):
        frame_products_entry = customtkinter.CTkScrollableFrame(master=parent_frame, orientation="horizontal", width=280, height=150, label_text="PRODUCTS:")
        frame_products_entry.pack()

        products = [
            ("Hair Oil blend", "product1.png"),
            ("Shampoo", "product2.png"),
            ("Conditioner", "product3.png"),
            ("Shampoo (Coconut)", "product4.png")
        ]

        self.checkboxes1 = {}
        for product_name, image_path in products:
            self.create_checkbox(frame_products_entry, product_name, image_path)

    def create_checkbox(self, parent_frame, name, image_path):
        image = Image.open(image_path)
        image = image.resize((100, 100), Image.LANCZOS)
        photo = ImageTk.PhotoImage(image)

        var = tk.BooleanVar(value=False)
        self.checkboxes[name] = var

        service_frame = customtkinter.CTkFrame(parent_frame)
        service_frame.pack(side="left", padx=10)

        checkbox = customtkinter.CTkCheckBox(service_frame, variable=var, text="", command=self.on_check)
        checkbox.pack(side="top")

        checkbox_image_label = customtkinter.CTkLabel(service_frame, image=photo, text=name, compound="top")
        checkbox_image_label.photo = photo  # Keep a reference to avoid garbage collection
        checkbox_image_label.pack()

        # Bind the image label to the toggle function
        checkbox_image_label.bind("<Button-1>", lambda event: self.toggle_checkbox(name))

    def toggle_checkbox(self, name):
        current_state = self.checkboxes[name].get()
        self.checkboxes[name].set(not current_state)  # Toggle the state
        print(f"{name} is {'checked' if not current_state else 'unchecked'}")

    def on_check(self):
        for service, var in self.checkboxes.items():
            print(f"{service} is {'checked' if var.get() else 'unchecked'}")

    def submit(self):
        print("Submit button clicked")
        username = self.username_entry.get()
        email = self.email_entry.get()
        selected_date = self.date_entry.get()
        selected_time = self.time_var.get()

        print(f"Username: {username}")
        print(f"Email: {email}")
        print(f"Selected date: {selected_date}")
        print(f"Selected time: {selected_time}")

        for service, var in self.checkboxes.items():
            print(f"{service}: {var.get()}")

        for product, var in self.checkboxes1.items():
            print(f"{product}: {var.get()}")

    def show_about_us(self):
        print("About Us clicked")

    def show_gallery(self):
        print("Gallery clicked")

    def show_offers(self):
        print("Offers clicked")

    def show_homepage(self):
        print("Homepage clicked")



class StaffWindow:
    def __init__(self):
        self.window = tk.Tk()
        self.window.geometry("900x500")
        self.window.title("Staff Management System")

        # Load icons
        self.toggle_icon = tk.PhotoImage(file="menu.png").subsample(20, 20)
        self.toggle_icon_close = tk.PhotoImage(file="menu.png").subsample(20, 20)
        self.receipt_icon = tk.PhotoImage(file="bill.png").subsample(17, 17)
        self.product_icon = tk.PhotoImage(file="bill.png").subsample(17, 17)

        # Menu bar color
        self.menu_bar_colour = "#2b2927"

        # Create frames
        self.page_frame = tk.Frame(self.window)
        self.page_frame.place(relwidth=2, relheight=2, x=50)

        self.menu_bar_frame = tk.Frame(self.window, bg=self.menu_bar_colour)
        self.menu_bar_frame.pack(fill=tk.Y, side=tk.LEFT, padx=0, pady=0)
        self.menu_bar_frame.pack_propagate(flag=False)

        # Create toggle button
        self.toggle_menu_button = tk.Button(self.menu_bar_frame, image=self.toggle_icon, bg=self.menu_bar_colour, bd=0, activebackground=self.menu_bar_colour, command=self.extend_menu_bar)
        self.toggle_menu_button.place(x=10, y=4)

        # Create receipt button
        self.receipt_indicator = tk.Label(self.menu_bar_frame, bg=self.menu_bar_colour)
        self.receipt_indicator.place(x=3, y=130, width=3, height=30)
        receipt_btn = tk.Button(self.menu_bar_frame, image=self.receipt_icon, bg=self.menu_bar_colour, bd=0, activebackground=self.menu_bar_colour, command=lambda: self.switch_indication(self.receipt_indicator))
        receipt_btn.place(x=10, y=130, width=30, height=30)
        receipt_lb = tk.Label(self.menu_bar_frame, text="Receipt", font=('Bold', 15), bg=self.menu_bar_colour, fg="white", anchor=tk.W)
        receipt_lb.place(x=45, y=130, width=150, height=30)
        receipt_lb.bind("<Button-1>", lambda e: self.switch_indication(self.receipt_indicator))

        # Create product button
        self.product_indicator = tk.Label(self.menu_bar_frame, bg=self.menu_bar_colour)
        self.product_indicator.place(x=3, y=170, width=3, height=30)
        product_btn = tk.Button(self.menu_bar_frame, image=self.product_icon, bg=self.menu_bar_colour, bd=0, activebackground=self.menu_bar_colour, command=lambda: self.switch_indication(self.product_indicator))
        product_btn.place(x=10, y=170, width=30, height=30)
        product_lb = tk.Label(self.menu_bar_frame, text="Product", font=('Bold', 15), bg=self.menu_bar_colour, fg="white", anchor=tk.W)
        product_lb.place(x=45, y=170, width=150, height=30)
        product_lb.place(x=45, y=130, width=150, height=30)
        product_lb.bind("<Button-1>", lambda e: self.switch_indication(indicator_lb= self.product_indicator))

        # Set initial width of menu bar
        self.menu_bar_frame.configure(width=45)

        # Start the main loop
        self.window.mainloop()

    def switch_indication(self, indicator_lb):
        self.receipt_indicator.config(bg=self.menu_bar_colour)
        self.product_indicator.config(bg=self.menu_bar_colour)

        indicator_lb.config(bg="white")

        if self.menu_bar_frame.winfo_width() > 45:
            self.collapse_menu()

    def extending_menu_bar(self):
        current_width = self.menu_bar_frame.winfo_width()
        if not current_width > 150:
            current_width += 10
            self.menu_bar_frame.configure(width=current_width)
            self.window.after(ms=8, func=self.extending_menu_bar)

    def folding_menu_bar(self):
        current_width = self.menu_bar_frame.winfo_width()
        if not current_width != 45:
            current_width -= 10
            self.menu_bar_frame.configure(width=current_width)
            self.window.after(ms=8, func=self.folding_menu_bar)

    def extend_menu_bar(self):
        self.extending_menu_bar()
        self.menu_bar_frame.configure(width=150)
        self.toggle_menu_button.configure(image=self.toggle_icon_close, command=self.collapse_menu)

    def collapse_menu(self):
        self.folding_menu_bar()
        self.menu_bar_frame.configure(width=45)
        self.toggle_menu_button.configure(image=self.toggle_icon, command=self.extend_menu_bar)

        self.window.mainloop()



class ReceiptApp:
    def __init__(self, parent):
        self.window = tk.Frame(parent)
        self.window.place(fill=tk.BOTH, expand=True)

        self.items = []
        self.db = Database()  # Initialize the database connection

        self.setup_ui()

    def setup_ui(self):
        # Header
        self.header_frame = tk.Frame(self.window, bg="#212121", pady=10)
        self.header_frame.grid(row=0, column=0, columnspan=2, sticky="ew")
        
        self.salon_name_label = tk.Label(self.header_frame, text="BEOTIQUE SALON", bg="#d2b48c", font=("Arial", 18, "bold"))
        self.salon_name_label.pack()
        
        self.address_label = tk.Label(self.header_frame, text="123 Beauty Street, Glamour City", bg="#d2b48c", font=("Arial", 12))
        self.address_label.pack()
        
        self.contact_label = tk.Label(self.header_frame, text="Phone: (123) 456-7890 | Email: info@beautique.com", bg="#d2b48c", font=("Arial", 12))
        self.contact_label.pack()

        self.date_label = tk.Label(self.header_frame, text=f"Date: {datetime.now().strftime('%Y-%m-%d')}", bg="#d2b48c", font=("Arial", 12))
        self.date_label.pack()

        frame_login = tk.Frame(self.window, width=320, height=360, bg="#2b2927", bd=10, relief=tk.RIDGE)
        frame_login.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        # Product entry
        self.item_label = tk.Label(frame_login, text="Product Name:", bg="#2b2927", fg="#f5f5dc")
        self.item_label.grid(row=0, column=0, padx=10, pady=10)
        self.item_combobox = ttk.Combobox(frame_login, values=["Shampoo", "Conditioner", "Haircut", "Coloring"])
        self.item_combobox.grid(row=0, column=1, padx=10, pady=10)

        # Services Entry
        self.service_label = tk.Label(frame_login, text="Service:", bg="#2b2927", fg="#f5f5dc")
        self.service_label.grid(row=1, column=0, padx=10, pady=10)
        self.service_combobox = ttk.Combobox(frame_login, values=["Wash", "Cut", "Style", "Color"])
        self.service_combobox.grid(row=1, column=1, padx=10, pady=10)

        # Quantity entry
        self.quantity_label = tk.Label(frame_login, text="Quantity:", bg="#2b2927", fg="#f5f5dc")
        self.quantity_label.grid(row=2, column=0, padx=10, pady=10)
        self.quantity_combobox = ttk.Combobox(frame_login, values=[1, 2, 3, 4, 5])
        self.quantity_combobox.grid(row=2, column=1, padx=10, pady=10)

        # Price entry
        self.price_label = tk.Label(frame_login, text="Price:", bg="#2b2927", fg="#f5f5dc")
        self.price_label.grid(row=3, column=0, padx=10, pady=10)
        self.price_combobox = ttk.Combobox(frame_login, values=[10.0, 20.0, 30.0, 40.0, 50.0])
        self.price_combobox.grid(row=3, column=1, padx=10, pady=10)
        
        # Add item button
        self.add_button = tk.Button(frame_login, text="Add Item", command=self.add_item, bg="#8b4513", fg="white")
        self.add_button.grid(row=4, column=0, columnspan=2, padx=10, pady=10)
        
        # Receipt text box
        self.receipt_text = tk.Text(self.window, height=10, width=50)
        self.receipt_text.grid(row=5, column=0, columnspan=2, padx=10, pady=10)
        
        # Generate receipt button
        self.generate_button = tk.Button(self.window, text="Generate Receipt", command=self.generate_receipt, bg="#8b4513", fg="white")
        self.generate_button.grid(row=6, column=0, columnspan=2, padx=10, pady=10)

    def add_item(self):
        item = self.item_combobox.get()
        service = self.service_combobox.get()
        quantity = self.quantity_combobox.get()
        price = self.price_combobox.get()

        if item and service and quantity.isdigit() and price.replace('.', '', 1).isdigit():
            self.items.append({"item": item, "service": service, "quantity": int(quantity), "price": float(price)})

            # Insert into database using the Database class
            self.db.insert_receipt(item, service, quantity, price)
            
            self.item_combobox.set('')
            self.service_combobox.set('')
            self.quantity_combobox.set('')
            self.price_combobox.set('')
        else:
            messagebox.showerror("Input Error", "Please enter valid item, service, quantity, and price.")

    def generate_receipt(self):
        rows = self.db.fetch_receipts()  # Fetch receipts using the Database class

        total_price = 0
        receipt = "****************************************\n"
        receipt += "                E-RECEIPT                \n"
        receipt += "****************************************\n"
        
        for row in rows:
            item, service, quantity, price = row
            total_item_price = quantity * price
            total_price += total_item_price
            receipt += f"{item:10} {service:10} {quantity:3} x {price:5.2f} = {total_item_price:7.2f}\n"
        
        receipt += "****************************************\n"
        receipt += f"TOTAL: {total_price:32.2f}\n"
        receipt += "****************************************\n"

        self.receipt_text.delete(1.0, tk.END)
        self.receipt_text.insert(tk.END, receipt)

    def __del__(self):
        self.db.close()  # Close the database connection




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