import tkinter as tk
import customtkinter
import tkinter.messagebox as messagebox
from PIL import Image, ImageTk
from tkcalendar import DateEntry

from database import Database

class WelcomeWindow:

        
    def main(self):
        # Initialize the main window
        self.root = customtkinter.CTk()
        customtkinter.set_appearance_mode("dark")
        
        self.root.title("Beautique Salon")
        self.root.geometry("1200x700")
        self.root.configure(fg_color="#241C1C")  # Rich dark background
        
        try:
            self.root.iconbitmap("Beauty Beoutique.ico")
        except:
            pass  # Skip if icon not found
            
        # Center window on screen
        window_width = 1200
        window_height = 700
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        position_x = int((screen_width - window_width) / 2)
        position_y = int((screen_height - window_height) / 2)
        self.root.geometry(f"{window_width}x{window_height}+{position_x}+{position_y}")
        
        # Primary brand color
        self.brand_color = "#8E5E8F"  # Rich purple shade
        self.accent_color = "#D4A5D9"  # Light purple accent
        self.dark_accent = "#3F2E40"  # Dark purple for hover effects
        
        # Create main content frame
        self.content_frame = customtkinter.CTkFrame(self.root, fg_color="#241C1C", corner_radius=0)
        self.content_frame.pack(fill="both", expand=True, padx=0, pady=0)
        
        # Create header
        self.create_header()
        
        # Create content sections
        self.create_hero_section()
        
        # Create footer
        self.create_footer()
        
        self.root.mainloop()

    def create_header(self):
        # Create gradient header
        header_frame = customtkinter.CTkFrame(self.root, fg_color=self.brand_color, corner_radius=0, height=70)
        header_frame.pack(fill="x", pady=(0,0))
        
        # Load logo image
        try:
            logo_img = Image.open("Beauty Beoutique.ico").convert("RGBA")
            logo_img = logo_img.resize((50, 50))
            self.logo = customtkinter.CTkImage(light_image=logo_img, dark_image=logo_img, size=(50, 50))
            
            logo_label = customtkinter.CTkLabel(
                header_frame, 
                image=self.logo, 
                text="BEAUTIQUE", 
                font=("Brush Script MT", 34, "bold"),
                text_color="#FFFFFF",
                compound="left",
                padx=10
            )
            logo_label.pack(side="left", padx=20, pady=10)
        except:
            logo_label = customtkinter.CTkLabel(
                header_frame, 
                text="BEAUTIQUE", 
                font=("Brush Script MT", 34, "bold"),
                text_color="#FFFFFF"
            )
            logo_label.pack(side="left", padx=20, pady=10)
        
        # Navigation menu
        nav_frame = customtkinter.CTkFrame(header_frame, fg_color="transparent")
        nav_frame.pack(side="right", padx=20)
        
        # Navigation buttons with elegant design
        nav_buttons = [
            ("HOME", self.show_homepage),
            ("SERVICES", self.show_services),
            ("GALLERY", self.show_gallery),
            ("ABOUT US", self.show_about_us),
        ]
        
        for text, command in nav_buttons:
            button = customtkinter.CTkButton(
                nav_frame, 
                text=text,
                font=("Helvetica", 14),
                fg_color="transparent", 
                text_color="#FFFFFF",
                hover_color=self.dark_accent,
                corner_radius=10,
                command=command
            )
            button.pack(side="left", padx=10, pady=15)

    def create_hero_section(self):
        # Create split hero section
        hero_frame = customtkinter.CTkFrame(self.content_frame, fg_color="transparent")
        hero_frame.pack(fill="both", expand=True, padx=30, pady=(20, 30))
        
        # Left section - Text content
        left_frame = customtkinter.CTkFrame(hero_frame, fg_color="transparent")
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 15))
        
        # Main headline with gradient text effect
        main_headline = customtkinter.CTkLabel(
            left_frame,
            text="FINE HANDS FOR\nSTUNNING BEAUTY",
            font=("Playfair Display", 60, "bold"),
            text_color="#FFFFFF"
        )
        main_headline.pack(anchor="w", pady=(50, 10))
        
        # Subheading
        services_text = customtkinter.CTkLabel(
            left_frame,
            text="✨ Hair Styling and Haircut\n✨ Facial Treatments\n✨ Manicure & Pedicure\n✨ Spa Treatments",
            font=("Helvetica", 18),
            text_color=self.accent_color,
            justify="left"
        )
        services_text.pack(anchor="w", pady=(10, 30))
        
        # Appointment button
        book_button = customtkinter.CTkButton(
            left_frame,
            text="BOOK YOUR APPOINTMENT",
            font=("Helvetica", 18, "bold"),
            fg_color=self.brand_color,
            hover_color=self.dark_accent,
            corner_radius=30,
            height=50,
            command=self.create_booking_form
        )
        book_button.pack(anchor="w", pady=(20, 0))
        
        # Right section - Image
        right_frame = customtkinter.CTkFrame(hero_frame, fg_color="transparent")
        right_frame.pack(side="right", fill="both", expand=True, padx=(15, 0))
        
        # Try loading the image
        try:
            hero_img = Image.open("pic1.png")
            self.hero_image = customtkinter.CTkImage(
                light_image=hero_img,
                dark_image=hero_img,
                size=(450, 500)
            )
            
            # Image with decorative frame
            image_frame = customtkinter.CTkFrame(
                right_frame, 
                fg_color=self.brand_color,
                corner_radius=20,
                border_width=2,
                border_color=self.accent_color
            )
            image_frame.pack(padx=20, pady=40)
            
            image_label = customtkinter.CTkLabel(
                image_frame,
                image=self.hero_image,
                text=""
            )
            image_label.pack(padx=10, pady=10)
        except:
            placeholder = customtkinter.CTkLabel(
                right_frame,
                text="Beauty Services\nImage",
                font=("Helvetica", 24),
                fg_color=self.brand_color,
                corner_radius=20,
                width=450,
                height=500
            )
            placeholder.pack(padx=20, pady=40)

    def create_footer(self):
        # Create footer with gradient
        footer_bg = customtkinter.CTkFrame(self.root, fg_color="#FFFFFF", corner_radius=0, height=150)
        footer_bg.pack(side="bottom", fill="x")
        
        # Tagline in center
        tagline_frame = customtkinter.CTkFrame(footer_bg, fg_color="transparent")
        tagline_frame.pack(side="top", fill="x", pady=(15, 10))
        
        tagline = customtkinter.CTkLabel(
            tagline_frame,
            text="SERVICE BEYOND EXPECTATION",
            font=("Georgia", 30, "bold"),
            text_color="#241C1C"
        )
        tagline.pack()
        
        # Contact information with icons
        contact_frame = customtkinter.CTkFrame(footer_bg, fg_color="transparent")
        contact_frame.pack(fill="x", pady=(0, 10))
        
        # Left - Address
        try:
            place_icon = Image.open("place.png")
            place_icon = customtkinter.CTkImage(place_icon, size=(30, 30))
            
            address_label = customtkinter.CTkLabel(
                contact_frame,
                text="123 Beauty St, Glamour City",
                font=("Helvetica", 14),
                text_color="#241C1C",
                image=place_icon,
                compound="left"
            )
            address_label.pack(side="left", padx=50)
        except:
            address_label = customtkinter.CTkLabel(
                contact_frame,
                text="📍 123 Beauty St, Glamour City",
                font=("Helvetica", 14),
                text_color="#241C1C"
            )
            address_label.pack(side="left", padx=50)
            
        # Right - Contact info
        try:
            comm_icon = Image.open("communicate.png")
            comm_icon = customtkinter.CTkImage(comm_icon, size=(30, 30))
            
            contact_label = customtkinter.CTkLabel(
                contact_frame,
                text="Email: info@beautique.com | Phone: (63) 958-7890",
                font=("Helvetica", 14),
                text_color="#241C1C",
                image=comm_icon,
                compound="left"
            )
            contact_label.pack(side="right", padx=50)
        except:
            contact_label = customtkinter.CTkLabel(
                contact_frame,
                text="📞 Email: info@beautique.com | Phone: (63) 958-7890",
                font=("Helvetica", 14),
                text_color="#241C1C"
            )
            contact_label.pack(side="right", padx=50)
        
        # Copyright info
        copyright_frame = customtkinter.CTkFrame(footer_bg, fg_color="transparent")
        copyright_frame.pack(side="bottom", fill="x", pady=(0, 10))
        
        copyright_label = customtkinter.CTkLabel(
            copyright_frame,
            text="© 2025 Beautique Salon. All rights reserved.",
            font=("Helvetica", 12),
            text_color="#666666"
        )
        copyright_label.pack()

    # Content display functions
    def clear_content(self):
        # Keep the main frame but clear all children except header and footer
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    def show_homepage(self):
        self.clear_content()
        self.create_hero_section()
        
    def show_services(self):
        self.clear_content()
        
        services_frame = customtkinter.CTkFrame(self.content_frame, fg_color="transparent")
        services_frame.pack(fill="both", expand=True, padx=40, pady=40)
        
        # Title
        title = customtkinter.CTkLabel(
            services_frame,
            text="OUR PREMIUM SERVICES",
            font=("Georgia", 36, "bold"),
            text_color="#FFFFFF"
        )
        title.pack(pady=(0, 30))
        
        # Services grid
        services = [
            {
                "name": "Hair Styling",
                "price": "From $50",
                "desc": "Professional haircuts, styling, coloring, and treatments"
            },
            {
                "name": "Facial Treatments or Make up",
                "price": "From $65",
                "desc": "Revitalizing facials, peels, and skin rejuvenation, special event makeup"
            },
            {
                "name": "Manicure & Pedicure",
                "price": "From $35",
                "desc": "Nail care, polish, and artistic nail designs"
            },
            {
                "name": "Spa Treatments",
                "price": "From $80",
                "desc": "Relaxing massages, body scrubs, and wellness packages"
            }
        ]
        
        grid_frame = customtkinter.CTkFrame(services_frame, fg_color="transparent")
        grid_frame.pack(fill="both", expand=True)
        
        # Create 2x2 grid
        row, col = 0, 0
        for service in services:
            # Create service card
            card = customtkinter.CTkFrame(
                grid_frame,
                fg_color=self.dark_accent,
                corner_radius=15,
                border_width=1,
                border_color=self.accent_color,
                width=450,
                height=200
            )
            card.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
            
            # Add service content
            name = customtkinter.CTkLabel(
                card,
                text=service["name"],
                font=("Georgia", 22, "bold"),
                text_color="#FFFFFF"
            )
            name.pack(anchor="w", padx=20, pady=(20, 5))
            
            price = customtkinter.CTkLabel(
                card,
                text=service["price"],
                font=("Helvetica", 18),
                text_color=self.accent_color
            )
            price.pack(anchor="w", padx=20, pady=(0, 10))
            
            desc = customtkinter.CTkLabel(
                card,
                text=service["desc"],
                font=("Helvetica", 16),
                text_color="#DDDDDD"
            )
            desc.pack(anchor="w", padx=20, pady=(0, 10))
            
            book_btn = customtkinter.CTkButton(
                card,
                text="BOOK NOW",
                font=("Helvetica", 14),
                fg_color=self.brand_color,
                hover_color=self.dark_accent,
                corner_radius=20,
                command=self.create_booking_form
            )
            book_btn.pack(anchor="w", padx=20, pady=(10, 15))
            
            # Update grid position
            col += 1
            if col > 1:
                col = 0
                row += 1
                
        # Configure grid weights
        grid_frame.grid_columnconfigure(0, weight=1)
        grid_frame.grid_columnconfigure(1, weight=1)
        grid_frame.grid_rowconfigure(0, weight=1)
        grid_frame.grid_rowconfigure(1, weight=1)
        
    def show_gallery(self):
        self.clear_content()  # Clear previous content

        # Create a frame for the gallery content
        gallery_frame = customtkinter.CTkFrame(self.content_frame, fg_color="transparent")
        gallery_frame.pack(fill="both", expand=True, padx=40, pady=40)

        # Title
        title = customtkinter.CTkLabel(
            gallery_frame,
            text="OUR GALLERY",
            font=("Georgia", 36, "bold"),
            text_color="#FFFFFF"
        )
        title.pack(pady=(0, 30))

        # Create a grid for gallery images
        grid_frame = customtkinter.CTkFrame(gallery_frame, fg_color="transparent")
        grid_frame.pack(fill="both", expand=True)

        # Sample gallery - normally would load actual images
        gallery_items = [
            "Hair Styling", "Facial Treatments", "Manicure",
            "Pedicure", "Spa Services", "Makeup"
        ]

        # Create a 2x3 grid for gallery
        row, col = 0, 0
        for item in gallery_items:
            img_frame = customtkinter.CTkFrame(
                grid_frame,
                fg_color=self.dark_accent,
                corner_radius=15,
                border_width=1,
                border_color=self.accent_color,
                width=350,
                height=250
            )
            img_frame.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

            # Try to load a placeholder image, or create a text placeholder
            try:
                self.gallery_img = customtkinter.CTkImage(
                    light_image=Image.open("pic1.png"),  # Would use different images
                    dark_image=Image.open("pic1.png"),
                    size=(330, 190)
                )

                img_label = customtkinter.CTkLabel(
                    img_frame,
                    image=self.gallery_img,
                    text=""
                )
                img_label.pack(padx=10, pady=(10, 5))
            except:
                placeholder = customtkinter.CTkLabel(
                    img_frame,
                    text="Gallery Image",
                    font=("Helvetica", 18),
                    fg_color=self.brand_color,
                    corner_radius=10,
                    width=330,
                    height=190
                )
                placeholder.pack(padx=10, pady=(10, 5))

            caption = customtkinter.CTkLabel(
                img_frame,
                text=item,
                font=("Georgia", 16),
                text_color="#FFFFFF"
            )
            caption.pack(pady=(0, 10))

            col += 1
            if col > 2:
                col = 0
                row += 1

        # Configure grid weights
        for i in range(3):
            grid_frame.grid_columnconfigure(i, weight=1)
        for i in range(2):
            grid_frame.grid_rowconfigure(i, weight=1)

        # Ensure footer is packed after the gallery frame
        self.create_footer()  # Call to create footer after gallery content

    def show_about_us(self):
        self.clear_content()
        
        about_frame = customtkinter.CTkFrame(self.content_frame, fg_color="transparent")
        about_frame.pack(fill="both", expand=True, padx=40, pady=40)
        
        title = customtkinter.CTkLabel(
            about_frame,
            text="ABOUT BEAUTIQUE",
            font=("Georgia", 36, "bold"),
            text_color="#FFFFFF"
        )
        title.pack(pady=(0, 30))
        
        content_frame = customtkinter.CTkFrame(about_frame, fg_color="transparent")
        content_frame.pack(fill="both", expand=True)
        
        left_frame = customtkinter.CTkFrame(content_frame, fg_color="transparent")
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 20))
        
        story_title = customtkinter.CTkLabel(
            left_frame,
            text="Our Story",
            font=("Georgia", 24, "bold"),
            text_color=self.accent_color
        )
        story_title.pack(anchor="w", pady=(0, 10))
        
        story_text = """Beautique was founded in 2020 with a passion for bringing exceptional beauty services to our community. 
            
    Our salon combines luxury and expertise to deliver treatments that not only enhance your appearance but also promote wellness and self-care.

    We believe that beauty is about feeling confident and celebrating your unique features. Our dedicated team of professionals stays at the forefront of beauty trends and techniques to provide you with the best service possible."""
        
        story = customtkinter.CTkLabel(
            left_frame,
            text=story_text,
            font=("Helvetica", 16),
            text_color="#FFFFFF",
            justify="left",
            wraplength=500
        )
        story.pack(anchor="w", pady=(0, 20))
        
        right_frame = customtkinter.CTkFrame(content_frame, fg_color="transparent")
        right_frame.pack(side="right", fill="both", expand=True, padx=(20, 0))
        
        team_title = customtkinter.CTkLabel(
            right_frame,
            text="Our Team",
            font=("Georgia", 24, "bold"),
            text_color=self.accent_color
        )
        team_title.pack(anchor="w", pady=(0, 20))
        
        team_members = [
            {"name": "Vice Johnson", "role": "Founder & Lead Stylist"},
            {"name": "Michael Chen lee", "role": "Senior Beautician"},
            {"name": "Shanechu  turo", "role": "Nail Art Specialist"}
        ]
        
        for member in team_members:
            member_frame = customtkinter.CTkFrame(
                right_frame,
                fg_color=self.dark_accent,
                corner_radius=10,
                border_width=1,
                border_color=self.accent_color
            )
            member_frame.pack(fill="x", pady=10)
            
            name = customtkinter.CTkLabel(
                member_frame,
                text=member["name"],
                font=("Georgia", 18, "bold"),
                text_color="#FFFFFF"
            )
            name.pack(anchor="w", padx=15, pady=(15, 5))
            
            role = customtkinter.CTkLabel(
                member_frame,
                text=member["role"],
                font=("Helvetica", 16),
                text_color=self.accent_color
            )
            role.pack(anchor="w", padx=15, pady=(0, 15))



    def create_booking_form(self):
        # Create a new window for booking with additional fields

        booking_window = customtkinter.CTkToplevel(self.root)
        booking_window.title("Book Your Appointment")
        booking_window.geometry("600x700")
        booking_window.configure(fg_color="#241C1C")
        
        # Center the window
        window_width = 600
        window_height = 700
        screen_width = booking_window.winfo_screenwidth()
        screen_height = booking_window.winfo_screenheight()
        position_x = int((screen_width - window_width) / 2)
        position_y = int((screen_height - window_height) / 2)
        booking_window.geometry(f"{window_width}x{window_height}+{position_x}+{position_y}")
        
        # Make sure the grid system expands properly
        booking_window.grid_columnconfigure(0, weight=1)
        booking_window.grid_columnconfigure(1, weight=1)
        
        # Heading
        heading = customtkinter.CTkLabel(
            booking_window,
            text="Book Your Beauty Session",
            font=("Georgia", 28, "bold"),
            text_color="#FFFFFF"
        )
        heading.grid(row=0, column=0, columnspan=2, pady=(30, 10))
        
        subheading = customtkinter.CTkLabel(
            booking_window,
            text="Fill out the form below to schedule your appointment",
            font=("Helvetica", 16),
            text_color=self.accent_color
        )
        subheading.grid(row=1, column=0, columnspan=2, pady=(0, 30))
        
        # Create form
        form_frame = customtkinter.CTkFrame(
            booking_window,
            fg_color=self.dark_accent,
            corner_radius=15,
            border_width=1,
            border_color=self.accent_color
        )
        form_frame.grid(row=2, column=0, columnspan=2, padx=40, pady=20, sticky="nsew")
        
        # Configure form_frame grid
        form_frame.grid_columnconfigure(0, weight=1)
        form_frame.grid_columnconfigure(1, weight=3)
        
        # Personal Information
        personal_info = customtkinter.CTkLabel(
            form_frame,
            text="Personal Information",
            font=("Georgia", 18, "bold"),
            text_color="#FFFFFF"
        )
        personal_info.grid(row=0, column=0, columnspan=2, sticky="w", padx=20, pady=(20, 10))
        
        # Name
        name_label = customtkinter.CTkLabel(
            form_frame,
            text="Full Name",
            font=("Helvetica", 14),
            text_color="#FFFFFF"
        )
        name_label.grid(row=1, column=0, sticky="w", padx=20, pady=(10, 0))
        
        name_entry = customtkinter.CTkEntry(
            form_frame,
            placeholder_text="Enter your full name",
            font=("Helvetica", 14),
            width=400,
            height=40,
            corner_radius=8,
            border_color=self.accent_color
        )
        name_entry.grid(row=1, column=1, padx=(0, 20), pady=(5, 10), sticky="we")
        
        # Email
        email_label = customtkinter.CTkLabel(
            form_frame,
            text="Email Address",
            font=("Helvetica", 14),
            text_color="#FFFFFF"
        )
        email_label.grid(row=3, column=0, sticky="w", padx=20, pady=(10, 0))
        
        email_entry = customtkinter.CTkEntry(
            form_frame,
            placeholder_text="Enter your email address",
            font=("Helvetica", 14),
            width=400,
            height=40,
            corner_radius=8,
            border_color=self.accent_color
        )
        email_entry.grid(row=3, column=1, padx=(0, 20), pady=(5, 10), sticky="we")
        
        # Date and Time
        datetime_label = customtkinter.CTkLabel(
            form_frame,
            text="Preferred Date and Time",
            font=("Georgia", 18, "bold"),
            text_color="#FFFFFF"
        )
        datetime_label.grid(row=5, column=0, columnspan=2, sticky="w", padx=20, pady=(20, 10))
        
        # Date picker using tkcalendar
        date_label = customtkinter.CTkLabel(
            form_frame,
            text="Date",
            font=("Helvetica", 14),
            text_color="#FFFFFF"
        )
        date_label.grid(row=6, column=0, sticky="w", padx=20, pady=(10, 0))
        
        # Import tkcalendar's DateEntry
        try:
            from tkcalendar import DateEntry
            
            # Create a frame to host the DateEntry widget
            date_frame = tk.Frame(form_frame, bg=self.dark_accent)
            date_frame.grid(row=6, column=1, padx=(0, 20), pady=(5, 10), sticky="we")
            
            date_entry = DateEntry(
                date_frame,
                font=("Helvetica", 14),
                width=20,
                background=self.brand_color,
                foreground='white',
                borderwidth=2,
                date_pattern='MM/dd/yyyy'
            )
            date_entry.pack(fill="both", expand=True)
        except ImportError:
            # Fallback if tkcalendar is not installed
            date_entry = customtkinter.CTkEntry(
                form_frame,
                placeholder_text="MM/DD/YYYY",
                font=("Helvetica", 14),
                width=400,
                height=40,
                corner_radius=8,
                border_color=self.accent_color
            )
            date_entry.grid(row=6, column=1, padx=(0, 20), pady=(5, 10), sticky="we")
        
        # Time picker
        time_label = customtkinter.CTkLabel(
            form_frame,
            text="Time",
            font=("Helvetica", 14),
            text_color="#FFFFFF"
        )
        time_label.grid(row=7, column=0, sticky="w", padx=20, pady=(10, 0))

        # Generate organized time slots
        morning_slots = [f"{hour}:00 AM" for hour in range(8, 12)]
        afternoon_slots = [f"{12}:00 PM"] + [f"{hour-12}:00 PM" for hour in range(13, 18)]
        time_slots = morning_slots + afternoon_slots  # Combine morning and afternoon slots

        # Create a StringVar for the selected time
        time_var = customtkinter.StringVar(value=time_slots[0])

        # Create the dropdown menu for time selection
        time_dropdown = customtkinter.CTkOptionMenu(
            form_frame,
            values=time_slots,
            variable=time_var,
            font=("Helvetica", 14),
            dropdown_font=("Helvetica", 14),
            width=400,
            height=40,
            corner_radius=8,
            fg_color=self.brand_color,
            button_color=self.dark_accent,
            button_hover_color=self.accent_color
        )
        time_dropdown.grid(row=7, column=1, padx=(0, 20), pady=(5, 20), sticky="we")
        
        def on_submit():  # Validation
            username = name_entry.get().strip()
            email = email_entry.get().strip()

            # Get date based on widget type
            try:
                date = date_entry.get()
            except:
                date = date_entry.get_date().strftime("%m/%d/%Y")
            
            if not username:
                messagebox.showerror("Error", "Please enter your full name.")
                return
            if not email or "@" not in email or "." not in email.split("@")[-1]:
                messagebox.showerror("Error", "Please enter a valid email address.")
                return
            
            # Check if email exists in the database
            db = Database()
            if not db.is_email_exists(email):
                messagebox.showerror("Error", "Email not found in our Beautique. Please use a registered email or register first.")
                return
            
            # Add booking to the database
            db.add_booking(username, email, date, time_var.get())  # Ensure this matches the method definition
            
            # Show confirmation message
            for widget in booking_window.winfo_children():
                widget.destroy()
            
            success_frame = customtkinter.CTkFrame(
                booking_window,
                fg_color="transparent"
            )
            success_frame.pack(expand=True, fill="both")
            
            success_icon = "✓"  # Unicode checkmark
            
            success_label = customtkinter.CTkLabel(
                success_frame,
                text=success_icon,
                font=("Arial", 80),
                text_color=self.brand_color
            )
            success_label.pack(pady=(100, 20))
            
            thank_you = customtkinter.CTkLabel(
                success_frame,
                text="Booking Confirmed!",
                font=("Georgia", 32, "bold"),
                text_color="#FFFFFF"
            )
            thank_you.pack(pady=(0, 20))
            
            message = customtkinter.CTkLabel(
                success_frame,
                text=f"Thank you {username}! Your appointment has been scheduled for:\n{date} at {time_var.get()}",
                font=("Helvetica", 16),
                text_color="#FFFFFF"
            )
            message.pack(pady=10)
            
            confirmation = customtkinter.CTkLabel(
                success_frame,
                text="A confirmation email has been sent to your inbox.\nWe look forward to seeing you!",
                font=("Helvetica", 14),
                text_color=self.accent_color
            )
            confirmation.pack(pady=10)
            
            close_button = customtkinter.CTkButton(
                success_frame,
                text="Close",
                font=("Helvetica", 16),
                fg_color=self.brand_color,
                hover_color=self.dark_accent,
                corner_radius=30,
                command=booking_window.destroy
            )
            close_button.pack(pady=30)

        # Submit button with validation
        submit_button = customtkinter.CTkButton(
            form_frame,
            text="SUBMIT",
            font=("Helvetica", 16),
            fg_color=self.brand_color,
            hover_color=self.dark_accent,
            corner_radius=30,
            command=on_submit
        )
        submit_button.grid(row=8, column=0, columnspan=2, pady=30)
