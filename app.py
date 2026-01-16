"""
Library Management System - Flask Application
A simple library management system for college project
Author: Student Project
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash
import csv
import os
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = 'library_secret_key_123'  # For session management

# ============================================
# DATA FILE PATHS
# ============================================
DATA_DIR = 'data'
BOOKS_FILE = os.path.join(DATA_DIR, 'books.csv')
MEMBERS_FILE = os.path.join(DATA_DIR, 'members.csv')
TRANSACTIONS_FILE = os.path.join(DATA_DIR, 'transactions.csv')

# Admin credentials (hardcoded for simplicity)
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin123'

# Fine calculation: Rs.5 per day after 14 days
FINE_PER_DAY = 5
RETURN_DAYS = 14

# ============================================
# HELPER FUNCTIONS FOR CSV OPERATIONS
# ============================================

def ensure_data_files():
    """Create data directory and CSV files if they don't exist"""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    
    # Create books.csv with headers
    if not os.path.exists(BOOKS_FILE):
        with open(BOOKS_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Book_ID', 'Title', 'Author', 'Category', 'Available'])
    
    # Create members.csv with headers
    if not os.path.exists(MEMBERS_FILE):
        with open(MEMBERS_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Member_ID', 'Name', 'Email', 'Phone', 'Join_Date'])
    
    # Create transactions.csv with headers
    if not os.path.exists(TRANSACTIONS_FILE):
        with open(TRANSACTIONS_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Transaction_ID', 'Book_ID', 'Member_ID', 'Issue_Date', 'Return_Date', 'Fine'])

def read_csv(filename):
    """Read data from CSV file and return as list of dictionaries"""
    data = []
    if os.path.exists(filename):
        with open(filename, 'r') as f:
            reader = csv.DictReader(f)
            data = list(reader)
    return data

def write_csv(filename, data, fieldnames):
    """Write data to CSV file"""
    with open(filename, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)

def get_next_id(data, id_field):
    """Generate next ID for new entries"""
    if not data:
        return 1
    max_id = max([int(item[id_field]) for item in data])
    return max_id + 1

def calculate_fine(issue_date_str):
    """Calculate fine based on issue date"""
    issue_date = datetime.strptime(issue_date_str, '%Y-%m-%d')
    today = datetime.now()
    days_passed = (today - issue_date).days
    
    if days_passed > RETURN_DAYS:
        overdue_days = days_passed - RETURN_DAYS
        fine = overdue_days * FINE_PER_DAY
        return fine
    return 0

# ============================================
# ROUTES - LOGIN & LOGOUT
# ============================================

@app.route('/')
def index():
    """Home page - redirect to login"""
    if 'logged_in' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Admin login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Check credentials
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['logged_in'] = True
            session['username'] = username
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials! Try: admin / admin123', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Logout and clear session"""
    session.clear()
    flash('Logged out successfully!', 'success')
    return redirect(url_for('login'))

# ============================================
# ROUTES - DASHBOARD
# ============================================

@app.route('/dashboard')
def dashboard():
    """Main dashboard showing statistics"""
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    # Get statistics
    books = read_csv(BOOKS_FILE)
    members = read_csv(MEMBERS_FILE)
    transactions = read_csv(TRANSACTIONS_FILE)
    
    total_books = len(books)
    available_books = len([b for b in books if b['Available'] == 'Yes'])
    total_members = len(members)
    issued_books = len([t for t in transactions if t['Return_Date'] == ''])
    
    stats = {
        'total_books': total_books,
        'available_books': available_books,
        'total_members': total_members,
        'issued_books': issued_books
    }
    
    return render_template('dashboard.html', stats=stats)

# ============================================
# ROUTES - BOOKS MANAGEMENT
# ============================================

@app.route('/books', methods=['GET', 'POST'])
def books():
    """Display and add books"""
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        # Add new book
        books_data = read_csv(BOOKS_FILE)
        new_book = {
            'Book_ID': str(get_next_id(books_data, 'Book_ID')),
            'Title': request.form.get('title'),
            'Author': request.form.get('author'),
            'Category': request.form.get('category'),
            'Available': 'Yes'
        }
        books_data.append(new_book)
        write_csv(BOOKS_FILE, books_data, ['Book_ID', 'Title', 'Author', 'Category', 'Available'])
        flash('Book added successfully!', 'success')
        return redirect(url_for('books'))
    
    # Display all books
    books_data = read_csv(BOOKS_FILE)
    
    # Search functionality
    search = request.args.get('search', '')
    if search:
        books_data = [b for b in books_data if 
                     search.lower() in b['Title'].lower() or 
                     search.lower() in b['Book_ID'].lower()]
    
    return render_template('books.html', books=books_data, search=search)

# ============================================
# ROUTES - MEMBERS MANAGEMENT
# ============================================

@app.route('/members', methods=['GET', 'POST'])
def members():
    """Display and add members"""
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        # Add new member
        members_data = read_csv(MEMBERS_FILE)
        new_member = {
            'Member_ID': str(get_next_id(members_data, 'Member_ID')),
            'Name': request.form.get('name'),
            'Email': request.form.get('email'),
            'Phone': request.form.get('phone'),
            'Join_Date': datetime.now().strftime('%Y-%m-%d')
        }
        members_data.append(new_member)
        write_csv(MEMBERS_FILE, members_data, ['Member_ID', 'Name', 'Email', 'Phone', 'Join_Date'])
        flash('Member added successfully!', 'success')
        return redirect(url_for('members'))
    
    # Display all members
    members_data = read_csv(MEMBERS_FILE)
    
    return render_template('members.html', members=members_data)

# ============================================
# ROUTES - ISSUE BOOKS
# ============================================

@app.route('/issue', methods=['GET', 'POST'])
def issue_book():
    """Issue book to member"""
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        book_id = request.form.get('book_id')
        member_id = request.form.get('member_id')
        
        # Check if book is available
        books_data = read_csv(BOOKS_FILE)
        book = next((b for b in books_data if b['Book_ID'] == book_id), None)
        
        if not book:
            flash('Book not found!', 'error')
            return redirect(url_for('issue_book'))
        
        if book['Available'] == 'No':
            flash('Book is already issued!', 'error')
            return redirect(url_for('issue_book'))
        
        # Mark book as unavailable
        book['Available'] = 'No'
        write_csv(BOOKS_FILE, books_data, ['Book_ID', 'Title', 'Author', 'Category', 'Available'])
        
        # Create transaction record
        transactions_data = read_csv(TRANSACTIONS_FILE)
        new_transaction = {
            'Transaction_ID': str(get_next_id(transactions_data, 'Transaction_ID')),
            'Book_ID': book_id,
            'Member_ID': member_id,
            'Issue_Date': datetime.now().strftime('%Y-%m-%d'),
            'Return_Date': '',
            'Fine': '0'
        }
        transactions_data.append(new_transaction)
        write_csv(TRANSACTIONS_FILE, transactions_data, 
                 ['Transaction_ID', 'Book_ID', 'Member_ID', 'Issue_Date', 'Return_Date', 'Fine'])
        
        flash(f'Book issued successfully! Return within {RETURN_DAYS} days to avoid fine.', 'success')
        return redirect(url_for('issue_book'))
    
    # Display available books and members
    books_data = read_csv(BOOKS_FILE)
    available_books = [b for b in books_data if b['Available'] == 'Yes']
    members_data = read_csv(MEMBERS_FILE)
    
    return render_template('issue.html', books=available_books, members=members_data)

# ============================================
# ROUTES - RETURN BOOKS
# ============================================

@app.route('/return', methods=['GET', 'POST'])
def return_book():
    """Return book and calculate fine"""
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        transaction_id = request.form.get('transaction_id')
        
        # Find transaction
        transactions_data = read_csv(TRANSACTIONS_FILE)
        transaction = next((t for t in transactions_data if t['Transaction_ID'] == transaction_id), None)
        
        if not transaction:
            flash('Transaction not found!', 'error')
            return redirect(url_for('return_book'))
        
        # Calculate fine
        fine = calculate_fine(transaction['Issue_Date'])
        transaction['Return_Date'] = datetime.now().strftime('%Y-%m-%d')
        transaction['Fine'] = str(fine)
        
        # Update transaction
        write_csv(TRANSACTIONS_FILE, transactions_data,
                 ['Transaction_ID', 'Book_ID', 'Member_ID', 'Issue_Date', 'Return_Date', 'Fine'])
        
        # Mark book as available
        books_data = read_csv(BOOKS_FILE)
        book = next((b for b in books_data if b['Book_ID'] == transaction['Book_ID']), None)
        if book:
            book['Available'] = 'Yes'
            write_csv(BOOKS_FILE, books_data, ['Book_ID', 'Title', 'Author', 'Category', 'Available'])
        
        if fine > 0:
            flash(f'Book returned! Fine: Rs.{fine}', 'warning')
        else:
            flash('Book returned successfully! No fine.', 'success')
        
        return redirect(url_for('return_book'))
    
    # Display issued books
    transactions_data = read_csv(TRANSACTIONS_FILE)
    books_data = read_csv(BOOKS_FILE)
    members_data = read_csv(MEMBERS_FILE)
    
    # Get active transactions (not returned)
    active_transactions = [t for t in transactions_data if t['Return_Date'] == '']
    
    # Enrich with book and member details
    for t in active_transactions:
        book = next((b for b in books_data if b['Book_ID'] == t['Book_ID']), None)
        member = next((m for m in members_data if m['Member_ID'] == t['Member_ID']), None)
        t['Book_Title'] = book['Title'] if book else 'Unknown'
        t['Member_Name'] = member['Name'] if member else 'Unknown'
        t['Pending_Fine'] = calculate_fine(t['Issue_Date'])
    
    return render_template('return.html', transactions=active_transactions)

# ============================================
# ROUTES - REPORTS
# ============================================

@app.route('/reports')
def reports():
    """Display reports: issued books and available books"""
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    books_data = read_csv(BOOKS_FILE)
    transactions_data = read_csv(TRANSACTIONS_FILE)
    members_data = read_csv(MEMBERS_FILE)
    
    # Available books
    available_books = [b for b in books_data if b['Available'] == 'Yes']
    
    # Issued books (active transactions)
    issued_transactions = [t for t in transactions_data if t['Return_Date'] == '']
    
    # Enrich issued books with details
    for t in issued_transactions:
        book = next((b for b in books_data if b['Book_ID'] == t['Book_ID']), None)
        member = next((m for m in members_data if m['Member_ID'] == t['Member_ID']), None)
        t['Book_Title'] = book['Title'] if book else 'Unknown'
        t['Member_Name'] = member['Name'] if member else 'Unknown'
    
    return render_template('reports.html', 
                         available_books=available_books,
                         issued_books=issued_transactions)

# ============================================
# MAIN - RUN APPLICATION
# ============================================

if __name__ == '__main__':
    ensure_data_files()  # Create CSV files on first run
    print("\n" + "="*50)
    print("Library Management System Started!")
    print("="*50)
    print("Admin Login: admin / admin123")
    print("Open: http://127.0.0.1:5000")
    print("="*50 + "\n")
    app.run(debug=True)
