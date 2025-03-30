import logging
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkcalendar import DateEntry
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
from datetime import datetime, timedelta
import pymysql
import csv
import os
from decimal import Decimal
import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet


class AdminDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Salon Administrator Dashboard")
        self.root.geometry("1200x800")
        self.root.configure(bg="#241C1C")
        
        # Create a connection to the database
        self.connection = self.connect_to_database()
        
        # Initialize variables
        self.current_view = "dashboard"
        self.time_filter = "today"
        
        # Load fonts and styles
        self.define_styles()
        
        # Create main frames
        self.create_sidebar()
        self.create_main_frame()
        
        # Load dashboard by default
        self.load_dashboard()
    
    def define_styles(self):
        # Define colors
        self.colors = {
            "bg_dark": "#241C1C",
            "primary": "#8E5E8F",
            "dark_accent": "#3F2E40",
            "light_text": "#F0F0F0",
            "secondary_text": "#D2C5D3",
            "highlight": "#AB79AD",
            "card_bg": "#2D2424"
        }
    
    def connect_to_database(self) -> pymysql.Connection:
        try:
            self.conn = pymysql.connect(
                host="localhost",
                user="root",
                password="1234567890",
                database="Salon_database"
            )
            print("Connected to database successfully")
        except Exception as e:
            messagebox.showerror("Database Connection Error", f"Failed to connect to database: {e}")
            logging.error("Database connection failed: %s", e)
            self.root.destroy()
    
    def create_sidebar(self):
        # Create sidebar frame with rounded corners effect
        self.sidebar = tk.Frame(self.root, bg=self.colors["dark_accent"], width=220)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        self.sidebar.pack_propagate(False)
        
        # App logo and title
        logo_frame = tk.Frame(self.sidebar, bg=self.colors["dark_accent"])
        logo_frame.pack(pady=25)
        
        title_label = tk.Label(logo_frame, text="Beauty", bg=self.colors["dark_accent"], 
                            fg=self.colors["primary"], font=("Helvetica", 22, "bold"))
        title_label.pack(side=tk.TOP)
        
        subtitle_label = tk.Label(logo_frame, text="SALON ADMIN", bg=self.colors["dark_accent"], 
                               fg=self.colors["light_text"], font=("Helvetica", 12))
        subtitle_label.pack(side=tk.TOP)
        
        # Separator
        separator = tk.Frame(self.sidebar, height=2, bg=self.colors["primary"], bd=0)
        separator.pack(fill=tk.X, padx=20, pady=10)
        
        # Navigation buttons with icons (using Unicode for simplicity)
        nav_buttons = [
            ("Dashboard", "📊", self.load_dashboard),
            ("Appointments", "📅", self.load_appointments),
            ("Bookings", "📝", self.load_bookings),
            ("Payments", "💰", self.load_payments),
            ("Stylists", "💇", self.load_stylists),
            ("Reports", "📈", self.load_reports),
        ]
        
        # Create a container for the nav buttons
        self.nav_container = tk.Frame(self.sidebar, bg=self.colors["dark_accent"])
        self.nav_container.pack(fill=tk.X, pady=10)
        
        self.nav_buttons = {}
        self.active_button = None
        
        for text, icon, command in nav_buttons:
            btn_frame = tk.Frame(self.nav_container, bg=self.colors["dark_accent"])
            btn_frame.pack(fill=tk.X, pady=5)
            
            icon_label = tk.Label(btn_frame, text=icon, bg=self.colors["dark_accent"], 
                                fg=self.colors["secondary_text"], font=("Helvetica", 16))
            icon_label.pack(side=tk.LEFT, padx=15)
            
            btn = tk.Button(btn_frame, text=text, bg=self.colors["dark_accent"], 
                          fg=self.colors["secondary_text"], font=("Helvetica", 12),
                          relief=tk.FLAT, bd=0, highlightthickness=0, 
                          activebackground=self.colors["primary"],
                          activeforeground=self.colors["light_text"],
                          command=command, anchor="w", padx=10)
            btn.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            self.nav_buttons[text] = {"button": btn, "frame": btn_frame, "icon": icon_label}
            
            # Add hover and click effects
            btn_frame.bind("<Enter>", lambda e, b=btn, i=icon_label: self.on_hover(b, i, True))
            btn_frame.bind("<Leave>", lambda e, b=btn, i=icon_label: self.on_hover(b, i, False))
            btn.bind("<Enter>", lambda e, b=btn, i=icon_label: self.on_hover(b, i, True))
            btn.bind("<Leave>", lambda e, b=btn, i=icon_label: self.on_hover(b, i, False))
        
        # Add logout button at bottom
        footer_frame = tk.Frame(self.sidebar, bg=self.colors["dark_accent"])
        footer_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=20)
        
        logout_btn = tk.Button(footer_frame, text="Logout", bg=self.colors["dark_accent"],
                             fg=self.colors["secondary_text"], font=("Helvetica", 11),
                             relief=tk.FLAT, bd=0, highlightthickness=0, padx=20)
        logout_btn.pack(side=tk.BOTTOM, pady=5)
        
        # Version info
        version_label = tk.Label(footer_frame, text="v2.0.1", bg=self.colors["dark_accent"],
                              fg=self.colors["secondary_text"], font=("Helvetica", 8))
        version_label.pack(side=tk.BOTTOM)
    
    def on_hover(self, button, icon, is_hover):
        if is_hover and button != self.active_button:
            button.config(bg=self.colors["primary"], fg=self.colors["light_text"])
            icon.config(bg=self.colors["primary"], fg=self.colors["light_text"])
        elif not is_hover and button != self.active_button:
            button.config(bg=self.colors["dark_accent"], fg=self.colors["secondary_text"])
            icon.config(bg=self.colors["dark_accent"], fg=self.colors["secondary_text"])
    
    def set_active_button(self, view_name):
        # Reset all buttons
        for name, elements in self.nav_buttons.items():
            elements["button"].config(bg=self.colors["dark_accent"], fg=self.colors["secondary_text"])
            elements["icon"].config(bg=self.colors["dark_accent"], fg=self.colors["secondary_text"])
        
        # Set active button
        if view_name in self.nav_buttons:
            self.nav_buttons[view_name]["button"].config(bg=self.colors["primary"], fg=self.colors["light_text"])
            self.nav_buttons[view_name]["icon"].config(bg=self.colors["primary"], fg=self.colors["light_text"])
            self.active_button = self.nav_buttons[view_name]["button"]
    
    def create_main_frame(self):
        # Create main content frame
        self.main_frame = tk.Frame(self.root, bg=self.colors["bg_dark"])
        self.main_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create header frame with shadow effect
        self.header_frame = tk.Frame(self.main_frame, bg=self.colors["card_bg"], height=100)
        self.header_frame.pack(side=tk.TOP, fill=tk.X, pady=(0, 15))
        
        # Title in header
        self.header_title = tk.Label(self.header_frame, text="Dashboard", bg=self.colors["card_bg"], 
                                   fg=self.colors["light_text"], font=("Helvetica", 22, "bold"))
        self.header_title.pack(side=tk.LEFT, padx=25, pady=25)
        
        # Search bar
        search_frame = tk.Frame(self.header_frame, bg=self.colors["card_bg"])
        search_frame.pack(side=tk.LEFT, padx=20)
        
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=self.search_var, 
                             font=("Helvetica", 11), bg=self.colors["bg_dark"], 
                             fg=self.colors["light_text"], insertbackground=self.colors["light_text"],
                             relief=tk.FLAT, width=25)
        search_entry.pack(side=tk.LEFT, ipady=5, padx=5)
        
        search_btn = tk.Button(search_frame, text="🔍", bg=self.colors["primary"], 
                             fg=self.colors["light_text"], relief=tk.FLAT, bd=0)
        search_btn.pack(side=tk.LEFT, padx=5, ipady=2)
        
        # Time filter frame
        filter_frame = tk.Frame(self.header_frame, bg=self.colors["card_bg"])
        filter_frame.pack(side=tk.RIGHT, padx=20, pady=20)
        
        tk.Label(filter_frame, text="Filter:", bg=self.colors["card_bg"], 
               fg=self.colors["light_text"], font=("Helvetica", 12)).pack(side=tk.LEFT, padx=5)
        
        # Time filter options with styled radiobuttons
        self.filter_var = tk.StringVar(value="today")
        filter_options = [
            ("Today", "today"),
            ("Week", "week"),
            ("Month", "month"),
            ("Year", "year"),
            ("Custom", "custom")
        ]
        
        for text, value in filter_options:
            rb_frame = tk.Frame(filter_frame, bg=self.colors["card_bg"])
            rb_frame.pack(side=tk.LEFT, padx=3)
            
            rb = tk.Radiobutton(rb_frame, text=text, variable=self.filter_var, value=value, 
                             bg=self.colors["card_bg"], selectcolor=self.colors["dark_accent"],
                             fg=self.colors["light_text"], font=("Helvetica", 10), 
                             command=self.filter_changed, indicatoron=0,
                             relief=tk.FLAT, bd=0, highlightthickness=0,
                             padx=8, pady=3)
            rb.pack(fill=tk.BOTH)
            
            # Add selection effect
            rb.bind("<Enter>", lambda e, b=rb: b.config(bg=self.colors["primary"]) 
                    if self.filter_var.get() != b["value"] else None)
            rb.bind("<Leave>", lambda e, b=rb: b.config(bg=self.colors["card_bg"]) 
                    if self.filter_var.get() != b["value"] else None)
        
        # Create custom date range frame (hidden by default)
        self.custom_date_frame = tk.Frame(self.main_frame, bg=self.colors["card_bg"], padx=10, pady=10)
        
        date_label_style = {"bg": self.colors["card_bg"], "fg": self.colors["light_text"], "font": ("Helvetica", 11)}
        date_style = {"background": self.colors["primary"], "foreground": self.colors["light_text"], 
                    "bordercolor": self.colors["primary"], "headersbackground": self.colors["dark_accent"]}
        
        tk.Label(self.custom_date_frame, text="Start Date:", **date_label_style).pack(side=tk.LEFT, padx=5)
        self.start_date = DateEntry(self.custom_date_frame, width=12, **date_style, date_pattern='yyyy-mm-dd')
        self.start_date.pack(side=tk.LEFT, padx=5)
        
        tk.Label(self.custom_date_frame, text="End Date:", **date_label_style).pack(side=tk.LEFT, padx=5)
        self.end_date = DateEntry(self.custom_date_frame, width=12, **date_style, date_pattern='yyyy-mm-dd')
        self.end_date.pack(side=tk.LEFT, padx=5)
        
        apply_btn = tk.Button(self.custom_date_frame, text="Apply", font=("Helvetica", 10),
                           bg=self.colors["primary"], fg=self.colors["light_text"],
                           relief=tk.FLAT, bd=0, padx=15, pady=5,
                           command=self.apply_custom_date)
        apply_btn.pack(side=tk.LEFT, padx=15)
        
        # Add hover effect to button
        apply_btn.bind("<Enter>", lambda e: apply_btn.config(bg=self.colors["highlight"]))
        apply_btn.bind("<Leave>", lambda e: apply_btn.config(bg=self.colors["primary"]))
        
        # Export button with icon
        self.export_btn = tk.Button(self.header_frame, text="📥 Export", font=("Helvetica", 10, "bold"),
                                 bg=self.colors["primary"], fg=self.colors["light_text"],
                                 relief=tk.FLAT, bd=0, padx=15, pady=5,
                                 command=self.export_data)
        self.export_btn.pack(side=tk.RIGHT, padx=10)
        
        # Add hover effect to export button
        self.export_btn.bind("<Enter>", lambda e: self.export_btn.config(bg=self.colors["highlight"]))
        self.export_btn.bind("<Leave>", lambda e: self.export_btn.config(bg=self.colors["primary"]))
        
        # Create a canvas with scrollbars for the content
        self.canvas_container = tk.Frame(self.main_frame, bg=self.colors["bg_dark"])
        self.canvas_container.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Add styled scrollbars
        self.v_scrollbar = tk.Scrollbar(self.canvas_container, orient=tk.VERTICAL, 
                                      bg=self.colors["dark_accent"], troughcolor=self.colors["bg_dark"],
                                      activebackground=self.colors["primary"])
        self.v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.h_scrollbar = tk.Scrollbar(self.canvas_container, orient=tk.HORIZONTAL,
                                      bg=self.colors["dark_accent"], troughcolor=self.colors["bg_dark"],
                                      activebackground=self.colors["primary"])
        self.h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Create canvas with custom styling
        self.canvas = tk.Canvas(self.canvas_container, bg=self.colors["bg_dark"], 
                              highlightthickness=0, bd=0,
                              yscrollcommand=self.v_scrollbar.set,
                              xscrollcommand=self.h_scrollbar.set)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Configure scrollbars
        self.v_scrollbar.config(command=self.canvas.yview)
        self.h_scrollbar.config(command=self.canvas.xview)
        
        # Create content frame inside canvas
        self.content_frame = tk.Frame(self.canvas, bg=self.colors["bg_dark"])
        self.canvas_window = self.canvas.create_window((0, 0), window=self.content_frame, anchor="nw")
        
        # Configure event handlers for resizing
        self.content_frame.bind("<Configure>", self.on_frame_configure)
        self.canvas.bind("<Configure>", self.on_canvas_configure)
        
        # Bind mousewheel events for scrolling
        self.canvas.bind_all("<MouseWheel>", self.on_mousewheel)
    
    def on_frame_configure(self, event=None):
        # Update the scrollregion when the content frame changes size
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
    
    def on_canvas_configure(self, event=None):
        # Update the width of the content frame when the canvas changes size
        canvas_width = event.width
        self.canvas.itemconfig(self.canvas_window, width=canvas_width)
    
    def on_mousewheel(self, event):
        # Enable mousewheel scrolling
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    def filter_changed(self):
        filter_value = self.filter_var.get()
        
        # Show or hide custom date frame
        if filter_value == "custom":
            self.custom_date_frame.pack(after=self.header_frame, fill=tk.X, padx=5, pady=5)
        else:
            self.custom_date_frame.pack_forget()
            # Reload current view with new filter
            if self.current_view == "dashboard":
                self.load_dashboard()
            elif self.current_view == "appointments":
                self.load_appointments()
            elif self.current_view == "bookings":
                self.load_bookings()
            elif self.current_view == "payments":
                self.load_payments()
            elif self.current_view == "stylists":
                self.load_stylists()
            elif self.current_view == "reports":
                self.load_reports()
    
    def apply_custom_date(self):
        # Reload current view with custom date range
        if self.current_view == "dashboard":
            self.load_dashboard()
        elif self.current_view == "appointments":
            self.load_appointments()
        elif self.current_view == "bookings":
            self.load_bookings()
        elif self.current_view == "payments":
            self.load_payments()
        elif self.current_view == "stylists":
            self.load_stylists()
        elif self.current_view == "reports":
            self.load_reports()
    
    def get_date_range(self):
        filter_value = self.filter_var.get()
        today = datetime.datetime.now().date()
        
        if filter_value == "today":
            return today, today
        elif filter_value == "week":
            start_of_week = today - timedelta(days=today.weekday())
            return start_of_week, today
        elif filter_value == "month":
            start_of_month = today.replace(day=1)
            return start_of_month, today
        elif filter_value == "year":
            start_of_year = today.replace(month=1, day=1)
            return start_of_year, today
        elif filter_value == "custom":
            start_date = self.start_date.get_date()
            end_date = self.end_date.get_date()
            return start_date, end_date
    
    def clear_frame(self, frame):
        for widget in frame.winfo_children():
            widget.destroy()
    
    def load_dashboard(self):
        self.current_view = "dashboard"
        self.header_title.config(text="Dashboard")
        self.clear_frame(self.content_frame)
        
        # Show loading indicator
        loading_label = tk.Label(self.content_frame, text="Loading data...", bg="#f0f0f0", font=("Arial", 14))
        loading_label.pack(pady=50)
        self.root.update()
        
        # Get date range for filtering
        start_date, end_date = self.get_date_range()
        
        # Fetch metrics data
        metrics = self.get_dashboard_metrics(start_date, end_date)
        
        # Remove loading indicator
        loading_label.destroy()
        
        # Create metrics frames
        metrics_frame = tk.Frame(self.content_frame, bg="#f0f0f0")
        metrics_frame.pack(side=tk.TOP, fill=tk.X, pady=10)
        
        # Configure grid for metrics frame
        for i in range(3):
            metrics_frame.columnconfigure(i, weight=1)
        for i in range(2):
            metrics_frame.rowconfigure(i, weight=1)
        
        # Create metric cards
        metric_cards = [
            {"title": "Total Appointments", "value": metrics['total_appointments'], "color": "#4CAF50"},
            {"title": "Approved Bookings", "value": metrics['approved_bookings'], "color": "#2196F3"},
            {"title": "Pending Bookings", "value": metrics['pending_bookings'], "color": "#FFC107"},
            {"title": "Total Revenue", "value": f"${metrics['total_revenue']:.2f}", "color": "#9C27B0"},
            {"title": "Top Stylist", "value": metrics['top_stylist'], "color": "#FF5722"},
            {"title": "Paid Appointments", "value": metrics['paid_appointments'], "color": "#00BCD4"}
        ]
        
        for i, card in enumerate(metric_cards):
            self.create_metric_card(metrics_frame, card, i % 3, i // 3)
        
        # Create charts frame with proper layout
        charts_frame = tk.Frame(self.content_frame, bg="#f0f0f0")
        charts_frame.pack(side=tk.TOP, fill=tk.X, pady=10, padx=5)
        
        # Create a frame for holding the charts in a grid
        chart_grid = tk.Frame(charts_frame, bg="#f0f0f0")
        chart_grid.pack(fill=tk.X, expand=True)
        
        # Configure the grid
        for i in range(3):
            chart_grid.columnconfigure(i, weight=1)
        
        # Create charts with fixed sizes and grid positioning
        # Check if there is data to display in charts
        if metrics['daily_appointments']:
            appointments_frame = self.create_appointments_chart(chart_grid, metrics['daily_appointments'])
            appointments_frame.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
        else:
            self.create_empty_chart(chart_grid, "Appointments by Day", 0, 0)
        
        if metrics['revenue_by_day']:
            revenue_frame = self.create_revenue_chart(chart_grid, metrics['revenue_by_day'])
            revenue_frame.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")
        else:
            self.create_empty_chart(chart_grid, "Revenue by Day", 0, 1)
        
        if metrics['stylist_performance']:
            performance_frame = self.create_stylist_performance_chart(chart_grid, metrics['stylist_performance'])
            performance_frame.grid(row=0, column=2, padx=5, pady=5, sticky="nsew")
        else:
            self.create_empty_chart(chart_grid, "Stylist Performance", 0, 2)
        
        # Add resize capability
        self.content_frame.update_idletasks()
        self.on_frame_configure()
    
    def create_empty_chart(self, parent, title, row, col):
        chart_frame = tk.LabelFrame(parent, text=title, bg="white", font=("Arial", 12, "bold"), width=350, height=350)
        chart_frame.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
        chart_frame.pack_propagate(False)
        
        # Add "No data" message
        no_data_label = tk.Label(chart_frame, text="No data available", bg="white", fg="#999", font=("Arial", 14))
        no_data_label.pack(expand=True)
        
        return chart_frame
    
    def create_metric_card(self, parent, card_data, col, row):
        card = tk.Frame(parent, bg="white", bd=1, relief=tk.SOLID, width=350, height=100)
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        card.grid_propagate(False)
        
        # Color indicator
        indicator = tk.Frame(card, bg=card_data["color"], width=10)
        indicator.pack(side=tk.LEFT, fill=tk.Y)
        
        # Content
        content = tk.Frame(card, bg="white")
        content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        tk.Label(content, text=card_data["title"], bg="white", fg="#555", font=("Arial", 12)).pack(anchor=tk.W)
        tk.Label(content, text=str(card_data["value"]), bg="white", fg="#333", font=("Arial", 24, "bold")).pack(anchor=tk.W, pady=5)
        
        return card
    
    def create_appointments_chart(self, parent, data):
        # Create frame for the chart with fixed size
        chart_frame = tk.LabelFrame(parent, text="Appointments by Day", bg="white", font=("Arial", 12, "bold"), width=350, height=350)
        chart_frame.pack_propagate(False)
        
        # Create figure and axis with fixed size
        fig = plt.Figure(figsize=(4, 3.5), dpi=100)
        ax = fig.add_subplot(111)
        
        # Plot data
        dates = list(data.keys())
        counts = list(data.values())
        
        # Format dates for better display if needed
        if len(dates) > 10:  # If there are too many dates, format them differently
            formatted_dates = [d.split('-')[-1] for d in dates]  # Just show the day part
            ax.bar(range(len(counts)), counts, color="#2196F3")
            ax.set_xticks(range(len(counts)))
            ax.set_xticklabels(formatted_dates, rotation=45)
        else:
            ax.bar(dates, counts, color="#2196F3")
            plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
        
        # Format plot
        ax.set_title("Appointments by Day")
        ax.set_xlabel("Date")
        ax.set_ylabel("Number of Appointments")
        fig.tight_layout()
        
        # Embed plot in tkinter
        canvas = FigureCanvasTkAgg(fig, master=chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        return chart_frame
    
    def create_revenue_chart(self, parent, data):
        # Create frame for the chart with fixed size
        chart_frame = tk.LabelFrame(parent, text="Revenue by Day", bg="white", font=("Arial", 12, "bold"), width=350, height=350)
        chart_frame.pack_propagate(False)
        
        # Create figure and axis with fixed size
        fig = plt.Figure(figsize=(4, 3.5), dpi=100)
        ax = fig.add_subplot(111)
        
        # Plot data
        dates = list(data.keys())
        revenue = list(data.values())
        
        # Format dates for better display if needed
        if len(dates) > 10:  # If there are too many dates, format them differently
            formatted_dates = [d.split('-')[-1] for d in dates]  # Just show the day part
            ax.plot(range(len(revenue)), revenue, marker='o', color="#4CAF50", linewidth=2)
            ax.set_xticks(range(len(revenue)))
            ax.set_xticklabels(formatted_dates, rotation=45)
        else:
            ax.plot(dates, revenue, marker='o', color="#4CAF50", linewidth=2)
            plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
        
        # Format plot
        ax.set_title("Revenue by Day")
        ax.set_xlabel("Date")
        ax.set_ylabel("Revenue ($)")
        fig.tight_layout()
        
        # Embed plot in tkinter
        canvas = FigureCanvasTkAgg(fig, master=chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        return chart_frame
    
    def create_stylist_performance_chart(self, parent, data):
        # Create frame for the chart with fixed size
        chart_frame = tk.LabelFrame(parent, text="Stylist Performance", bg="white", font=("Arial", 12, "bold"), width=350, height=350)
        chart_frame.pack_propagate(False)
        
        # Create figure and axis with fixed size
        fig = plt.Figure(figsize=(4, 3.5), dpi=100)
        ax = fig.add_subplot(111)
        
        # Plot data
        stylists = list(data.keys())
        counts = list(data.values())
        
        # Limit number of stylists displayed if there are too many
        if len(stylists) > 8:
            # Sort by performance and take top 8
            combined = sorted(zip(counts, stylists), reverse=True)
            counts = [count for count, _ in combined[:8]]
            stylists = [stylist for _, stylist in combined[:8]]
        
        # Create horizontal bar chart
        bars = ax.barh(stylists, counts, color="#FF5722")
        
        # Add value labels to the right of each bar
        for i, bar in enumerate(bars):
            width = bar.get_width()
            ax.text(width + 0.5, bar.get_y() + bar.get_height()/2, 
                    str(counts[i]), ha='left', va='center')
        
        # Format plot
        ax.set_title("Appointments by Stylist")
        ax.set_xlabel("Number of Appointments")
        # No y-label needed as stylist names are shown
        fig.tight_layout()
        
        # Embed plot in tkinter
        canvas = FigureCanvasTkAgg(fig, master=chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        return chart_frame
    
    def get_dashboard_metrics(self, start_date, end_date):
        metrics = {
            'total_appointments': 0,
            'approved_bookings': 0,
            'pending_bookings': 0,
            'total_revenue': 0,
            'top_stylist': "None",
            'paid_appointments': 0,
            'daily_appointments': {},
            'revenue_by_day': {},
            'stylist_performance': {}
        }
        
        try:
            with self.conn.cursor() as cursor:
                # Total appointments
                cursor.execute("""
                    SELECT COUNT(*) 
                    FROM appointments 
                    WHERE date BETWEEN %s AND %s
                """, (start_date, end_date))
                metrics['total_appointments'] = cursor.fetchone()[0]
                
                # Approved bookings
                cursor.execute("""
                    SELECT COUNT(*) 
                    FROM bookings 
                    WHERE status = 'approved' AND date BETWEEN %s AND %s
                """, (start_date, end_date))
                metrics['approved_bookings'] = cursor.fetchone()[0]
                
                # Pending bookings
                cursor.execute("""
                    SELECT COUNT(*) 
                    FROM bookings 
                    WHERE status = 'pending' AND date BETWEEN %s AND %s
                """, (start_date, end_date))
                metrics['pending_bookings'] = cursor.fetchone()[0]
                
                # Total revenue
                cursor.execute("""
                    SELECT SUM(total_price) 
                    FROM appointments 
                    WHERE date BETWEEN %s AND %s
                """, (start_date, end_date))
                result = cursor.fetchone()[0]
                metrics['total_revenue'] = float(result) if result else 0
                
                # Paid appointments
                cursor.execute("""
                    SELECT COUNT(*) 
                    FROM appointments 
                    WHERE payment_status = 'paid' AND date BETWEEN %s AND %s
                """, (start_date, end_date))
                metrics['paid_appointments'] = cursor.fetchone()[0]
                
                # Top stylist
                cursor.execute("""
                    SELECT stylist, COUNT(*) as count
                    FROM appointments
                    WHERE date BETWEEN %s AND %s
                    GROUP BY stylist
                    ORDER BY count DESC
                    LIMIT 1
                """, (start_date, end_date))
                result = cursor.fetchone()
                metrics['top_stylist'] = result[0] if result else "None"
                
                # Daily appointments
                cursor.execute("""
                    SELECT date, COUNT(*) as count
                    FROM appointments
                    WHERE date BETWEEN %s AND %s
                    GROUP BY date
                    ORDER BY date
                """, (start_date, end_date))
                for row in cursor.fetchall():
                    date_str = row[0].strftime('%Y-%m-%d')
                    metrics['daily_appointments'][date_str] = row[1]
                
                # Revenue by day
                cursor.execute("""
                    SELECT DATE(date) as date, SUM(total_price) as total
                    FROM appointments
                    WHERE date BETWEEN %s AND %s
                    GROUP BY DATE(date)
                    ORDER BY date
                """, (start_date, end_date))
                for row in cursor.fetchall():
                    date_str = row[0].strftime('%Y-%m-%d')
                    metrics['revenue_by_day'][date_str] = float(row[1])
                
                # Stylist performance
                cursor.execute("""
                    SELECT stylist, COUNT(*) as count
                    FROM appointments
                    WHERE date BETWEEN %s AND %s
                    GROUP BY stylist
                    ORDER BY count DESC
                """, (start_date, end_date))
                for row in cursor.fetchall():
                    metrics['stylist_performance'][row[0]] = row[1]
                
        except Exception as e:
            messagebox.showerror("Database Error", f"Error fetching dashboard metrics: {e}")
        
        return metrics
        
    def load_appointments(self):
        self.current_view = "appointments"
        self.header_title.config(text="Appointments")
        self.clear_frame(self.content_frame)
        
        # Get date range for filtering
        start_date, end_date = self.get_date_range()
        
        # Create table frame
        table_frame = tk.Frame(self.content_frame, bg="white")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create treeview
        columns = ("ID", "Client", "Services", "Stylist", "Date", "Time", "Price", "Status")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=22)
        
        # Configure columns
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100, anchor=tk.CENTER)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(fill=tk.BOTH, expand=True)
        
        # Fetch appointments
        try:
            with self.conn.cursor() as cursor:
                query = """
                    SELECT id, client_name, services, stylist, date, time, total_price, payment_status
                    FROM appointments
                    WHERE date BETWEEN %s AND %s
                    ORDER BY date DESC, time DESC
                """
                cursor.execute(query, (start_date, end_date))
                appointments = cursor.fetchall()
                
                for appt in appointments:
                    tree.insert("", tk.END, values=(
                        appt[0],
                        appt[1],
                        appt[2],
                        appt[3],
                        appt[4].strftime('%Y-%m-%d'),
                        appt[5],
                        f"${float(appt[6]):.2f}",
                        appt[7]
                    ))
        
        except Exception as e:
            messagebox.showerror("Database Error", f"Error fetching appointments: {e}")
        
        # Add buttons frame
        btn_frame = tk.Frame(self.content_frame, bg="#332A2A", bd=1, relief=tk.RAISED)
        btn_frame.pack(fill=tk.X, pady=10, padx=15)
        
        # Add detail view button with custom styling
        detail_btn = tk.Button(btn_frame, 
                            text="View Details", 
                            command=lambda: self.view_appointment_details(tree),
                            bg="#8E5E8F",
                            fg="white",
                            font=("Helvetica", 10, "bold"),
                            activebackground="#3F2E40",
                            activeforeground="white",
                            relief=tk.FLAT,
                            padx=15,
                            pady=5)
        detail_btn.pack(side=tk.LEFT, padx=10, pady=8)
    
    def view_appointment_details(self, tree):
        selected_item = tree.selection()
        if not selected_item:
            messagebox.showinfo("Selection Required", "Please select an appointment to view details.")
            return
        
        # Get appointment ID
        appointment_id = tree.item(selected_item[0], "values")[0]
        
        # Create new window for details
        detail_window = tk.Toplevel(self.root)
        detail_window.title("Appointment Details")
        detail_window.geometry("600x400")
        
        # Fetch appointment details
        try:
            with self.conn.cursor() as cursor:
                query = """
                    SELECT * FROM appointments WHERE id = %s
                """
                cursor.execute(query, (appointment_id,))
                appointment = cursor.fetchone()
                
                if appointment:
                    # Create form for details
                    details_frame = tk.Frame(detail_window, padx=20, pady=20)
                    details_frame.pack(fill=tk.BOTH, expand=True)
                    
                    # Display appointment details
                    fields = [
                        ("ID", appointment[0]),
                        ("Client", appointment[1]),
                        ("Services", appointment[2]),
                        ("Stylist", appointment[3]),
                        ("Date", appointment[4].strftime('%Y-%m-%d')),
                        ("Time", appointment[5]),
                        ("Specifications", appointment[6] or "None"),
                        ("Total Price", f"${float(appointment[7]):.2f}"),
                        ("Payment Status", appointment[8])
                    ]
                    
                    for i, (label, value) in enumerate(fields):
                        tk.Label(details_frame, text=f"{label}:", font=("Arial", 11, "bold")).grid(row=i, column=0, sticky=tk.W, pady=5)
                        tk.Label(details_frame, text=str(value), font=("Arial", 11)).grid(row=i, column=1, sticky=tk.W, pady=5, padx=10)
                    
                    # If paid, show payment details
                    if appointment[8] == "paid":
                        payment_query = """
                            SELECT * FROM payments WHERE appointment_id = %s
                        """
                        cursor.execute(payment_query, (appointment_id,))
                        payment = cursor.fetchone()
                        
                        if payment:
                            tk.Label(details_frame, text="Payment Details", font=("Arial", 14, "bold")).grid(row=len(fields)+1, column=0, columnspan=2, sticky=tk.W, pady=10)
                            
                            payment_fields = [
                                ("Payment Method", payment[2]),
                                ("Amount Paid", f"${float(payment[3]):.2f}"),
                                ("Amount Received", f"${float(payment[4]):.2f}"),
                                ("Change", f"${float(payment[5]):.2f}"),
                                ("Payment Date", payment[6].strftime('%Y-%m-%d'))
                            ]
                            
                            for i, (label, value) in enumerate(payment_fields):
                                tk.Label(details_frame, text=f"{label}:", font=("Arial", 11, "bold")).grid(row=len(fields)+2+i, column=0, sticky=tk.W, pady=5)
                                tk.Label(details_frame, text=str(value), font=("Arial", 11)).grid(row=len(fields)+2+i, column=1, sticky=tk.W, pady=5, padx=10)
                
        except Exception as e:
            messagebox.showerror("Database Error", f"Error fetching appointment details: {e}")
    
    def load_bookings(self):
        self.current_view = "bookings"
        self.header_title.config(text="Bookings")
        self.clear_frame(self.content_frame)
        
        # Get date range for filtering
        start_date, end_date = self.get_date_range()
        
        # Create table frame
        table_frame = tk.Frame(self.content_frame, bg="white")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create treeview
        columns = ("ID", "Username", "Email", "Date", "Time", "Status")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=22)
        
        # Configure columns
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100, anchor=tk.CENTER)
    
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(fill=tk.BOTH, expand=True)
        
        # Fetch bookings
        try:
            with self.conn.cursor() as cursor:
                query = """
                    SELECT id, username, email, date, time, status
                    FROM bookings
                    WHERE date BETWEEN %s AND %s
                    ORDER BY date DESC, time DESC
                """
                cursor.execute(query, (start_date, end_date))
                bookings = cursor.fetchall()
                
                for booking in bookings:
                    tree.insert("", tk.END, values=(
                        booking[0],
                        booking[1],
                        booking[2],
                        booking[3].strftime('%Y-%m-%d'),
                        booking[4],
                        booking[5]
                    ))
        
        except Exception as e:
            messagebox.showerror("Database Error", f"Error fetching bookings: {e}")
        
        # Bind double-click event to show booking details
        tree.bind("<Double-1>", self.show_booking_details)
        
        # Add refresh button
        btn_frame = tk.Frame(self.content_frame, bg="#332A2A", bd=1, relief=tk.RAISED)
        btn_frame.pack(fill=tk.X, pady=10, padx=15)
        
        # Add refresh button
        refresh_button = tk.Button(btn_frame, 
                                text="Refresh", 
                                command=self.load_bookings,
                                bg="#8E5E8F",
                                fg="white",
                                font=("Helvetica", 10, "bold"),
                                activebackground="#3F2E40",
                                activeforeground="white",
                                relief=tk.FLAT,
                                padx=15,
                                pady=5)
        refresh_button.pack(side=tk.RIGHT, padx=10, pady=8)

        
    def show_booking_details(self, event):
        # Get selected booking
        selected_item = event.widget.selection()
        if selected_item:
            values = event.widget.item(selected_item)['values']
            booking_id = values[0]
            self.show_booking_details(booking_id)
        else:
            messagebox.showwarning("No Selection", "Please select a booking to view details.")      

    def load_payments(self):
        self.current_view = "payments"
        self.header_title.config(text="Payments")
        self.clear_frame(self.content_frame)

        # Create table frame
        table_frame = tk.Frame(self.content_frame, bg="white")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Create treeview
        columns = ("ID", "Appointment ID", "Method", "Amount Paid", "Payment Date", "Client")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=22)
        
        # Configure columns
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100, anchor=tk.CENTER)

        # Add scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(fill=tk.BOTH, expand=True)

        # Fetch payments
        try:
            with self.conn.cursor() as cursor:
                query = """
                    SELECT p.id, p.appointment_id, p.payment_method, p.amount_paid, 
                        p.payment_date, a.client_name
                    FROM payments p
                    JOIN appointments a ON p.appointment_id = a.id
                    ORDER BY p.payment_date DESC
                """
                cursor.execute(query)
                payments = cursor.fetchall()

                for payment in payments:
                    tree.insert("", tk.END, values=(
                        payment[0],  # Payment ID
                        payment[1],  # Appointment ID
                        payment[2],  # Payment Method
                        f"${float(payment[3]):.2f}",  # Amount Paid
                        payment[4].strftime('%Y-%m-%d'),  # Payment Date
                        payment[5]   # Client Name
                    ))

        except Exception as e:
            print(f"Error fetching payments: {e}")  # Print the error to the console for debugging
            messagebox.showerror("Database Error ⬤", f"Error fetching payments: {e}")

    def load_stylists(self):
        self.current_view = "stylists"
        self.header_title.config(text="Stylists")
        self.clear_frame(self.content_frame)
        
        # Get date range for filtering
        start_date, end_date = self.get_date_range()
        
        # Create top frame for stylist performance metrics
        performance_frame = tk.Frame(self.content_frame, bg="white", bd=1, relief=tk.SOLID)
        performance_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Fetch stylist performance data
        stylist_data = {}
        
        try:
            with self.conn.cursor() as cursor:
                # Get all stylists
                cursor.execute("""
                    SELECT DISTINCT stylist FROM appointments
                """)
                stylists = [row[0] for row in cursor.fetchall()]
                
                for stylist in stylists:
                    stylist_data[stylist] = {
                        'appointments': 0,
                        'revenue': 0,
                        'services': {}
                    }
                
                # Get appointment counts and revenue
                cursor.execute("""
                    SELECT stylist, COUNT(*) as count, SUM(total_price) as revenue
                    FROM appointments
                    WHERE date BETWEEN %s AND %s
                    GROUP BY stylist
                """, (start_date, end_date))
                
                for row in cursor.fetchall():
                    if row[0] in stylist_data:
                        stylist_data[row[0]]['appointments'] = row[1]
                        stylist_data[row[0]]['revenue'] = float(row[2] if row[2] else 0)
                
                # Get service breakdown
                cursor.execute("""
                    SELECT stylist, services, COUNT(*) as count
                    FROM appointments
                    WHERE date BETWEEN %s AND %s
                    GROUP BY stylist, services
                """, (start_date, end_date))
                
                for row in cursor.fetchall():
                    if row[0] in stylist_data:
                        stylist_data[row[0]]['services'][row[1]] = row[2]
        
        except Exception as e:
            messagebox.showerror("Database Error", f"Error fetching stylist data: {e}")
        
        # Create charts for stylist performance
        if stylist_data:
            # Create frame for charts
            charts_frame = tk.Frame(self.content_frame, bg="#f0f0f0")
            charts_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            # Create appointments chart
            appointments_frame = tk.LabelFrame(charts_frame, text="Appointments by Stylist", bg="white", font=("Arial", 12, "bold"))
            appointments_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
            
            fig1, ax1 = plt.subplots(figsize=(5, 4))
            
            stylists = list(stylist_data.keys())
            appointments = [stylist_data[s]['appointments'] for s in stylists]
            
            ax1.bar(stylists, appointments, color="#2196F3")
            ax1.set_title("Appointments by Stylist")
            ax1.set_xlabel("Stylist")
            ax1.set_ylabel("Number of Appointments")
            plt.xticks(rotation=45)
            plt.tight_layout()
            
            canvas1 = FigureCanvasTkAgg(fig1, master=appointments_frame)
            canvas1.draw()
            canvas1.get_tk_widget().pack(fill=tk.BOTH, expand=True)
            
            # Create revenue chart
            revenue_frame = tk.LabelFrame(charts_frame, text="Revenue by Stylist", bg="white", font=("Arial", 12, "bold"))
            revenue_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
            
            fig2, ax2 = plt.subplots(figsize=(5, 4))
            
            revenue = [stylist_data[s]['revenue'] for s in stylists]
            
            ax2.bar(stylists, revenue, color="#4CAF50")
            ax2.set_title("Revenue by Stylist")
            ax2.set_xlabel("Stylist")
            ax2.set_ylabel("Revenue ($)")
            plt.xticks(rotation=45)
            plt.tight_layout()
            
            canvas2 = FigureCanvasTkAgg(fig2, master=revenue_frame)
            canvas2.draw()
            canvas2.get_tk_widget().pack(fill=tk.BOTH, expand=True)


    def load_reports(self):
        self.current_view = "reports"
        self.header_title.config(text="Reports")
        self.clear_frame(self.content_frame)
        
        # Create report selection frame
        selection_frame = tk.LabelFrame(self.content_frame, 
                                    text="Generate Reports", 
                                    bg="#241C1C", 
                                    fg="#A58FA6", 
                                    font=("Helvetica", 14, "bold"),
                                    bd=2,
                                    relief=tk.RIDGE,
                                    padx=15, pady=15)
        selection_frame.pack(fill=tk.X, padx=15, pady=15)
        
        # Report types
        report_types = [
            ("Revenue Report", "Generate detailed revenue breakdown by service type, stylist, and time period"),
            ("Appointment Report", "Generate appointment statistics including cancellations and no-shows"),
            ("Stylist Performance", "Analyze stylist performance including revenue, client retention, and service types"),
            ("Service Report", "Analyze most popular services and revenue by service type"),
            ("Client Report", "Client statistics including new clients, repeat clients, and spending patterns")
        ]
        
        # Create report buttons
        for i, (title, description) in enumerate(report_types):
            # Create card-style report option
            report_frame = tk.Frame(selection_frame, 
                                bg="#332A2A", 
                                bd=1, 
                                relief=tk.RAISED,
                                highlightbackground="#8E5E8F",
                                highlightthickness=1)
            report_frame.pack(fill=tk.X, padx=10, pady=8)
            
            # Add left color bar for visual interest
            color_bar = tk.Frame(report_frame, bg="#8E5E8F", width=6)
            color_bar.pack(side=tk.LEFT, fill=tk.Y)
            
            # Content frame for text
            content_frame = tk.Frame(report_frame, bg="#332A2A", padx=10, pady=10)
            content_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            
            # Title with improved styling
            title_label = tk.Label(content_frame, 
                                text=title, 
                                bg="#332A2A", 
                                fg="#D8BFD8", 
                                font=("Helvetica", 12, "bold"),
                                anchor=tk.W)
            title_label.pack(anchor=tk.W, pady=(0, 5))
            
            # Description with improved styling
            desc_label = tk.Label(content_frame, 
                                text=description, 
                                bg="#332A2A", 
                                fg="#A58FA6",
                                font=("Helvetica", 10),
                                justify=tk.LEFT,
                                wraplength=500)
            desc_label.pack(anchor=tk.W)
            
            # Button frame for alignment
            button_frame = tk.Frame(report_frame, bg="#332A2A", padx=10, pady=10)
            button_frame.pack(side=tk.RIGHT, fill=tk.Y)
            
            # Generate report button with enhanced styling
            generate_btn = tk.Button(button_frame, 
                                    text="Generate", 
                                    command=lambda t=title: self.generate_report(t),
                                    bg="#8E5E8F",
                                    fg="white",
                                    activebackground="#3F2E40",
                                    activeforeground="white",
                                    font=("Helvetica", 10, "bold"),
                                    relief=tk.RAISED,
                                    bd=1,
                                    padx=15, pady=5,
                                    cursor="hand2")
            generate_btn.pack(pady=5)

    def generate_report(self, report_type):
        """
        Generate a report preview and provide export options
        """
        # Get date range for filtering
        start_date, end_date = self.get_date_range()
        
        # Create top-level window for report preview
        preview_window = tk.Toplevel(self.root)
        preview_window.title(f"{report_type} Preview")
        preview_window.geometry("800x600")
        preview_window.transient(self.root)  # Make window modal
        preview_window.grab_set()  # Make window modal
        
        # Create main frame for the report
        main_frame = tk.Frame(preview_window, bg="white")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create header for the report
        header_frame = tk.Frame(main_frame, bg="white")
        header_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(header_frame, text=f"{report_type}", bg="white", font=("Arial", 16, "bold")).pack(side=tk.LEFT)
        
        date_range_text = f"Period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}"
        tk.Label(header_frame, text=date_range_text, bg="white", font=("Arial", 12)).pack(side=tk.RIGHT)
        
        # Create export options frame
        export_frame = tk.Frame(header_frame, bg="white")
        export_frame.pack(side=tk.RIGHT, padx=10)
        
        # Export format selection
        export_format = tk.StringVar(value="csv")
        csv_rb = tk.Radiobutton(export_frame, text="CSV", variable=export_format, value="csv", bg="white")
        csv_rb.pack(side=tk.LEFT, padx=5)
        
        pdf_rb = tk.Radiobutton(export_frame, text="PDF", variable=export_format, value="pdf", bg="white")
        pdf_rb.pack(side=tk.LEFT, padx=5)
        
        # Create export button with selected format
        export_btn = tk.Button(export_frame, text="Export Report", 
                            command=lambda: self.export_report(report_type, export_format.get()))
        export_btn.pack(side=tk.LEFT, padx=10)
        
        # Create close button
        close_btn = tk.Button(header_frame, text="Close", command=preview_window.destroy)
        close_btn.pack(side=tk.RIGHT, padx=5)
        
        # Create report content frame
        report_content = tk.Frame(main_frame, bg="white")
        report_content.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Generate appropriate report based on type
        if report_type == "Revenue Report":
            self.generate_revenue_report(start_date, end_date, report_content)
        elif report_type == "Appointment Report":
            self.generate_appointment_report(start_date, end_date, report_content)
        elif report_type == "Stylist Performance":
            self.generate_stylist_report(start_date, end_date, report_content)
        elif report_type == "Service Report":
            self.generate_service_report(start_date, end_date, report_content)
        elif report_type == "Client Report":
            self.generate_client_report(start_date, end_date, report_content)

    # Example of one of the report generation methods (you would need to update all of them)
    def generate_revenue_report(self, start_date, end_date, container):
        # Create scrollable frame for report data
        report_canvas = tk.Canvas(container, bg="white")
        scrollbar = tk.Scrollbar(container, orient="vertical", command=report_canvas.yview)
        scrollable_frame = tk.Frame(report_canvas, bg="white")
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: report_canvas.configure(scrollregion=report_canvas.bbox("all"))
        )
        
        report_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        report_canvas.configure(yscrollcommand=scrollbar.set)
        
        report_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Add summary section
        summary_frame = tk.LabelFrame(scrollable_frame, text="Summary", bg="white", font=("Arial", 12, "bold"))
        summary_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Query for summary data
        with self.conn.cursor() as cursor:
            cursor.execute("""
                SELECT SUM(p.amount_paid) as total_revenue,
                    COUNT(DISTINCT a.id) as total_appointments,
                    AVG(p.amount_paid) as average_payment
                FROM payments p
                JOIN appointments a ON p.appointment_id = a.id
                WHERE p.payment_date BETWEEN %s AND %s
            """, (start_date, end_date))
            
            summary_data = cursor.fetchone()
            
            # Display summary
            total_revenue = summary_data[0] if summary_data[0] else 0
            total_appts = summary_data[1] if summary_data[1] else 0
            avg_payment = summary_data[2] if summary_data[2] else 0
            
            tk.Label(summary_frame, text=f"Total Revenue: ${total_revenue:.2f}", bg="white", font=("Arial", 12)).pack(anchor=tk.W, padx=10, pady=5)
            tk.Label(summary_frame, text=f"Total Appointments: {total_appts}", bg="white", font=("Arial", 12)).pack(anchor=tk.W, padx=10, pady=5)
            tk.Label(summary_frame, text=f"Average Payment: ${avg_payment:.2f}", bg="white", font=("Arial", 12)).pack(anchor=tk.W, padx=10, pady=5)
        
        # Revenue by stylist section
        stylist_frame = tk.LabelFrame(scrollable_frame, text="Revenue by Stylist", bg="white", font=("Arial", 12, "bold"))
        stylist_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Create treeview for stylist data
        stylist_tree = ttk.Treeview(stylist_frame, columns=("stylist", "appointments", "revenue", "average"), show="headings")
        stylist_tree.heading("stylist", text="Stylist")
        stylist_tree.heading("appointments", text="Appointments")
        stylist_tree.heading("revenue", text="Total Revenue")
        stylist_tree.heading("average", text="Average Revenue")
        
        stylist_tree.column("stylist", width=150)
        stylist_tree.column("appointments", width=100)
        stylist_tree.column("revenue", width=100)
        stylist_tree.column("average", width=120)
        
        stylist_tree.pack(fill=tk.X, padx=5, pady=5)
        
        # Get stylist data
        with self.conn.cursor() as cursor:
            cursor.execute("""
                SELECT a.stylist, COUNT(*) as appt_count, 
                    SUM(p.amount_paid) as total_revenue,
                    AVG(p.amount_paid) as avg_revenue
                FROM appointments a
                JOIN payments p ON a.id = p.appointment_id
                WHERE a.date BETWEEN %s AND %s
                GROUP BY a.stylist
                ORDER BY total_revenue DESC
            """, (start_date, end_date))
            
            for i, row in enumerate(cursor.fetchall()):
                stylist_tree.insert("", "end", values=(
                    row[0],
                    row[1],
                    f"${float(row[2]):.2f}" if row[2] else "$0.00",
                    f"${float(row[3]):.2f}" if row[3] else "$0.00"
                ))
        
        # Revenue by payment method
        payment_frame = tk.LabelFrame(scrollable_frame, text="Revenue by Payment Method", bg="white", font=("Arial", 12, "bold"))
        payment_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Create treeview for payment method data
        payment_tree = ttk.Treeview(payment_frame, columns=("method", "count", "total"), show="headings")
        payment_tree.heading("method", text="Payment Method")
        payment_tree.heading("count", text="Count")
        payment_tree.heading("total", text="Total Revenue")
        
        payment_tree.column("method", width=150)
        payment_tree.column("count", width=100)
        payment_tree.column("total", width=150)
        
        payment_tree.pack(fill=tk.X, padx=5, pady=5)
        
        # Get payment method data
        with self.conn.cursor() as cursor:
            cursor.execute("""
                SELECT p.payment_method, COUNT(*) as count, SUM(p.amount_paid) as total
                FROM payments p
                JOIN appointments a ON p.appointment_id = a.id
                WHERE p.payment_date BETWEEN %s AND %s
                GROUP BY p.payment_method
                ORDER BY total DESC
            """, (start_date, end_date))
            
            for row in cursor.fetchall():
                payment_tree.insert("", "end", values=(
                    row[0],
                    row[1],
                    f"${float(row[2]):.2f}" if row[2] else "$0.00"
                ))
    def export_report(self, report_type, export_format="csv"):
        """
        Export the current report to a CSV or PDF file
        """
        file_extension = f".{export_format}"
        file_path = filedialog.asksaveasfilename(
            defaultextension=file_extension,
            filetypes=[("CSV files", "*.csv"), ("PDF files", "*.pdf")],
            initialfile=f"{report_type.replace(' ', '_').lower()}_{datetime.datetime.now().strftime('%Y%m%d')}"
        )
        
        if not file_path:
            return
        
        try:
            # Get date range for filtering
            start_date, end_date = self.get_date_range()
            date_filter = f"WHERE DATE(p.payment_date) BETWEEN '{start_date.strftime('%Y-%m-%d')}' AND '{end_date.strftime('%Y-%m-%d')}'"
            appointment_filter = f"WHERE DATE(date) BETWEEN '{start_date.strftime('%Y-%m-%d')}' AND '{end_date.strftime('%Y-%m-%d')}'"
            
            if file_path.endswith('.csv'):
                with open(file_path, mode='w', newline='') as file:
                    writer = csv.writer(file)
                    
                    # Write headers and data based on report type
                    if report_type == "Revenue Report":
                        writer.writerow(["Date", "Total Revenue", "Stylist", "Payment Method"])
                        
                        with self.conn.cursor() as cursor:
                            cursor.execute(f"""
                                SELECT DATE(p.payment_date) as date, p.amount_paid, a.stylist, p.payment_method
                                FROM payments p
                                JOIN appointments a ON p.appointment_id = a.id
                                {date_filter}
                                ORDER BY date
                            """)
                            
                            for row in cursor.fetchall():
                                writer.writerow([
                                    row[0].strftime('%Y-%m-%d') if row[0] else '',
                                    float(row[1]) if row[1] else 0,
                                    row[2] if row[2] else '',
                                    row[3] if row[3] else ''
                                ])
                    
                    elif report_type == "Appointment Report":
                        writer.writerow(["Date", "Client Name", "Services", "Stylist", "Status"])
                        
                        with self.conn.cursor() as cursor:
                            cursor.execute(f"""
                                SELECT date, client_name, services, stylist, payment_status
                                FROM appointments
                                {appointment_filter}
                                ORDER BY date
                            """)
                            
                            for row in cursor.fetchall():
                                writer.writerow(row)
                    
                    elif report_type == "Stylist Performance":
                        writer.writerow(["Stylist", "Appointments", "Total Revenue", "Average Revenue"])
                        
                        with self.conn.cursor() as cursor:
                            cursor.execute(f"""
                                SELECT a.stylist, COUNT(*) as appt_count, 
                                    SUM(p.amount_paid) as total_revenue,
                                    AVG(p.amount_paid) as avg_revenue
                                FROM appointments a
                                JOIN payments p ON a.id = p.appointment_id
                                {date_filter}
                                GROUP BY a.stylist
                                ORDER BY total_revenue DESC
                            """)
                            
                            for row in cursor.fetchall():
                                writer.writerow([
                                    row[0],
                                    row[1],
                                    float(row[2]) if row[2] else 0,
                                    float(row[3]) if row[3] else 0
                                ])
                    
                    elif report_type == "Service Report":
                        writer.writerow(["Service", "Count", "Total Revenue", "Average Revenue"])
                        
                        with self.conn.cursor() as cursor:
                            cursor.execute(f"""
                                SELECT a.services, COUNT(*) as count, 
                                    SUM(p.amount_paid) as total, 
                                    AVG(p.amount_paid) as average
                                FROM payments p
                                JOIN appointments a ON p.appointment_id = a.id
                                {date_filter}
                                GROUP BY a.services
                                ORDER BY total DESC
                            """)
                            
                            for row in cursor.fetchall():
                                writer.writerow([
                                    row[0],
                                    row[1],
                                    float(row[2]) if row[2] else 0,
                                    float(row[3]) if row[3] else 0
                                ])
                    
                    elif report_type == "Client Report":
                        writer.writerow(["Client", "Appointments", "Total Spent", "Average Spent"])
                        
                        with self.conn.cursor() as cursor:
                            cursor.execute(f"""
                                SELECT a.client_name, COUNT(*) as visits, 
                                    SUM(p.amount_paid) as total_spent,
                                    AVG(p.amount_paid) as avg_spent
                                FROM appointments a
                                JOIN payments p ON a.id = p.appointment_id
                                {date_filter}
                                GROUP BY a.client_name
                                ORDER BY total_spent DESC
                            """)
                            
                            for row in cursor.fetchall():
                                writer.writerow([
                                    row[0],
                                    row[1],
                                    float(row[2]) if row[2] else 0,
                                    float(row[3]) if row[3] else 0
                                ])
            
            elif file_path.endswith('.pdf'):
                try:

                    
                    # Create PDF document
                    doc = SimpleDocTemplate(file_path, pagesize=(letter))
                    elements = []
                    
                    # Add title and date range
                    styles = getSampleStyleSheet()
                    title = Paragraph(f"{report_type}", styles['Title'])
                    elements.append(title)
                    
                    date_range = Paragraph(f"Period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}", styles['Normal'])
                    elements.append(date_range)
                    elements.append(Spacer(1, 12))
                    
                    # Get headers and data based on report type
                    if report_type == "Revenue Report":
                        headers = ["Date", "Total Revenue", "Stylist", "Payment Method"]
                        
                        with self.conn.cursor() as cursor:
                            cursor.execute(f"""
                                SELECT DATE(p.payment_date) as date, p.amount_paid, a.stylist, p.payment_method
                                FROM payments p
                                JOIN appointments a ON p.appointment_id = a.id
                                {date_filter}
                                ORDER BY date
                            """)
                            data = cursor.fetchall()
                        
                        # Format data for the table
                        table_data = [headers]
                        for row in data:
                            formatted_row = [
                                row[0].strftime('%Y-%m-%d') if row[0] else '',
                                f"${float(row[1]):.2f}" if row[1] else '$0.00',
                                row[2] if row[2] else '',
                                row[3] if row[3] else ''
                            ]
                            table_data.append(formatted_row)
                        
                        # Add summary at the end
                        if data:
                            total_revenue = sum(float(row[1]) if row[1] else 0 for row in data)
                            elements.append(Paragraph(f"Total Revenue: ${total_revenue:.2f}", styles['Heading2']))
                    
                    elif report_type == "Appointment Report":
                        headers = ["Date", "Client Name", "Services", "Stylist", "Status"]
                        
                        with self.conn.cursor() as cursor:
                            cursor.execute(f"""
                                SELECT date, client_name, services, stylist, payment_status
                                FROM appointments
                                {appointment_filter}
                                ORDER BY date
                            """)
                            data = cursor.fetchall()
                        
                        table_data = [headers]
                        for row in data:
                            table_data.append(row)
                        
                        # Add summary
                        elements.append(Paragraph(f"Total Appointments: {len(data)}", styles['Heading2']))
                    
                    elif report_type == "Stylist Performance":
                        headers = ["Stylist", "Appointments", "Total Revenue", "Average Revenue"]
                        
                        with self.conn.cursor() as cursor:
                            cursor.execute(f"""
                                SELECT a.stylist, COUNT(*) as appt_count, 
                                    SUM(p.amount_paid) as total_revenue,
                                    AVG(p.amount_paid) as avg_revenue
                                FROM appointments a
                                JOIN payments p ON a.id = p.appointment_id
                                {date_filter}
                                GROUP BY a.stylist
                                ORDER BY total_revenue DESC
                            """)
                            data = cursor.fetchall()
                        
                        table_data = [headers]
                        for row in data:
                            formatted_row = [
                                row[0],
                                row[1],
                                f"${float(row[2]):.2f}" if row[2] else '$0.00',
                                f"${float(row[3]):.2f}" if row[3] else '$0.00'
                            ]
                            table_data.append(formatted_row)
                    
                    elif report_type == "Service Report":
                        headers = ["Service", "Count", "Total Revenue", "Average Revenue"]
                        
                        with self.conn.cursor() as cursor:
                            cursor.execute(f"""
                                SELECT a.services, COUNT(*) as count, 
                                    SUM(p.amount_paid) as total, 
                                    AVG(p.amount_paid) as average
                                FROM payments p
                                JOIN appointments a ON p.appointment_id = a.id
                                {date_filter}
                                GROUP BY a.services
                                ORDER BY total DESC
                            """)
                            data = cursor.fetchall()
                        
                        table_data = [headers]
                        for row in data:
                            formatted_row = [
                                row[0],
                                row[1],
                                f"${float(row[2]):.2f}" if row[2] else '$0.00',
                                f"${float(row[3]):.2f}" if row[3] else '$0.00'
                            ]
                            table_data.append(formatted_row)
                    
                    elif report_type == "Client Report":
                        headers = ["Client", "Appointments", "Total Spent", "Average Spent"]
                        
                        with self.conn.cursor() as cursor:
                            cursor.execute(f"""
                                SELECT a.client_name, COUNT(*) as visits, 
                                    SUM(p.amount_paid) as total_spent,
                                    AVG(p.amount_paid) as avg_spent
                                FROM appointments a
                                JOIN payments p ON a.id = p.appointment_id
                                {date_filter}
                                GROUP BY a.client_name
                                ORDER BY total_spent DESC
                            """)
                            data = cursor.fetchall()
                        
                        table_data = [headers]
                        for row in data:
                            formatted_row = [
                                row[0],
                                row[1],
                                f"${float(row[2]):.2f}" if row[2] else '$0.00',
                                f"${float(row[3]):.2f}" if row[3] else '$0.00'
                            ]
                            table_data.append(formatted_row)
                    
                    # Create and style the table
                    if table_data:
                        table = Table(table_data)
                        table.setStyle(TableStyle([
                            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
                            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                            ('FONTSIZE', (0, 0), (-1, 0), 12),
                            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                            ('GRID', (0, 0), (-1, -1), 1, colors.black),
                            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                            ('FONTSIZE', (0, 1), (-1, -1), 10),
                            ('TOPPADDING', (0, 1), (-1, -1), 8),
                            ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
                            # Alternate row colors for better readability
                            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                        ]))
                        
                        # Add alternating row colors
                        for i in range(1, len(table_data)):
                            if i % 2 == 0:
                                table.setStyle(TableStyle([
                                    ('BACKGROUND', (0, i), (-1, i), colors.lightgrey)
                                ]))
                        
                        elements.append(table)
                        
                        # Add timestamp
                        timestamp = Paragraph(f"Generated on: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal'])
                        elements.append(Spacer(1, 20))
                        elements.append(timestamp)
                        
                        # Build the PDF
                        doc.build(elements)
                    else:
                        messagebox.showinfo("No Data", "No data available for the selected date range.")
                        return
                        
                except ImportError:
                    messagebox.showerror("Export Error", "PDF export requires reportlab package. Please install it or export as CSV.")
                    return
            
            messagebox.showinfo("Success", f"{report_type} exported successfully to {file_path}")
        
        except Exception as e:
            messagebox.showerror("Export Error", f"Error exporting data: {e}")

    def generate_appointment_report(self, start_date, end_date, container):
        """
        Generate appointment statistics report
        """
        # Create frame for report content
        content_frame = tk.Frame(container, bg="white")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Fetch appointment data
        appointments_by_day = {}
        appointments_by_stylist = {}
        appointment_status = {
            'approved': 0,
            'unpaid': 0,
            'paid': 0
        }
        
        try:
            with self.conn.cursor() as cursor:
                # Appointments by day
                cursor.execute("""
                    SELECT date, COUNT(*) as count
                    FROM appointments
                    WHERE date BETWEEN %s AND %s
                    GROUP BY date
                    ORDER BY date
                """, (start_date, end_date))
                
                for row in cursor.fetchall():
                    date_str = row[0].strftime('%Y-%m-%d')
                    appointments_by_day[date_str] = row[1]
                
                # Appointments by stylist
                cursor.execute("""
                    SELECT stylist, COUNT(*) as count
                    FROM appointments
                    WHERE date BETWEEN %s AND %s
                    GROUP BY stylist
                    ORDER BY count DESC
                """, (start_date, end_date))
                
                for row in cursor.fetchall():
                    appointments_by_stylist[row[0]] = row[1]
                
                # Appointment status counts
                cursor.execute("""
                    SELECT payment_status, COUNT(*) as count
                    FROM appointments
                    WHERE date BETWEEN %s AND %s
                    GROUP BY payment_status
                """, (start_date, end_date))
                
                for row in cursor.fetchall():
                    if row[0] in appointment_status:
                        appointment_status[row[0]] = row[1]
        
        except Exception as e:
            messagebox.showerror("Database Error", f"Error fetching appointment data: {e}")
            return
        
        # Create summary statistics
        summary_frame = tk.Frame(content_frame, bg="white", bd=1, relief=tk.SOLID)
        summary_frame.pack(fill=tk.X, pady=10)
        
        total_appointments = sum(appointments_by_day.values())
        avg_daily_appointments = total_appointments / len(appointments_by_day) if appointments_by_day else 0
        top_stylist = max(appointments_by_stylist.items(), key=lambda x: x[1])[0] if appointments_by_stylist else "None"
        
        summary_items = [
            ("Total Appointments", f"{total_appointments}"),
            ("Avg. Daily Appointments", f"{avg_daily_appointments:.1f}"),
            ("Paid Appointments", f"{appointment_status['paid']} ({appointment_status['paid']/total_appointments*100:.1f}%)" if total_appointments > 0 else "0%"),
            ("Unpaid Appointments", f"{appointment_status['unpaid']} ({appointment_status['unpaid']/total_appointments*100:.1f}%)" if total_appointments > 0 else "0%")
        ]
        
        for i, (label, value) in enumerate(summary_items):
            tk.Label(summary_frame, text=label, font=("Arial", 11, "bold"), bg="white").grid(row=0, column=i, padx=20, pady=5)
            tk.Label(summary_frame, text=value, font=("Arial", 12), bg="white").grid(row=1, column=i, padx=20, pady=5)
        
        # Create charts
        charts_frame = tk.Frame(content_frame, bg="white")
        charts_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Appointments by day chart
        if appointments_by_day:
            daily_frame = tk.LabelFrame(charts_frame, text="Daily Appointments", bg="white")
            daily_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
            
            fig1, ax1 = plt.subplots(figsize=(6, 4))
            
            dates = list(appointments_by_day.keys())
            counts = list(appointments_by_day.values())
            
            ax1.bar(dates, counts, color="#4CAF50")
            ax1.set_title("Daily Appointments")
            ax1.set_xlabel("Date")
            ax1.set_ylabel("Number of Appointments")
            plt.xticks(rotation=45)
            plt.tight_layout()
            
            canvas1 = FigureCanvasTkAgg(fig1, master=daily_frame)
            canvas1.draw()
            canvas1.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Status distribution chart (pie chart)
        status_frame = tk.LabelFrame(charts_frame, text="Appointment Status", bg="white")
        status_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        fig2, ax2 = plt.subplots(figsize=(6, 4))
        
        labels = list(appointment_status.keys())
        sizes = list(appointment_status.values())
        colors = ['#4CAF50', '#FFC107', '#F44336']
        
        ax2.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
        ax2.axis('equal')
        ax2.set_title("Appointment Status Distribution")
        plt.tight_layout()
        
        canvas2 = FigureCanvasTkAgg(fig2, master=status_frame)
        canvas2.draw()
        canvas2.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Appointments by stylist table
        if appointments_by_stylist:
            stylist_frame = tk.LabelFrame(content_frame, text="Appointments by Stylist", bg="white")
            stylist_frame.pack(fill=tk.BOTH, expand=True, pady=10)
            
            # Create treeview
            columns = ("Stylist", "Appointments", "Percentage")
            tree = ttk.Treeview(stylist_frame, columns=columns, show="headings")
            
            # Configure columns
            for col in columns:
                tree.heading(col, text=col)
            
            tree.column("Stylist", width=200, anchor=tk.W)
            tree.column("Appointments", width=100, anchor=tk.CENTER)
            tree.column("Percentage", width=100, anchor=tk.CENTER)
            
            # Add scrollbar
            scrollbar = ttk.Scrollbar(stylist_frame, orient=tk.VERTICAL, command=tree.yview)
            tree.configure(yscroll=scrollbar.set)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            # Add data
            for stylist, count in appointments_by_stylist.items():
                percentage = (count / total_appointments * 100) if total_appointments > 0 else 0
                tree.insert("", tk.END, values=(
                    stylist,
                    count,
                    f"{percentage:.1f}%"
                ))

    def generate_stylist_report(self, start_date, end_date, container):
        """
        Generate stylist performance report
        """
        # Create frame for report content
        content_frame = tk.Frame(container, bg="white")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Fetch stylist performance data
        stylist_revenue = {}
        stylist_appointments = {}
        stylist_services = {}
        
        try:
            with self.conn.cursor() as cursor:
                # Revenue by stylist
                cursor.execute("""
                    SELECT a.stylist, SUM(p.amount_paid) as total, COUNT(*) as count
                    FROM payments p
                    JOIN appointments a ON p.appointment_id = a.id
                    WHERE p.payment_date BETWEEN %s AND %s
                    GROUP BY a.stylist
                    ORDER BY total DESC
                """, (start_date, end_date))
                
                for row in cursor.fetchall():
                    stylist = row[0]
                    revenue = float(row[1]) if row[1] else 0
                    count = row[2]
                    
                    stylist_revenue[stylist] = revenue
                    stylist_appointments[stylist] = count
                
                # Services by stylist (approximate)
                cursor.execute("""
                    SELECT a.stylist, a.services, COUNT(*) as count
                    FROM appointments a
                    WHERE a.date BETWEEN %s AND %s
                    GROUP BY a.stylist, a.services
                    ORDER BY a.stylist, count DESC
                """, (start_date, end_date))
                
                for row in cursor.fetchall():
                    stylist = row[0]
                    service = row[1]
                    count = row[2]
                    
                    if stylist not in stylist_services:
                        stylist_services[stylist] = {}
                    
                    stylist_services[stylist][service] = count
        
        except Exception as e:
            messagebox.showerror("Database Error", f"Error fetching stylist data: {e}")
            return
        
        # Create summary table
        summary_frame = tk.LabelFrame(content_frame, text="Stylist Performance Summary", bg="white")
        summary_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Create treeview
        columns = ("Stylist", "Appointments", "Total Revenue", "Avg Revenue per Appointment", "Most Common Service")
        tree = ttk.Treeview(summary_frame, columns=columns, show="headings")
        
        # Configure columns
        for col in columns:
            tree.heading(col, text=col)
        
        tree.column("Stylist", width=150, anchor=tk.W)
        tree.column("Appointments", width=100, anchor=tk.CENTER)
        tree.column("Total Revenue", width=150, anchor=tk.CENTER)
        tree.column("Avg Revenue per Appointment", width=200, anchor=tk.CENTER)
        tree.column("Most Common Service", width=200, anchor=tk.W)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(summary_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Add data
        for stylist in stylist_revenue.keys():
            appt_count = stylist_appointments.get(stylist, 0)
            revenue = stylist_revenue.get(stylist, 0)
            avg_revenue = revenue / appt_count if appt_count > 0 else 0
            
            # Find most common service
            most_common_service = "None"
            if stylist in stylist_services and stylist_services[stylist]:
                most_common_service = max(stylist_services[stylist].items(), key=lambda x: x[1])[0]
            
            tree.insert("", tk.END, values=(
                stylist,
                appt_count,
                f"${revenue:.2f}",
                f"${avg_revenue:.2f}",
                most_common_service
            ))
        
        # Create stylist revenue comparison chart
        if stylist_revenue:
            chart_frame = tk.LabelFrame(content_frame, text="Stylist Revenue Comparison", bg="white")
            chart_frame.pack(fill=tk.BOTH, expand=True, pady=10)
            
            fig, ax = plt.subplots(figsize=(10, 6))
            
            stylists = list(stylist_revenue.keys())
            revenues = list(stylist_revenue.values())
            
            bars = ax.bar(stylists, revenues, color="#2196F3")
            
            # Add labels above bars
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 5,
                        f'${height:.0f}',
                        ha='center', va='bottom', rotation=0)
            
            ax.set_title("Stylist Revenue Comparison")
            ax.set_xlabel("Stylist")
            ax.set_ylabel("Revenue ($)")
            plt.xticks(rotation=45)
            plt.tight_layout()
            
            canvas = FigureCanvasTkAgg(fig, master=chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def generate_service_report(self, start_date, end_date, container):
        """
        Generate service analysis report
        """
        # Create frame for report content
        content_frame = tk.Frame(container, bg="white")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Fetch service data
        service_count = {}
        service_revenue = {}
        
        try:
            with self.conn.cursor() as cursor:
                # Services and revenue (approximate)
                cursor.execute("""
                    SELECT a.services, COUNT(*) as count, SUM(p.amount_paid) as total
                    FROM appointments a
                    JOIN payments p ON a.id = p.appointment_id
                    WHERE p.payment_date BETWEEN %s AND %s
                    GROUP BY a.services
                    ORDER BY count DESC
                """, (start_date, end_date))
                
                for row in cursor.fetchall():
                    service = row[0]
                    count = row[1]
                    revenue = float(row[2]) if row[2] else 0
                    
                    service_count[service] = count
                    service_revenue[service] = revenue
        
        except Exception as e:
            messagebox.showerror("Database Error", f"Error fetching service data: {e}")
            return
        
        # Create summary statistics
        summary_frame = tk.Frame(content_frame, bg="white", bd=1, relief=tk.SOLID)
        summary_frame.pack(fill=tk.X, pady=10)
        
        total_services = sum(service_count.values())
        total_revenue = sum(service_revenue.values())
        top_service = max(service_count.items(), key=lambda x: x[1])[0] if service_count else "None"
        top_revenue_service = max(service_revenue.items(), key=lambda x: x[1])[0] if service_revenue else "None"
        
        summary_items = [
            ("Total Services Performed", f"{total_services}"),
            ("Total Revenue", f"${total_revenue:.2f}"),
            ("Most Popular Service", f"{top_service}"),
            ("Highest Revenue Service", f"{top_revenue_service}")
        ]
        
        for i, (label, value) in enumerate(summary_items):
            tk.Label(summary_frame, text=label, font=("Arial", 11, "bold"), bg="white").grid(row=0, column=i, padx=20, pady=5)
            tk.Label(summary_frame, text=value, font=("Arial", 12), bg="white").grid(row=1, column=i, padx=20, pady=5)
        
        # Create service analysis table
        table_frame = tk.LabelFrame(content_frame, text="Service Analysis", bg="white")
        table_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Create treeview
        columns = ("Service", "Count", "% of Total", "Revenue", "% of Revenue", "Avg Revenue")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        
        # Configure columns
        for col in columns:
            tree.heading(col, text=col)
        
        tree.column("Service", width=200, anchor=tk.W)
        tree.column("Count", width=80, anchor=tk.CENTER)
        tree.column("% of Total", width=80, anchor=tk.CENTER)
        tree.column("Revenue", width=100, anchor=tk.CENTER)
        tree.column("% of Revenue", width=100, anchor=tk.CENTER)
        tree.column("Avg Revenue", width=100, anchor=tk.CENTER)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Add data
        for service in service_count.keys():
            count = service_count.get(service, 0)
            revenue = service_revenue.get(service, 0)
            
            count_pct = (count / total_services * 100) if total_services > 0 else 0
            revenue_pct = (revenue / total_revenue * 100) if total_revenue > 0 else 0
            avg_revenue = revenue / count if count > 0 else 0
            
            tree.insert("", tk.END, values=(
                service,
                count,
                f"{count_pct:.1f}%",
                f"${revenue:.2f}",
                f"{revenue_pct:.1f}%",
                f"${avg_revenue:.2f}"
            ))
        
        # Create visualization
        if service_count and len(service_count) > 0:
            chart_frame = tk.Frame(content_frame, bg="white")
            chart_frame.pack(fill=tk.BOTH, expand=True, pady=10)
            
            # Service popularity chart
            pop_frame = tk.LabelFrame(chart_frame, text="Service Popularity", bg="white")
            pop_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
            
            fig1, ax1 = plt.subplots(figsize=(5, 4))
            
            # Limit to top 5 services for clarity
            top_services = dict(sorted(service_count.items(), key=lambda x: x[1], reverse=True)[:5])
            services = list(top_services.keys())
            counts = list(top_services.values())
            
            ax1.bar(services, counts, color="#4CAF50")
            ax1.set_title("Most Popular Services")
            ax1.set_xlabel("Service")
            ax1.set_ylabel("Number of Appointments")
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            
            canvas1 = FigureCanvasTkAgg(fig1, master=pop_frame)
            canvas1.draw()
            canvas1.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            # Service revenue chart
            rev_frame = tk.LabelFrame(chart_frame, text="Service Revenue", bg="white")
            rev_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
            
            fig2, ax2 = plt.subplots(figsize=(5, 4))
            
            # Limit to top 5 revenue services for clarity
            top_rev_services = dict(sorted(service_revenue.items(), key=lambda x: x[1], reverse=True)[:5])
            rev_services = list(top_rev_services.keys())
            revenues = list(top_rev_services.values())
            
            ax2.bar(rev_services, revenues, color="#2196F3")
            ax2.set_title("Highest Revenue Services")
            ax2.set_xlabel("Service")
            ax2.set_ylabel("Revenue ($)")
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            
            canvas2 = FigureCanvasTkAgg(fig2, master=rev_frame)
            canvas2.draw()
            canvas2.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def generate_client_report(self, start_date, end_date, container):
        # Clear preview frame
        
        
        # Create frame for report content
        content_frame = tk.Frame(container, bg="white")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Initialize client data dictionaries
        client_visits = {}
        client_spending = {}
        
        # Fetch client data
        try:
            with self.conn.cursor() as cursor:
                # Client visits - using client_name from appointments table
                cursor.execute("""
                    SELECT client_name, COUNT(id) as visit_count
                    FROM appointments
                    WHERE date BETWEEN %s AND %s
                    GROUP BY client_name
                    ORDER BY visit_count DESC
                """, (start_date, end_date))
                
                for row in cursor.fetchall():
                    client_name = row[0]
                    visits = int(row[1]) if row[1] else 0
                    client_visits[client_name] = visits
                
                # Client spending - joined with payments table
                cursor.execute("""
                    SELECT a.client_name, SUM(p.amount_paid) as total_spent
                    FROM appointments a
                    JOIN payments p ON a.id = p.appointment_id
                    WHERE a.date BETWEEN %s AND %s
                    GROUP BY a.client_name
                    ORDER BY total_spent DESC
                """, (start_date, end_date))
                
                for row in cursor.fetchall():
                    client_name = row[0]
                    spent = float(row[1]) if row[1] else 0
                    client_spending[client_name] = spent
        
        except Exception as e:
            messagebox.showerror("Database Error", f"Error fetching client data: {e}")
            return
        
        # Create summary statistics
        summary_frame = tk.Frame(content_frame, bg="white", bd=1, relief=tk.SOLID)
        summary_frame.pack(fill=tk.X, pady=10)
        
        total_clients = len(client_visits)
        total_visits = sum(client_visits.values())
        total_revenue = sum(client_spending.values())
        avg_revenue_per_client = total_revenue / total_clients if total_clients > 0 else 0
        
        summary_items = [
            ("Total Clients", str(total_clients)),
            ("Total Visits", str(total_visits)),
            ("Total Revenue", f"${total_revenue:.2f}"),
            ("Avg. Revenue/Client", f"${avg_revenue_per_client:.2f}")
        ]
        
        for i, (label, value) in enumerate(summary_items):
            tk.Label(summary_frame, text=label, font=("Arial", 11, "bold"), bg="white").grid(row=0, column=i, padx=20, pady=5)
            tk.Label(summary_frame, text=value, font=("Arial", 12), bg="white").grid(row=1, column=i, padx=20, pady=5)
        
        # Create client analysis table
        table_frame = tk.LabelFrame(content_frame, text="Top Client Analysis", bg="white")
        table_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Create treeview
        columns = ("Client", "Visits", "Total Spent", "Avg Spent per Visit")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        
        # Configure columns
        for col in columns:
            tree.heading(col, text=col)
        
        tree.column("Client", width=200, anchor=tk.W)
        tree.column("Visits", width=100, anchor=tk.CENTER)
        tree.column("Total Spent", width=150, anchor=tk.CENTER)
        tree.column("Avg Spent per Visit", width=150, anchor=tk.CENTER)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Add data (top 20 clients by visits)
        top_clients = dict(sorted(client_visits.items(), key=lambda x: x[1], reverse=True)[:20])
        for client in top_clients.keys():
            visits = client_visits.get(client, 0)
            spent = client_spending.get(client, 0)
            avg_spent = spent / visits if visits > 0 else 0
            
            tree.insert("", tk.END, values=(
                client,
                visits,
                f"${spent:.2f}",
                f"${avg_spent:.2f}"
            ))
        
        # Create visualization
        if client_visits and len(client_visits) > 0:
            chart_frame = tk.Frame(content_frame, bg="white")
            chart_frame.pack(fill=tk.BOTH, expand=True, pady=10)
            
            # Top clients by visits chart
            visits_frame = tk.LabelFrame(chart_frame, text="Top Clients by Visits", bg="white")
            visits_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
            
            fig1, ax1 = plt.subplots(figsize=(5, 4))
            
            # Limit to top 10 clients for clarity
            top_visit_clients = dict(sorted(client_visits.items(), key=lambda x: x[1], reverse=True)[:10])
            clients = list(top_visit_clients.keys())
            visits = list(top_visit_clients.values())
            
            ax1.barh(clients, visits, color="#4CAF50")
            ax1.set_title("Top Clients by Number of Visits")
            ax1.set_xlabel("Number of Visits")
            ax1.set_ylabel("Client")
            plt.tight_layout()
            
            canvas1 = FigureCanvasTkAgg(fig1, master=visits_frame)
            canvas1.draw()
            canvas1.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            # Top clients by spending chart
            spend_frame = tk.LabelFrame(chart_frame, text="Top Clients by Spending", bg="white")
            spend_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
            
            fig2, ax2 = plt.subplots(figsize=(5, 4))
            
            # Limit to top 10 spending clients for clarity
            top_spend_clients = dict(sorted(client_spending.items(), key=lambda x: x[1], reverse=True)[:10])
            spend_clients = list(top_spend_clients.keys())
            spending = list(top_spend_clients.values())
            
            ax2.barh(spend_clients, spending, color="#2196F3")
            ax2.set_title("Top Clients by Total Spending")
            ax2.set_xlabel("Total Spent ($)")
            ax2.set_ylabel("Client")
            plt.tight_layout()
            
            canvas2 = FigureCanvasTkAgg(fig2, master=spend_frame)
            canvas2.draw()
            canvas2.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)



    def export_data(self):
        """
        Export all appointments data to CSV or PDF file
        """
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("PDF files", "*.pdf")],
            initialfile=f"all_appointments_{datetime.datetime.now().strftime('%Y%m%d')}"
        )
        
        if not file_path:
            return

        try:
            if file_path.endswith('.csv'):
                with open(file_path, mode='w', newline='') as file:
                    writer = csv.writer(file)
                    writer.writerow(["ID", "Client Name", "Services", "Stylist", "Date", "Time", "Total Price", "Payment Status"])
                    
                    with self.conn.cursor() as cursor:
                        cursor.execute("SELECT * FROM appointments")
                        for row in cursor.fetchall():
                            writer.writerow(row)
            
            elif file_path.endswith('.pdf'):
                try:
                   
                    # Create PDF document
                    doc = SimpleDocTemplate(file_path, pagesize=letter)
                    elements = []
                    
                    # Add title
                    styles = getSampleStyleSheet()
                    title = Paragraph("Appointments Report", styles['Title'])
                    elements.append(title)
                    elements.append(Spacer(1, 12))
                    
                    # Get data
                    with self.conn.cursor() as cursor:
                        cursor.execute("SELECT * FROM appointments")
                        data = cursor.fetchall()
                    
                    # Add headers
                    headers = ["ID", "Client Name", "Services", "Stylist", "Date", "Time", "Total Price", "Payment Status"]
                    table_data = [headers]
                    
                    # Add rows
                    for row in data:
                        table_data.append(row)
                    
                    # Create table
                    table = Table(table_data)
                    table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, 0), 12),
                        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                        ('GRID', (0, 0), (-1, -1), 1, colors.black),
                        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                        ('FONTSIZE', (0, 1), (-1, -1), 10),
                        ('TOPPADDING', (0, 1), (-1, -1), 8),
                        ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
                    ]))
                    
                    elements.append(table)
                    doc.build(elements)
                    
                except ImportError:
                    messagebox.showerror("Export Error", "PDF export requires reportlab package. Please install it or export as CSV.")
                    return
                    
            messagebox.showinfo("Success", "Data exported successfully to " + file_path)
        except Exception as e:
            messagebox.showerror("Export Error", f"Error exporting data: {e}")

    

# Main application
if __name__ == "__main__":
    root = tk.Tk()
    app = AdminDashboard(root)
    root.mainloop()
