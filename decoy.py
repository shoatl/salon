import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import customtkinter

# Set CustomTkinter theme
customtkinter.set_appearance_mode("light")  # Light or Dark mode
customtkinter.set_default_color_theme("blue")  # Theme: blue, green, dark-blue, etc.

class BookingForm:
    def __init__(self, staff_window):
        self.staff_window = staff_window
        self.create_booking_form()

    def create_booking_form(self):
        self.data = customtkinter.CTkToplevel()
        self.data.title("Beoutique")
        self.data.geometry("400x500")
        self.data.configure(bg="#f0f0f0")

        # Main frame
        frame_booknow = customtkinter.CTkFrame(master=self.data, width=380, height=470, border_color="#6A4C93", corner_radius=15)
        frame_booknow.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        # Title
        title_label = customtkinter.CTkLabel(master=frame_booknow, text="Booking Form", font=("Arial", 20, "bold"), text_color="#6A4C93")
        title_label.pack(pady=15)

        # Username Entry
        self.username_entry = customtkinter.CTkEntry(master=frame_booknow, width=300, placeholder_text="Username", font=("Arial", 14))
        self.username_entry.pack(pady=10)

        # Email Entry
        self.email_entry = customtkinter.CTkEntry(master=frame_booknow, width=300, placeholder_text="Email Address", font=("Arial", 14))
        self.email_entry.pack(pady=10)

        # Date Selection
        date_label = customtkinter.CTkLabel(frame_booknow, text="Select Date:", font=("Arial", 14))
        date_label.pack(pady=5)

        self.date_entry = DateEntry(frame_booknow, date_pattern="yyyy-mm-dd", width=12, font=("Arial", 12))
        self.date_entry.pack(pady=10)

        # Time Selection
        time_label = customtkinter.CTkLabel(frame_booknow, text="Select Time (HH:MM):", font=("Arial", 14))
        time_label.pack(pady=5)

        self.time_var = tk.StringVar(value="08:00")
        time_combobox = ttk.Combobox(frame_booknow, textvariable=self.time_var, state='readonly', font=("Arial", 12))
        time_options = [f"{hour:02d}:{minute:02d}" for hour in range(8, 21) for minute in [0, 30]]  # Fixed time options
        time_combobox['values'] = time_options
        time_combobox.pack(pady=5)

        # Confirm Button
        confirm_button = customtkinter.CTkButton(frame_booknow, text="Confirm Booking", command=self.confirm_booking, fg_color="#6A4C93", hover_color="#A17BCA", font=("Arial", 14, "bold"))
        confirm_button.pack(pady=20)

    def confirm_booking(self):
        username = self.username_entry.get()
        email = self.email_entry.get()
        date = self.date_entry.get()
        time = self.time_var.get()
        datetime_combined = f"{date} {time}"

        if username and email and date and time:
            self.staff_window.add_request(username, email, datetime_combined)
            self.data.destroy()
        else:
            messagebox.showerror("Input Error", "Please fill in all fields.")

class StaffWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Salon Staff Window")
        self.root.geometry("1000x700")
        self.root.configure(bg="#f0f0f0")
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

        # Packages with prices
        self.packages = {
            "Basic Package": (["Haircut", "Manicure"], 50),  # Total price for the package
            "Premium Package": (["Makeup", "Facial Treatment"], 80),
            "Deluxe Package": (["Hair Color", "Foot Spa", "Facial Treatment"], 120)
        }

        # Header
        header = customtkinter.CTkFrame(root, height=60, fg_color="#6A4C93")
        header.pack(fill=tk.X)

        title = customtkinter.CTkLabel(header, text="Salon Staff Window", fg_color="transparent", text_color="white", font=("Arial", 24, "bold"))
        title.pack(pady=15)

        # Navigation Bar
        nav = customtkinter.CTkFrame(root, height=50, fg_color="#6A4C93")
        nav.pack(fill=tk.X)

        self.create_button(nav, "Request List", lambda: self.show_section("request_list"))
        self.create_button(nav, "Appointment List", lambda: self.show_section("appointment_list"))
        self.create_button(nav, "Payment", lambda: self.show_section("payment"))

        # Create sections
        self.create_request_list()
        self.create_appointment_list()
        self.create_payment_section()
        self.show_section("request_list")

    def create_button(self, parent, text, command):
        button = customtkinter.CTkButton(parent, text=text, command=command, fg_color="#A17BCA", hover_color="#6A4C93", font=("Arial", 14, "bold"), width=150, height=40)
        button.pack(side=tk.LEFT, padx=10, pady=5)
        return button

    def show_section(self, section):
        for sec in self.sections.values():
            sec.pack_forget()
        self.sections[section].pack(expand=True, fill=tk.BOTH, padx=20, pady=20)

    def create_request_list(self):
        frame = customtkinter.CTkFrame(self.root, fg_color="white", corner_radius=15)
        
        # Title Label
        label = customtkinter.CTkLabel(frame, text="Request List", font=("Arial", 20, "bold"), text_color="#6A4C93")
        label.pack(pady=10)

        # Search Frame
        search_frame = customtkinter.CTkFrame(frame, fg_color="transparent")
        search_frame.pack(pady=10)

        self.search_entry = customtkinter.CTkEntry(search_frame, width=300, placeholder_text="Search by Username, Email, or Date", font=("Arial", 14))
        self.search_entry.pack(side=tk.LEFT, padx=10)

        search_button = customtkinter.CTkButton(search_frame, text="Search", command=self.search_request, fg_color="#6A4C93", hover_color="#A17BCA", font=("Arial", 14, "bold"))
        search_button.pack(side=tk.LEFT)

        # Treeview for Request List with Scrollbars
        self.request_list_tree = ttk.Treeview(frame, columns=("Username", "Email", "Date & Time"), show="headings", style="Custom.Treeview")
        for col in ("Username", "Email", "Date & Time"):
            self.request_list_tree.heading(col, text=col)

        # Scrollbars
        self.request_list_scrollbar_y = ttk.Scrollbar(frame, orient="vertical", command=self.request_list_tree.yview)
        self.request_list_scrollbar_x = ttk.Scrollbar(frame, orient="horizontal", command=self.request_list_tree.xview)
        self.request_list_tree.configure(yscrollcommand=self.request_list_scrollbar_y.set, xscrollcommand=self.request_list_scrollbar_x.set)

        self.request_list_tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        self.request_list_scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.request_list_scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)

        # Edit and Remove Buttons
        button_frame = customtkinter.CTkFrame(frame, fg_color="transparent")
        button_frame.pack(pady=10)

        edit_button = customtkinter.CTkButton(button_frame, text="Edit", command=self.edit_request, fg_color="#6A4C93", hover_color="#A17BCA", font=("Arial", 14, "bold"))
        edit_button.pack(side=tk.LEFT, padx=10)

        remove_button = customtkinter.CTkButton(button_frame, text="Remove", command=self.remove_request, fg_color="#6A4C93", hover_color="#A17BCA", font=("Arial", 14, "bold"))
        remove_button.pack(side=tk.LEFT)

        self.sections["request_list"] = frame

    def search_request(self):
        search_term = self.search_entry.get().lower()
        for item in self.request_list_tree.get_children():
            values = self.request_list_tree.item(item, "values")
            if any(search_term in str(value).lower() for value in values):
                self.request_list_tree.selection_set(item)
                self.request_list_tree.see(item)
            else:
                self.request_list_tree.selection_remove(item)

    def create_appointment_list(self):
        frame = customtkinter.CTkFrame(self.root, fg_color="white", corner_radius=15)
        
        # Title Label
        label = customtkinter.CTkLabel(frame, text="Appointment List", font=("Arial", 20, "bold"), text_color="#6A4C93")
        label.pack(pady=10)

        # Treeview for Appointment List with Scrollbars
        self.appointment_list_tree = ttk.Treeview(frame, columns=("Username", "Email", "Date & Time", "Service", "Total Price", "Stylist", "Specifications", "Package"), show="headings", style="Custom.Treeview")
        for col in ("Username", "Email", "Date & Time", "Service", "Total Price", "Stylist", "Specifications", "Package"):
            self.appointment_list_tree.heading(col, text=col)

        # Scrollbars
        self.appointment_list_scrollbar_y = ttk.Scrollbar(frame, orient="vertical", command=self.appointment_list_tree.yview)
        self.appointment_list_scrollbar_x = ttk.Scrollbar(frame, orient="horizontal", command=self.appointment_list_tree.xview)
        self.appointment_list_tree.configure(yscrollcommand=self.appointment_list_scrollbar_y.set, xscrollcommand=self.appointment_list_scrollbar_x.set)

        self.appointment_list_tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        self.appointment_list_scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.appointment_list_scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)

        # Buttons
        button_frame = customtkinter.CTkFrame(frame, fg_color="transparent")
        button_frame.pack(pady=10)

        print_receipt_button = customtkinter.CTkButton(button_frame, text="Print Receipt", command=self.print_receipt_from_appointment_list, fg_color="#6A4C93", hover_color="#A17BCA", font=("Arial", 14, "bold"))
        print_receipt_button.pack(side=tk.LEFT)

        send_payment_button = customtkinter.CTkButton(button_frame, text="Send to Payment", command=self.send_to_payment, fg_color="#6A4C93", hover_color="#A17BCA", font=("Arial", 14, "bold"))
        send_payment_button.pack(side=tk.LEFT, padx=10)

        self.sections["appointment_list"] = frame

    def print_receipt_from_appointment_list(self):
        selected_item = self.appointment_list_tree.selection()
        if not selected_item:
            messagebox.showerror("Selection Error", "Please select an appointment to print the receipt.")
            return

        appointment_details = self.appointment_list_tree.item(selected_item, "values")
        if len(appointment_details) < 8:  # Ensure all details are present
            messagebox.showerror("Data Error", "Appointment details are incomplete.")
            return

        username, email, datetime_combined, service, total_price, stylist, specifications, package = appointment_details
        self.print_customer_receipt(username, total_price)  # Customer receipt
        self.print_beautician_receipt(stylist, service, total_price)  # Beautician receipt

    def print_customer_receipt(self, username, total_price):
        # Create a new window for the customer's receipt
        customer_receipt_window = customtkinter.CTkToplevel(self.root)
        customer_receipt_window.title("Customer Receipt")
        customer_receipt_window.geometry("500x450")
        customer_receipt_window.configure(bg="#f0f0f0")

        # Main frame for the customer's receipt
        main_frame = customtkinter.CTkFrame(customer_receipt_window, fg_color="white", corner_radius=15)
        main_frame.pack(padx=20, pady=20, fill=tk.BOTH, expand=True)

        receipt_label = customtkinter.CTkLabel(main_frame, text="Customer Receipt", font=("Arial", 20, "bold"), text_color="#6A4C93")
        receipt_label.pack(pady=10)

        customer_label = customtkinter.CTkLabel(main_frame, text=f"Customer: {username}", font=("Arial", 14), text_color="#333333")
        customer_label.pack(pady=5)

        total_label = customtkinter.CTkLabel(main_frame, text=f"Total Price: ${total_price}", font=("Arial", 16), text_color="#333333")
        total_label.pack(pady=5)

        close_button = customtkinter.CTkButton(main_frame, text="Close", command=customer_receipt_window.destroy, fg_color="#6A4C93", hover_color="#A17BCA", font=("Arial", 14, "bold"))
        close_button.pack(pady=10)

    def print_beautician_receipt(self, stylist, service, total_price):
        # Create a new window for the beautician's receipt
        beautician_receipt_window = customtkinter.CTkToplevel(self.root)
        beautician_receipt_window.title("Beautician Receipt")
        beautician_receipt_window.geometry("500x450")
        beautician_receipt_window.configure(bg="#f0f0f0")

        # Main frame for the beautician's receipt
        main_frame = customtkinter.CTkFrame(beautician_receipt_window, fg_color="white", corner_radius=15)
        main_frame.pack(padx=20, pady=20, fill=tk.BOTH, expand=True)

        receipt_label = customtkinter.CTkLabel(main_frame, text="Beautician Receipt", font=("Arial", 20, "bold"), text_color="#6A4C93")
        receipt_label.pack(pady=10)

        stylist_label = customtkinter.CTkLabel(main_frame, text=f"Stylist: {stylist}", font=("Arial", 14), text_color="#333333")
        stylist_label.pack(pady=5)

        service_label = customtkinter.CTkLabel(main_frame, text=f"Service: {service}", font=("Arial", 16), text_color="#333333")
        service_label.pack(pady=5)

        total_label = customtkinter.CTkLabel(main_frame, text=f"Total Price: ${total_price}", font=("Arial", 16), text_color="#333333")
        total_label.pack(pady=5)

        close_button = customtkinter.CTkButton(main_frame, text="Close", command=beautician_receipt_window.destroy, fg_color="#6A4C93", hover_color="#A17BCA", font=("Arial", 14, "bold"))
        close_button.pack(pady=10)

    def create_payment_section(self):
        frame = customtkinter.CTkFrame(self.root, fg_color="white", corner_radius=15)

        # Title Label
        label = customtkinter.CTkLabel(frame, text="Payment", font=("Arial", 20, "bold"), text_color="#6A4C93")
        label.pack(pady=10)

        # Treeview for Payment List with Scrollbars
        self.payment_list_tree = ttk.Treeview(frame, columns=("Username", "Email", "Date & Time", "Total Price", "Status"), show="headings", style="Custom.Treeview")
        for col in ("Username", "Email", "Date & Time", "Total Price", "Status"):
            self.payment_list_tree.heading(col, text=col)

        # Scrollbars
        self.payment_list_scrollbar_y = ttk.Scrollbar(frame, orient="vertical", command=self.payment_list_tree.yview)
        self.payment_list_scrollbar_x = ttk.Scrollbar(frame, orient="horizontal", command=self.payment_list_tree.xview)
        self.payment_list_tree.configure(yscrollcommand=self.payment_list_scrollbar_y.set, xscrollcommand=self.payment_list_scrollbar_x.set)

        self.payment_list_tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        self.payment_list_scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.payment_list_scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)

        # Payment Amount Entry
        self.payment_amount_entry = customtkinter.CTkEntry(frame, width=300, placeholder_text="Enter Amount Received", font=("Arial", 14))
        self.payment_amount_entry.pack(pady=10)

        # Payment Button
        payment_button = customtkinter.CTkButton(frame, text="Process Payment", command=self.process_payment, fg_color="#6A4C93", hover_color="#A17BCA", font=("Arial", 14, "bold"))
        payment_button.pack(pady=10)

        self.sections["payment"] = frame

    def send_to_payment(self):
        selected_item = self.appointment_list_tree.selection()
        if not selected_item:
            messagebox.showerror("Selection Error", "Please select an appointment to send to payment.")
            return
        
        appointment_details = self.appointment_list_tree.item(selected_item, "values")
        if len(appointment_details) < 8:  # Ensure all details are present
            messagebox.showerror("Data Error", "Appointment details are incomplete.")
            return
        
        # Add payment details to the payment list
        self.payment_list_tree.insert("", "end", values=(appointment_details[0], appointment_details[1], appointment_details[2], appointment_details[4], "Pending"))
        
        # Optionally, remove the appointment from the appointment list
        self.appointment_list_tree.delete(selected_item)

    def process_payment(self):
        selected_item = self.payment_list_tree.selection()
        if not selected_item:
            messagebox.showerror("Selection Error", "Please select a payment to process.")
            return
        
        # Get the total price from the selected payment
        total_price = float(self.payment_list_tree.item(selected_item, "values")[3].replace('$', ''))
        
        # Get the amount received from the entry
        amount_received = self.payment_amount_entry.get()
        if not amount_received:
            messagebox.showerror("Input Error", "Please enter the amount received.")
            return
        
        try:
            amount_received = float(amount_received)
        except ValueError:
            messagebox.showerror("Input Error", "Please enter a valid amount.")
            return
        
        # Calculate change
        change = amount_received - total_price
        
        if change < 0:
            messagebox.showerror("Payment Error", "Amount received is less than the total price.")
            return
        
        # Update the payment status to "Paid"
        self.payment_list_tree.item(selected_item, values=(*self.payment_list_tree.item(selected_item, "values")[:-1], "Paid"))
        
        # Show receipt with change
        self.show_receipt_with_change(selected_item, amount_received, change)

    def show_receipt_with_change(self, selected_item, amount_received, change):
        # Get the payment details
        payment_details = self.payment_list_tree.item(selected_item, "values")
        username, email, datetime_combined, total_price, _ = payment_details
        
        # Create a new window for the receipt
        receipt_window = customtkinter.CTkToplevel(self.root)
        receipt_window.title("Payment Receipt")
        receipt_window.geometry("500x450")
        receipt_window.configure(bg="#f0f0f0")

        # Main frame for the receipt
        main_frame = customtkinter.CTkFrame(receipt_window, fg_color="white", corner_radius=15)
        main_frame.pack(padx=20, pady=20, fill=tk.BOTH, expand=True)

        receipt_label = customtkinter.CTkLabel(main_frame, text="Payment Receipt", font=("Arial", 20, "bold"), text_color="#6A4C93")
        receipt_label.pack(pady=10)

        customer_label = customtkinter.CTkLabel(main_frame, text=f"Customer: {username}", font=("Arial", 14), text_color="#333333")
        customer_label.pack(pady=5)

        total_label = customtkinter.CTkLabel(main_frame, text=f"Total Price: ${total_price}", font=("Arial", 16), text_color="#333333")
        total_label.pack(pady=5)

        received_label = customtkinter.CTkLabel(main_frame, text=f"Amount Received: ${amount_received}", font=("Arial", 16), text_color="#333333")
        received_label.pack(pady=5)

        change_label = customtkinter.CTkLabel(main_frame, text=f"Change: ${change:.2f}", font=("Arial", 16, "bold"), text_color="#333333")
        change_label.pack(pady=10)

        # Print button
        print_button = customtkinter.CTkButton(main_frame, text="Print Receipt", command=lambda: self.print_receipt(username, total_price, amount_received, change), fg_color="#6A4C93", hover_color="#A17BCA", font=("Arial", 14, "bold"))
        print_button.pack(pady=5)

        close_button = customtkinter.CTkButton(main_frame, text="Close", command=receipt_window.destroy, fg_color="#6A4C93", hover_color="#A17BCA", font=("Arial", 14, "bold"))
        close_button.pack(pady=10)

    def print_receipt(self, username, total_price, amount_received, change):
        # Create a new window for printing the receipt without buttons
        print_window = tk.Toplevel(self.root)
        print_window.title("Print Receipt")
        print_window.geometry("500x450")
        print_window.configure(bg="#f0f0f0")  # Light gray background

        # Main frame for the receipt
        main_frame = tk.Frame(print_window, bg="#ffffff", padx=20, pady=20, relief=tk.RAISED, borderwidth=2)
        main_frame.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        receipt_label = tk.Label(main_frame, text="Payment Receipt", font=("Arial", 20, "bold"), bg="#ffffff")
        receipt_label.pack(pady=10)

        customer_label = tk.Label(main_frame, text=f"Customer: {username}", font=("Arial", 14), bg="#ffffff")
        customer_label.pack(pady=5)

        total_label = tk.Label(main_frame, text=f"Total Price: ${total_price}", font=("Arial", 16), bg="#ffffff")
        total_label.pack(pady=5)

        received_label = tk.Label(main_frame, text=f"Amount Received: ${amount_received}", font=("Arial", 16), bg="#ffffff")
        received_label.pack(pady=5)

        change_label = tk.Label(main_frame, text=f"Change: ${change:.2f}", font=("Arial", 16, "bold"), bg="#ffffff")
        change_label.pack(pady=10)

    def add_request(self, username, email, datetime_combined):
        self.request_list_tree.insert("", "end", values=(username, email, datetime_combined))

    def edit_request(self):
        selected_item = self.request_list_tree.selection()
        if not selected_item:
            messagebox.showerror("Selection Error", "Please select a booking to edit.")
            return
        
        edit_window = customtkinter.CTkToplevel()
        edit_window.title("Edit Booking")
        edit_window.geometry("400x700")
        edit_window.configure(bg="#f0f0f0")

        # Title Label
        title_label = customtkinter.CTkLabel(edit_window, text="Edit Booking", font=("Arial", 20, "bold"), text_color="#6A4C93")
        title_label.pack(pady=10)

        # Frame for services
        service_frame = customtkinter.CTkFrame(edit_window, fg_color="transparent")
        service_frame.pack(pady=10)

        service_label = customtkinter.CTkLabel(service_frame, text="Select services:", font=("Arial", 14), text_color="#333333")
        service_label.pack(pady=5)
        
        service_vars = {service: tk.IntVar() for service in self.service_prices.keys()}
        for service, price in self.service_prices.items():
            customtkinter.CTkCheckBox(service_frame, text=f"{service} - ${price}", variable=service_vars[service], font=("Arial", 12), text_color="#555555").pack(anchor='w')

        package_label = customtkinter.CTkLabel(edit_window, text="Select Package:", font=("Arial", 14))
        package_label.pack(pady=5)

        self.package_var = tk.StringVar(value="None")
        package_options = ["None"] + list(self.packages.keys())
        package_combobox = ttk.Combobox(edit_window, textvariable=self.package_var, values=package_options, state='readonly', font=("Arial", 12))
        package_combobox.pack(pady=5)
        
        # Preferred Stylist Selection
        stylist_frame = customtkinter.CTkFrame(edit_window, fg_color="transparent")
        stylist_frame.pack(pady=10)

        stylist_label = customtkinter.CTkLabel(stylist_frame, text="Preferred Stylist:", font=("Arial", 14), text_color="#333333")
        stylist_label.pack(pady=5)

        stylist_var = tk.StringVar(value="A")  # Default value
        customtkinter.CTkRadioButton(stylist_frame, text="A", variable=stylist_var, value="A", font=("Arial", 12), text_color="#555555").pack(anchor='w')
        customtkinter.CTkRadioButton(stylist_frame, text="B", variable=stylist_var, value="B", font=("Arial", 12), text_color="#555555").pack(anchor='w')
        customtkinter.CTkRadioButton(stylist_frame, text="C", variable=stylist_var, value="C", font=("Arial", 12), text_color="#555555").pack(anchor='w')

        # Specifications Entry
        specifications_frame = customtkinter.CTkFrame(edit_window, fg_color="transparent")
        specifications_frame.pack(pady=10)

        specifications_label = customtkinter.CTkLabel(specifications_frame, text="Specifications:", font=("Arial", 14), text_color="#333333")
        specifications_label.pack(pady=5)

        specifications_entry = customtkinter.CTkEntry(specifications_frame, width=300, font=("Arial", 12))
        specifications_entry.pack(pady=5)

        def submit_edit():
            selected_services = [service for service, var in service_vars.items() if var.get()]
            total_price = sum(self.service_prices[service] for service in selected_services)
            package_price = 0
            
            if self.package_var.get() != "None":
                package_services, package_price = self.packages[self.package_var.get()]
                total_price += package_price
            
            stylist = stylist_var.get()
            specifications = specifications_entry.get()
            specifications_str = specifications if specifications else "None"
            
            # Update the appointment list tree with the new values
            self.appointment_list_tree.insert("", "end", values=self.request_list_tree.item(selected_item, "values") + (", ".join(selected_services), f"${total_price}", stylist, specifications_str, self.package_var.get()))
            self.request_list_tree.delete(selected_item)  # Remove the old entry
            edit_window.destroy()  # Close the edit window

        # Submit Button
        submit_button = customtkinter.CTkButton(edit_window, text="Submit", command=submit_edit, fg_color="#6A4C93", hover_color="#A17BCA", font=("Arial", 14, "bold"))
        submit_button.pack(pady=20)

    def remove_request(self):
        selected_item = self.request_list_tree.selection()
        if not selected_item:
            messagebox.showerror("Selection Error", "Please select a booking to remove.")
            return
        self.request_list_tree.delete(selected_item)

if __name__ == "__main__":
    root = customtkinter.CTk()
    staff_window = StaffWindow(root)
    BookingForm(staff_window)
    root.mainloop()