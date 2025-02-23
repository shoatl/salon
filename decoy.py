import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import customtkinter

class BookingForm:
    def __init__(self, staff_window):
        self.staff_window = staff_window
        self.create_booking_form()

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
            self.staff_window.add_request(username, email, datetime_combined)
            self.data.destroy()
        else:
            messagebox.showerror("Input Error", "Please fill in all fields.")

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

        edit_button = tk.Button(frame, text="Edit", command=self.edit_request)
        edit_button.pack(pady=5)

        remove_button = tk.Button(frame, text="Remove", command=self.remove_request)
        remove_button.pack(pady=5)

        self.sections["request_list"] = frame

    def create_appointment_list(self):
        frame = tk.Frame(self.root)
        label = tk.Label(frame, text="Appointment List", font=("Arial", 16, "bold"))
        label.pack(pady=10)

        self.appointment_list_tree = ttk.Treeview(frame, columns=("Username", "Email", "Date & Time", "Service", "Total Price"), show="headings")
        for col in ("Username", "Email", "Date & Time", "Service", "Total Price"):
            self.appointment_list_tree.heading(col, text=col)
        self.appointment_list_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Button to send appointment details to ticketing system
        send_ticket_button = customtkinter.CTkButton(frame, text="Send to Ticketing System", command=self.send_to_ticketing_system)
        send_ticket_button.pack(pady=5)

        self.sections["appointment_list"] = frame

    def send_to_ticketing_system(self):
        selected_item = self.appointment_list_tree.selection()
        if not selected_item:
            messagebox.showerror("Selection Error", "Please select an appointment to send to the ticketing system.")
            return
        
        appointment_details = self.appointment_list_tree.item(selected_item, "values")
        ticket_description = f"Appointment for {appointment_details[0]} on {appointment_details[2]} for services: {appointment_details[3]}"
        
        # Add the ticket description to the ticketing system
        self.ticket_listbox.insert(tk.END, ticket_description)
        
        # Remove the selected appointment from the appointment list
        self.appointment_list_tree.delete(selected_item)
        
        messagebox.showinfo("Success", "Appointment details sent to ticketing system and removed from the appointment list.")

    def create_ticketing_system(self):
        frame = tk.Frame(self.root)
        label = tk.Label(frame, text="Ticketing System", font=("Arial", 16, "bold"))
        label.pack(pady=10)

        self.ticket_listbox = tk.Listbox(frame)
        self.ticket_listbox.pack(pady=10, fill=tk.BOTH)

        payment_button = customtkinter.CTkButton(frame, text="Process Payment", command=self.process_payment)
        payment_button.pack(pady=5)

        self.sections["ticketing_system"] = frame

    def add_request(self, username, email, datetime_combined):
        self.request_list_tree.insert("", "end", values=(username, email, datetime_combined))

    def edit_request(self):
        selected_item = self.request_list_tree.selection()
        if not selected_item:
            messagebox.showerror("Selection Error", "Please select a booking to edit.")
            return
        
        edit_window = tk.Toplevel()
        edit_window.title("Edit Booking")
        edit_window.geometry("400x500")  # Increased height for additional fields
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
        
        # Extracting the service details from the ticket description
        appointment_details = ticket_description.split(" for services: ")
        if len(appointment_details) < 2:
            messagebox.showerror("Error", "Invalid ticket format.")
            return
        
        services = appointment_details[1].split(", ")
        total_price = sum(self.service_prices[service] for service in services if service in self.service_prices)

        # Create a new window for the receipt
        self.show_receipt_window(appointment_details[0], services, total_price)

    def show_receipt_window(self, customer_name, services, total_price):
        receipt_window = tk.Toplevel(self.root)
        receipt_window.title("Payment Receipt")
        receipt_window.geometry("500x450")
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

  

        
if __name__ == "__main__":
    root = tk.Tk()
    staff_window = StaffWindow(root)
    BookingForm(staff_window)
    root.mainloop()