import sqlite3

def connect_db():
    return sqlite3.connect("service.db")

def create_tables():
    conn = connect_db()
    cur = conn.cursor()

    # USERS TABLE
    cur.execute('''CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    vehicle TEXT,
    phone TEXT,
    email TEXT,
    face TEXT,
    delivery_code TEXT
    )''')

    # ISSUE REQUEST TABLE
    cur.execute('''CREATE TABLE IF NOT EXISTS service_requests(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    issue_id INTEGER,
    comment TEXT,
    status TEXT,
    delivery TEXT
    )''')

    # ISSUES LIST TABLE
    cur.execute('''CREATE TABLE IF NOT EXISTS issues_list(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    issue_name TEXT,
    description TEXT,
    price INTEGER
    )''')

    # INVOICE TABLE
    cur.execute('''CREATE TABLE IF NOT EXISTS invoice(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id INTEGER,
    total INTEGER
    )''')

    # SPARE PARTS TABLE
    cur.execute('''CREATE TABLE IF NOT EXISTS spare_parts(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    part_name TEXT,
    price INTEGER,
    stock INTEGER
    )''')

    conn.commit()
    conn.close()

def insert_default_issues():

    conn = connect_db()
    cur = conn.cursor()

    # check if issues already inserted
    cur.execute("SELECT COUNT(*) FROM issues_list")
    count = cur.fetchone()[0]

    if count == 0:

        data = [
        ("Engine Problem","Engine repair service",5000),
        ("Brake Issues","Brake pad service",1500),
        ("Tyre & Wheel Problems","Tyre replacement",3000),
        ("Battery & Electrical Issues","Battery repair",2500),
        ("AC & Cooling Issues","AC service",2000),
        ("Suspension & Steering Issues","Suspension repair",3500)
        ]

        cur.executemany(
        "INSERT INTO issues_list(issue_name,description,price) VALUES(?,?,?)",
        data
        )

    conn.commit()
    conn.close()