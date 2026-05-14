from flask import Flask, render_template, request, redirect
from database import create_tables, connect_db, insert_default_issues
from face_auth import capture_face, verify_face
from email_service import send_delivery_email, send_delivery_code
from datetime import datetime
import serial

app = Flask(__name__)

# =========================
# CONFIG
# =========================
ARDUINO_PORT = 'COM7'
BAUD_RATE = 9600

delivery_date = datetime.now().strftime("%d-%m-%Y")

create_tables()
insert_default_issues()

# =========================
# ARDUINO FUNCTION
# =========================
def open_arduino_gate():
    try:
        arduino = serial.Serial(ARDUINO_PORT, BAUD_RATE, timeout=1)
        arduino.write(b'O')  # Command to open gate
        arduino.close()
        return True
    except Exception as e:
        print("Arduino Error:", e)
        return False


# =========================
# INDEX
# =========================
@app.route('/')
def index():
    try:
        serial.Serial(ARDUINO_PORT, BAUD_RATE).close()
        status = f"Arduino Connected ({ARDUINO_PORT})"
    except:
        status = "Arduino Not Connected"

    return render_template("index.html", status=status)


# =========================
# ADMIN LOGIN
# =========================
@app.route('/admin_login', methods=['GET','POST'])
def admin_login():
    if request.method == 'POST':
        if request.form['username']=="admin" and request.form['password']=="admin":
            return redirect('/admin_dashboard')
    return render_template("admin_login.html")


@app.route('/admin_dashboard')
def admin_dashboard():
    return render_template("admin_dashboard.html")


# =========================
# VEHICLE REGISTRATION
# =========================
@app.route('/register_vehicle',methods=['GET','POST'])
def register_vehicle():
    if request.method == 'POST':
        name = request.form['name']
        vehicle = request.form['vehicle']
        email = request.form['email']

        face = capture_face(vehicle)

        conn = connect_db()
        cur = conn.cursor()

        cur.execute("""
        INSERT INTO users(name,vehicle,email,face)
        VALUES(?,?,?,?)
        """,(name,vehicle,email,face))

        user_id = cur.lastrowid

        conn.commit()
        conn.close()

        return redirect('/report_issue/'+str(user_id))

    return render_template("register_vehicle.html")


@app.route('/report_issue/<int:user_id>')
def report_issue(user_id):
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM issues_list")
    issues = cur.fetchall()

    conn.close()

    return render_template("report_issue.html",issues=issues,user_id=user_id)


@app.route('/submit_issue',methods=['POST'])
def submit_issue():
    user_id = request.form['user_id']
    selected_issues = request.form.getlist('issues')

    conn = connect_db()
    cur = conn.cursor()

    for issue in selected_issues:
        cur.execute("""
        INSERT INTO service_requests(user_id,issue_id,status)
        VALUES(?,?,?)
        """,(user_id,issue,"Pending"))

    conn.commit()
    conn.close()

    return redirect('/admin_dashboard')


# =========================
# USER LOGIN
# =========================
@app.route('/user_login',methods=['GET','POST'])
def user_login():
    if request.method == 'POST':
        vehicle = request.form['vehicle']
        return redirect('/user_dashboard/'+vehicle)

    return render_template("user_login.html")


@app.route('/user_dashboard/<vehicle>')
def user_dashboard(vehicle):
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
    SELECT issues_list.issue_name,
    service_requests.status,
    service_requests.delivery
    FROM service_requests
    JOIN issues_list ON service_requests.issue_id = issues_list.id
    JOIN users ON service_requests.user_id = users.id
    WHERE users.vehicle=?
    """,(vehicle,))

    data = cur.fetchall()

    conn.close()

    return render_template("user_dashboard.html",data=data,vehicle=vehicle)


# =========================
# TECHNICIAN
# =========================
@app.route('/technician_login',methods=['GET','POST'])
def technician_login():
    if request.method == 'POST':
        if request.form['username']=="tech" and request.form['password']=="1234":
            return redirect('/technician_dashboard')
    return render_template("technician_login.html")


@app.route('/technician_dashboard')
def technician_dashboard():
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
    SELECT DISTINCT users.vehicle
    FROM users
    JOIN service_requests ON users.id = service_requests.user_id
    """)

    vehicles = cur.fetchall()
    conn.close()

    return render_template("technician_dashboard.html", vehicles=vehicles)


@app.route('/update_issue_status',methods=['POST'])
def update_issue_status():
    ids = request.form.getlist('id')
    statuses = request.form.getlist('status')

    conn = connect_db()
    cur = conn.cursor()

    for i in range(len(ids)):
        cur.execute("UPDATE service_requests SET status=? WHERE id=?",
                    (statuses[i],ids[i]))

    conn.commit()
    conn.close()

    return redirect('/technician_dashboard')


# =========================
# MANAGER
# =========================
@app.route('/manager_login',methods=['GET','POST'])
def manager_login():
    if request.method == 'POST':
        if request.form['username']=="manager" and request.form['password']=="1234":
            return redirect('/manager_dashboard')
    return render_template("manager_login.html")


@app.route('/manager_dashboard')
def manager_dashboard():
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
    SELECT DISTINCT users.vehicle
    FROM users
    JOIN service_requests ON users.id = service_requests.user_id
    """)

    vehicles = cur.fetchall()
    conn.close()

    return render_template("manager_dashboard.html",vehicles=vehicles)


# =========================
# DELIVERY (FIXED)
# =========================
@app.route('/delivery_login', methods=['GET','POST'])
def delivery_login():
    if request.method == 'POST':
        vehicle = request.form['vehicle']

        try:
            serial.Serial(ARDUINO_PORT, BAUD_RATE).close()
            return redirect('/delivery_dashboard/'+vehicle)
        except:
            return "Arduino not connected. Check COM7."

    return render_template("delivery_login.html")


@app.route('/verify_delivery/<vehicle>')
def verify_delivery(vehicle):

    if verify_face(vehicle):
        if open_arduino_gate():
            return "Face Matched - Gate Opened"
        else:
            return "Face Matched but Arduino Error"

    return "Face Not Matched"


# =========================
# OTP DELIVERY
# =========================
@app.route('/verify_code', methods=['POST'])
def verify_code():
    vehicle = request.form['vehicle']
    code = request.form['code']

    conn = connect_db()
    cur = conn.cursor()

    cur.execute("SELECT delivery_code FROM users WHERE vehicle=?", (vehicle,))
    stored_code = cur.fetchone()[0]

    conn.close()

    if code == stored_code:
        if open_arduino_gate():
            return redirect('/')
        else:
            return "Arduino Error"
    else:
        return "Invalid OTP"


# =========================
# RUN
# =========================
if __name__ == "__main__":
    app.run(debug=True)