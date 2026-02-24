import streamlit as st
import sqlite3
import os
import pandas as pd
from datetime import datetime

# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="ASVK Admin System", layout="centered")

# ---------------- DATABASE ----------------
conn = sqlite3.connect("asvk_students.db", check_same_thread=False)
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT,
    photo_path TEXT,
    submitted_at TEXT
)
""")
conn.commit()

# ---------------- SESSION ----------------
if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False

# ---------------- SIDEBAR ----------------
menu = st.sidebar.selectbox("Menu", ["Student Application", "Admin Login"])

# =========================================================
# ================= STUDENT APPLICATION ===================
# =========================================================

if menu == "Student Application":

    st.title("ASVK")
    st.subheader("Student Application Form")
    st.write("---")

    with st.form("student_form"):
        full_name = st.text_input("Full Name")
        photo = st.file_uploader("Upload Photo", type=["jpg", "jpeg", "png"])
        submit = st.form_submit_button("Submit")

    if submit:
        if full_name and photo:

            if not os.path.exists("student_photos"):
                os.makedirs("student_photos")

            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            filename = f"{full_name.replace(' ','_')}_{timestamp}.jpg"
            filepath = os.path.join("student_photos", filename)

            with open(filepath, "wb") as f:
                f.write(photo.getbuffer())

            c.execute("INSERT INTO students (full_name, photo_path, submitted_at) VALUES (?, ?, ?)",
                      (full_name, filepath, timestamp))
            conn.commit()

            st.success("Application Submitted Successfully")
        else:
            st.error("Please fill all fields")

# =========================================================
# ====================== ADMIN LOGIN ======================
# =========================================================

elif menu == "Admin Login":

    if not st.session_state.admin_logged_in:

        st.title("ASVK Admin Login")

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            if username == "admin" and password == "admin123":
                st.session_state.admin_logged_in = True
                st.success("Login Successful")
            else:
                st.error("Invalid Credentials")

    else:
        st.title("ASVK Admin Dashboard")

        # Fetch data
        df = pd.read_sql_query("SELECT * FROM students", conn)

        st.subheader("All Students")

        if not df.empty:
            st.dataframe(df)

            # CSV Download
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name="asvk_students.csv",
                mime="text/csv"
            )
        else:
            st.info("No student records found")

        if st.button("Logout"):
            st.session_state.admin_logged_in = False
            st.success("Logged Out")