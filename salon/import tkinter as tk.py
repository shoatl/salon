import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
from datetime import datetime
from tkinter import messagebox
import pymysql

class ReceiptApp:
    def __init__(self):
        self.window= tk.Frame(page_frame)

        self.window.place(fill=tk.BOTH, expand= True)
        self.window = tk.Tk()
        self.window.title("BEOTIQUE E-Receipt")
        self.window.geometry("600x500")
        self.window.configure(bg="#212121")

        self.items = []
        
        # Initialize database
        self.conn = pymysql.connect('receipts.db')
        self.create_table()
        
        self.setup_ui()
    
    def create_table(self):
        c = self.conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS receipts
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                     item TEXT,
                     service TEXT,
                     quantity INTEGER,
                     price REAL)''')
        self.conn.commit()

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

            # Insert into database
            c = self.conn.cursor()
            c.execute("INSERT INTO receipts (item, service, quantity, price) VALUES (?, ?, ?, ?)", (item, service, quantity, price))
            self.conn.commit()
            
            self.item_combobox.set('')
            self.service_combobox.set('')
            self.quantity_combobox.set('')
            self.price_combobox.set('')
        else:
            messagebox.showerror("Input Error", "Please enter valid item, service, quantity, and price.")

    def generate_receipt(self):
        c = self.conn.cursor()
        c.execute("SELECT item, service, quantity, price FROM receipts")
        rows = c.fetchall()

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

        self.window.mainloop()
    
