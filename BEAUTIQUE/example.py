import customtkinter
import tkinter as tk
from tkinter import messagebox, ttk
import mysql.connector
from database import Database
from datetime import datetime
from tkcalendar import DateEntry
import os

class StaffWindow:
    def __init__(self, root=None):
        self.root = root
        if self.root is None:
            self.root = customtkinter.CTk()
        self.root.title("Salon Staff Window")
        self.root.geometry("1200x800")
        self.root.configure(bg="#2E2E2E")

        self.sections = {}
        self.last_receipt_id = self.load_last_receipt_id()

        self.service_prices = {
            "Haircut": 30,
            "Makeup": 50,
            "Facial Treatment": 40,
            "Manicure": 25,
            "Hair Color": 60,
            "Foot Spa": 35
        }

        self.create_header()
        self.create_navigation()
        self.create_inquiry_list()
        self.create_walk_in_list()
        self.create_appointment_list()
        self.create_payment_section()
        self.show_section("inquiry_list")

    def create_header(self):
        header = customtkinter.CTkFrame(self.root, height=60, fg_color="#6A4C93")
        header.pack(fill=tk.X)
        title = customtkinter.CTkLabel(header, text="Salon Staff Window", fg_color="transparent", text_color="white", font=("Arial", 24, "bold"))
        title.pack(pady=15)

    def create_navigation(self):
        nav = customtkinter.CTkFrame(self.root, height=50, fg_color="#6A4C93")
        nav.pack(fill=tk.X)
        self.create_button(nav, "Inquiry List", lambda: self.show_section("inquiry_list"))
        self.create_button(nav, "Walk-In", lambda: self.show_section("walk_in_list"))
        self.create_button(nav, "Appointment List", lambda: self.show_section("appointment_list"))
        self.create_button(nav, "Payment", lambda: self.show_section("payment"))
        self.create_button(nav, "Logout", self.logout)

    def create_button(self, parent, text, command):
        button = customtkinter.CTkButton(parent, text=text, command=command, fg_color="#A17BCA", hover_color="#6A4C93", font=("Arial", 14, "bold"), width=150, height=40)
        button.pack(side=tk.LEFT, padx=10)

    def show_section(self, section):
        for sec in self.sections.values():
            sec.pack_forget()
        self.sections[section].pack(expand=True, fill=tk.BOTH, padx=20, pady=20)

    def create_inquiry_list(self):
        self.current_inquiries = self.fetch_inquiries_from_db()
        frame = customtkinter.CTkFrame(self.root, fg_color="#3E3E3E", corner_radius=15)
        label = customtkinter.CTkLabel(frame, text="Inquiry List", font=("Arial", 20, "bold"), text_color="white")
        label.pack(pady=10)

        self.create_date_filter(frame)
        self.create_search_frame(frame)
        self.create_inquiry_treeview(frame)
        self.create_inquiry_buttons(frame)

        self.sections["inquiry_list"] = frame
        self.populate_inquiry_list()

    def create_date_filter(self, parent):
        filter_frame = customtkinter.CTkFrame(parent, fg_color="transparent")
        filter_frame.pack(pady=10)

        filter_label = customtkinter.CTkLabel(filter_frame, text="Filter by Date:", font=("Arial", 14), text_color="white")
        filter_label.pack(side=tk.LEFT, padx=5)

        self.filter_date_entry = DateEntry(filter_frame, date_pattern="yyyy-mm-dd", width=12, font=("Arial", 12))
        self.filter_date_entry.pack(side=tk.LEFT, padx=5)

        filter_button = customtkinter.CTkButton(filter_frame, text="Filter", command=self.filter_inquiries, fg_color="#6A4C93",
            hover_color="#A17BCA",
            font=("Montserrat", 14, "bold"),
            corner_radius=20)
        filter_button.pack(side=tk.LEFT, padx=5)

    def create_search_frame(self, parent):
        search_frame = customtkinter.CTkFrame(parent, fg_color="transparent")
        search_frame.pack(pady=10)

        self.search_entry = customtkinter.CTkEntry(search_frame, width=300, placeholder_text="Search by Username, Email, or Date", font=("Arial", 14))
        self.search_entry.pack(side=tk.LEFT, padx=10)

        search_button = customtkinter.CTkButton(search_frame, text="Search", command=self.search_inquiry, fg_color="#6A4C93",
            hover_color="#A17BCA",
            font=("Montserrat", 14, "bold"),
            corner_radius=20)
        search_button.pack(side=tk.LEFT)

    def create_inquiry_treeview(self, parent):
        self.inquiry_list_tree = ttk.Treeview(parent, columns=("ID", "Username", "Email", "Date", "Time"), show="headings", style="Custom.Treeview")

        for col in ("ID", "Username", "Email", "Date", "Time"):
            self.inquiry_list_tree.heading(col, text=col)

        style = ttk.Style()
        style.theme_use("default")  # Ensure the default theme is used as a basis
        style.configure("Custom.Treeview",
                        background="#3E3E3E",  # Slightly lighter than the frame
                        foreground="white",
                        fieldbackground="#3E3E3E",  # Correct option for background
                        bordercolor="black",  # Optional border color
                        borderwidth=0)  # Remove border

        style.map("Custom.Treeview",
                  background=[("selected", "#A17BCA")],
                  foreground=[("selected", "white")])

        self.inquiry_list_scrollbar_y = ttk.Scrollbar(parent, orient="vertical", command=self.inquiry_list_tree.yview)
        self.inquiry_list_scrollbar_x = ttk.Scrollbar(parent, orient="horizontal", command=self.inquiry_list_tree.xview)

        self.inquiry_list_tree.configure(yscrollcommand=self.inquiry_list_scrollbar_y.set, xscrollcommand=self.inquiry_list_scrollbar_x.set)

        self.inquiry_list_tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        self.inquiry_list_scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.inquiry_list_scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)

    def create_inquiry_buttons(self, parent):
        button_frame = customtkinter.CTkFrame(parent, fg_color="transparent")
        button_frame.pack(pady=10)

        approval_button = customtkinter.CTkButton(button_frame, text="Approve", command=self.approve_inquiry, fg_color="#6A4C93",
            hover_color="#A17BCA",
            font=("Montserrat", 14, "bold"),
            corner_radius=20)
        approval_button.pack(side=tk.LEFT, padx=10)

        remove_button = customtkinter.CTkButton(button_frame, text="Remove", command=self.remove_inquiry, fg_color="#6A4C93",
            hover_color="#A17BCA",
            font=("Montserrat", 14, "bold"),
            corner_radius=20)
        remove_button.pack(side=tk.LEFT)

    def fetch_inquiries_from_db(self):
        try:
            connection = Database.create_db_connection()
            cursor = connection.cursor()
            cursor.execute("SELECT id, username, email, date, time FROM bookings")
            inquiries = cursor.fetchall()
            cursor.close()
            connection.close()
            return [{"id": row[0], "username": row[1], "email": row[2], "date": row[3], "time": row[4]} for row in inquiries]
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"Error: {err}")
            return []

    def filter_inquiries(self):
        selected_date = self.filter_date_entry.get()
        self.inquiry_list_tree.delete(*self.inquiry_list_tree.get_children())

        try:
            connection = Database.create_db_connection()
            cursor = connection.cursor()
            cursor.execute("SELECT id, username, email, date, time FROM bookings WHERE date = %s", (selected_date,))
            results = cursor.fetchall()
            cursor.close()
            connection.close()

            for row in results:
                self.inquiry_list_tree.insert("", "end", values=row)
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"Error: {err}")
        except Exception as e:
            messagebox.showerror("Error", f"An unexpected error occurred: {e}")

    def search_inquiry(self):
        search_term = self.search_entry.get().lower()
        for item in self.inquiry_list_tree.get_children():
            values = self.inquiry_list_tree.item(item, "values")
            if any(search_term in str(value).lower() for value in values):
                self.inquiry_list_tree.selection_set(item)
                self.inquiry_list_tree.see(item)
            else:
                self.inquiry_list_tree.selection_remove(item)

    def create_walk_in_list(self):
        frame = customtkinter.CTkFrame(self.root, fg_color="#3E3E3E", corner_radius=15)

        label = customtkinter.CTkLabel(frame, text="Walk-In Services", font=("Arial", 20, "bold"), text_color="white")
        label.pack(pady=10)

        self.walk_in_client_name_entry = self.create_entry_with_icon(frame, "Client Name:", "Enter client name", "👤", 14)
        self.walk_in_service_vars = self.create_service_selection(frame)
        self.walk_in_specifications_entry = self.create_specifications_entry(frame)
        self.stylist_combobox = self.create_stylist_selection(frame)
        self.create_submit_button(frame)

        self.sections["walk_in_list"] = frame

    def create_entry_with_icon(self, parent, label_text, placeholder, icon_text, font_size):
        input_frame = customtkinter.CTkFrame(parent, fg_color="transparent")
        input_frame.pack(pady=10, fill="x")

        icon_label = customtkinter.CTkLabel(input_frame, text=icon_text, font=("Segoe UI Emoji", font_size), width=30, text_color="white")
        icon_label.pack(side="left")

        entry = customtkinter.CTkEntry(input_frame, placeholder_text=placeholder, font=("Montserrat", 14), fg_color="#404040", border_color="#6A4C93", text_color="white", width=250, height=40)
        entry.pack(side="left", fill="x", expand=True)

        return entry

    def create_service_selection(self, parent):
        services_card = customtkinter.CTkFrame(parent, fg_color="#404040", corner_radius=10)
        services_card.pack(pady=10, fill="x", padx=20)

        services_title = customtkinter.CTkLabel(services_card, text="✨ Select Services", font=("Montserrat", 16, "bold"), text_color="#A17BCA")
        services_title.pack(pady=5)

        scroll_frame = customtkinter.CTkScrollableFrame(services_card, height=150, fg_color="#404040")
        scroll_frame.pack(fill="both", expand=True, padx=10)

        service_vars = {service: tk.IntVar() for service in self.service_prices.keys()}
        for service, var in service_vars.items():
            service_check = customtkinter.CTkCheckBox(scroll_frame, text=f"{service} ➔ ${self.service_prices[service]}", variable=var, font=("Montserrat", 12), checkbox_width=20, checkbox_height=20, border_color="#6A4C93", hover_color="#A17BCA", fg_color="#6A4C93", text_color="white")
            service_check.pack(anchor="w", pady=3)

        return service_vars

    def create_stylist_selection(self, parent):
        stylist_frame = customtkinter.CTkFrame(parent, fg_color="transparent")
        stylist_frame.pack(pady=10, fill="x")

        customtkinter.CTkLabel(
            stylist_frame,
            text="Preferred Stylist:",
            font=("Arial", 14),
            text_color="white"
        ).pack(side="left", padx=(0, 5))

        self.stylist_var = tk.StringVar(value="Select Stylist")
        stylist_combobox = customtkinter.CTkComboBox(
            stylist_frame,
            variable=self.stylist_var,
            values=["None"] + self.get_stylist_options(),
            font=("Arial", 14),
            dropdown_font=("Arial", 12),
            button_color="#6A4C93",
            border_color="#6A4C93",
            dropdown_hover_color="#A17BCA",
            text_color="white",
            width=250
        )
        stylist_combobox.pack(side="left", fill="x", expand=True)

        return stylist_combobox

    def get_stylist_options(self):
        try:
            connection = Database.create_db_connection()
            cursor = connection.cursor()
            cursor.execute("SELECT name, availability FROM stylists")
            stylists = cursor.fetchall()
            cursor.close()
            connection.close()

            options = []
            for stylist in stylists:
                name = stylist[0]
                availability = stylist[1]
                if availability:
                    options.append(f"{name} - Available")
                else:
                    options.append(f"{name} - Busy")
            return options
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"Error: {err}")
            return []

    def create_specifications_entry(self, parent):
        specs_frame = customtkinter.CTkFrame(parent, fg_color="transparent")
        specs_frame.pack(pady=10, fill="x")

        customtkinter.CTkLabel(specs_frame, text="Specifications:", font=("Arial", 14), text_color="white").pack(anchor="w")

        self.specifications_entry = customtkinter.CTkTextbox(
            specs_frame,
            height=80,
            width=300,
            font=("Arial", 12),
            fg_color="#404040",
            border_color="#6A4C93",
            text_color="white"
        )
        self.specifications_entry.pack(fill="x")

        self.char_counter = customtkinter.CTkLabel(specs_frame, text="0/200", text_color="#808080", font=("Arial", 10))
        self.char_counter.pack(anchor="e")

        self.specifications_entry.bind("<KeyRelease>", lambda event: self.update_char_counter())
        return specs_frame

    def update_char_counter(self):
        text = self.specifications_entry.get("1.0", "end-1c")
        self.char_counter.configure(text=f"{len(text)}/200")
        if len(text) >= 190:
            self.char_counter.configure(text_color="#FF5555")
        else:
            self.char_counter.configure(text_color="#808080")

    def create_submit_button(self, parent):
        submit_button = customtkinter.CTkButton(
            parent,
            text="Confirm Walk-In",
            command=self.confirm_walk_in,
            fg_color="#6A4C93",
            hover_color="#A17BCA",
            font=("Montserrat", 14, "bold"),
            corner_radius=20,
            width=200,
            height=45
        )
        submit_button.pack(pady=15)

    def confirm_walk_in(self):
        client_name = self.walk_in_client_name_entry.get()
        selected_services = [service for service, var in self.walk_in_service_vars.items() if var.get()]
        total_price = sum(self.service_prices[service] for service in selected_services)
        specifications = self.specifications_entry.get("1.0", "end-1c").strip()
        stylist = self.stylist_var.get()

        if not client_name:
            messagebox.showerror("Input Error", "Please enter the client's name.")
            return
        if not selected_services:
            messagebox.showerror("Input Error", "Please select at least one service.")
            return

        if stylist == "Select Stylist":
            stylist = "N/A"

        message = f"Client: {client_name}\nServices: {', '.join(selected_services)}\nStylist: {stylist}\nSpecifications: {specifications}\nTotal: ${total_price}"
        if messagebox.askokcancel("Confirm Walk-In", message):
            self.add_walk_in_to_appointments(client_name, selected_services, stylist, specifications, total_price)
            self.clear_walk_in_fields()

    def clear_walk_in_fields(self):
        self.walk_in_client_name_entry.delete(0, tk.END)
        for var in self.walk_in_service_vars.values():
            var.set(0)
        self.specifications_entry.delete("1.0", tk.END)
        self.stylist_var.set("Select Stylist")
        self.update_char_counter()

    def add_walk_in_to_appointments(self, client_name, selected_services, stylist, specifications, total_price):
        specifications_str = specifications if specifications else "None"

        self.appointment_list_tree.insert("", "end", values=(
            client_name,
            ", ".join(selected_services),
            stylist,
            specifications_str,
            f"${total_price}",
            "Scheduled" # Or any default status
        ))
        messagebox.showinfo("Success", "Walk-in appointment added!")

    def create_appointment_list(self):
        frame = customtkinter.CTkFrame(self.root, fg_color="#3E3E3E", corner_radius=15)
        label = customtkinter.CTkLabel(frame, text="Appointments", font=("Arial", 20, "bold"), text_color="white")
        label.pack(pady=10)

        self.appointment_list_tree = ttk.Treeview(
            frame,
            columns=("Client Name", "Services", "Stylist", "Specifications", "Price", "Status"),
            show="headings",
            style="Custom.Treeview"
        )

        for col in ("Client Name", "Services", "Stylist", "Specifications", "Price", "Status"):
            self.appointment_list_tree.heading(col, text=col)

        style = ttk.Style()
        style.configure("Custom.Treeview",
                        background="#3E3E3E",
                        foreground="white",
                        fieldbackground="#3E3E3E",
                        bordercolor="black",
                        borderwidth=0)
        style.map("Custom.Treeview",
                  background=[("selected", "#A17BCA")],
                  foreground=[("selected", "white")])

        self.appointment_list_scrollbar_y = ttk.Scrollbar(frame, orient="vertical", command=self.appointment_list_tree.yview)
        self.appointment_list_scrollbar_x = ttk.Scrollbar(frame, orient="horizontal", command=self.appointment_list_tree.xview)

        self.appointment_list_tree.configure(yscrollcommand=self.appointment_list_scrollbar_y.set, xscrollcommand=self.appointment_list_scrollbar_x.set)

        self.appointment_list_tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        self.appointment_list_scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.appointment_list_scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)

        self.sections["appointment_list"] = frame

    def create_payment_section(self):
        frame = customtkinter.CTkFrame(self.root, fg_color="#3E3E3E", corner_radius=15)
        label = customtkinter.CTkLabel(frame, text="Payment Processing", font=("Arial", 20, "bold"), text_color="white")
        label.pack(pady=10)
        self.sections["payment"] = frame

    def load_last_receipt_id(self):
        return 0

    def logout(self):
        if messagebox.askokcancel("Logout", "Are you sure you want to logout?"):
            self.root.destroy()

    def approve_inquiry(self):
        selected_item = self.inquiry_list_tree.selection()
        if not selected_item:
            messagebox.showinfo("Selection Required", "Please select an inquiry to approve.")
            return

        inquiry_id = self.inquiry_list_tree.item(selected_item, 'values')[0]
        username = self.inquiry_list_tree.item(selected_item, 'values')[1]
        email = self.inquiry_list_tree.item(selected_item, 'values')[2]
        date = self.inquiry_list_tree.item(selected_item, 'values')[3]
        time = self.inquiry_list_tree.item(selected_item, 'values')[4]

        try:
            connection = Database.create_db_connection()
            cursor = connection.cursor()

            insert_sql = """
                INSERT INTO appointments (client_name, services, stylist, specifications, price, status, date, time)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            values = (username, "Default Service", "Default Stylist", "No Specs", "$0", "Pending", date, time)
            cursor.execute(insert_sql, values)

            delete_sql = "DELETE FROM bookings WHERE id = %s"
            cursor.execute(delete_sql, (inquiry_id,))

            connection.commit()
            messagebox.showinfo("Success", "Inquiry approved and moved to appointments!")

            self.current_inquiries = self.fetch_inquiries_from_db()
            self.populate_inquiry_list()
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"Error: {err}")
        finally:
            if connection:
                cursor.close()
                connection.close()

    def remove_inquiry(self):
        selected_item = self.inquiry_list_tree.selection()
        if not selected_item:
            messagebox.showinfo("Selection Required", "Please select an inquiry to remove.")
            return

        inquiry_id = self.inquiry_list_tree.item(selected_item, 'values')[0]

        if not messagebox.askokcancel("Confirm Removal", "Are you sure you want to remove this inquiry?"):
            return

        try:
            connection = Database.create_db_connection()
            cursor = connection.cursor()

            sql = "DELETE FROM bookings WHERE id = %s"
            cursor.execute(sql, (inquiry_id,))

            connection.commit()
            messagebox.showinfo("Success", "Inquiry removed successfully!")

            self.current_inquiries = self.fetch_inquiries_from_db()
            self.populate_inquiry_list()
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"Error: {err}")
        finally:
            if connection:
                cursor.close()
                connection.close()

    def populate_inquiry_list(self):
        for item in self.inquiry_list_tree.get_children():
            self.inquiry_list_tree.delete(item)

        for inquiry in self.current_inquiries:
            self.inquiry_list_tree.insert("", "end", values=(
                inquiry["id"],
                inquiry["username"],
                inquiry["email"],
                inquiry["date"],
                inquiry["time"]
            ))

if __name__ == "__main__":
    app = customtkinter.CTk()
    staff_window = StaffWindow(app)
    app.mainloop()
