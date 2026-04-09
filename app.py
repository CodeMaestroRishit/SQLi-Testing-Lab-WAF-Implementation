from flask import Flask, render_template, request, g
import sqlite3

app = Flask(__name__)

# Initialize the in-memory SQLite database connection
def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(':memory:')
        g.db.row_factory = sqlite3.Row
        
        # Populate the database for the first time
        cursor = g.db.cursor()
        cursor.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)")
        cursor.execute("CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, description TEXT)")
        cursor.execute("CREATE TABLE sensitive_data (id INTEGER PRIMARY KEY, customer_name TEXT, ssn TEXT, cc_number TEXT)")
        cursor.execute("INSERT INTO users (username, password) VALUES ('admin', 'admin123')")
        
        # Populate dummy products
        cursor.execute("INSERT INTO products (name, description) VALUES ('Smartphone X', 'Latest flagship smartphone')")
        cursor.execute("INSERT INTO products (name, description) VALUES ('Laptop Pro', 'High performance laptop for professionals')")
        cursor.execute("INSERT INTO products (name, description) VALUES ('Wireless Earbuds', 'Noise cancelling bluetooth earbuds')")
        
        # Populate sensitive data (SSNs and CCs)
        cursor.execute("INSERT INTO sensitive_data (customer_name, ssn, cc_number) VALUES ('Alice Smith', 'AAA-GG-SSSS', '4111-2222-3333-4444')")
        cursor.execute("INSERT INTO sensitive_data (customer_name, ssn, cc_number) VALUES ('Bob Jones', 'BBB-GG-SSSS', '5555-6666-7777-8888')")
        cursor.execute("INSERT INTO sensitive_data (customer_name, ssn, cc_number) VALUES ('Charlie Brown', 'CCC-GG-SSSS', '4444-5555-6666-7777')")
        
        g.db.commit()
    return g.db

@app.teardown_appcontext
def close_db(error):
    db = g.pop('db', None)
    if db is not None:
        db.close()

@app.route('/')
def index():
    # Make sure DB exists
    get_db()
    return render_template('index.html')

@app.route('/vulnerable-login', methods=['POST'])
def vulnerable_login():
    db = get_db()
    cursor = db.cursor()
    
    username = request.form.get('username', '')
    password = request.form.get('password', '')
    
    # -------------------------------------------------------------
    # VULNERABLE CODE - Unsafe string concatenation
    # -------------------------------------------------------------
    # Using f-strings to pass user input directly into the SQL query
    # allowing for logic manipulation via inputs like ' OR 1=1 --
    raw_query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
    
    login_success = False
    
    try:
        # Executing the raw concatenated query
        cursor.execute(raw_query)
        user = cursor.fetchone()
        if user:
            login_success = True
    except sqlite3.Error as e:
        # For the lab we catch the syntax error but for demonstration we don't crash
        pass
    
    return render_template('index.html', 
                           is_vulnerable=True,
                           submitted_username=username,
                           query_executed=raw_query,
                           login_success=login_success)

@app.route('/secure-login', methods=['POST'])
def secure_login():
    db = get_db()
    cursor = db.cursor()
    
    username = request.form.get('username', '')
    password = request.form.get('password', '')
    
    # -------------------------------------------------------------
    # SECURE CODE - Parameterized Queries / Prepared Statements
    # -------------------------------------------------------------
    # Using parameterized queries. The '?' acts as a placeholder
    # ensuring the data is strictly evaluated as a literal string.
    secure_query = "SELECT * FROM users WHERE username=? AND password=?"
    
    login_success = False
    
    try:
        # Executing the query with a tuple of parameters
        cursor.execute(secure_query, (username, password))
        user = cursor.fetchone()
        if user:
            login_success = True
    except sqlite3.Error as e:
        pass
    
    # For visualization, we explicitly format how the driver executed it safely
    visualization_query = f"Execution Type: Prepared Statement (Parameterized)\n"
    visualization_query += f"Prepared Query: SELECT * FROM users WHERE username=? AND password=?\n"
    visualization_query += f"Bound Parameters: ('{username}', '{password}')\n\n"
    visualization_query += f"Driver strictly binds the parameters to placeholders structure."
    
    return render_template('index.html', 
                           is_vulnerable=False,
                           submitted_username=username,
                           query_executed=visualization_query,
                           login_success=login_success)

@app.route('/vulnerable-search', methods=['POST'])
def vulnerable_search():
    db = get_db()
    cursor = db.cursor()
    
    search_term = request.form.get('search_term', '')
    
    # -------------------------------------------------------------
    # VULNERABLE CODE - Unsafe string concatenation (UNION SQLi)
    # -------------------------------------------------------------
    # Example payload: ' UNION SELECT customer_name, ssn FROM sensitive_data --
    raw_query = f"SELECT name, description FROM products WHERE name LIKE '%{search_term}%'"
    
    results = []
    try:
        cursor.execute(raw_query)
        # Fetching all results, effectively dumping the database if UNION is used
        results = [dict(row) for row in cursor.fetchall()]
    except sqlite3.Error as e:
        pass
        
    return render_template('index.html',
                           is_vulnerable=True,
                           search_mode=True,
                           submitted_search=search_term,
                           query_executed=raw_query,
                           search_results=results)

@app.route('/secure-search', methods=['POST'])
def secure_search():
    db = get_db()
    cursor = db.cursor()
    
    search_term = request.form.get('search_term', '')
    
    # -------------------------------------------------------------
    # SECURE CODE - Parameterized queries
    # -------------------------------------------------------------
    secure_query = "SELECT name, description FROM products WHERE name LIKE ?"
    
    results = []
    try:
        # We append wildcard manually to the parameter, NOT the query string
        cursor.execute(secure_query, (f"%{search_term}%",))
        results = [dict(row) for row in cursor.fetchall()]
    except sqlite3.Error as e:
        pass
        
    visualization_query = f"Execution Type: Prepared Statement (Parameterized)\n"
    visualization_query += f"Prepared Query: SELECT name, description FROM products WHERE name LIKE ?\n"
    visualization_query += f"Bound Parameters: ('%{search_term}%',)\n\n"
    
    return render_template('index.html',
                           is_vulnerable=False,
                           search_mode=True,
                           submitted_search=search_term,
                           query_executed=visualization_query,
                           search_results=results)

if __name__ == '__main__':
    # Run securely locally but bind to 0.0.0.0 so Docker/SafeLine can reach it if needed
    app.run(host='0.0.0.0', port=5050, debug=True)
