import customtkinter
from auth import LoginForm

if __name__ == "__main__":
    root = customtkinter.CTk()
    login_form = LoginForm(root)
    root.mainloop()