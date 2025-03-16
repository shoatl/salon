import customtkinter
import re
from tkinter import messagebox
import tkinter as tk
from database import Database
from employee_management import EmployeeManagementSystem
from staff import StaffWindow
from welcome import WelcomeWindow
from admin import AdminWindow
from PIL import Image, ImageTk
import mysql.connector

# Define theme colors for consistent use across all windows
THEME_BG_COLOR = "#3D2C2E"         # Dark brown
THEME_ACCENT_COLOR = "#6A4C93"     # Violet
THEME_TEXT_COLOR = "#F5E6CC"       # Light cream
THEME_HIGHLIGHT_COLOR = "#9B6A6C"  # Dusty rose
THEME_BUTTON_COLOR = "#6A4C93"     # Violet
THEME_HOVER_COLOR = "#8A6CB3"      # Light violet
THEME_DARK_BG = "#2B2B2B"          # Dark background
THEME_ENTRY_BG = "#404040"         # Entry background


class LoginForm:
    def __init__(self, salonApp):
        self.salonApp = salonApp
        customtkinter.set_appearance_mode("dark")
        customtkinter.set_default_color_theme("blue")

        self.salonApp.geometry("900x600")
        self.salonApp.title("Salonistar - Elegant Salon Management")
        self.login_attempts = 0

        # Try to load background image or use a solid color as fallback
        try:
            self.background_img = ImageTk.PhotoImage(Image.open("Bg.jpg"), Image.LANCZOS)
            bg = customtkinter.CTkLabel(master=self.salonApp, image=self.background_img)
            bg.pack(fill=tk.BOTH, expand=True)
        except:
            # Fallback to solid color if image not found
            bg_frame = customtkinter.CTkFrame(master=self.salonApp, fg_color=THEME_BG_COLOR)
            bg_frame.pack(fill=tk.BOTH, expand=True)

        # Create a header
        header_frame = customtkinter.CTkFrame(master=self.salonApp, fg_color=THEME_ACCENT_COLOR, height=60, corner_radius=0)
        header_frame.place(relx=0, rely=0, relwidth=1)
        
        # Add salon logo text to header
        logo_label = customtkinter.CTkLabel(
            master=header_frame, 
            text="✂ Salonistar", 
            font=('Georgia', 24, "bold"), 
            text_color=THEME_TEXT_COLOR
        )
        logo_label.place(relx=0.02, rely=0.5, anchor=tk.W)

        # Create login frame with decorative border
        frame_login = customtkinter.CTkFrame(
            master=self.salonApp, 
            width=340, 
            height=380, 
            corner_radius=15, 
            fg_color=THEME_DARK_BG, 
            border_color=THEME_ACCENT_COLOR, 
            border_width=2
        )
        frame_login.place(relx=0.5, rely=0.53, anchor=tk.CENTER)

        # Add decorative element
        decorative_line = customtkinter.CTkFrame(
            master=frame_login, 
            width=320, 
            height=3, 
            fg_color=THEME_ACCENT_COLOR
        )
        decorative_line.place(x=10, y=80)

        # Add title to login frame
        title_label = customtkinter.CTkLabel(
            master=frame_login, 
            text="LOG-IN TO YOUR ACCOUNT", 
            font=('Georgia', 20, "bold"), 
            text_color=THEME_TEXT_COLOR
        )
        title_label.place(x=25, y=40)

        # Create username entry
        self.entry1 = customtkinter.CTkEntry(
            master=frame_login, 
            width=260, 
            height=40,
            placeholder_text="Username or Email", 
            placeholder_text_color="gray", 
            text_color=THEME_TEXT_COLOR, 
            fg_color=THEME_ENTRY_BG, 
            border_color=THEME_ACCENT_COLOR, 
            border_width=2
        )
        self.entry1.place(x=40, y=120)

        # Create password entry
        self.entry2 = customtkinter.CTkEntry(
            master=frame_login, 
            width=260, 
            height=40,
            placeholder_text="Password", 
            show="*", 
            placeholder_text_color="gray", 
            text_color=THEME_TEXT_COLOR, 
            fg_color=THEME_ENTRY_BG, 
            border_color=THEME_ACCENT_COLOR, 
            border_width=2
        )
        self.entry2.place(x=40, y=180)

        # Create login button
        self.buttonlogin = customtkinter.CTkButton(
            master=frame_login,
            width=260,
            height=40,
            text='Login',
            font=('Georgia', 14, "bold"),
            text_color=THEME_TEXT_COLOR,
            corner_radius=8,
            fg_color=THEME_ACCENT_COLOR,
            hover_color=THEME_HOVER_COLOR,
            command=self.check_button
        )
        self.buttonlogin.place(x=40, y=260)

        # Create "Forget Password" and "Sign Up" links
        self.l2 = customtkinter.CTkLabel(
            master=frame_login, 
            text="Forget Password", 
            font=('Verdana', 12), 
            text_color=THEME_TEXT_COLOR,
            cursor="hand2"
        )
        self.l2.place(x=190, y=225)
        self.l2.bind("<Button-1>", lambda event: self.open_forgot_password())

        self.l3 = customtkinter.CTkLabel(
            master=frame_login, 
            text="Sign Up", 
            font=('Verdana', 12), 
            cursor="hand2", 
            text_color=THEME_TEXT_COLOR
        )
        self.l3.place(x=40, y=225)
        self.l3.bind("<Button-1>", lambda event: self.open_signup())

        # Add footer
        footer_frame = customtkinter.CTkFrame(master=self.salonApp, fg_color=THEME_ACCENT_COLOR, height=30, corner_radius=0)
        footer_frame.place(relx=0, rely=0.97, relwidth=1)
        
        footer_text = customtkinter.CTkLabel(
            master=footer_frame, 
            text="© 2025 Salonistar. All rights reserved.", 
            font=('Verdana', 10), 
            text_color=THEME_TEXT_COLOR
        )
        footer_text.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    def check_button(self):
        """Validate username and password."""
        username_or_email = self.entry1.get()  
        password = self.entry2.get() 

        if username_or_email == "" or password == "":
            messagebox.showerror("Error", "Please fill in all fields to proceed.", parent=self.salonApp)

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
                messagebox.showerror("Error", f"Invalid credentials. You have {remaining_attempts} attempts left.", parent=self.salonApp)


    def button_function(self, role):
        self.salonApp.destroy()  # Destroy the current window
        if role == "Staff":
            StaffWindow(tk.Tk())
        elif role == "Admin":
            AdminWindow()
        elif role == "Employee":
            new_window = tk.Tk()
            new_window.title("Salon Employee Management")
            EmployeeManagementSystem(new_window)  # Pass the new window as master
        else:
            WelcomeWindow().main()

    def open_signup(self):
        self.salonApp.destroy()
        SignUp()
    
    def open_forgot_password(self):
        self.salonApp.destroy()  # Close the current window
        self.open_password_window()  # Open the password window

    def open_password_window(self):
        password_window = customtkinter.CTk()  # Create a customtkinter window
        PasswordWindow(password_window)  # Pass the customtkinter window to PasswordWindow
        password_window.mainloop() 


class PasswordWindow:
    def __init__(self, parent):
        self.parent = parent
        self.parent.geometry("500x400")
        self.parent.title("Forgot Password")
        self.parent.resizable(False, False)

        # Try loading background image or use solid color
        try:
            self.background_img = Image.open("Bg.jpg").resize((500, 400), Image.LANCZOS)
            self.background_photo = ImageTk.PhotoImage(self.background_img)
            bg = customtkinter.CTkLabel(master=self.parent, image=self.background_photo)
            bg.pack(fill=tk.BOTH, expand=True)
        except:
            # Fallback to solid color
            bg_frame = customtkinter.CTkFrame(master=self.parent, fg_color=THEME_BG_COLOR)
            bg_frame.pack(fill=tk.BOTH, expand=True)

        # Create header
        header_frame = customtkinter.CTkFrame(master=self.parent, fg_color=THEME_ACCENT_COLOR, height=60, corner_radius=0)
        header_frame.place(relx=0, rely=0, relwidth=1)
        
        logo_label = customtkinter.CTkLabel(
            master=header_frame, 
            text="✂ Salonistar", 
            font=('Georgia', 20, "bold"), 
            text_color=THEME_TEXT_COLOR
        )
        logo_label.place(relx=0.02, rely=0.5, anchor=tk.W)

        # Create main frame
        frame_login = customtkinter.CTkFrame(
            master=self.parent, 
            width=360, 
            height=280, 
            corner_radius=15, 
            fg_color=THEME_DARK_BG, 
            border_color=THEME_ACCENT_COLOR, 
            border_width=2
        )
        frame_login.place(relx=0.5, rely=0.55, anchor=tk.CENTER)

        # Add title and decorative line
        title_label = customtkinter.CTkLabel(
            master=frame_login, 
            text="RESET YOUR PASSWORD", 
            font=('Georgia', 18, "bold"), 
            text_color=THEME_TEXT_COLOR
        )
        title_label.place(relx=0.5, rely=0.15, anchor=tk.CENTER)

        decorative_line = customtkinter.CTkFrame(
            master=frame_login, 
            width=320, 
            height=2, 
            fg_color=THEME_ACCENT_COLOR
        )
        decorative_line.place(x=20, y=60)

        # Email entry
        self.email_entry = customtkinter.CTkEntry(
            master=frame_login, 
            width=300, 
            height=40,
            placeholder_text="Email Address", 
            placeholder_text_color="gray", 
            text_color=THEME_TEXT_COLOR, 
            fg_color=THEME_ENTRY_BG, 
            border_color=THEME_ACCENT_COLOR, 
            border_width=2
        )
        self.email_entry.place(relx=0.5, rely=0.4, anchor=tk.CENTER)

        # New password entry
        self.new_password_entry = customtkinter.CTkEntry(
            master=frame_login, 
            width=300, 
            height=40,
            placeholder_text="New Password", 
            placeholder_text_color="gray", 
            text_color=THEME_TEXT_COLOR, 
            fg_color=THEME_ENTRY_BG, 
            border_color=THEME_ACCENT_COLOR, 
            border_width=2, 
            show="*"
        )
        self.new_password_entry.place(relx=0.5, rely=0.6, anchor=tk.CENTER)

        # Submit button
        submit_button = customtkinter.CTkButton(
            master=frame_login,
            width=300,
            height=40,
            text="Reset Password",
            font=('Georgia', 14, "bold"),
            text_color=THEME_TEXT_COLOR,
            fg_color=THEME_ACCENT_COLOR, 
            hover_color=THEME_HOVER_COLOR,
            corner_radius=8,
            command=self.submit_update_password
        )
        submit_button.place(relx=0.5, rely=0.8, anchor=tk.CENTER)

        # Add footer
        footer_frame = customtkinter.CTkFrame(master=self.parent, fg_color=THEME_ACCENT_COLOR, height=30, corner_radius=0)
        footer_frame.place(relx=0, rely=0.95, relwidth=1)
        
        footer_text = customtkinter.CTkLabel(
            master=footer_frame, 
            text="© 2025 Salonistar. All rights reserved.", 
            font=('Verdana', 10), 
            text_color=THEME_TEXT_COLOR
        )
        footer_text.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    def submit_update_password(self):
        email = self.email_entry.get()
        new_password = self.new_password_entry.get()
        
        if not email or not new_password:
            messagebox.showerror("Error", "Email and new password fields cannot be empty.")
            return
        
        if len(new_password) < 8:
            messagebox.showerror("Error", "Password must be at least 8 characters.")
            return
        
        db = Database()
        # Assuming you have an update_password method in your Database class
        if db.is_email_exists(email):  # Check if the email exists in the database
            db.update_password(email, new_password)
            messagebox.showinfo("Success", "Password updated successfully.")
            self.parent.destroy()
            root = customtkinter.CTk()
            # Assuming you have a LoginForm class to redirect to
            LoginForm(root)
            root.mainloop()
        else:
            messagebox.showerror("Error", "Email does not exist in the database.")


class SignUp(customtkinter.CTk):
    def __init__(self):
        super().__init__()
        self.geometry("550x600")  # Increased height for better spacing
        self.title("Salonistar - Sign Up")
        self.resizable(False, False)
        self.db = Database()
        
        # Theme colors (from PasswordWindow)
        self.THEME_BG_COLOR = "#2B2B2B"  
        self.THEME_DARK_BG = "#2B2B2B"   
        self.THEME_ACCENT_COLOR = "#6A4C93"  
        self.THEME_TEXT_COLOR = "white"
        self.THEME_ENTRY_BG = "#404040"
        self.THEME_HOVER_COLOR = "#A17BCA"  
        
        # Try loading background image or use solid color
        try:
            self.background_img = Image.open("Bg.jpg").resize((550, 600), Image.LANCZOS)
            self.background_photo = ImageTk.PhotoImage(self.background_img)
            bg = customtkinter.CTkLabel(master=self, image=self.background_photo)
            bg.pack(fill=tk.BOTH, expand=True)
        except:
            # Fallback to solid color
            bg_frame = customtkinter.CTkFrame(master=self, fg_color=self.THEME_BG_COLOR)
            bg_frame.pack(fill=tk.BOTH, expand=True)

        # Create header
        header_frame = customtkinter.CTkFrame(master=self, fg_color=self.THEME_ACCENT_COLOR, height=70, corner_radius=0)
        header_frame.place(relx=0, rely=0, relwidth=1)
        
        logo_label = customtkinter.CTkLabel(
            master=header_frame, 
            text="✂ Salonistar", 
            font=('Georgia', 24, "bold"), 
            text_color=self.THEME_TEXT_COLOR
        )
        logo_label.place(relx=0.02, rely=0.5, anchor=tk.W)

        # Create main frame with more space
        frame_signup = customtkinter.CTkFrame(
            master=self, 
            width=450, 
            height=420, 
            corner_radius=15, 
            fg_color=self.THEME_DARK_BG, 
            border_color=self.THEME_ACCENT_COLOR, 
            border_width=2
        )
        frame_signup.place(relx=0.5, rely=0.52, anchor=tk.CENTER)

        # Add title with better spacing
        title_label = customtkinter.CTkLabel(
            master=frame_signup, 
            text="CREATE YOUR ACCOUNT", 
            font=('Georgia', 22, "bold"), 
            text_color=self.THEME_TEXT_COLOR
        )
        title_label.place(relx=0.5, rely=0.1, anchor=tk.CENTER)

        # Decorative line
        decorative_line = customtkinter.CTkFrame(
            master=frame_signup, 
            width=400, 
            height=2, 
            fg_color=self.THEME_ACCENT_COLOR
        )
        decorative_line.place(relx=0.5, rely=0.17, anchor=tk.CENTER)

        # Add field labels for better organization
        self.create_labeled_entry(frame_signup, "Email Address:", 0.25, "email")
        self.create_labeled_entry(frame_signup, "Username:", 0.4, "username")
        self.create_labeled_entry(frame_signup, "Password:", 0.55, "password", show="*")
        self.create_labeled_entry(frame_signup, "Confirm Password:", 0.7, "confirm_password", show="*")

        # Sign up button with better positioning
        signup_button = customtkinter.CTkButton(
            master=frame_signup,
            width=380,
            height=45,
            text="SIGN UP",
            font=('Georgia', 16, "bold"),
            text_color=self.THEME_TEXT_COLOR,
            fg_color=self.THEME_ACCENT_COLOR, 
            hover_color=self.THEME_HOVER_COLOR,
            corner_radius=8,
            command=self.submit_signup
        )
        signup_button.place(relx=0.5, rely=0.85, anchor=tk.CENTER)

        # Add "Already have an account?" text and link with better spacing
        account_frame = customtkinter.CTkFrame(
            master=self,
            width=300,
            height=30,
            fg_color="transparent"
        )
        account_frame.place(relx=0.5, rely=0.9, anchor=tk.CENTER)
        
        already_account_label = customtkinter.CTkLabel(
            master=account_frame, 
            text="Already have an account?", 
            font=('Georgia', 14), 
            text_color=self.THEME_TEXT_COLOR
        )
        already_account_label.place(relx=0.3, rely=0.5, anchor=tk.CENTER)
        
        login_button = customtkinter.CTkButton(
            master=account_frame,
            text="Log In",
            font=('Georgia', 14, "bold"),
            text_color=self.THEME_ACCENT_COLOR,
            fg_color="transparent",
            hover_color=self.THEME_BG_COLOR,
            width=20,
            corner_radius=0,
            command=self.go_to_login
        )
        login_button.place(relx=0.7, rely=0.5, anchor=tk.CENTER)

        # Add footer
        footer_frame = customtkinter.CTkFrame(master=self, fg_color=self.THEME_ACCENT_COLOR, height=40, corner_radius=0)
        footer_frame.place(relx=0, rely=0.95, relwidth=1)
        
        footer_text = customtkinter.CTkLabel(
            master=footer_frame, 
            text="© 2025 Salonistar. All rights reserved.", 
            font=('Verdana', 12), 
            text_color=self.THEME_TEXT_COLOR
        )
        footer_text.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        self.mainloop()
    
    def create_labeled_entry(self, master, label_text, y_position, attribute_name, show=None):
        """Create a labeled entry field with proper spacing and alignment"""
        # Label
        label = customtkinter.CTkLabel(
            master=master,
            text=label_text,
            font=('Georgia', 14),
            text_color=self.THEME_TEXT_COLOR,
            anchor="w"
        )
        label.place(relx=0.08, rely=y_position-0.05, anchor=tk.W)
        
        # Entry field
        entry = customtkinter.CTkEntry(
            master=master,
            width=380,
            height=40,
            placeholder_text=f"Enter your {label_text.lower().replace(':', '')}",
            placeholder_text_color="gray",
            text_color=self.THEME_TEXT_COLOR,
            fg_color=self.THEME_ENTRY_BG,
            border_color=self.THEME_ACCENT_COLOR,
            border_width=2,
            show=show
        )
        entry.place(relx=0.5, rely=y_position, anchor=tk.CENTER)
        
        # Store reference to entry
        setattr(self, f"{attribute_name}_entry", entry)
    
    def go_to_login(self):
        self.destroy()
        root = customtkinter.CTk()
        LoginForm(root)
        root.mainloop()
    
    def submit_signup(self):
        email = self.email_entry.get()
        username = self.username_entry.get()
        password = self.password_entry.get()
        confirm_password = self.confirm_password_entry.get()
        
        # Validation with clear error messages
        if email == "" or username == "" or password == "" or confirm_password == "":
            messagebox.showerror("Missing Information", "All fields are required to complete registration.")
            return
            
        if not self.is_valid_email(email):
            messagebox.showerror("Invalid Email", "Please enter a valid email address format.")
            return
        
        if password != confirm_password:
            messagebox.showerror("Password Mismatch", "Your password and confirmation do not match.")
            return
        
        if self.db.is_email_exists(email):
            messagebox.showerror("Email Already Registered", "This email is already registered in our system.")
            return
            
        if len(password) < 8:
            messagebox.showerror("Password Too Short", "Password must be at least 8 characters for security.")
            return
            
        # Insert user in database
        self.db.insert_user(email, username, password)  # Consider using password hashing for security
        
        messagebox.showinfo("Registration Complete", "Your account has been created successfully! Welcome to Salonistar!")
        self.destroy()
        root = customtkinter.CTk()
        LoginForm(root)
        root.mainloop()
    
    def is_valid_email(self, email):
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
