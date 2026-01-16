# Viva Questions & Answers

### 1. What is Flask and why did you use it?
**Answer:** Flask is a "micro" web framework for Python. I used it because it is lightweight, easy to learn for beginners, and perfect for small projects like this Library System.

### 2. Why did you use CSV files instead of a database like MySQL?
**Answer:** CSV files are simple, human-readable, and don't require any additional software installation or configuration. For a college project of this scale, CSV files provide an easy way to demonstrate data persistence.

### 3. How does the fine calculation logic work?
**Answer:** The system checks the `Issue_Date` from the transaction records. It calculates the difference between today's date and the issue date. if the difference is more than 14 days, it multiplies the extra days by the fine rate (Rs. 5) to get the total fine.

### 4. What is `app.secret_key` used for in your code?
**Answer:** It is used by Flask to securely sign the session cookie. This is necessary because we are using sessions to keep the admin logged in.

### 5. What are the key Python libraries used in this project?
**Answer:**
- `flask`: For creating the web server and handling routes.
- `csv`: For reading and writing data to the files.
- `os`: For handling file paths and directories.
- `datetime`: For handling dates and calculating fines.

### 6. How do you handle search functionality?
**Answer:** When the user enters a search term, the Python code reads the entire `books.csv` file into a list of dictionaries. It then uses a "list comprehension" to filter only those books where the search term matches the title or ID.

### 7. What happens if a book is already issued and someone tries to issue it again?
**Answer:** The code checks the `Available` column in the `books.csv` file. If the value is 'No', the request is rejected with an error message, and the book won't appear in the dropdown menu for issuing.

### 8. How can you scale this project for a real library?
**Answer:** For a professional version, we would replace CSV files with a relational database (like PostgreSQL), add a barcode scanner integration, and create a separate login for members to view their own history.
