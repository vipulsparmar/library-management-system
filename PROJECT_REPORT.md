# Project Report: Library Management System

## 1. Introduction
The Library Management System is a web-based application designed to automate the manual processes of a library. It allows the administrator to manage books, members, and the circulation (issue/return) of books efficiently. 

## 2. Objective
- To reduce manual paperwork in libraries.
- To maintain accurate records of books and members.
- To automatically calculate fines for late book returns.
- To provide quick search and reporting capabilities.

## 3. System Requirements
- **Hardware:** Any modern PC with at least 4GB RAM.
- **Software:** 
  - Python 3.8+
  - Flask Web Framework
  - Modern Web Browser (Chrome, Firefox, Edge)

## 4. Methodology
The project follows a modular approach:
- **Data Layer:** Uses CSV files to store information about books, members, and transactions. This removes the need for complex database installation.
- **Logic Layer (Python/Flask):** Handles the core business logic like authenticating the admin, processing book issues, and calculating overdue fines.
- **Presentation Layer (HTML/CSS):** Provides a clean and interactive user interface for the administrator.

## 5. Main Features
1. **Dashboard:** Gives a summary of total books, available books, and active members.
2. **Book Inventory:** Add new book entries and search existing ones.
3. **Member Registry:** Maintain a list of students or members who can borrow books.
4. **Transaction Management:** Handled via the 'Issue' and 'Return' modules.
5. **Fine Calculation Logic:** `Days Overdue = (Current Date - Issue Date) - 14`. If positive, `Fine = Overdue Days * 5`.

## 6. Conclusion
The system successfully demonstrates the use of Python for building real-world applications. By using file-based storage, it remains lightweight and portable, making it an ideal solution for small libraries or educational project demonstrations.
