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

if __name__ == "__main__":
    WelcomeWindow().main()