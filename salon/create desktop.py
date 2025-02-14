import tkinter as tk


StaffWindow = tk.Tk()
StaffWindow.geometry("900x500")
StaffWindow. title("Staff Management System")

toggle_icon = tk.PhotoImage(file="menu.png").subsample(20, 20)
toggle_icon_close = tk.PhotoImage(file="menu.png").subsample(20, 20)
receipt_icon = tk.PhotoImage(file="bill.png").subsample(17, 17 )
product_icon = tk.PhotoImage(file="bill.png").subsample(17, 17)

def switch_indication(indicator_lb):
    receipt_indicator.config(bg=menu_bar_colour)
    product_indicator.config(bg=menu_bar_colour)

    indicator_lb.config(bg="white")
    
    if menu_bar_frame.winfo_width > 45:
        collapse_menu()


def extending_menu_bar():
    current_width = menu_bar_frame.winfo_width()
    if not current_width > 150:

        current_width += 10
        menu_bar_frame.configure(width=current_width)
        StaffWindow.after(ms=8, func=extending_menu_bar)

def folding_menu_bar():
    current_width = menu_bar_frame.winfo_width()    
    if not current_width != 45:
        current_width -= 10
        menu_bar_frame.configure(width=current_width)
        StaffWindow.after(ms=8, func=folding_menu_bar)

def extend_menu_bar():
    extending_menu_bar()
    menu_bar_frame.configure(width=150)
    toggle_menu_button.configure(image=toggle_icon_close, command=collapse_menu)

def collapse_menu():
    folding_menu_bar()
    menu_bar_frame.configure(width=45)
    toggle_menu_button.configure(image=toggle_icon, command=extend_menu_bar) 


def receipt_page():
    receipt_fm = tk.Frame(page_frame)

    receipt_fm.place(fill=tk.BOTH, expand= True)
    
page_frame: tk.Frame = tk.Frame(StaffWindow)
page_frame.place(relwidth= 2, relheight=2, x=50)

menu_bar_colour = "#2b2927"
menu_bar_frame = tk.Frame(StaffWindow, bg=menu_bar_colour)
menu_bar_frame.pack(fill=tk.Y, side=tk.LEFT, padx=0, pady=0)
menu_bar_frame.pack_propagate(flag=False)


toggle_menu_button = tk.Button( menu_bar_frame, image=toggle_icon, bg="#2b2927", bd=0, activebackground="#2b2927", command=extend_menu_bar)
toggle_menu_button.place(x=10, y=4)


receipt_btn = tk.Button(menu_bar_frame, image=receipt_icon, bg=menu_bar_colour, bd=0, activebackground= menu_bar_colour, command=lambda: switch_indication(indicator_lb= receipt_indicator))
receipt_btn.place(x=10, y=130, width=30, height=30)
receipt_indicator = tk.Label(menu_bar_frame, bg= menu_bar_colour )
receipt_indicator.place(x=3, y=130, width=3, height=30)
receipt_lb = tk.Label(menu_bar_frame, text="Receipt", font=('Bold', 15), bg=menu_bar_colour, fg="white", anchor=tk.W)
receipt_lb.place(x=45, y=130, width=150, height=30)
receipt_lb.bind("<Button-1>", lambda e: switch_indication(indicator_lb= receipt_indicator))




product_btn = tk.Button(menu_bar_frame, image = product_icon, bg=menu_bar_colour, bd=0, activebackground=menu_bar_colour, command=lambda: switch_indication(indicator_lb= product_indicator))
product_btn.place(x=10, y=170, width=30, height=30) 
product_indicator = tk.Label(menu_bar_frame, bg=menu_bar_colour)
product_indicator.place(x=3, y=170, width=3, height=30)
product_lb = tk.Label(menu_bar_frame, text="Product", font=('Bold', 15), bg=menu_bar_colour, fg="white", anchor=tk.W)
product_lb.place(x=45, y=170, width=150, height=30)

menu_bar_frame.configure(width=45)

StaffWindow.mainloop()