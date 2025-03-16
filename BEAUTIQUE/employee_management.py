import tkinter as tk
from tkinter import messagebox, ttk
import re
import mysql.connector
from tkinter import font

# Database connection
con = mysql.connector.connect(
    host="localhost", user="root", password="1234567890", database="salon_database"
)

# Regular expressions for validation
email_regex = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
phone_pattern = re.compile("(0|91)?[7-9][0-9]{9}")

class EmployeeManagementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Salon Employee Management")
        self.root.geometry("900x700")
        
        # Define theme colors
        self.bg_color = "#3D2C2E"        # Dark brown
        self.accent_color = "#6A4C93"    # Violet
        self.text_color = "#F5E6CC"      # Light cream
        self.highlight_color = "#9B6A6C"  # Dusty rose
        self.button_color = "#6A4C93"    # Violet
        self.hover_color = "#8A6CB3"     # Light violet
        
        self.root.configure(bg=self.bg_color)
        
        # Create custom font
        self.header_font = font.Font(family="Georgia", size=18, weight="bold")
        self.title_font = font.Font(family="Georgia", size=14, weight="bold")
        self.normal_font = font.Font(family="Verdana", size=11)
        self.button_font = font.Font(family="Verdana", size=11, weight="bold")

        # Create a decorative header
        self.create_header()

        # Create a tab control
        self.style = ttk.Style()
        self.configure_styles()
        
        self.tab_control = ttk.Notebook(self.root)
        self.tab_control.pack(expand=1, fill="both", padx=15, pady=15)

        # Create tabs
        self.add_tab = ttk.Frame(self.tab_control)
        self.display_tab = ttk.Frame(self.tab_control)
        self.update_tab = ttk.Frame(self.tab_control)
        self.remove_tab = ttk.Frame(self.tab_control)
        self.search_tab = ttk.Frame(self.tab_control)
        self.schedule_tab = ttk.Frame(self.tab_control)  # New Schedule Tab

        self.tab_control.add(self.add_tab, text="Add Employee")
        self.tab_control.add(self.display_tab, text="Display Employees")
        self.tab_control.add(self.update_tab, text="Update Employee")
        self.tab_control.add(self.remove_tab, text="Remove Employee")
        self.tab_control.add(self.search_tab, text="Search Employee")
        self.tab_control.add(self.schedule_tab, text="Schedule Appointment")  # Add Schedule Tab

        # Initialize tabs
        self.create_add_employee_tab()
        self.create_display_employee_tab()
        self.create_update_employee_tab()
        self.create_remove_employee_tab()
        self.create_search_employee_tab()
        self.create_schedule_tab()  # Initialize Schedule Tab
        
        # Create footer
        self.create_footer()

    def configure_styles(self):
        # Configure styles for the application
        self.style.theme_use('clam')
        
        # Configure notebook style
        self.style.configure("TNotebook", background=self.bg_color, borderwidth=0)
        self.style.configure("TNotebook.Tab", background=self.bg_color, foreground=self.text_color, 
                            padding=[10, 5], font=self.normal_font)
        self.style.map("TNotebook.Tab", background=[("selected", self.accent_color)], 
                    foreground=[("selected", self.text_color)])
                    
        # Configure frame style
        self.style.configure("TFrame", background=self.bg_color)
        
        # Configure label style
        self.style.configure("TLabel", background=self.bg_color, foreground=self.text_color, font=self.normal_font)
        
        # Configure button style
        self.style.configure("TButton", background=self.button_color, foreground=self.text_color, 
                            font=self.button_font, borderwidth=0)
        self.style.map("TButton", background=[("active", self.hover_color)])
        
        # Configure entry style
        self.style.configure("TEntry", foreground=self.bg_color, fieldbackground=self.text_color, 
                            font=self.normal_font, borderwidth=0)
                            
        # Configure treeview style
        self.style.configure("Treeview", 
                            background=self.bg_color, 
                            foreground=self.text_color,
                            fieldbackground=self.bg_color,
                            font=self.normal_font)
        self.style.configure("Treeview.Heading", 
                            background=self.accent_color, 
                            foreground=self.text_color,
                            font=self.normal_font)
        self.style.map("Treeview", background=[("selected", self.highlight_color)], 
                    foreground=[("selected", self.text_color)])

    def create_header(self):
        # Create a decorative header
        header_frame = tk.Frame(self.root, bg=self.accent_color, height=80)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        
        # Create a salon logo (simulated with text)
        tk.Label(header_frame, text="✂ Beautique", font=self.header_font, bg=self.accent_color, 
                fg=self.text_color).pack(side=tk.LEFT, padx=20, pady=20)
        
        # Create a decorative line
        tk.Label(header_frame, text="Employee Management System", font=self.title_font, 
                bg=self.accent_color, fg=self.text_color).pack(side=tk.RIGHT, padx=20, pady=20)

    def create_footer(self):
        # Create a footer
        footer_frame = tk.Frame(self.root, bg=self.accent_color, height=40)
        footer_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=0, pady=0)
        
        # Add footer text
        tk.Label(footer_frame, text="© 2025 Beautique", font=self.normal_font, 
                bg=self.accent_color, fg=self.text_color).pack(pady=10)

    def create_styled_entry_frame(self, parent):
        # Create a frame with a decorative border
        outer_frame = tk.Frame(parent, bg=self.accent_color, padx=2, pady=2)
        inner_frame = tk.Frame(outer_frame, bg=self.bg_color, padx=20, pady=20)
        inner_frame.pack(fill="both", expand=True)
        return outer_frame, inner_frame

    def create_add_employee_tab(self):
        # Add Employee Tab
        outer_frame, entry_frame = self.create_styled_entry_frame(self.add_tab)
        
        # Create title
        tk.Label(entry_frame, text="Add New Employee", font=self.title_font, bg=self.bg_color, 
                fg=self.text_color).grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Create form fields
        labels = ["Employee ID", "Employee Name", "Email Address", "Phone Number", 
                "Home Address", "Position", "Salary"]
        
        self.add_entries = {}
        
        for i, label in enumerate(labels, start=1):
            tk.Label(entry_frame, text=label, font=self.normal_font, bg=self.bg_color, 
                    fg=self.text_color).grid(row=i, column=0, padx=10, pady=8, sticky="w")
            
            # Create entry with custom styling
            entry = tk.Entry(entry_frame, font=self.normal_font, bg=self.text_color, fg=self.bg_color,
                            width=25, bd=0, highlightbackground=self.accent_color, highlightthickness=1)
            entry.grid(row=i, column=1, padx=10, pady=8)
            
            field_name = label.lower().replace(" ", "_")
            self.add_entries[field_name] = entry
        
        # Create a button with hover effect
        btn_frame = tk.Frame(entry_frame, bg=self.bg_color)
        btn_frame.grid(row=len(labels)+1, column=0, columnspan=2, pady=20)
        
        add_btn = tk.Button(btn_frame, text="Add Employee", font=self.button_font, 
                            bg=self.button_color, fg=self.text_color, 
                            command=self.add_employee, width=15, bd=0, padx=10, pady=8)
        add_btn.grid(row=0, column=0, padx=5)
        add_btn.bind("<Enter>", lambda e: e.widget.config(bg=self.hover_color))
        add_btn.bind("<Leave>", lambda e: e.widget.config(bg=self.button_color))
        
        clear_btn = tk.Button(btn_frame, text="Clear Fields", font=self.button_font, 
                            bg=self.highlight_color, fg=self.text_color, 
                            command=self.clear_add_entries, width=15, bd=0, padx=10, pady=8)
        clear_btn.grid(row=0, column=1, padx=5)
        clear_btn.bind("<Enter>", lambda e: e.widget.config(bg="#B17F81"))
        clear_btn.bind("<Leave>", lambda e: e.widget.config(bg=self.highlight_color))
        
        outer_frame.pack(padx=20, pady=20, fill="both", expand=True)

    def create_display_employee_tab(self):
        # Display Employee Tab
        outer_frame, display_frame = self.create_styled_entry_frame(self.display_tab)
        
        # Create title
        tk.Label(display_frame, text="Employee Directory", font=self.title_font, bg=self.bg_color, 
                fg=self.text_color).pack(pady=(0, 20))
        
        # Create treeview with custom styling
        tree_frame = tk.Frame(display_frame, bg=self.bg_color)
        tree_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Create scrollbars
        y_scrollbar = ttk.Scrollbar(tree_frame, orient="vertical")
        y_scrollbar.pack(side=tk.RIGHT, fill="y")
        
        x_scrollbar = ttk.Scrollbar(tree_frame, orient="horizontal")
        x_scrollbar.pack(side=tk.BOTTOM, fill="x")
        
        # Create treeview
        columns = ("ID", "Name", "Email", "Phone", "Address", "Position", "Salary")
        self.display_tree = ttk.Treeview(tree_frame, columns=columns, show="headings",
                                        yscrollcommand=y_scrollbar.set, xscrollcommand=x_scrollbar.set)
        
        # Configure scrollbars
        y_scrollbar.config(command=self.display_tree.yview)
        x_scrollbar.config(command=self.display_tree.xview)
        
        # Configure column headings
        for col in columns:
            self.display_tree.heading(col, text=col)
            self.display_tree.column(col, width=100, anchor="center")
        
        self.display_tree.pack(fill="both", expand=True)
        
        # Create buttons
        btn_frame = tk.Frame(display_frame, bg=self.bg_color)
        btn_frame.pack(pady=15)
        
        load_btn = tk.Button(btn_frame, text="Load Employees", font=self.button_font, 
                            bg=self.button_color, fg=self.text_color, 
                            command=self.load_employees, width=15, bd=0, padx=10, pady=8)
        load_btn.grid(row=0, column=0, padx=5)
        load_btn.bind("<Enter>", lambda e: e.widget.config(bg=self.hover_color))
        load_btn.bind("<Leave>", lambda e: e.widget.config(bg=self.button_color))
        
        clear_btn = tk.Button(btn_frame, text="Clear Display", font=self.button_font, 
                            bg=self.highlight_color, fg=self.text_color, 
                            command=self.clear_display, width=15, bd=0, padx=10, pady=8)
        clear_btn.grid(row=0, column=1, padx=5)
        clear_btn.bind("<Enter>", lambda e: e.widget.config(bg="#B17F81"))
        clear_btn.bind("<Leave>", lambda e: e.widget.config(bg=self.highlight_color))
        
        outer_frame.pack(padx=20, pady=20, fill="both", expand=True)

    def create_update_employee_tab(self):
        # Update Employee Tab
        outer_frame, entry_frame = self.create_styled_entry_frame(self.update_tab)
        
        # Create title
        tk.Label(entry_frame, text="Update Employee Information", font=self.title_font, bg=self.bg_color, 
                fg=self.text_color).grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Create form fields
        labels = ["Employee ID", "New Email Address", "New Phone Number", "New Home Address"]
        
        self.update_entries = {}
        
        for i, label in enumerate(labels, start=1):
            tk.Label(entry_frame, text=label, font=self.normal_font, bg=self.bg_color, 
                    fg=self.text_color).grid(row=i, column=0, padx=10, pady=8, sticky="w")
            
            entry = tk.Entry(entry_frame, font=self.normal_font, bg=self.text_color, fg=self.bg_color,
                            width=25, bd=0, highlightbackground=self.accent_color, highlightthickness=1)
            entry.grid(row=i, column=1, padx=10, pady=8)
            
            field_name = label.lower().replace(" ", "_").replace("new_", "")
            self.update_entries[field_name] = entry
        
        # Create a button with hover effect
        btn_frame = tk.Frame(entry_frame, bg=self.bg_color)
        btn_frame.grid(row=len(labels)+1, column=0, columnspan=2, pady=20)
        
        update_btn = tk.Button(btn_frame, text="Update Employee", font=self.button_font, 
                            bg=self.button_color, fg=self.text_color, 
                            command=self.update_employee, width=15, bd=0, padx=10, pady=8)
        update_btn.pack(padx=5)
        update_btn.bind("<Enter>", lambda e: e.widget.config(bg=self.hover_color))
        update_btn.bind("<Leave>", lambda e: e.widget.config(bg=self.button_color))
        
        outer_frame.pack(padx=20, pady=20, fill="both", expand=True)

    def create_remove_employee_tab(self):
        # Remove Employee Tab
        outer_frame, entry_frame = self.create_styled_entry_frame(self.remove_tab)
        
        # Create title with a warning icon
        title_frame = tk.Frame(entry_frame, bg=self.bg_color)
        title_frame.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        tk.Label(title_frame, text="⚠ ", font=("Arial", 18), bg=self.bg_color, 
                fg="#FF6B6B").pack(side=tk.LEFT)
        tk.Label(title_frame, text="Remove Employee", font=self.title_font, bg=self.bg_color, 
                fg=self.text_color).pack(side=tk.LEFT)
        
        # Create form field
        tk.Label(entry_frame, text="Employee ID", font=self.normal_font, bg=self.bg_color, 
                fg=self.text_color).grid(row=1, column=0, padx=10, pady=8, sticky="w")
        
        self.remove_id_entry = tk.Entry(entry_frame, font=self.normal_font, bg=self.text_color, fg=self.bg_color,
                                        width=25, bd=0, highlightbackground=self.accent_color, highlightthickness=1)
        self.remove_id_entry.grid(row=1, column=1, padx=10, pady=8)
        
        # Create a warning message
        tk.Label(entry_frame, text="Warning: This action cannot be undone.", font=self.normal_font, 
                bg=self.bg_color, fg="#FF6B6B").grid(row=2, column=0, columnspan=2, pady=(15, 0))
        
        # Create a button with hover effect
        btn_frame = tk.Frame(entry_frame, bg=self.bg_color)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=20)
        
        remove_btn = tk.Button(btn_frame, text="Remove Employee", font=self.button_font, 
                            bg="#FF6B6B", fg=self.text_color, 
                            command=self.remove_employee, width=15, bd=0, padx=10, pady=8)
        remove_btn.pack(padx=5)
        remove_btn.bind("<Enter>", lambda e: e.widget.config(bg="#FF8888"))
        remove_btn.bind("<Leave>", lambda e: e.widget.config(bg="#FF6B6B"))
        
        outer_frame.pack(padx=20, pady=20, fill="both", expand=True)

    def create_search_employee_tab(self):
        # Search Employee Tab
        outer_frame, entry_frame = self.create_styled_entry_frame(self.search_tab)
        
        # Create title
        title_frame = tk.Frame(entry_frame, bg=self.bg_color)
        title_frame.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        tk.Label(title_frame, text="🔍 ", font=("Arial", 18), bg=self.bg_color, 
                fg=self.text_color).pack(side=tk.LEFT)
        tk.Label(title_frame, text="Search Employee", font=self.title_font, bg=self.bg_color, 
                fg=self.text_color).pack(side=tk.LEFT)
        
        # Create search options
        self.search_option = tk.StringVar(value="id")
        
        option_frame = tk.Frame(entry_frame, bg=self.bg_color)
        option_frame.grid(row=1, column=0, columnspan=2, pady=(0, 15))
        
        tk.Label(option_frame, text="Search by:", font=self.normal_font, bg=self.bg_color, 
                fg=self.text_color).pack(side=tk.LEFT, padx=5)
        
        options = [("ID", "id"), ("Name", "name"), ("Email", "email")]
        
        for text, value in options:
            rb = tk.Radiobutton(option_frame, text=text, variable=self.search_option, value=value, 
                                font=self.normal_font, bg=self.bg_color, fg=self.text_color, 
                                selectcolor=self.accent_color, activebackground=self.bg_color)
            rb.pack(side=tk.LEFT, padx=10)
        
        # Create search field
        tk.Label(entry_frame, text="Search Term:", font=self.normal_font, bg=self.bg_color, 
                fg=self.text_color).grid(row=2, column=0, padx=10, pady=8, sticky="w")
        
        self.search_entry = tk.Entry(entry_frame, font=self.normal_font, bg=self.text_color, fg=self.bg_color,
                                    width=25, bd=0, highlightbackground=self.accent_color, highlightthickness=1)
        self.search_entry.grid(row=2, column=1, padx=10, pady=8)
        
        # Create a button with hover effect
        btn_frame = tk.Frame(entry_frame, bg=self.bg_color)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=20)
        
        search_btn = tk.Button(btn_frame, text="Search", font=self.button_font, 
                            bg=self.button_color, fg=self.text_color, 
                            command=self.search_employee, width=15, bd=0, padx=10, pady=8)
        search_btn.pack(padx=5)
        search_btn.bind("<Enter>", lambda e: e.widget.config(bg=self.hover_color))
        search_btn.bind("<Leave>", lambda e: e.widget.config(bg=self.button_color))
        
        # Create result frame
        result_frame = tk.Frame(entry_frame, bg=self.bg_color)
        result_frame.grid(row=4, column=0, columnspan=2, pady=(20, 0), sticky="nsew")
        
        self.result_label = tk.Label(result_frame, text="", font=self.normal_font, bg=self.bg_color, 
                                    fg=self.text_color, wraplength=400, justify=tk.LEFT)
        self.result_label.pack(fill="both")
        
        outer_frame.pack(padx=20, pady=20, fill="both", expand=True)

    def create_schedule_tab(self):
        # Schedule Appointment Tab
        outer_frame, entry_frame = self.create_styled_entry_frame(self.schedule_tab)
        
        # Create title
        tk.Label(entry_frame, text="Schedule Appointment", font=self.title_font, bg=self.bg_color, 
                fg=self.text_color).grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Create form fields
        tk.Label(entry_frame, text="Client Name:", font=self.normal_font, bg=self.bg_color, 
                fg=self.text_color).grid(row=1, column=0, padx=10, pady=8, sticky="w")
        
        self.client_name_entry = tk.Entry(entry_frame, font=self.normal_font, bg=self.text_color, fg=self.bg_color,
                                           width=25, bd=0, highlightbackground=self.accent_color, highlightthickness=1)
        self.client_name_entry.grid(row=1, column=1, padx=10, pady=8)
        
        tk.Label(entry_frame, text="Select Time:", font=self.normal_font, bg=self.bg_color, 
                fg=self.text_color).grid(row=2, column=0, padx=10, pady=8, sticky="w")
        
        # Create a combobox for time selection
        self.time_combobox = ttk.Combobox(entry_frame, values=self.generate_time_slots(), 
                                           font=self.normal_font, state="readonly")
        self.time_combobox.grid(row=2, column=1, padx=10, pady=8)
        
        # Create a button with hover effect
        btn_frame = tk.Frame(entry_frame, bg=self.bg_color)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=20)
        
        schedule_btn = tk.Button(btn_frame, text="Schedule Appointment", font=self.button_font, 
                            bg=self.button_color, fg=self.text_color, 
                            command=self.schedule_appointment, width=20, bd=0, padx=10, pady=8)
        schedule_btn.pack(padx=5)
        schedule_btn.bind("<Enter>", lambda e: e.widget.config(bg=self.hover_color))
        schedule_btn.bind("<Leave>", lambda e: e.widget.config(bg=self.button_color))
        
        # Create a frame to display scheduled appointments
        self.appointment_frame = tk.Frame(entry_frame, bg=self.bg_color)
        self.appointment_frame.grid(row=4, column=0, columnspan=2, pady=(20, 0), sticky="nsew")
        
        tk.Label(self.appointment_frame, text="Scheduled Appointments:", font=self.title_font, 
                 bg=self.bg_color, fg=self.text_color).pack(pady=(0, 10))
        
        self.appointment_listbox = tk.Listbox(self.appointment_frame, font=self.normal_font, 
                                               bg=self.text_color, fg=self.bg_color, width=50, height=10)
        self.appointment_listbox.pack(padx=10, pady=10)
        
        outer_frame.pack(padx=20, pady=20, fill="both", expand=True)

    def generate_time_slots(self):
        # Generate time slots for appointments
        time_slots = []
        for hour in range(9, 18):  # From 9 AM to 5 PM
            time_slots.append(f"{hour}:00")
            time_slots.append(f"{hour}:30")
        return time_slots

    def schedule_appointment(self):
        client_name = self.client_name_entry.get()
        selected_time = self.time_combobox.get()
        
        if not client_name or not selected_time:
            self.show_message("Error", "Both fields must be filled out")
            return
        
        appointment = f"{client_name} - {selected_time}"
        self.appointment_listbox.insert(tk.END, appointment)
        
        # Clear the fields after scheduling
        self.client_name_entry.delete(0, tk.END)
        self.time_combobox.set('')

    def add_employee(self):
        try:
            emp_id = self.add_entries["employee_id"].get()
            name = self.add_entries["employee_name"].get()
            email = self.add_entries["email_address"].get()
            phone = self.add_entries["phone_number"].get()
            address = self.add_entries["home_address"].get()
            position = self.add_entries["position"].get()
            salary = self.add_entries["salary"].get()

            if not emp_id or not name or not email or not phone or not address or not position or not salary:
                self.show_message("Error", "All fields must be filled out")
                return
            if not re.fullmatch(email_regex, email):
                self.show_message("Error", "Invalid Email Format")
                return
            if not phone_pattern.match(phone):
                self.show_message("Error", "Invalid Phone Number Format")
                return
            if not salary.isdigit():
                self.show_message("Error", "Salary must be a number")
                return

            data = (emp_id, name, email, phone, address, position, salary)
            sql = 'INSERT INTO empdata VALUES (%s, %s, %s, %s, %s, %s, %s)'
            cursor = con.cursor()
            cursor.execute(sql, data)
            con.commit()
            self.show_message("Success", "Employee Added Successfully")

            # Clear the entries
            self.clear_add_entries()
        except mysql.connector.Error as err:
            self.show_message("Database Error", f"Error: {err}")

    def clear_add_entries(self):
        for entry in self.add_entries.values():
            entry.delete(0, tk.END)

    def load_employees(self):
        try:
            self.clear_display()
            sql = 'SELECT * FROM empdata'
            cursor = con.cursor()
            cursor.execute(sql)
            rows = cursor.fetchall()
            
            if not rows:
                self.show_message("Info", "No employees found in database")
                return
                
            for row in rows:
                self.display_tree.insert("", "end", values=row)
        except mysql.connector.Error as err:
            self.show_message("Database Error", f"Error: {err}")

    def clear_display(self):
        for item in self.display_tree.get_children():
            self.display_tree.delete(item)

    def update_employee(self):
        try:
            emp_id = self.update_entries["employee_id"].get()
            email = self.update_entries["email_address"].get()
            phone = self.update_entries["phone_number"].get()
            address = self.update_entries["home_address"].get()

            if not emp_id:
                self.show_message("Error", "Employee ID is required")
                return
            if not self.check_employee_exists(emp_id):
                self.show_message("Error", "Employee ID does not exist")
                return
            
            # Validation only if fields are not empty
            if email and not re.fullmatch(email_regex, email):
                self.show_message("Error", "Invalid Email Format")
                return
            if phone and not phone_pattern.match(phone):
                self.show_message("Error", "Invalid Phone Number Format")
                return
            
            # Build dynamic SQL query based on which fields are filled
            sql_parts = []
            data = []
            
            if email:
                sql_parts.append("Email_Id = %s")
                data.append(email)
            if phone:
                sql_parts.append("Phone_no = %s")
                data.append(phone)
            if address:
                sql_parts.append("Address = %s")
                data.append(address)
                
            if not sql_parts:
                self.show_message("Error", "At least one field must be filled out")
                return
                
            sql = f"UPDATE empdata SET {', '.join(sql_parts)} WHERE Id = %s"
            data.append(emp_id)
            
            cursor = con.cursor()
            cursor.execute(sql, tuple(data))
            con.commit()
            
            if cursor.rowcount > 0:
                self.show_message("Success", "Employee Updated Successfully")
            else:
                self.show_message("Info", "No changes were made")

            # Clear the entries
            for entry in self.update_entries.values():
                entry.delete(0, tk.END)
        except mysql.connector.Error as err:
            self.show_message("Database Error", f"Error: {err}")

    def remove_employee(self):
        try:
            emp_id = self.remove_id_entry.get()
            if not emp_id:
                self.show_message("Error", "Employee ID is required")
                return
            if not self.check_employee_exists(emp_id):
                self.show_message("Error", "Employee ID does not exist")
                return

            confirm = messagebox.askyesno("Confirm Removal", 
                                        f"Are you sure you want to remove employee with ID: {emp_id}?\n\nThis action cannot be undone.")
            if confirm:
                sql = 'DELETE FROM empdata WHERE Id = %s'
                data = (emp_id,)
                cursor = con.cursor()
                cursor.execute(sql, data)
                con.commit()
                self.show_message("Success", "Employee Removed Successfully")

                # Clear the entry
                self.remove_id_entry.delete(0, tk.END)
        except mysql.connector.Error as err:
            self.show_message("Database Error", f"Error: {err}")

    def search_employee(self):
        try:
            search_term = self.search_entry.get()
            search_type = self.search_option.get()
            
            if not search_term:
                self.show_message("Error", "Search term is required")
                return
                
            if search_type == "id":
                sql = 'SELECT * FROM empdata WHERE Id = %s'
            elif search_type == "name":
                sql = 'SELECT * FROM empdata WHERE Name LIKE %s'
                search_term = f"%{search_term}%"
            elif search_type == "email":
                sql = 'SELECT * FROM empdata WHERE Email_Id LIKE %s'
                search_term = f"%{search_term}%"
                
            data = (search_term,)
            cursor = con.cursor()
            cursor.execute(sql, data)
            rows = cursor.fetchall()
            
            if not rows:
                self.result_label.config(text="No matching employees found")
                return
                
            if len(rows) == 1:
                row = rows[0]
                result_text = f"ID: {row[0]}\nName: {row[1]}\nEmail: {row[2]}\n"
                result_text += f"Phone: {row[3]}\nAddress: {row[4]}\nPosition: {row[5]}\nSalary: {row[6]}"
                self.result_label.config(text=result_text)
            else:
                result_text = f"Found {len(rows)} matching employees:\n\n"
                for row in rows:
                    result_text += f"ID: {row[0]}, Name: {row[1]}\n"
                self.result_label.config(text=result_text)
        except mysql.connector.Error as err:
            self.show_message("Database Error", f"Error: {err}")

    def check_employee_exists(self, emp_id):
        try:
            sql = 'SELECT * FROM empdata WHERE Id = %s'
            data = (emp_id,)
            cursor = con.cursor()
            cursor.execute(sql, data)
            return cursor.fetchone() is not None
        except mysql.connector.Error:
            return False

    def show_message(self, title, message):
        # Create a custom stylized message box
        if title == "Error":
            bg_color = "#FF6B6B"
            icon = "⚠"
        elif title == "Success":
            bg_color = "#77DD77"
            icon = "✓"
        else:
            bg_color = self.accent_color
            icon = "ℹ"
            
        messagebox.showinfo(title, f"{icon} {message}")

if __name__ == "__main__":
    root = tk.Tk()
    app = EmployeeManagementSystem(root)
    root.mainloop()