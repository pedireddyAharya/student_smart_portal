import streamlit as st
import sqlite3

st.set_page_config(page_title="Smart College Portal", layout="centered")

# ---------------- DATABASE ----------------
conn = sqlite3.connect("college.db", check_same_thread=False)
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS schedule (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student TEXT,
    subject TEXT,
    day TEXT,
    time TEXT
)
""")
conn.commit()

cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT,
    password TEXT,
    role TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    message TEXT,
    posted_by TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student TEXT,
    subject TEXT,
    percentage INTEGER
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS marks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student TEXT,
    subject TEXT,
    marks INTEGER
)
""")

conn.commit()
cur.execute("""
CREATE TABLE IF NOT EXISTS info (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    content TEXT,
    posted_by TEXT
)
""")
conn.commit()

# ---------------- SESSION ----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user = None

# ---------------- AUTH ----------------
if not st.session_state.logged_in:
    st.title("🏫 Smart College Portal")

    tab1, tab2 = st.tabs(["Login", "Register"])

    with tab1:
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            cur.execute(
                "SELECT * FROM users WHERE email=? AND password=?",
                (email, password)
            )
            user = cur.fetchone()

            if user:
                st.session_state.logged_in = True
                st.session_state.user = user
                st.rerun()
            else:
                st.error("Invalid credentials")

    with tab2:
        name = st.text_input("Name")
        reg_email = st.text_input("Register Email")
        reg_pass = st.text_input("Register Password", type="password")
        role = st.selectbox("Role", ["Student", "Staff", "Placement Officer", "Admin"])

        if st.button("Register"):
            cur.execute(
                "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
                (name, reg_email, reg_pass, role)
            )
            conn.commit()
            st.success("Registered successfully")

    st.stop()

# ---------------- DASHBOARD ----------------
user = st.session_state.user
role = user[4]

st.sidebar.success(f"Logged in as {role}")
if st.sidebar.button("Logout"):
    st.session_state.clear()
    st.rerun()

# ---------------- ADMIN ----------------
if role == "Admin":
    st.title("👑 Admin Dashboard")

    cur.execute("SELECT COUNT(*) FROM users")
    users = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM notifications")
    notes = cur.fetchone()[0]

    st.metric("Total Users", users)
    st.metric("Total Notifications", notes)

# ---------------- STAFF ----------------
elif role == "Staff":
    st.title("🧑‍🏫 Staff Dashboard")

# ---------- Upload Attendance & Marks ----------
st.subheader("📊 Upload Attendance & Marks")

student_email = st.text_input("Student Email").strip().lower()
subject = st.text_input("Subject Name")
attendance = st.number_input("Attendance Percentage", 0, 100)
marks = st.number_input("Marks", 0, 100)

if st.button("Upload Attendance & Marks"):
    if student_email and subject:
        cur.execute(
            "INSERT INTO attendance (student, subject, percentage) VALUES (?, ?, ?)",
            (student_email, subject, attendance)
        )
        cur.execute(
            "INSERT INTO marks (student, subject, marks) VALUES (?, ?, ?)",
            (student_email, subject, marks)
        )
        conn.commit()
        st.success("Attendance and marks uploaded successfully")
    else:
        st.error("Please fill all fields")
st.divider()
st.subheader("📞 Contact & ℹ️ About Information")

title = st.selectbox(
    "Select Information Type",
    ["Contact", "About"]
)

content = st.text_area(
    "Enter Details",
    placeholder="Enter contact details or about information here..."
)

if st.button("Publish Information"):
    if content.strip():
        cur.execute(
            "INSERT INTO info (title, content, posted_by) VALUES (?, ?, ?)",
            (title, content, "Staff")
        )
        conn.commit()
        st.success(f"{title} information published successfully")
    else:
        st.error("Content cannot be empty")

# ---------- Upload Class Schedule ----------
st.divider()
st.subheader("🗓️ Upload Class Schedule")

schedule_student = st.text_input("Student Email (Schedule)").strip().lower()
schedule_subject = st.text_input("Subject (Schedule)")
day = st.selectbox("Day", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"])
time = st.text_input("Time (e.g. 10:00 AM - 11:00 AM)")

if st.button("Add Class Schedule"):
    if schedule_student and schedule_subject:
        cur.execute(
            "INSERT INTO schedule (student, subject, day, time) VALUES (?, ?, ?, ?)",
            (schedule_student, schedule_subject, day, time)
        )
        conn.commit()
        st.success("Class schedule added successfully")
    else:
        st.error("Please fill all schedule fields")

# ---------------- PLACEMENT OFFICER ----------------
elif role == "Placement Officer":
    st.title("💼 Placement Officer Dashboard")

    msg = st.text_area("Placement Notification")

    if st.button("Post Notification"):
        cur.execute(
            "INSERT INTO notifications (message, posted_by) VALUES (?, ?)",
            (msg, "Placement Officer")
        )
        conn.commit()
        st.success("Notification posted")

# ---------------- STUDENT ----------------
elif role == "Student":
    st.title("🎓 Student Dashboard")

student_email = user[2].strip().lower()

# ---------- Notifications ----------
st.subheader("📢 Notifications")

cur.execute("SELECT message FROM notifications")
notifications = cur.fetchall()

if notifications:
    for n in notifications:
        st.info(n[0])
else:
    st.info("No notifications available")
st.divider()
st.subheader("📞 Contact & ℹ️ About")

cur.execute("SELECT title, content FROM info")
info_data = cur.fetchall()

if info_data:
    for info in info_data:
        if info[0] == "Contact":
            st.info(f"📞 **Contact**\n\n{info[1]}")
        elif info[0] == "About":
            st.success(f"ℹ️ **About**\n\n{info[1]}")
else:
    st.info("No contact or about information available")

# ---------- Attendance ----------
st.divider()
st.subheader("📊 Attendance")

cur.execute(
    "SELECT subject, percentage FROM attendance WHERE student=?",
    (student_email,)
)
attendance_data = cur.fetchall()

if attendance_data:
    for a in attendance_data:
        st.write(f"📘 **{a[0]}** – {a[1]}%")
else:
    st.info("No attendance records found")

# ---------- Marks ----------
st.divider()
st.subheader("📝 Marks")

cur.execute(
    "SELECT subject, marks FROM marks WHERE student=?",
    (student_email,)
)
marks_data = cur.fetchall()

if marks_data:
    for m in marks_data:
        st.write(f"📝 **{m[0]}** – {m[1]}")
else:
    st.info("No marks records found")

# ---------- Class Schedule ----------
st.divider()
st.subheader("📅 Class Schedule")

cur.execute(
    "SELECT subject, day, time FROM schedule WHERE student=?",
    (student_email,)
)
schedule_data = cur.fetchall()

if schedule_data:
    for s in schedule_data:
        st.write(f"📘 **{s[0]}** | {s[1]} | {s[2]}")
else:
    st.info("No class schedule available")
