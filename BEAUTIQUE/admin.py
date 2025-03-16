class AdminWindow:
    def __init__(self, name, email):
        self.name = name
        self.email = email

    def display_info(self):
        print(f"Admin Name: {self.name}")
        print(f"Admin Email: {self.email}")

# Example usage
if __name__ == "__main__":
    admin = AdminWindow("John Doe", "john.doe@example.com")
    admin.display_info()
