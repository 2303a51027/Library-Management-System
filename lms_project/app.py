from flask import Flask, render_template, request, redirect, url_for, session
from lms_database import LMSDatabase, User, Book

app = Flask(__name__)
app.secret_key = "librarysecret"
db = LMSDatabase()

# ===== Prepopulate some demo users and books =====
def prepopulate():
    if not db.users:
        librarian = User("librarian", "admin123", "librarian")
        member = User("student1", "pass123", "member")
        db.users.extend([librarian, member])
        book1 = Book("Python Programming", "John Doe", 3)
        book2 = Book("Web Development", "Jane Smith", 2)
        db.books.extend([book1, book2])
prepopulate()

# ===== Helper =====
def get_current_user():
    if 'username' in session:
        return next((u for u in db.users if u.username == session['username']), None)
    return None

# ===== Home =====
@app.route('/')
def home():
    current_user = get_current_user()
    return render_template('home.html', books=db.books, current_user=current_user)

# ===== Register =====
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']
        if any(u.username == username for u in db.users):
            return "Username already exists!"
        user = User(username, password, role)
        db.users.append(user)
        session['username'] = user.username
        session['role'] = user.role
        return redirect(url_for('home'))
    return render_template('register.html')

# ===== Login =====
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method=='POST':
        username = request.form['username']
        password = request.form['password']
        user = next((u for u in db.users if u.username==username and u.password==password), None)
        if user:
            session['username'] = user.username
            session['role'] = user.role
            return redirect(url_for('home'))
        return "Invalid username or password!"
    return render_template('login.html')

# ===== Logout =====
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

# ===== Librarian Dashboard =====
@app.route('/librarian_dashboard')
def librarian_dashboard():
    current_user = get_current_user()
    if not current_user or current_user.role != "librarian":
        return redirect(url_for('login'))
    return render_template('librarian_dashboard.html', librarian=current_user, books=db.books)

# ===== Member Dashboard =====
@app.route('/member_dashboard')
def member_dashboard():
    current_user = get_current_user()
    if not current_user or current_user.role != "member":
        return redirect(url_for('login'))
    available_books = [b for b in db.books if b not in current_user.issued_books and b.copies>0]
    return render_template('member_dashboard.html', member=current_user, available_books=available_books)

# ===== Add Book =====
@app.route('/add_book', methods=['GET','POST'])
def add_book():
    current_user = get_current_user()
    if not current_user or current_user.role != "librarian":
        return redirect(url_for('login'))
    if request.method=='POST':
        title = request.form['title']
        author = request.form['author']
        copies = int(request.form['copies'])
        book = Book(title, author, copies)
        db.books.append(book)
        return redirect(url_for('librarian_dashboard'))
    return render_template('add_book.html')

# ===== Book Detail =====
@app.route('/book/<book_title>')
def book_detail(book_title):
    current_user = get_current_user()
    book = next((b for b in db.books if b.title==book_title), None)
    return render_template('book_detail.html', book=book, current_user=current_user)

# ===== Issue Book =====
@app.route('/issue/<book_title>')
def issue(book_title):
    current_user = get_current_user()
    if not current_user or current_user.role != "member":
        return redirect(url_for('login'))
    book = next((b for b in db.books if b.title==book_title), None)
    if book:
        book.issue_book(current_user)
    return redirect(url_for('member_dashboard'))

# ===== Return Book =====
@app.route('/return/<book_title>')
def return_book(book_title):
    current_user = get_current_user()
    if not current_user or current_user.role != "member":
        return redirect(url_for('login'))
    book = next((b for b in db.books if b.title==book_title), None)
    if book:
        book.return_book(current_user)
    return redirect(url_for('member_dashboard'))

if __name__=="__main__":
    app.run(debug=True)
