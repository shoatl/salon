import decimal
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import datetime
from tkinter import font
from tkcalendar import DateEntry  # You might need to install this with: pip install tkcalendar
import mysql.connector
import pyautogui
from datetime import datetime, timedelta
import mysql.connector
import decimal
from tkinter import messagebox
from database import Database1 # Assuming you have a database.py file for database operations


    

# Main application window
class StaffWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Salon Staff Window")
        self.root.geometry("1300x750")
        self.root.configure(bg="#121212")  # Deeper dark background
        
        # Initialize database
        self.db = Database1()
        self.payment_method_var = tk.StringVar(value="Cash")
        
        # Available time slots
        self.time_slots = [
            "9:00 AM", "10:00 AM", "11:00 AM", "12:00 PM",
            "1:00 PM", "2:00 PM", "3:00 PM", "4:00 PM", "5:00 PM"
        ]
        
        # Available services with prices
        self.services = {
            "Haircut": 30.00,
            "Hair Coloring": 60.00,
            "Hair Styling": 40.00,
            "Manicure": 25.00,
            "Pedicure": 30.00,
            "Facial": 45.00,
            "Massage": 50.00
        }
        
        # Custom colors
        self.colors = {
            "background": "#121212",
            "primary": "#BB86FC",  # Vibrant purple
            "secondary": "#03DAC6",  # Teal accent
            "text_primary": "#FFFFFF",
            "text_secondary": "#03DAC6"
        }
        
        # Create header
        self.create_header()
        
        # Create navigation bar
        self.create_navigation()
        
        # Create main content frame
        self.content_frame = tk.Frame(self.root, bg=self.colors["background"])
        self.content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Start with inquiry list section
        self.show_inquiry_list()
    
    def create_header(self):
        header_frame = tk.Frame(self.root, bg=self.colors["primary"], height=70)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        header_label = tk.Label(
            header_frame, 
            text="Salon Staff Management", 
            font=("Montserrat", 20, "bold"), 
            bg=self.colors["primary"], 
            fg=self.colors["text_primary"]
        )
        header_label.pack(expand=True)
    
    def create_navigation(self):
        nav_frame = tk.Frame(self.root, bg=self.colors["background"])
        nav_frame.pack(fill=tk.X, pady=10)
        
        button_style = {
            "bg": self.colors["primary"], 
            "fg": self.colors["text_primary"], 
            "font": ("Montserrat", 10, "bold"), 
            "width": 15, 
            "height": 2,
            "relief": tk.FLAT,
            "borderwidth": 0,
            "activebackground": self.colors["secondary"],
            "activeforeground": self.colors["background"]
        }
        
        nav_buttons = [
            ("Inquiry List", self.show_inquiry_list),
            ("Walk-In", self.show_walkin),
            ("Appointment List", self.show_appointment_list),
            ("Payment", self.show_payment),
            ("Stylist Availability", self.show_stylist_availability),
            ("Logout", self.logout)
        ]
        
        for text, command in nav_buttons:
            btn = tk.Button(
                nav_frame, 
                text=text, 
                command=command, 
                **button_style
            )
            btn.pack(side=tk.LEFT, padx=5)
            
            # Add hover effect
            btn.bind("<Enter>", lambda e, b=btn: b.configure(bg=self.colors["secondary"]))
            btn.bind("<Leave>", lambda e, b=btn: b.configure(bg=self.colors["primary"]))
    
    def clear_content(self):
        # Clear existing content
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    def show_inquiry_list(self):
        self.clear_content()
        
        # Updated color palette
        self.colors = {
            "background": "#241C1C",  # Dark, rich background
            "primary": "#8E5E8F",     # Rich purple primary color
            "secondary": "#3F2E40",   # Dark purple accent
            "text_primary": "#E0E0E0",  # Light text for readability
            "text_secondary": "#D4AF37"  # Golden accent for titles
        }
        
        # Title with enhanced styling
        title_label = tk.Label(
            self.content_frame, 
            text="Inquiry Management", 
            font=("Montserrat", 22, "bold"), 
            bg=self.colors["background"], 
            fg=self.colors["text_secondary"],
            padx=20,
            pady=10
        )
        title_label.pack(anchor="w")
        
        # Decorative separator
        separator = tk.Frame(
            self.content_frame, 
            height=2, 
            bg=self.colors["primary"]
        )
        separator.pack(fill=tk.X, pady=(0, 15))
        
        # Filter and search frame with improved layout
        filter_frame = tk.Frame(
            self.content_frame, 
            bg=self.colors["background"],
            bd=1,
            relief=tk.RAISED
        )
        filter_frame.pack(fill=tk.X, pady=10, padx=20)
        filter_frame.configure(
            highlightbackground=self.colors["primary"], 
            highlightcolor=self.colors["primary"], 
            highlightthickness=1
        )
        
        # Date filter with enhanced styling
        date_label = tk.Label(
            filter_frame, 
            text="Date Filter:", 
            bg=self.colors["background"], 
            fg=self.colors["text_primary"],
            font=("Montserrat", 10, "bold")
        )
        date_label.pack(side=tk.LEFT, padx=10)
        
        self.date_filter = DateEntry(
            filter_frame, 
            width=12, 
            background=self.colors["primary"], 
            foreground=self.colors["text_primary"], 
            borderwidth=0, 
            date_pattern="yyyy-mm-dd",
            font=("Montserrat", 10)
        )
        self.date_filter.pack(side=tk.LEFT, padx=5)
        
        filter_btn = tk.Button(
            filter_frame, 
            text="Filter", 
            bg=self.colors["primary"], 
            fg=self.colors["text_primary"], 
            command=self.filter_inquiries,
            font=("Montserrat", 10, "bold"),
            relief=tk.FLAT,
            activebackground=self.colors["secondary"],
            activeforeground=self.colors["text_primary"]
        )
        filter_btn.pack(side=tk.LEFT, padx=5)
        
        # Search with enhanced styling
        search_label = tk.Label(
            filter_frame, 
            text="Search:", 
            bg=self.colors["background"], 
            fg=self.colors["text_primary"],
            font=("Montserrat", 10, "bold")
        )
        search_label.pack(side=tk.LEFT, padx=20)
        
        self.search_entry = tk.Entry(
            filter_frame, 
            width=20, 
            bg="#1A1A1A", 
            fg=self.colors["text_primary"], 
            insertbackground=self.colors["primary"],
            font=("Montserrat", 10),
            relief=tk.FLAT,
            highlightcolor=self.colors["primary"],
            highlightbackground=self.colors["background"],
            highlightthickness=1
        )
        self.search_entry.pack(side=tk.LEFT, padx=5)
        
        search_btn = tk.Button(
            filter_frame, 
            text="Search", 
            bg=self.colors["primary"], 
            fg=self.colors["text_primary"], 
            command=self.search_inquiries,
            font=("Montserrat", 10, "bold"),
            relief=tk.FLAT,
            activebackground=self.colors["secondary"],
            activeforeground=self.colors["text_primary"]
        )
        search_btn.pack(side=tk.LEFT, padx=5)
        
        # Treeview frame
        treeview_frame = tk.Frame(
            self.content_frame, 
            bg=self.colors["background"],
            bd=1,
            relief=tk.RAISED
        )
        treeview_frame.pack(fill=tk.BOTH, expand=True, pady=(10), padx=20)
        
        # Custom scrollbar
        scrollbar = ttk.Scrollbar(
            treeview_frame, 
            style="Custom.Vertical.TScrollbar"
        )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Configure custom style for treeview
        style = ttk.Style()
        style.theme_use("default")
        
        # Custom Scrollbar Style
        style.configure("Custom.Vertical.TScrollbar", 
                        background=self.colors["primary"], 
                        arrowcolor=self.colors["text_primary"])
        
        # Treeview Style
        style.configure("Custom.Treeview", 
                        background=self.colors["background"], 
                        foreground=self.colors["text_primary"], 
                        fieldbackground=self.colors["background"],
                        font=("Montserrat", 10))
        style.configure("Custom.Treeview.Heading", 
                        background=self.colors["primary"], 
                        foreground=self.colors["text_primary"], 
                        font=("Montserrat", 10, "bold"))
        
        style.map("Custom.Treeview", 
                background=[('selected', self.colors["secondary"])],
                foreground=[('selected', self.colors["text_primary"])])
        
        # Create treeview with custom style
        columns = ("id", "username", "email", "date", "time", "actions")
        self.inquiry_tree = ttk.Treeview(
            treeview_frame, 
            columns=columns, 
            show="headings", 
            yscrollcommand=scrollbar.set,
            style="Custom.Treeview"
        )
        scrollbar.config(command=self.inquiry_tree.yview)
        
        # Configure columns
        for col in columns:
            display_col = col.replace("_", " ").title()
            self.inquiry_tree.heading(col, text=display_col, anchor=tk.CENTER)
            width = 200 if col in ["email"] else 100
            self.inquiry_tree.column(col, width=width, anchor=tk.CENTER)
        
        self.inquiry_tree.pack(fill=tk.BOTH, expand=True)
        
        # Populate treeview
        self.populate_inquiry_tree()
    
    def filter_inquiries(self):
        try:
            # Get the selected date and format it
            date = self.date_filter.get_date().strftime("%Y-%m-%d")
            
            # Retrieve inquiries for the selected date
            inquiries = self.db.get_inquiries(date)
            
            # Populate the treeview with filtered inquiries
            self.populate_inquiry_tree(inquiries)
        except Exception as e:
            # Show error message if filtering fails
            messagebox.showerror("Filter Error", f"Could not filter inquiries: {str(e)}")

    def search_inquiries(self):
        """
        Search inquiries based on the search term entered in the search entry
        """
        try:
            # Get the search term from the entry widget
            search_term = self.search_entry.get().strip()
            
            # If search term is empty, reset to show all inquiries
            if not search_term:
                self.populate_inquiry_tree()
                return
            
            # Call database method to search inquiries
            # Assuming the database method can search across multiple fields
            inquiries = self.db.search_inquiries(search_term)
            
            # Populate the treeview with search results
            self.populate_inquiry_tree(inquiries)
        
        except Exception as e:
            # Show error message if search fails
            messagebox.showerror("Search Error", f"Could not search inquiries: {str(e)}")

    def populate_inquiry_tree(self, inquiries=None):
        """
        Populate the inquiry treeview with inquiry data
        
        :param inquiries: Optional list of inquiries to display. 
                        If None, retrieves all inquiries from database
        """
        # Clear existing items in the treeview
        for item in self.inquiry_tree.get_children():
            self.inquiry_tree.delete(item)
        
        # If no inquiries provided, fetch from database
        if inquiries is None:
            try:
                inquiries = self.db.get_inquiries()
            except Exception as e:
                messagebox.showerror("Fetch Error", f"Could not retrieve inquiries: {str(e)}")
                return
        
        # Add inquiries to treeview
        for inquiry in inquiries:
            # Ensure inquiry is a dictionary or has appropriate access method
            try:
                item_id = self.inquiry_tree.insert("", tk.END, values=(
                    inquiry.get("id", "N/A"),
                    inquiry.get("username", "N/A"),
                    inquiry.get("email", "N/A"),
                    inquiry.get("date", "N/A"),
                    inquiry.get("time", "N/A"),
                    "Approve | Remove"  # Actions column
                ))
            except Exception as e:
                print(f"Error inserting inquiry: {e}")
        
        # Bind double-click event to open approval window
        self.inquiry_tree.bind("<Double-1>", self.on_tree_double_click)
        
        # Bind right-click event for context menu
        self.inquiry_tree.bind("<Button-3>", self.on_tree_right_click)

    def on_tree_double_click(self, event):
        """
        Handle double-click event on treeview
        """
        # Get the selected item
        selected_item = self.inquiry_tree.selection()
        if not selected_item:
            return
        
        # Get the inquiry ID from the selected row
        values = self.inquiry_tree.item(selected_item[0])['values']
        if values:
            booking_id = values[0]  # Assuming ID is the first column
            self.open_approval_window(booking_id)

    def on_tree_right_click(self, event):
        """
        Handle right-click event to show context menu
        """
        # Get the row under the mouse
        item = self.inquiry_tree.identify_row(event.y)
        if not item:
            return
        
        # Select the row
        self.inquiry_tree.selection_set(item)
        
        # Get the values of the selected row
        values = self.inquiry_tree.item(item)['values']
        if not values:
            return
        
        booking_id = values[0]  # Assuming ID is the first column
        
        # Create context menu
        context_menu = tk.Menu(self.root, tearoff=0)
        context_menu.add_command(
            label="Approve", 
            command=lambda: self.open_approval_window(booking_id)
        )
        context_menu.add_command(
            label="Remove", 
            command=lambda: self.remove_inquiry(booking_id)
        )
        
        # Display the context menu
        context_menu.post(event.x_root, event.y_root)
    
    def open_approval_window(self, booking_id):
        # Get booking details
        booking = self.db.get_booking_by_id(booking_id)
        if not booking:
            messagebox.showerror("Error", "Booking not found")
            return
        
        # Create approval window
        approval_window = tk.Toplevel(self.root)
        approval_window.title("Approve Inquiry")
        approval_window.geometry("500x600")
        approval_window.configure(bg="#2E2E2E")
        
        # Title
        title_label = tk.Label(
            approval_window, 
            text="Approve Inquiry", 
            font=("Arial", 16, "bold"), 
            bg="#2E2E2E", 
            fg="white"
        )
        title_label.pack(pady=10)
        
        # Form frame
        form_frame = tk.Frame(approval_window, bg="#2E2E2E")
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Client name
        name_label = tk.Label(
            form_frame, 
            text="Client Name:", 
            bg="#2E2E2E", 
            fg="white", 
            anchor="w"
        )
        name_label.pack(fill=tk.X, pady=(10, 2))
        
        name_entry = tk.Entry(form_frame, width=40)
        name_entry.pack(fill=tk.X, pady=(0, 10))
        name_entry.insert(0, booking["username"])
        
        # Services
        services_label = tk.Label(
            form_frame, 
            text="Select Services:", 
            bg="#2E2E2E", 
            fg="white", 
            anchor="w"
        )
        services_label.pack(fill=tk.X, pady=(10, 2))
        
        services_frame = tk.Frame(form_frame, bg="#2E2E2E")
        services_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Create checkbuttons for services with prices
        service_vars = {}
        row = 0
        col = 0
        for service, price in self.services.items():
            var = tk.BooleanVar()
            service_vars[service] = var
            
            service_check = tk.Checkbutton(
                services_frame, 
                text=f"{service} (${price:.2f})", 
                variable=var, 
                bg="#2E2E2E", 
                fg="white", 
                selectcolor="black", 
                activebackground="#2E2E2E", 
                activeforeground="white"
            )
            service_check.grid(row=row, column=col, sticky="w", padx=5, pady=2)
            
            col += 1
            if col > 1:
                col = 0
                row += 1
        
        # Stylist selection
        stylist_label = tk.Label(
            form_frame, 
            text="Select Stylist:", 
            bg="#2E2E2E", 
            fg="white", 
            anchor="w"
        )
        stylist_label.pack(fill=tk.X, pady=(10, 2))
        
        stylists = [stylist["name"] for stylist in self.db.get_stylists()]
        stylist_var = tk.StringVar()
        stylist_dropdown = ttk.Combobox(
            form_frame, 
            textvariable=stylist_var, 
            values=stylists, 
            state="readonly"
        )
        stylist_dropdown.pack(fill=tk.X, pady=(0, 10))
        if stylists:
            stylist_dropdown.current(0)
        
        # Time slot selection
        time_label = tk.Label(
            form_frame, 
            text="Select Time Slot:", 
            bg="#2E2E2E", 
            fg="white", 
            anchor="w"
        )
        time_label.pack(fill=tk.X, pady=(10, 2))
        
        time_var = tk.StringVar()
        time_var.set(booking["time"])  # Set to the requested time
        time_dropdown = ttk.Combobox(
            form_frame, 
            textvariable=time_var, 
            values=self.time_slots, 
            state="readonly"
        )
        time_dropdown.pack(fill=tk.X, pady=(0, 10))
        
        # Update time slots when stylist is selected
        def update_time_slots(*args):
            if stylist_var.get():
                date = booking["date"].strftime('%Y-%m-%d') if isinstance(booking["date"], datetime.date) else booking["date"]
                booked_slots = self.db.get_booked_slots(stylist_var.get(), date)
                available_slots = [slot for slot in self.time_slots if slot not in booked_slots]
                time_dropdown['values'] = available_slots
                if available_slots and time_var.get() not in available_slots:
                    time_var.set(available_slots[0])
        
        stylist_var.trace("w", update_time_slots)
        
        # Specifications
        specs_label = tk.Label(
            form_frame, 
            text="Specifications:", 
            bg="#2E2E2E", 
            fg="white", 
            anchor="w"
        )
        specs_label.pack(fill=tk.X, pady=(10, 2))
        
        specs_text = scrolledtext.ScrolledText(form_frame, height=5)
        specs_text.pack(fill=tk.X, pady=(0, 10))
        
        # Submit button
        submit_btn = tk.Button(
            form_frame, 
            text="Create Appointment", 
            bg="#6A4C93", 
            fg="white", 
            font=("Arial", 12), 
            height=2, 
            command=lambda: self.approve_inquiry(
                booking_id, 
                name_entry.get(), 
                service_vars, 
                stylist_var.get(), 
                booking["date"], 
                time_var.get(), 
                specs_text.get("1.0", tk.END), 
                approval_window
            )
        )
        submit_btn.pack(fill=tk.X, pady=10)



    def approve_inquiry(self, booking_id, client_name, service_vars, stylist, date, time, specifications, window):
        # Validate inputs
        if not client_name or not stylist or not time:
            messagebox.showerror("Error", "Please fill in all required fields")
            return
        
        # Get selected services
        selected_services = []
        total_price = 0
        for service, var in service_vars.items():
            if var.get():
                selected_services.append(service)
                total_price += self.services[service]
        
        if not selected_services:
            messagebox.showerror("Error", "Please select at least one service")
            return
        
        # Format date properly
        if hasattr(date, 'strftime'):  # More robust type checking
            date = date.strftime('%Y-%m-%d')
        elif isinstance(date, str):
            # Optional: validate date string format if needed
            pass
        else:
            messagebox.showerror("Error", "Invalid date format")
            return
        
        # Create appointment
        services_str = ", ".join(selected_services)
        self.db.add_appointment(client_name, services_str, stylist, date, time, specifications, total_price)
        
        # Approve inquiry in database
        self.db.approve_inquiry(booking_id)
        
        # Show success message
        messagebox.showinfo("Success", "Appointment created successfully")
        
        # Close the window
        window.destroy()
        
        # Refresh inquiry list
        self.populate_inquiry_tree()

    def remove_inquiry(self, booking_id):
        # Ask for confirmation
        if messagebox.askyesno("Confirm", "Are you sure you want to remove this inquiry?"):
            self.db.remove_inquiry(booking_id)
            self.populate_inquiry_tree()

            
    def show_walkin(self):
        # Updated color palette
        colors = {
            "background": "#241C1C",  # Dark base background
            "primary": "#8E5E8F",     # Rich purple
            "dark_accent": "#3F2E40", # Dark purple for hover/depth
            "text_primary": "#FFFFFF",
            "text_secondary": "#E0E0E0"
        }
        
        self.clear_content()
        
        # Main container with reduced padding
        main_container = tk.Frame(
            self.content_frame, 
            bg=colors["background"], 
            borderwidth=2, 
            relief=tk.RAISED
        )
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Title with reduced height
        title_frame = tk.Frame(
            main_container, 
            bg=colors["primary"],
            borderwidth=0,
            highlightthickness=0
        )
        title_frame.pack(fill=tk.X, pady=(0, 10))
        
        title_label = tk.Label(
            title_frame, 
            text="Walk-In Registration", 
            font=("Segoe UI", 16, "bold"), 
            bg=colors["primary"], 
            fg=colors["text_primary"],
            padx=15,
            pady=5
        )
        title_label.pack(anchor="w")
        
        # Form frame with reduced padding
        form_frame = tk.Frame(main_container, bg=colors["background"])
        form_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=5)
        
        # Custom style for entry and combobox
        style = ttk.Style()
        style.theme_use('default')
        
        # Enhanced entry widget style
        style.configure("Custom.TEntry", 
            background=colors["primary"],
            foreground=colors["text_primary"],
            fieldbackground=colors["dark_accent"],
            borderwidth=0,
            relief=tk.FLAT
        )
        
        # Enhanced combobox style
        style.configure("Custom.TCombobox", 
            background=colors["primary"],
            foreground=colors["text_primary"],
            fieldbackground=colors["dark_accent"],
            borderwidth=0,
            arrowcolor=colors["text_primary"]
        )
        
        # Function to create styled labels with smaller font
        def create_styled_label(parent, text):
            return tk.Label(
                parent, 
                text=text, 
                bg=colors["background"], 
                fg=colors["text_primary"], 
                font=("Segoe UI", 10, "bold"),
                anchor="w"
            )
        
        # Client Name Entry with reduced height
        name_label = create_styled_label(form_frame, "Client Name")
        name_label.pack(fill=tk.X, pady=(5, 1))
        
        name_entry = ttk.Entry(
            form_frame, 
            width=40, 
            font=("Segoe UI", 9),
            style="Custom.TEntry"
        )
        name_entry.pack(fill=tk.X, pady=(0, 5))
        
        # Services Checkboxes with compact layout
        services_label = create_styled_label(form_frame, "Select Services")
        services_label.pack(fill=tk.X, pady=(5, 2))
        
        services_frame = tk.Frame(form_frame, bg=colors["background"])
        services_frame.pack(fill=tk.X, pady=(0, 5))
        
        service_vars = {}
        row = 0
        col = 0
        for service, price in self.services.items():
            var = tk.BooleanVar()
            service_vars[service] = var
            
            service_check = tk.Checkbutton(
                services_frame, 
                text=f"{service} (${price:.2f})", 
                variable=var, 
                bg=colors["background"], 
                fg=colors["text_primary"], 
                selectcolor=colors["primary"], 
                font=("Segoe UI", 8),
                activebackground=colors["background"], 
                activeforeground=colors["text_secondary"]
            )
            service_check.grid(row=row, column=col, sticky="w", padx=5, pady=1)
            
            col += 1
            if col > 2:
                col = 0
                row += 1
        
        # Date Picker with reduced size
        date_label = create_styled_label(form_frame, "Select Date")
        date_label.pack(fill=tk.X, pady=(5, 1))
        
        date_picker = DateEntry(
            form_frame, 
            width=15, 
            background=colors["primary"], 
            foreground=colors["text_primary"], 
            borderwidth=0, 
            font=("Segoe UI", 9),
            date_pattern="yyyy-mm-dd"
        )
        date_picker.pack(fill=tk.X, pady=(0, 5))
        
        # Stylist Dropdown with reduced height
        stylist_label = create_styled_label(form_frame, "Select Stylist")
        stylist_label.pack(fill=tk.X, pady=(5, 1))
        
        stylists = [stylist["name"] for stylist in self.db.get_stylists()]
        stylist_var = tk.StringVar()
        
        stylist_dropdown = ttk.Combobox(
            form_frame, 
            textvariable=stylist_var, 
            values=stylists, 
            state="readonly",
            font=("Segoe UI", 9),
            style="Custom.TCombobox"
        )
        stylist_dropdown.pack(fill=tk.X, pady=(0, 5))
        if stylists:
            stylist_dropdown.current(0)
        
        # Time Slot Dropdown with reduced height
        time_label = create_styled_label(form_frame, "Select Time Slot")
        time_label.pack(fill=tk.X, pady=(5, 1))
        
        time_var = tk.StringVar()
        time_dropdown = ttk.Combobox(
            form_frame, 
            textvariable=time_var, 
            values=self.time_slots, 
            state="readonly",
            font=("Segoe UI", 9),
            style="Custom.TCombobox"
        )
        time_dropdown.pack(fill=tk.X, pady=(0, 5))
        if self.time_slots:
            time_dropdown.current(0)
        
        # Update time slots when stylist or date changes (unchanged logic)
        def update_time_slots(*args):
            if stylist_var.get():
                selected_date = date_picker.get_date().strftime('%Y-%m-%d')
                booked_slots = self.db.get_booked_slots(stylist_var.get(), selected_date)
                available_slots = [slot for slot in self.time_slots if slot not in booked_slots]
                time_dropdown['values'] = available_slots
                if available_slots:
                    time_var.set(available_slots[0])  # Set to the first available slot
                else:
                    time_var.set("")  # Clear the selection if no slots are available
                    messagebox.showwarning(
                        "No Available Slots", 
                        "No available time slots for selected stylist and date",
                        icon=messagebox.WARNING
                    )
                
        stylist_var.trace("w", update_time_slots)
        date_picker.bind("<<DateEntrySelected>>", update_time_slots)
        
        # Specifications Text Area with reduced height
        specs_label = create_styled_label(form_frame, "Additional Specifications")
        specs_label.pack(fill=tk.X, pady=(5, 1))
        
        specs_text = scrolledtext.ScrolledText(
            form_frame, 
            height=3,  # Reduced height 
            font=("Segoe UI", 9),
            wrap=tk.WORD,
            bg=colors["dark_accent"],
            fg=colors["text_primary"],
            insertbackground=colors["text_primary"],
            borderwidth=0,
            relief=tk.FLAT
        )
        specs_text.pack(fill=tk.X, pady=(0, 5))
        
        # Submit Button with reduced height
        submit_btn = tk.Button(
            form_frame, 
            text="Create Appointment", 
            bg=colors["primary"], 
            fg=colors["text_primary"], 
            font=("Segoe UI", 12, "bold"), 
            height=1,  # Reduced height
            relief=tk.RAISED,
            borderwidth=0,
            activebackground=colors["dark_accent"],
            activeforeground=colors["text_primary"],
            command=lambda: self.create_walkin_appointment(
                name_entry.get(), 
                service_vars, 
                stylist_var.get(), 
                date_picker.get_date(), 
                time_var.get(), 
                specs_text.get("1.0", tk.END).strip()
            )
        )
        submit_btn.pack(fill=tk.X, pady=(5, 5))

    def create_walkin_appointment(self, client_name, service_vars, stylist, date, time, specifications):
        # Gather selected services
        selected_services = [service for service, var in service_vars.items() if var.get()]
        
        if not selected_services:
            messagebox.showwarning("No Services Selected", "Please select at least one service.")
            return
        
        # Check if the selected time is available
        booked_slots = self.db.get_booked_slots(stylist, date.strftime("%Y-%m-%d"))
        if time in booked_slots:
            messagebox.showwarning("Time Slot Unavailable", "The selected time slot is already booked.")
            return
        
        # Calculate total price
        total_price = sum(self.services[service] for service in selected_services)
        
        # Add the appointment to the database
        appointment_id = self.db.add_appointment(
            client_name=client_name,
            services=", ".join(selected_services),
            stylist=stylist,
            date=date.strftime("%Y-%m-%d"),
            time=time,
            specifications=specifications,
            total_price=total_price
        )
        
        # Show success message
        messagebox.showinfo("Appointment Created", f"Walk-in appointment created successfully!\nAppointment ID: {appointment_id}")
        
        # Optionally, you can refresh the appointment list or clear the form
        self.show_appointment_list()  # Refresh the appointment list

    def show_appointment_list(self):
        self.clear_content()
        
        # Background color update
        self.content_frame.configure(bg="#241C1C")
        
        # Title with creative typography
        title_label = tk.Label(
            self.content_frame, 
            text="Beautique Salon Appointments", 
            font=("Arial", 18, "bold"), 
            bg="#241C1C", 
            fg="#8E5E8F",
            borderwidth=2,
            relief="flat"
        )
        title_label.pack(pady=15, anchor="w")
        
        # Filter frame with enhanced styling
        filter_frame = tk.Frame(self.content_frame, bg="#241C1C")
        filter_frame.pack(fill=tk.X, pady=10)
        
        # Date filter label
        date_label = tk.Label(
            filter_frame, 
            text="Select Date:", 
            bg="#241C1C", 
            fg="#8E5E8F",
            font=("Arial", 10, "bold")
        )
        date_label.pack(side=tk.LEFT, padx=10)
        
        # DateEntry with custom styling
        self.appointment_date_filter = DateEntry(
            filter_frame, 
            width=12, 
            background="#8E5E8F", 
            foreground="white", 
            borderwidth=0, 
            date_pattern="yyyy-mm-dd",
            font=("Arial", 10)
        )
        self.appointment_date_filter.pack(side=tk.LEFT, padx=5)
        
        # Filter button with hover effect
        filter_btn = tk.Button(
            filter_frame, 
            text="Filter", 
            bg="#8E5E8F", 
            fg="white", 
            font=("Arial", 10, "bold"),
            activebackground="#3F2E40",
            activeforeground="white",
            relief="flat",
            command=self.filter_appointments
        )
        filter_btn.pack(side=tk.LEFT, padx=10)
        
        # Treeview frame
        treeview_frame = tk.Frame(self.content_frame, bg="#241C1C")
        treeview_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 100))

        # Scrollbar
        scrollbar = ttk.Scrollbar(treeview_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Enhanced Treeview style
        style = ttk.Style()
        style.theme_use('default')
        style.configure("Treeview", 
                        background="#241C1C", 
                        foreground="white", 
                        fieldbackground="#241C1C",
                        font=("Arial", 10))
        style.configure("Treeview.Heading", 
                        background="#8E5E8F", 
                        foreground="white", 
                        relief="flat",
                        font=("Arial", 10, "bold"))
        style.map('Treeview', 
                background=[('selected', '#3F2E40')],
                foreground=[('selected', 'white')])
        
        # Columns configuration
        columns = ("id", "client", "services", "stylist", "date", "time", "total", "status")
        self.appointment_tree = ttk.Treeview(
            treeview_frame, 
            columns=columns, 
            show="headings", 
            yscrollcommand=scrollbar.set,
            style="Treeview"
        )
        scrollbar.config(command=self.appointment_tree.yview)
        
        # Configure columns with updated styling
        column_configs = {
            "id": {"width": 50, "anchor": tk.CENTER},
            "client": {"width": 120},
            "services": {"width": 150},
            "stylist": {"width": 100},
            "date": {"width": 100, "anchor": tk.CENTER},
            "time": {"width": 80, "anchor": tk.CENTER},
            "total": {"width": 80, "anchor": tk.CENTER},
            "status": {"width": 200, "anchor": tk.CENTER}
        }
        
        for col in columns:
            self.appointment_tree.heading(col, text=col.replace("_", " ").title())
            self.appointment_tree.column(col, **column_configs[col])
        
        self.appointment_tree.pack(fill=tk.BOTH, expand=True)
        
        # Create a frame for action buttons
        self.actions_frame = tk.Frame(self.content_frame, bg="#241C1C")
        self.actions_frame.pack(fill=tk.X, padx=20, pady=5)

        # Populate treeview
        self.populate_appointment_tree()

    def populate_appointment_tree(self, appointments=None):
        # Clear existing items
        for item in self.appointment_tree.get_children():
            self.appointment_tree.delete(item)
        
        # Get appointments if not provided
        if appointments is None:
            appointments = self.db.get_appointments()
        
        # Add appointments to treeview
        for appointment in appointments:
            item_id = self.appointment_tree.insert("", tk.END, values=(
                appointment["id"],
                appointment["client_name"],
                appointment["services"],
                appointment["stylist"],
                appointment["date"],
                appointment["time"],
                f"${appointment['total_price']:.2f}",  # Ensure this is a float
                appointment["payment_status"]  # Assuming this is the correct field
            ))
            
            # Bind selection event to update action buttons
            self.appointment_tree.bind("<<TreeviewSelect>>", self.update_action_buttons)

    def update_action_buttons(self, event):
        # Clear previous buttons
        for widget in self.actions_frame.winfo_children():
            widget.destroy()
        
        # Get selected item
        selected_item = self.appointment_tree.selection()
        if selected_item:
            values = self.appointment_tree.item(selected_item[0])['values']
            appointment_id = values[0]  # Assuming ID is the first column
            client_name = values[1]
            services = values[2]
            stylist = values[3]
            date = values[4]
            time = values[5]
            
            # Corrected total price extraction
            total_price_str = values[6]  # This is the formatted string with a dollar sign
            total_price = float(total_price_str.replace('$', '').replace(',', ''))  # Convert to float
            
            payment_status = values[7]  # Payment status column

            # Add print receipt button
            print_btn = tk.Button(
                self.actions_frame, 
                text="Print Receipt", 
                bg="#8E5E8F", 
                fg="white", 
                font=("Arial", 8, "bold"),
                activebackground="#3F2E40",
                relief="flat",
                command=lambda aid=appointment_id, cn=client_name, svs=services, sty=stylist, 
                                dt=date, tm=time, tp=total_price, ps=payment_status: 
                        self.print_receipt(aid, cn, svs, sty, dt, tm, tp, ps)
            )
            print_btn.pack(side=tk.LEFT, padx=2)
            
            # Add send to payment button
            payment_btn = tk.Button(
                self.actions_frame, 
                text="To Payment", 
                bg="#8E5E8F", 
                fg="white", 
                font=("Arial", 8, "bold"),
                activebackground="#3F2E40",
                relief="flat",
                command=lambda: self.send_to_payment(appointment_id)  # Pass the ID correctly
            )
            payment_btn.pack(side=tk.LEFT, padx=2)

    def filter_appointments(self):
        date = self.appointment_date_filter.get_date().strftime("%Y-%m-%d")
        appointments = self.db.get_appointments(date)
        self.populate_appointment_tree(appointments)
    
    
    def print_receipt(self, appointment_id, client_name, services, stylist, date, time, total_price, payment_status, specifications=''):
        # Rest of the method remains the same
        receipt_window = tk.Toplevel(self.root)
        receipt_window.title("Print Receipt")
        receipt_window.geometry("600x800")  # Increased height for more receipt-like layout
        receipt_window.configure(bg="white")  # White background like paper
        
        # Create notebook with more subtle styling
        notebook_style = ttk.Style()
        notebook_style.configure("TNotebook", background="white")
        notebook_style.configure("TNotebook.Tab", background="#F0F0F0", foreground="black")
        
        notebook = ttk.Notebook(receipt_window, style="TNotebook")
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Customer receipt tab
        customer_tab = tk.Frame(notebook, bg="white")
        notebook.add(customer_tab, text="Customer Copy")
        
        # Beautician receipt tab
        beautician_tab = tk.Frame(notebook, bg="white")
        notebook.add(beautician_tab, text="Salon Copy")
        
        # Create receipt contents
        self.create_customer_receipt(customer_tab, appointment_id, client_name, services, stylist, date, time, total_price, specifications)
        self.create_beautician_receipt(beautician_tab, appointment_id, client_name, services, stylist, date, time, specifications)
        
        # Print buttons with receipt-like styling
        button_frame = tk.Frame(receipt_window, bg="white")
        button_frame.pack(fill=tk.X, pady=10)
        
        print_customer_btn = tk.Button(
            button_frame, 
            text="Print Customer Copy", 
            bg="#E0E0E0", 
            fg="black", 
            font=("Courier", 10),
            relief="groove",
            command=lambda: messagebox.showinfo("Print", "Customer receipt printed successfully")
        )
        print_customer_btn.pack(side=tk.LEFT, padx=10)
        
        print_beautician_btn = tk.Button(
            button_frame, 
            text="Print Salon Copy", 
            bg="#E0E0E0", 
            fg="black", 
            font=("Courier", 10),
            relief="groove",
            command=lambda: messagebox.showinfo("Print", "Beautician receipt printed successfully")
        )
        print_beautician_btn.pack(side=tk.LEFT, padx=10)
        
        close_btn = tk.Button(
            button_frame, 
            text="Close", 
            bg="#E0E0E0", 
            fg="black", 
            font=("Courier", 10),
            relief="groove",
            command=receipt_window.destroy
        )
        close_btn.pack(side=tk.RIGHT, padx=10)

    def create_customer_receipt(self, parent, appointment_id, client_name, services, stylist, date, time, total_price, specifications):
        # Ensure total_price is a float
        total_price = float(total_price)  # Convert to float if it's not already

        # Receipt-like font and layout
        receipt_frame = tk.Frame(parent, bg="white", padx=20, pady=10)
        receipt_frame.pack(fill=tk.BOTH, expand=True)

        # Dotted line function
        def add_dotted_line(frame):
            dotted_line = tk.Label(
                frame, 
                text="-" * 50, 
                font=("Courier", 10), 
                bg="white"
            )
            dotted_line.pack(fill=tk.X, pady=5)

        # Salon name with receipt-like styling
        salon_label = tk.Label(
            receipt_frame, 
            text="BEATIQUE SALON", 
            font=("Courier", 14, "bold"), 
            bg="white"
        )
        salon_label.pack(pady=(10, 5))
        
        # Address with receipt-like styling
        address_label = tk.Label(
            receipt_frame, 
            text="123 Beauty Street, Styletown", 
            font=("Courier", 8), 
            bg="white"
        )
        address_label.pack()
        
        # Phone with receipt-like styling
        phone_label = tk.Label(
            receipt_frame, 
            text="Phone: (123) 456-7890", 
            font=("Courier", 8), 
            bg="white"
        )
        phone_label.pack()

        # Add dotted line
        add_dotted_line(receipt_frame)
        
        # Receipt details
        details_frame = tk.Frame(receipt_frame, bg="white")
        details_frame.pack(fill=tk.X, padx=10)

        # Detailed receipt information
        details = [
            f"Receipt #: {appointment_id}",
            f"Date: {date}",
            f"Time: {time}",
            f"Stylist: {stylist}",
            f"Client: {client_name}"
        ]

        for detail in details:
            detail_label = tk.Label(
                details_frame, 
                text=detail, 
                font=("Courier", 10), 
                bg="white", 
                anchor="w"
            )
            detail_label.pack(anchor="w")

        # Add dotted line
        add_dotted_line(receipt_frame)
        
        # Services section
        services_frame = tk.Frame(receipt_frame, bg="white")
        services_frame.pack(fill=tk.X, padx=10)

        # Services heading
        services_heading = tk.Label(
            services_frame, 
            text="SERVICES", 
            font=("Courier", 12, "bold"), 
            bg="white"
        )
        services_heading.pack(pady=5)
        
        # Services list
        services_list = services.split(", ")
        service_price = total_price / len(services_list)  # Divide total price equally
        for service in services_list:
            service_label = tk.Label(
                services_frame, 
                text=f"{service:<20} ${service_price:.2f}", 
                font=("Courier", 10), 
                bg="white"
            )
            service_label.pack(anchor="w")

        # Add dotted line
        add_dotted_line(receipt_frame)
        
        # Total section
        total_frame = tk.Frame(receipt_frame, bg="white")
        total_frame.pack(fill=tk.X, padx=10)

        total_label = tk.Label(
            total_frame, 
            text=f"TOTAL:             ${total_price:.2f}", 
            font=("Courier", 12, "bold"), 
            bg="white"
        )
        total_label.pack(anchor="e")

        # Specifications
        if specifications and specifications.strip():
            # Add dotted line
            add_dotted_line(receipt_frame)
            
            specs_label = tk.Label(
                receipt_frame, 
                text="Special Instructions:", 
                font=("Courier", 10, "bold"), 
                bg="white"
            )
            specs_label.pack(anchor="w", padx=10)
            
            specs_text = tk.Label(
                receipt_frame, 
                text=specifications.strip(), 
                font=("Courier", 10), 
                bg="white", 
                wraplength=400
            )
            specs_text.pack(anchor="w", padx=10)

        # Add final dotted line
        add_dotted_line(receipt_frame)
        
        # Thank you note
        thank_label = tk.Label(
            receipt_frame, 
            text="THANK YOU FOR CHOOSING BEAUTIQUE SALON!", 
            font=("Courier", 10, "bold"), 
            bg="white"
        )
        thank_label.pack(pady=(10, 5))

    def create_beautician_receipt(self, parent, appointment_id, client_name, services, stylist, date, time, specifications):
        # Set parent background to white for consistent look
        parent.configure(bg="white")

        # Dotted line function for consistent separator
        def add_dotted_line(frame):
            dotted_line = tk.Label(
                frame, 
                text="-" * 50, 
                font=("Courier", 10), 
                bg="white"
            )
            dotted_line.pack(fill=tk.X, pady=5)

        # Salon name with receipt-like styling
        salon_label = tk.Label(
            parent, 
            text="BEAUTIQUE SALON", 
            font=("Courier", 16, "bold"), 
            bg="white"
        )
        salon_label.pack(pady=(20, 5))
        
        # Receipt title
        receipt_label = tk.Label(
            parent, 
            text="STYLIST SERVICE SHEET", 
            font=("Courier", 12, "bold"), 
            bg="white"
        )
        receipt_label.pack(pady=5)
        
        # Add dotted line
        add_dotted_line(parent)
        
        # Receipt details
        details_frame = tk.Frame(parent, bg="white")
        details_frame.pack(fill=tk.X, padx=40)

        # Detailed receipt information
        details = [
            f"Appointment #: {appointment_id}",
            f"Date: {date}",
            f"Time: {time}",
            f"Stylist: {stylist}",
            f"Client: {client_name}"
        ]

        for detail in details:
            detail_label = tk.Label(
                details_frame, 
                text=detail, 
                font=("Courier", 10), 
                bg="white", 
                anchor="w"
            )
            detail_label.pack(anchor="w")

        # Add dotted line
        add_dotted_line(parent)
        
        # Services heading
        services_heading = tk.Label(
            parent, 
            text="SERVICES TO PERFORM", 
            font=("Courier", 12, "bold"), 
            bg="white"
        )
        services_heading.pack(pady=5)
        
        # Services list
        services_list = services.split(", ")
        for service in services_list:
            service_label = tk.Label(
                parent, 
                text=f"• {service}", 
                font=("Courier", 10), 
                bg="white", 
                anchor="w"
            )
            service_label.pack(fill=tk.X, padx=50, pady=2, anchor="w")
        
        # Specifications section
        if specifications and specifications.strip():
            # Add dotted line
            add_dotted_line(parent)
            
            specs_label = tk.Label(
                parent, 
                text="Special Instructions:", 
                font=("Courier", 12, "bold"), 
                bg="white", 
                anchor="w"
            )
            specs_label.pack(fill=tk.X, padx=40, pady=(10, 2))
            
            specs_text = tk.Label(
                parent, 
                text=specifications.strip(), 
                font=("Courier", 10), 
                bg="white", 
                anchor="w", 
                justify=tk.LEFT, 
                wraplength=400
            )
            specs_text.pack(fill=tk.X, padx=40, pady=2)
        
        # Add dotted line
        add_dotted_line(parent)
        
        # Stylist Checklist
        checklist_label = tk.Label(
            parent, 
            text="STYLIST CHECKLIST", 
            font=("Courier", 12, "bold"), 
            bg="white"
        )
        checklist_label.pack(pady=5)
        
        # Checklist items with checkboxes
        checklist_items = [
            "Confirmed services with client",
            "Discussed client preferences",
            "Explained process/procedures",
            "Checked for allergies/sensitivities",
            "Completed all requested services",
            "Client satisfied with results"
        ]
        
        for item in checklist_items:
            item_frame = tk.Frame(parent, bg="white")
            item_frame.pack(fill=tk.X, padx=50, pady=2, anchor="w")
            
            checkvar = tk.IntVar()
            checkbox = tk.Checkbutton(
                item_frame, 
                variable=checkvar,
                bg="white",
                activebackground="white",
                selectcolor="white"  # Makes checkbox more subtle
            )
            checkbox.pack(side=tk.LEFT)
            
            item_label = tk.Label(
                item_frame, 
                text=item, 
                font=("Courier", 10), 
                bg="white", 
                anchor="w"
            )
            item_label.pack(side=tk.LEFT, fill=tk.X)
        
        # Final dotted line
        add_dotted_line(parent)
        
        # Signature line
        signature_label = tk.Label(
            parent, 
            text="Stylist Signature: ____________________", 
            font=("Courier", 10), 
            bg="white"
        )
        signature_label.pack(pady=10)

    def send_to_payment(self, appointment_id):
        print(f"Attempting to send appointment ID {appointment_id} to payment.")
        
        # Get appointment details
        appointment = self.db.get_appointment_by_id(appointment_id)
        print(f"Retrieved appointment: {appointment}")  # Debugging line
        
        if not appointment:
            messagebox.showerror("Error", "Appointment not found.")
            return
    
            
            # Refresh appointment list
        self.populate_appointment_tree()
            
            # Switch to payment tab
        self.show_payment()

    def show_payment(self):
        self.clear_content()
        
        # Updated color scheme
        BG_DARK = "#241C1C"
        PRIMARY_PURPLE = "#8E5E8F"
        DARK_ACCENT = "#3F2E40"
        TEXT_WHITE = "#F5F5F5"
        
        # Main container with gradient-like effect
        main_container = tk.Frame(
            self.content_frame, 
            bg=BG_DARK, 
            highlightthickness=2, 
            highlightbackground=PRIMARY_PURPLE
        )
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title with custom styling
        title_frame = tk.Frame(main_container, bg=BG_DARK)
        title_frame.pack(fill=tk.X, pady=(10, 20))
        
        title_label = tk.Label(
            title_frame, 
            text="Payment Processing", 
            font=("Segoe UI", 18, "bold"), 
            bg=BG_DARK, 
            fg=TEXT_WHITE
        )
        title_label.pack()
        
        # Separator
        separator = tk.Frame(title_frame, height=2, bg=PRIMARY_PURPLE)
        separator.pack(fill=tk.X, pady=(5, 0))
        
        # Main content frame
        content_frame = tk.Frame(main_container, bg=BG_DARK)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left side: Payment List
        payment_list_frame = tk.Frame(content_frame, bg=BG_DARK)
        payment_list_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        payment_list_label = tk.Label(
            payment_list_frame, 
            text="Payment Queue", 
            font=("Segoe UI", 14, "bold"), 
            bg=BG_DARK, 
            fg=TEXT_WHITE
        )
        payment_list_label.pack(anchor="w", pady=(0, 10))
        
        # Treeview with custom style
        tree_frame = tk.Frame(payment_list_frame, bg=BG_DARK)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        style = ttk.Style()
        style.theme_use('default')
        style.configure(
            "Custom.Treeview", 
            background=BG_DARK, 
            foreground=TEXT_WHITE, 
            fieldbackground=BG_DARK,
            font=('Segoe UI', 10)
        )
        style.configure(
            "Custom.Treeview.Heading", 
            background=PRIMARY_PURPLE, 
            foreground=TEXT_WHITE, 
            font=('Segoe UI', 11, 'bold')
        )
        style.map(
            'Custom.Treeview', 
            background=[('selected', DARK_ACCENT)]
        )
        
        # Scrollbar
        payment_scrollbar = ttk.Scrollbar(tree_frame)
        payment_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Treeview
        columns = ("id", "client", "services", "total", "status")
        self.payment_tree = ttk.Treeview(
            tree_frame, 
            columns=columns, 
            show="headings", 
            yscrollcommand=payment_scrollbar.set,
            style="Custom.Treeview"
        )
        payment_scrollbar.config(command=self.payment_tree.yview)
        
        # Configure columns
        self.payment_tree.heading("id", text="ID")
        self.payment_tree.heading("client", text="Client")
        self.payment_tree.heading("services", text="Services")
        self.payment_tree.heading("total", text="Total")
        self.payment_tree.heading("status", text="Status")
        
        self.payment_tree.column("id", width=40, anchor=tk.CENTER)
        self.payment_tree.column("client", width=100)
        self.payment_tree.column("services", width=120)
        self.payment_tree.column("total", width=60, anchor=tk.CENTER)
        self.payment_tree.column("status", width=80, anchor=tk.CENTER)
        
        self.payment_tree.pack(fill=tk.BOTH, expand=True)
        
        # Bind selection event
        self.payment_tree.bind("<<TreeviewSelect>>", self.load_payment_details)
        
        # Populate payment list
        self.populate_payment_tree()
        
        # Right side: Payment Details
        payment_details_frame = tk.Frame(content_frame, bg=BG_DARK, width=400)
        payment_details_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        payment_details_frame.pack_propagate(False)
        
        details_title = tk.Label(
            payment_details_frame, 
            text="Payment Details", 
            font=("Segoe UI", 14, "bold"), 
            bg=BG_DARK, 
            fg=TEXT_WHITE
        )
        details_title.pack(anchor="w", pady=(0, 10))
        
        # Client Details
        self.client_details_var = tk.StringVar(value="Client: ")
        client_label = tk.Label(
            payment_details_frame, 
            textvariable=self.client_details_var, 
            font=("Segoe UI", 12), 
            bg=BG_DARK, 
            fg=TEXT_WHITE, 
            anchor="w"
        )
        client_label.pack(fill=tk.X, pady=5)
        
        # Services Details
        self.services_details_var = tk.StringVar(value="Services: ")
        services_label = tk.Label(
            payment_details_frame, 
            textvariable=self.services_details_var, 
            font=("Segoe UI", 12), 
            bg=BG_DARK, 
            fg=TEXT_WHITE, 
            anchor="w", 
            justify=tk.LEFT, 
            wraplength=380
        )
        services_label.pack(fill=tk.X, pady=5)
        
        # Total Price
        self.total_details_var = tk.StringVar(value="Total: $0.00")
        total_label = tk.Label(
            payment_details_frame, 
            textvariable=self.total_details_var, 
            font=("Segoe UI", 12, "bold"), 
            bg=BG_DARK, 
            fg=PRIMARY_PURPLE
        )
        total_label.pack(fill=tk.X, pady=5)
        
        # Payment Method Selection
        method_frame = tk.Frame(payment_details_frame, bg=BG_DARK)
        method_frame.pack(fill=tk.X, pady=10)
        
        method_label = tk.Label(
            method_frame, 
            text="Payment Method:", 
            font=("Segoe UI", 12), 
            bg=BG_DARK, 
            fg=TEXT_WHITE
        )
        method_label.pack(side=tk.LEFT, padx=(0, 10))
        
        self.payment_method_var = tk.StringVar(value="Cash")
        methods = ["Cash"]
        
        for method in methods:
            rb = tk.Radiobutton(
                method_frame, 
                text=method, 
                variable=self.payment_method_var, 
                value=method, 
                bg=BG_DARK, 
                fg=TEXT_WHITE, 
                selectcolor=DARK_ACCENT, 
                font=("Segoe UI", 10)
            )
            rb.pack(side=tk.LEFT, padx=5)
        
        # Amount Received
        amount_frame = tk.Frame(payment_details_frame, bg=BG_DARK)
        amount_frame.pack(fill=tk.X, pady=10)
        
        amount_label = tk.Label(
            amount_frame, 
            text="Amount Received:", 
            font=("Segoe UI", 12), 
            bg=BG_DARK, 
            fg=TEXT_WHITE
        )
        amount_label.pack(side=tk.LEFT, padx=(0, 10))
        
        self.amount_received_var = tk.StringVar()
        amount_entry = tk.Entry(
            amount_frame, 
            textvariable=self.amount_received_var, 
            width=10, 
            font=("Segoe UI", 10),
            bg=DARK_ACCENT,
            fg=TEXT_WHITE,
            insertbackground=TEXT_WHITE
        )
        amount_entry.pack(side=tk.LEFT)
        
        calculate_btn = tk.Button(
            amount_frame, 
            text="Calculate Change", 
            bg=PRIMARY_PURPLE, 
            fg=TEXT_WHITE, 
            font=("Segoe UI", 10),
            command=self.calculate_change
        )
        calculate_btn.pack(side=tk.LEFT, padx=10)
        
        # Change Amount
        self.change_var = tk.StringVar(value="Change: $0.00")
        change_label = tk.Label(
            payment_details_frame, 
            textvariable=self.change_var, 
            font=("Segoe UI", 12), 
            bg=BG_DARK, 
            fg=PRIMARY_PURPLE
        )
        change_label.pack(fill=tk.X, pady=5)
        
        # Action Buttons
        button_frame = tk.Frame(payment_details_frame, bg=BG_DARK)
        button_frame.pack(fill=tk.X, pady=10)
        
        process_btn = tk.Button(
            button_frame, 
            text="Process Payment", 
            font=("Segoe UI", 12, "bold"), 
            bg=PRIMARY_PURPLE, 
            fg=TEXT_WHITE, 
            command=self.process_payment
        )
        process_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
        
        print_receipt_btn = tk.Button(
            button_frame, 
            text="Print Receipt", 
            font=("Segoe UI", 12), 
            bg=DARK_ACCENT, 
            fg=TEXT_WHITE, 
            command=self.print_payment_receipt
        )
        print_receipt_btn.pack(side=tk.RIGHT, expand=True, fill=tk.X, padx=5)

    def populate_payment_tree(self):
        # Clear existing items
        for item in self.payment_tree.get_children():
            self.payment_tree.delete(item)
        
        # Get payment queue
        payment_queue = self.db.get_payment_queue()
        
        # Add payments to treeview
        for payment in payment_queue:
            # Use .get() to avoid KeyError if 'status' is not present
            status = payment.get("payment_status", "Unknown")  # Default to "Unknown" if key is missing
            
            # Insert payment details into the treeview
            self.payment_tree.insert("", tk.END, values=(
                payment["id"],
                payment["client_name"],
                payment["services"][:20] + "..." if len(payment["services"]) > 20 else payment["services"],
                f"${payment['total_price']:.2f}",
                status  # Use the retrieved status
            ))


    def on_payment_tree_right_click(self, event):
        # Get the row under the mouse
        item = self.payment_tree.identify_row(event.y)
        if not item:
            return
        
        # Select the row
        self.payment_tree.selection_set(item)
        
        # Create context menu
        context_menu = tk.Menu(self.root, tearoff=0)
        context_menu.add_command(
            label="Toggle Payment Status", 
            command=lambda: self.toggle_payment_status()
        )
        
        # Display the context menu
        context_menu.post(event.x_root, event.y_root)

    def toggle_payment_status(self):
        # Get selected item
        selection = self.payment_tree.selection()
        if not selection:
            return
        
        item = self.payment_tree.item(selection[0])
        payment_id = item["values"][0]  # Assuming ID is the first column
        current_status = item["values"][4]  # Assuming status is the last column

        # Toggle status
        new_status = "paid" if current_status == "unpaid" else "unpaid"
        self.db.update_payment_status(payment_id, new_status)  # Update the status in the database
        messagebox.showinfo("Success", f"Payment status updated to '{new_status}'.")

        # Refresh the payment tree
        self.populate_payment_tree()
    def load_payment_details(self, event):
        # Get selected item
        selection = self.payment_tree.selection()
        if not selection:
            return
        
        item = self.payment_tree.item(selection[0])
        appointment_id = item["values"][0]
        
        # Get appointment details
        appointment = self.db.get_appointment_by_id(appointment_id)
        if not appointment:
            return
        
        # Update details display
        client_name = appointment.get('client_name', 'Unknown Client')  # Default to 'Unknown Client' if not found
        self.client_details_var.set(f"Client: {client_name}")
        self.services_details_var.set(f"Services: {appointment.get('services', 'No services found')}")
        self.total_details_var.set(f"Total: ${appointment.get('total_price', 0):.2f}")
        
        # Store current appointment ID and price
        self.current_payment_id = appointment_id
        self.current_payment_total = appointment.get('total_price', 0)
        
        # Reset change and amount received
        self.amount_received_var.set("")
        self.change_var.set("Change: $0.00")

    def calculate_change(self):
        try:
            amount_received = float(self.amount_received_var.get())
            change = amount_received - float(self.current_payment_total)  # Convert to float
            if change < 0:
                messagebox.showwarning("Insufficient Amount", "The amount received is less than the total price.")
                self.change_var.set("Change: Insufficient Amount")
            else:
                self.change_var.set(f"Change: ${change:.2f}")
        except (ValueError, AttributeError):
            messagebox.showerror("Invalid Input", "Please enter a valid amount")

    def process_payment(self):
        # Check if an appointment is selected
        if not hasattr(self, 'current_payment_id'):
            messagebox.showwarning("No Selection", "Please select an appointment to process payment")
            return
        
        # Check if amount received is entered
        if not self.amount_received_var.get():
            messagebox.showwarning("Missing Information", "Please enter the amount received")
            return
        
        try:
            amount_received = float(self.amount_received_var.get())
            if amount_received < self.current_payment_total:
                messagebox.showwarning("Insufficient Amount", "The amount received is less than the total price")
                return
            
            # Process payment in database
            self.db.process_payment(
                self.current_payment_id, 
                self.payment_method_var.get(), 
                amount_received, 
                amount_received - self.current_payment_total
            )
            
            # Update the payment status to 'paid'
            self.db.update_payment_status(self.current_payment_id, 'paid')
            
            # Show success message
            messagebox.showinfo("Success", "Payment processed successfully")
            
            # Refresh payment list
            self.populate_payment_tree()
            
            # Clear details
            self.client_details_var.set("Client: ")
            self.services_details_var.set("Services: ")
            self.total_details_var.set("Total: $0.00")
            self.amount_received_var.set("")
            self.change_var.set("Change: $0.00")
            
            # Offer to print receipt
            if messagebox.askyesno("Print Receipt", "Do you want to print a payment receipt?"):
                self.print_payment_receipt()
        
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter a valid amount")   
    
    def print_payment_receipt(self):
        """
        Print payment receipt with error handling and database retrieval
        """
        if not hasattr(self, 'current_payment_id'):
            messagebox.showwarning("No Selection", "Please select an appointment to print receipt")
            return

        try:
            with self.db.conn.cursor(dictionary=True) as cursor:
                # Get payment details
                cursor.execute("SELECT * FROM payments WHERE appointment_id = %s", (self.current_payment_id,))
                payment = cursor.fetchone()
                
                if not payment:
                    messagebox.showerror("Error", "Payment information not found")
                    return

                # Get appointment details
                cursor.execute("SELECT * FROM appointments WHERE id = %s", (self.current_payment_id,))
                appointment = cursor.fetchone()
                
                if not appointment:
                    messagebox.showerror("Error", "Appointment information not found")
                    return

                # Create receipt window
                receipt_window = tk.Toplevel(self.root)
                self.create_payment_receipt(receipt_window, appointment, payment)

        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"An error occurred: {err}")

    def create_payment_receipt(self, receipt_window, appointment, payment):
        """
        Create a professional-looking payment receipt
        
        Args:
            receipt_window (tk.Toplevel): The window to display the receipt
            appointment (dict): Appointment details
            payment (dict): Payment details
        """
        # Set up styling
        receipt_window.title("Salon Payment Receipt")
        receipt_window.geometry("450x700")
        receipt_window.resizable(False, False)

        # Create canvas for receipt
        canvas = tk.Canvas(receipt_window, width=450, height=700, bg='white')
        canvas.pack(fill='both', expand=True)

        # Fonts
        header_font = font.Font(family='Arial', size=16, weight='bold')
        subheader_font = font.Font(family='Arial', size=12, weight='bold')
        normal_font = font.Font(family='Arial', size=10)

        # Business Information
        canvas.create_text(225, 50, text="Beautique Salon", font=header_font, fill='black')
        canvas.create_text(225, 75, text="123 Beauty Street, Salon City", font=normal_font, fill='black')
        canvas.create_text(225, 95, text="Contact: (555) 123-4567", font=normal_font, fill='black')

        # Receipt Title
        canvas.create_text(225, 130, text="PAYMENT RECEIPT", font=header_font, fill='black')

        # Horizontal Lines
        canvas.create_line(50, 160, 400, 160, fill='black', width=2)

        # Payment and Appointment Details
        y_start = 180
        details = [
            f"Receipt No: {payment.get('id', 'N/A')}",
            f"Date: {payment.get('payment_date', 'N/A')}",  # Use payment date from the payment record
            f"Client Name: {appointment.get('client_name', 'N/A')}",
            f"Services: {appointment.get('services', 'N/A')}",
            f"Stylist: {appointment.get('stylist', 'N/A')}",
            f"Appointment Date: {appointment.get('date', 'N/A')}"  # Include appointment date
        ]

        for detail in details:
            canvas.create_text(75, y_start, text=detail, font=normal_font, anchor='w', fill='black')
            y_start += 25

        # Horizontal Line
        canvas.create_line(50, y_start, 400, y_start, fill='black', width=1)
        y_start += 20

        # Pricing Details
        total_price = float(appointment.get('total_price', 0))
        amount_paid = float(payment.get('amount_paid', 0))
        amount_received = float(payment.get('amount_received', 0))
        change_amount = float(payment.get('change_amount', 0))
        payment_method = payment.get('payment_method', 'N/A')

        pricing_details = [
            f"Total Amount: ${total_price:.2f}",
            f"Payment Method: {payment_method}",
            f"Amount Received: ${amount_received:.2f}",
            f"Change Given: ${change_amount:.2f}"
        ]

        for detail in pricing_details:
            canvas.create_text(75, y_start, text=detail, font=subheader_font, anchor='w', fill='black')
            y_start += 25

        # Horizontal Line
        canvas.create_line(50, y_start, 400, y_start, fill='black', width=2)
        y_start += 20

        # Thank You Message
        canvas.create_text(225, y_start, text="THANK YOU FOR YOUR BUSINESS!", 
                        font=subheader_font, fill='black')
        
        y_start += 30
        canvas.create_text(225, y_start, text="We appreciate your visit!", 
                        font=normal_font, fill='black')

        # Optional: QR Code or Business Stamp Area
        canvas.create_rectangle(150, y_start + 30, 300, y_start + 180, 
                                outline='black', width=1)
        canvas.create_text(225, y_start + 105, text="", 
                        font=normal_font, fill='gray')


    def show_stylist_availability(self):
        # Updated color palette for dark and elegant theme
        colors = {
            "background": "#241C1C",     # Dark base background
            "primary": "#8E5E8F",        # Rich purple primary color
            "secondary": "#3F2E40",      # Dark purple accent
            "text_primary": "#FFFFFF",   # Light text for readability
            "text_secondary": "#D4AF37"  # Golden accent for titles
        }
        
        # Clear existing content
        self.clear_content()
        
        # Title with styling
        title_label = tk.Label(
            self.content_frame, 
            text="Stylist Availability", 
            font=("Montserrat", 22, "bold"), 
            bg=colors["background"], 
            fg=colors["text_secondary"],
            padx=20,
            pady=10
        )
        title_label.pack(anchor="w", fill=tk.X)
        
        # Date selection frame
        date_frame = tk.Frame(self.content_frame, bg=colors["background"])
        date_frame.pack(fill=tk.X, pady=10, padx=20)
        
        # Date picker
        date_label = tk.Label(
            date_frame, 
            text="Select Date:", 
            bg=colors["background"], 
            fg=colors["text_primary"],
            font=("Montserrat", 10, "bold")
        )
        date_label.pack(side=tk.LEFT, padx=10)
        
        date_picker = DateEntry(
            date_frame, 
            width=12, 
            background=colors["primary"], 
            foreground=colors["text_primary"], 
            borderwidth=0, 
            date_pattern="yyyy-mm-dd",
            font=("Montserrat", 10)
        )
        date_picker.pack(side=tk.LEFT, padx=5)
        
        # Availability content frame with scrollbar
        availability_frame = tk.Frame(self.content_frame, bg=colors["background"])
        availability_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(availability_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Canvas for scrollable content
        canvas = tk.Canvas(availability_frame, bg=colors["background"], 
                        yscrollcommand=scrollbar.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=canvas.yview)
        
        # Inner frame to hold stylist rows
        inner_frame = tk.Frame(canvas, bg=colors["background"])
        canvas.create_window((0, 0), window=inner_frame, anchor="nw")
        
        # Time slots
        time_slots = [
            "9:00 AM", "10:00 AM", "11:00 AM", "12:00 PM", 
            "1:00 PM", "2:00 PM", "3:00 PM", "4:00 PM", "5:00 PM"
        ]
        
        # Header frame for time slots
        header_frame = tk.Frame(inner_frame, bg=colors["background"])
        header_frame.pack(fill=tk.X, pady=5)
        
        # Stylist column in header
        stylist_header = tk.Label(header_frame, text="Stylist", 
                bg=colors["background"], 
                fg=colors["text_secondary"], 
                font=("Montserrat", 10, "bold"),
                width=15)
        stylist_header.pack(side=tk.LEFT, padx=5)
        
        # Time slot headers
        for slot in time_slots:
            slot_header = tk.Label(header_frame, text=slot, 
                    bg=colors["background"], 
                    fg=colors["text_secondary"], 
                    font=("Montserrat", 10, "bold"),
                    width=10)
            slot_header.pack(side=tk.LEFT, padx=5)
        
        # Function to update availability
        def update_availability(*args):
            # Clear existing stylist rows
            for widget in inner_frame.winfo_children()[1:]:
                widget.destroy()
            
            # Get selected date
            selected_date = date_picker.get_date().strftime('%Y-%m-%d')
            
            # Get all stylists
            stylists = self.db.get_stylists()
            
            # Create rows for each stylist
            for stylist in stylists:
                stylist_name = stylist["name"]
                booked_slots = self.db.get_booked_slots(stylist_name, selected_date)
                
                # Stylist row frame
                stylist_frame = tk.Frame(inner_frame, bg=colors["background"])
                stylist_frame.pack(fill=tk.X, pady=2)
                
                # Stylist name label
                stylist_label = tk.Label(stylist_frame, text=stylist_name, 
                        bg=colors["background"], 
                        fg=colors["text_primary"], 
                        font=("Montserrat", 10),
                        width=15, 
                        anchor='w')
                stylist_label.pack(side=tk.LEFT, padx=5)
                
                # Time slot availability
                for slot in time_slots:
                    slot_label = tk.Label(stylist_frame, 
                                        text="Available" if slot not in booked_slots else "Booked", 
                                        font=("Montserrat", 10),
                                        width=10,
                                        anchor='center')
                    
                    # Color coding
                    if slot in booked_slots:
                        slot_label.config(bg="#8B0000", fg="white")
                    else:
                        slot_label.config(bg=colors["secondary"], fg=colors["text_primary"])
                    
                    slot_label.pack(side=tk.LEFT, padx=5)
        
        # Bind date selection to update function
        date_picker.bind("<<DateEntrySelected>>", update_availability)
        
        # Configure canvas scrolling
        inner_frame.update_idletasks()
        canvas.config(scrollregion=canvas.bbox("all"))
        
        # Initial population
        update_availability()
                    
    def logout(self):
        # Confirm logout
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.root.destroy()
            # Launch login window
            from auth import LoginForm
            root = tk.Tk()
            app = LoginForm(root)
            root.mainloop()

if __name__ == "__main__":
    root = tk.Tk()  # Create the root window first
    app = StaffWindow(root)  # Then create the StaffWindow instance
    root.mainloop()  # Start the Tkinter event loop