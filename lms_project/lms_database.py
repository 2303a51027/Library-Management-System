# Singleton pattern Library Management System database

class LMSDatabase:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.users = []
            cls._instance.books = []
        return cls._instance

class User:
    def __init__(self, username, password, role="member"):
        self.username = username
        self.password = password
        self.role = role
        self.issued_books = []

class Book:
    def __init__(self, title, author, copies=1):
        self.title = title
        self.author = author
        self.copies = copies
        self.issued_to = []

    def issue_book(self, user):
        if self.copies > 0 and user not in self.issued_to:
            self.issued_to.append(user)
            user.issued_books.append(self)
            self.copies -= 1
            return True
        return False

    def return_book(self, user):
        if user in self.issued_to:
            self.issued_to.remove(user)
            user.issued_books.remove(self)
            self.copies += 1
            return True
        return False
