
from flask import Flask, request, redirect, url_for, session, render_template_string, flash
import sqlite3
import os
from functools import wraps
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get("HOSPITAL_SECRET", "change-this-secret-key")

DB = "Himanshu_Hospital_Website.db"
ADMIN_USER = "admin"
ADMIN_PASSWORD = os.environ.get("HOSPITAL_ADMIN_PASSWORD", "Hospital@123")

# ---------------- DATABASE ----------------

def database():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def setup_database():
    con = database()
    con.execute("""
        CREATE TABLE IF NOT EXISTS appointments(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient TEXT NOT NULL,
            mobile TEXT NOT NULL,
            department TEXT,
            doctor TEXT,
            visit_date TEXT,
            message TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TEXT
        )
    """)
    con.execute("""
        CREATE TABLE IF NOT EXISTS contacts(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            mobile TEXT,
            message TEXT,
            created_at TEXT
        )
    """)
    con.commit()
    con.close()


setup_database()

DEPARTMENTS = [
    "General Medicine",
    "Orthopedics",
    "Gynecology",
    "Pediatrics",
    "Cardiology",
    "ENT",
    "Emergency",
    "Dental Care",
    "Dermatology",
    "Neurology"
]

# ---------------- DESIGN ----------------

BASE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ title }} | Himanshu Health Care Hospital</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
body{
font-family:Arial,sans-serif;background:#f5f8fc;
color:#24344d;line-height:1.6
}
:root{
--navy:#102b50;--blue:#1769aa;--teal:#0c9c91;
--gold:#e7b957;--purple:#7654a6
}
header{
background:var(--navy);color:white;padding:15px 6%;
display:flex;justify-content:space-between;align-items:center;
flex-wrap:wrap;gap:15px
}
.logo{font-size:21px;font-weight:bold}
.logo span{color:#54d5c3}
nav{display:flex;gap:17px;flex-wrap:wrap}
nav a{color:white;text-decoration:none;font-size:14px}
nav a:hover{color:var(--gold)}
.hero{
min-height:550px;color:white;padding:90px 8%;
display:flex;align-items:center;
background:linear-gradient(90deg,rgba(7,27,54,.92),rgba(7,27,54,.35)),
url('https://images.unsplash.com/photo-158医院?auto=format&fit=crop&w=1600&q=85');
background-image:linear-gradient(90deg,rgba(7,27,54,.92),rgba(7,27,54,.35)),
url('https://images.unsplash.com/photo-1586773860418-d37222d8fce3?auto=format&fit=crop&w=1600&q=85');
background-size:cover;background-position:center
}
.hero-content{max-width:680px}
.hero h1{font-size:48px;line-height:1.15;margin-bottom:20px}
.hero p{font-size:18px;margin-bottom:25px;color:#e4edf9}
.btn{
display:inline-block;padding:13px 23px;background:var(--teal);
color:white;text-decoration:none;border:0;border-radius:7px;
font-weight:bold;cursor:pointer
}
.btn.gold{background:var(--gold);color:#192b45}
section{padding:65px 7%}
.heading{text-align:center;margin-bottom:35px}
.heading h2{font-size:32px;color:var(--navy)}
.heading p{color:#66768b;margin-top:8px}
.stats{
display:grid;grid-template-columns:repeat(4,1fr);
gap:15px;margin-top:-35px;position:relative;padding:0 7%
}
.stat{
background:white;text-align:center;padding:25px 10px;
border-radius:12px;box-shadow:0 5px 25px #102b5014
}
.stat h3{font-size:27px;color:var(--teal)}
.grid{
display:grid;grid-template-columns:repeat(3,1fr);gap:22px
}
.card{
background:white;border-radius:13px;overflow:hidden;
box-shadow:0 5px 22px #102b5010
}
.card img{width:100%;height:190px;object-fit:cover}
.card-body{padding:20px}
.card h3{color:var(--navy);margin-bottom:8px}
.card p{color:#65758a;font-size:14px}
.about{
display:grid;grid-template-columns:1fr 1fr;gap:35px;align-items:center
}
.about img{width:100%;height:350px;object-fit:cover;border-radius:15px}
.about h2{font-size:32px;color:var(--navy);margin-bottom:15px}
.features{margin-top:20px}
.features li{margin:9px 0;list-style:none}
.features li:before{content:"✓ ";color:var(--teal);font-weight:bold}
.gallery img{height:220px}
.appointment{
background:linear-gradient(120deg,#102b50,#1769aa);
color:white
}
.appointment .heading h2,.appointment .heading p{color:white}
.form{
background:white;color:#24344d;padding:28px;
max-width:750px;margin:auto;border-radius:14px
}
input,select,textarea{
width:100%;padding:13px;margin:7px 0 15px;
border:1px solid #d6dfeb;border-radius:6px;font-size:14px
}
label{font-weight:bold;font-size:14px}
textarea{min-height:100px}
.form-row{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.tools{
display:grid;grid-template-columns:repeat(4,1fr);gap:15px
}
.tool{
padding:23px;background:white;border-radius:12px;text-align:center
}
.tool h3{color:var(--blue);margin-bottom:8px}
footer{background:#0b203b;color:#dce7f5;padding:40px 7% 15px}
.footer-grid{display:grid;grid-template-columns:2fr 1fr 1fr;gap:25px}
footer h3{color:white;margin-bottom:12px}
footer a{color:#dce7f5;text-decoration:none}
.credit{
border-top:1px solid #ffffff25;text-align:center;
margin-top:30px;padding-top:18px;color:#f2ca71
}
.notice{
padding:12px;background:#e1f7ef;color:#126b4e;
text-align:center;margin:10px auto;max-width:900px
}
.whatsapp{
position:fixed;right:20px;bottom:20px;
background:#19b85b;color:white;padding:14px 19px;
border-radius:30px;text-decoration:none;font-weight:bold;
box-shadow:0 5px 20px #0003
}
.admin{max-width:1100px;margin:40px auto;padding:20px}
table{width:100%;border-collapse:collapse;background:white}
td,th{padding:12px;border:1px solid #dce3ec;text-align:left}
th{background:var(--navy);color:white}
@media(max-width:800px){
.grid{grid-template-columns:repeat(2,1fr)}
.stats{grid-template-columns:repeat(2,1fr)}
.about{grid-template-columns:1fr}
.tools{grid-template-columns:repeat(2,1fr)}
.hero h1{font-size:36px}
.footer-grid{grid-template-columns:1fr}
}
@media(max-width:520px){
.grid{grid-template-columns:1fr}
.form-row{grid-template-columns:1fr}
header{justify-content:center}
nav{justify-content:center}
.hero{padding:65px 6%}
}
</style>
</head>
<body>

<header>
<div class="logo">✚ HIMANSHU <span>HEALTH CARE</span></div>
<nav>
<a href="/">Home</a>
<a href="/#about">About</a>
<a href="/#departments">Departments</a>
<a href="/#services">Services</a>
<a href="/#doctors">Doctors</a>
<a href="/#gallery">Gallery</a>
<a href="/#appointment">Appointment</a>
<a href="/#contact">Contact</a>
</nav>
</header>

{% with messages = get_flashed_messages() %}
{% if messages %}
<div class="notice">{{ messages[0] }}</div>
{% endif %}
{% endwith %}

{{ content|safe }}

<footer id="contact">
<div class="footer-grid">
<div>
<h3>HIMANSHU HEALTH CARE HOSPITAL</h3>
<p>CARE • COMPASSION • COMMITMENT</p>
<p>Ghazipur, Uttar Pradesh, India</p>
<p>Quality healthcare with care and compassion.</p>
</div>
<div>
<h3>Quick Links</h3>
<p><a href="/">Home</a></p>
<p><a href="/#about">About Hospital</a></p>
<p><a href="/#departments">Departments</a></p>
<p><a href="/#appointment">Book Appointment</a></p>
</div>
<div>
<h3>Contact</h3>
<p>Phone: Replace with your hospital number</p>
<p>Email: Add your hospital email</p>
<p>Ghazipur, Uttar Pradesh</p>
</div>
</div>
<div class="credit">
Designed & Developed by Himanshu Sharma
<br><small>© 2026 Himanshu Health Care Hospital</small>
</div>
</footer>

<a class="whatsapp" href="https://wa.me/" target="_blank">WhatsApp</a>
</body>
</html>
"""


def page(title, content):
    return render_template_string(
        BASE, title=title, content=content
    )


# ---------------- HOME PAGE ----------------

@app.route("/")
def home():

    departments = [
        ("General Medicine", "General health checkups and medical consultation.",
         "photo-1576091160399-112ba8d25d1d"),
        ("Orthopedics", "Bone, joint and orthopedic consultation.",
         "photo-1582750433449-648ed127bb54"),
        ("Gynecology", "Women's health and maternity consultation.",
         "photo-1579684385127-1ef15d508118"),
        ("Pediatrics", "Healthcare and consultation for children.",
         "photo-1631815588090-d4bfec5b1ccb"),
        ("Cardiology", "Heart health consultation and assessment.",
         "photo-1628348068343-c6a848d2b6dd"),
        ("ENT", "Ear, nose and throat consultation.",
         "photo-1584982751601-97dcc096659c")
    ]

    dept_html = ""
    for name, description, photo in departments:
        dept_html += f"""
        <div class="card">
        <img src="https://images.unsplash.com/{photo}?auto=format&fit=crop&w=700&q=80">
        <div class="card-body">
        <h3>{name}</h3><p>{description}</p>
        </div></div>
        """

    gallery_photos = [
        "photo-1586773860418-d37222d8fce3",
        "photo-1551076805-e1869033e561",
        "photo-1579684385127-1ef15d508118",
        "photo-1584982751601-97dcc096659c",
        "photo-1519494026892-80bbd2d6fd0d",
        "photo-1584515933487-779824d29309"
    ]

    gallery_html = "".join(
        f'<div class="card gallery"><img src="https://images.unsplash.com/{p}?auto=format&fit=crop&w=700&q=80"></div>'
        for p in gallery_photos
    )

    content = """
    <div class="hero">
      <div class="hero-content">
        <h1>Your Health.<br>Our Priority.</h1>
        <p>Welcome to Himanshu Health Care Hospital.
        CARE • COMPASSION • COMMITMENT.</p>
        <a class="btn" href="#appointment">Book Appointment</a>
        <a class="btn gold" href="#departments">Our Departments</a>
      </div>
    </div>

    <div class="stats">
      <div class="stat"><h3>24/7</h3><p>Care Information</p></div>
      <div class="stat"><h3>10+</h3><p>Departments Planned</p></div>
      <div class="stat"><h3>Patient</h3><p>Focused Approach</p></div>
      <div class="stat"><h3>Care</h3><p>With Compassion</p></div>
    </div>

    <section id="about">
      <div class="about">
        <img src="https://images.unsplash.com/photo-1586773860418-d37222d8fce3?auto=format&fit=crop&w=1000&q=85">
        <div>
          <h2>About Our Hospital</h2>
          <p>Himanshu Health Care Hospital is a healthcare website
          project for presenting hospital information, departments
          and appointment requests.</p>
          <ul class="features">
            <li>Patient-focused information</li>
            <li>Department information</li>
            <li>Online appointment request</li>
            <li>Health education tools</li>
          </ul>
          <a class="btn" href="#appointment">Contact Us</a>
        </div>
      </div>
    </section>

    <section id="departments">
      <div class="heading">
        <h2>Our Medical Departments</h2>
        <p>Explore our healthcare departments</p>
      </div>
      <div class="grid">DEPARTMENT_CARDS</div>
    </section>

    <section id="services" style="background:#eaf1fa">
      <div class="heading">
        <h2>Hospital Services</h2>
        <p>Services can be listed after confirming actual availability.</p>
      </div>
      <div class="grid">
        <div class="card"><div class="card-body"><h3>OPD</h3><p>Outpatient consultation information.</p></div></div>
        <div class="card"><div class="card-body"><h3>Emergency</h3><p>Emergency contact information.</p></div></div>
        <div class="card"><div class="card-body"><h3>Laboratory</h3><p>Diagnostic test information.</p></div></div>
        <div class="card"><div class="card-body"><h3>Pharmacy</h3><p>Medicine service information.</p></div></div>
        <div class="card"><div class="card-body"><h3>IPD</h3><p>Inpatient service information.</p></div></div>
        <div class="card"><div class="card-body"><h3>Health Checkup</h3><p>Preventive health information.</p></div></div>
      </div>
    </section>

    <section id="doctors">
      <div class="heading">
        <h2>Our Doctors</h2>
        <p>Doctor profiles will be added after receiving verified details.</p>
      </div>
      <div class="grid">
        <div class="card">
          <img src="https://images.unsplash.com/photo-1612349317150-e413f6a5b16d?auto=format&fit=crop&w=700&q=80">
          <div class="card-body"><h3>Doctor Profile</h3><p>Add verified doctor name and qualification.</p></div>
        </div>
        <div class="card">
          <img src="https://images.unsplash.com/photo-1559839734-2b71ea197ec2?auto=format&fit=crop&w=700&q=80">
          <div class="card-body"><h3>Doctor Profile</h3><p>Add verified doctor name and qualification.</p></div>
        </div>
        <div class="card">
          <img src="https://images.unsplash.com/photo-1622253692010-333f2da6031d?auto=format&fit=crop&w=700&q=80">
          <div class="card-body"><h3>Doctor Profile</h3><p>Add verified doctor name and qualification.</p></div>
        </div>
      </div>
    </section>

    <section id="gallery" style="background:#eaf1fa">
      <div class="heading">
        <h2>Hospital Gallery</h2>
        <p>Illustrative hospital photographs. Replace with actual hospital images.</p>
      </div>
      <div class="grid">GALLERY_CARDS</div>
    </section>

    <section id="appointment" class="appointment">
      <div class="heading">
        <h2>Book An Appointment</h2>
        <p>Send an appointment request to the hospital.</p>
      </div>
      <form class="form" method="POST" action="/appointment">
        <div class="form-row">
          <div><label>Patient Name</label><input name="patient" required maxlength="100"></div>
          <div><label>Mobile Number</label><input name="mobile" required pattern="[0-9+ -]{8,18}" maxlength="18"></div>
          <div><label>Department</label>
            <select name="department" required>
              DEPARTMENT_OPTIONS
            </select>
          </div>
          <div><label>Preferred Doctor</label><input name="doctor" maxlength="100"></div>
          <div><label>Preferred Date</label><input name="visit_date" type="date" required></div>
        </div>
        <label>Message</label>
        <textarea name="message" maxlength="1000" placeholder="Reason for appointment (avoid sharing sensitive medical details here)"></textarea>
        <button class="btn" type="submit">Submit Appointment Request</button>
      </form>
    </section>

    <section id="health">
      <div class="heading">
        <h2>Health Tools</h2>
        <p>Basic educational calculators, not medical diagnosis.</p>
      </div>
      <div class="tools">
        <div class="tool"><h3>BMI Calculator</h3><a href="/health/bmi">Open Tool</a></div>
        <div class="tool"><h3>Water Calculator</h3><a href="/health/water">Open Tool</a></div>
        <div class="tool"><h3>Age Calculator</h3><a href="/health/age">Open Tool</a></div>
        <div class="tool"><h3>Calorie Guide</h3><a href="/health/calories">Open Tool</a></div>
      </div>
    </section>
    """

    content = content.replace("DEPARTMENT_CARDS", dept_html)
    content = content.replace("GALLERY_CARDS", gallery_html)

    options = "".join(
        f'<option value="{d}">{d}</option>' for d in DEPARTMENTS
    )
    content = content.replace("DEPARTMENT_OPTIONS", options)

    return page("Home", content)


# ---------------- APPOINTMENTS ----------------

@app.route("/appointment", methods=["POST"])
def appointment():
    patient = request.form.get("patient", "").strip()
    mobile = request.form.get("mobile", "").strip()
    department = request.form.get("department", "")
    doctor = request.form.get("doctor", "")
    visit_date = request.form.get("visit_date", "")
    message = request.form.get("message", "")

    if not patient or not mobile or not department or not visit_date:
        flash("Please complete all required fields.")
        return redirect(url_for("home") + "#appointment")

    if department not in DEPARTMENTS:
        flash("Invalid department.")
        return redirect(url_for("home") + "#appointment")

    try:
        datetime.strptime(visit_date, "%Y-%m-%d")
    except ValueError:
        flash("Invalid appointment date.")
        return redirect(url_for("home") + "#appointment")

    con = database()
    con.execute("""
        INSERT INTO appointments
        (patient,mobile,department,doctor,visit_date,message,created_at)
        VALUES(?,?,?,?,?,?,?)
    """, (
        patient, mobile, department, doctor, visit_date,
        message, datetime.now().isoformat(timespec="seconds")
    ))
    con.commit()
    con.close()

    flash("Your appointment request has been received. The hospital must confirm it.")
    return redirect(url_for("home") + "#appointment")


# ---------------- HEALTH TOOLS ----------------

TOOL_PAGE = """
<section>
<div class="heading"><h2>{{ heading }}</h2>
<p>Educational calculator. It does not replace medical advice.</p></div>
<form class="form" method="POST">
{{ fields|safe }}
<button class="btn">Calculate</button>
{% if result %}<h3 style="margin-top:20px;color:#087f8c">{{ result }}</h3>{% endif %}
</form>
</section>
"""

@app.route("/health/bmi", methods=["GET", "POST"])
def bmi():
    result = ""
    if request.method == "POST":
        try:
            weight = float(request.form["weight"])
            height = float(request.form["height"]) / 100
            if weight <= 0 or height <= 0:
                raise ValueError()
            value = weight / (height * height)
            result = f"Your BMI: {value:.1f}"
        except (ValueError, KeyError, ZeroDivisionError):
            result = "Please enter valid positive numbers."

    fields = """
    <label>Weight (kg)</label><input name="weight" type="number" step="0.1" required>
    <label>Height (cm)</label><input name="height" type="number" step="0.1" required>
    """
    return page("BMI Calculator", render_template_string(
        TOOL_PAGE, heading="BMI Calculator", fields=fields, result=result
    ))


@app.route("/health/water", methods=["GET", "POST"])
def water():
    result = ""
    if request.method == "POST":
        try:
            weight = float(request.form["weight"])
            if weight <= 0:
                raise ValueError()
            result = f"Illustrative estimate: {weight * 0.033:.2f} litres/day. Actual needs vary."
        except ValueError:
            result = "Please enter a valid weight."

    fields = """
    <label>Weight (kg)</label><input name="weight" type="number" step="0.1" required>
    """
    return page("Water Calculator", render_template_string(
        TOOL_PAGE, heading="Daily Water Estimate", fields=fields, result=result
    ))


@app.route("/health/age", methods=["GET", "POST"])
def age():
    result = ""
    if request.method == "POST":
        try:
            dob = datetime.strptime(request.form["dob"], "%Y-%m-%d").date()
            today = datetime.today().date()
            if dob > today:
                raise ValueError()
            years = today.year - dob.year - (
                (today.month, today.day) < (dob.month, dob.day)
            )
            result = f"Your age is {years} years."
        except ValueError:
            result = "Please enter a valid date of birth."

    fields = """
    <label>Date of Birth</label><input name="dob" type="date" required>
    """
    return page("Age Calculator", render_template_string(
        TOOL_PAGE, heading="Age Calculator", fields=fields, result=result
    ))


@app.route("/health/calories", methods=["GET", "POST"])
def calories():
    result = ""
    if request.method == "POST":
        try:
            weight = float(request.form["weight"])
            height = float(request.form["height"])
            age_value = int(request.form["age"])
            if weight <= 0 or height <= 0 or age_value <= 0:
                raise ValueError()
            result = "Basic calorie estimates require sex and activity level too. Please consult a qualified dietitian."
        except ValueError:
            result = "Please enter valid values."

    fields = """
    <label>Weight (kg)</label><input name="weight" type="number" step="0.1" required>
    <label>Height (cm)</label><input name="height" type="number" required>
    <label>Age</label><input name="age" type="number" required>
    """
    return page("Calorie Guide", render_template_string(
        TOOL_PAGE, heading="Calorie Guide", fields=fields, result=result
    ))


# ---------------- CONTACT ----------------

@app.route("/contact", methods=["POST"])
def contact():
    name = request.form.get("name", "").strip()
    mobile = request.form.get("mobile", "").strip()
    message = request.form.get("message", "").strip()

    if not name or not mobile or not message:
        flash("Please complete the contact form.")
        return redirect(url_for("home") + "#contact")

    con = database()
    con.execute(
        "INSERT INTO contacts(name,mobile,message,created_at) VALUES(?,?,?,?)",
        (name, mobile, message, datetime.now().isoformat(timespec="seconds"))
    )
    con.commit()
    con.close()
    flash("Your message has been received.")
    return redirect(url_for("home") + "#contact")


# ---------------- ADMIN ----------------

def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        return function(*args, **kwargs)
    return wrapper


@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if username == ADMIN_USER and password == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect(url_for("admin_dashboard"))

        flash("Incorrect username or password.")

    content = """
    <section>
    <div class="heading"><h2>Hospital Admin Login</h2></div>
    <form class="form" method="POST">
    <label>Username</label><input name="username" required>
    <label>Password</label><input name="password" type="password" required>
    <button class="btn">Login</button>
    </form>
    </section>
    """
    return page("Admin Login", content)


@app.route("/admin/dashboard")
@login_required
def admin_dashboard():
    con = database()
    appointments = con.execute(
        "SELECT * FROM appointments ORDER BY id DESC"
    ).fetchall()
    contacts = con.execute(
        "SELECT * FROM contacts ORDER BY id DESC"
    ).fetchall()
    con.close()

    rows = ""
    for a in appointments:
        rows += f"""
        <tr>
        <td>{a['id']}</td><td>{a['patient']}</td>
        <td>{a['mobile']}</td><td>{a['department']}</td>
        <td>{a['visit_date']}</td><td>{a['status']}</td>
        <td><a href="/admin/status/{a['id']}/Confirmed">Confirm</a> |
        <a href="/admin/status/{a['id']}/Rejected">Reject</a></td>
        </tr>
        """

    contact_rows = ""
    for c in contacts:
        contact_rows += (
            f"<tr><td>{c['name']}</td><td>{c['mobile']}</td>"
            f"<td>{c['message']}</td></tr>"
        )

    content = f"""
    <div class="admin">
    <h2>Hospital Admin Dashboard</h2>
    <p><a href="/admin/logout">Logout</a></p>
    <h3 style="margin:20px 0">Appointment Requests</h3>
    <div style="overflow-x:auto">
    <table>
    <tr><th>ID</th><th>Patient</th><th>Mobile</th>
    <th>Department</th><th>Date</th><th>Status</th><th>Action</th></tr>
    {rows}
    </table></div>
    <h3 style="margin:25px 0">Contact Messages</h3>
    <div style="overflow-x:auto">
    <table><tr><th>Name</th><th>Mobile</th><th>Message</th></tr>
    {contact_rows}
    </table></div>
    </div>
    """
    return page("Admin Dashboard", content)


@app.route("/admin/status/<int:appointment_id>/<status>")
@login_required
def update_status(appointment_id, status):
    if status not in ["Confirmed", "Rejected"]:
        return "Invalid status", 400

    con = database()
    con.execute(
        "UPDATE appointments SET status=? WHERE id=?",
        (status, appointment_id)
    )
    con.commit()
    con.close()
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))


if __name__ == "__main__":
    print("-------------------------------------")
    print("HIMANSHU HEALTH CARE HOSPITAL")
    print("Website starting...")
    print("Open: http://127.0.0.1:5000")
    print("Admin: http://127.0.0.1:5000/admin")
    print("Default admin username: admin")
    print("Default admin password: Hospital@123")
    print("-------------------------------------")

    app.run(host="127.0.0.1", port=5000, debug=False)
