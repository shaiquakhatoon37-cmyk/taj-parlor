import streamlit as st
from datetime import datetime
import sqlite3
import pandas as pd

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Taj Parlor",
    page_icon="✂️",
    layout="wide"
)

# ---------------- DATABASE ----------------
conn = sqlite3.connect("taj_parlor.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_name TEXT,
    service TEXT,
    barber TEXT,
    booking_date TEXT,
    booking_time TEXT,
    status TEXT
)
""")

conn.commit()

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>

.main {
    background-color: #f5f5f5;
}

.title {
    text-align:center;
    font-size:40px;
    font-weight:bold;
    color:black;
}

.box {
    background:white;
    padding:25px;
    border-radius:15px;
    box-shadow:0px 0px 10px rgba(0,0,0,0.1);
}

.stButton>button {
    width:100%;
    height:50px;
    border-radius:10px;
    background:black;
    color:white;
    font-size:18px;
}

.confirmed {
    color:green;
    font-weight:bold;
}

.pending {
    color:orange;
    font-weight:bold;
}

</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.markdown("<div class='title'>✂️ TAJ PARLOR</div>", unsafe_allow_html=True)

st.write("Online Appointment Booking System")

# ---------------- TABS ----------------
tab1, tab2 = st.tabs(["📅 Customer Booking", "🛠️ Admin Panel"])

# =========================================================
# CUSTOMER BOOKING
# =========================================================
with tab1:

    st.markdown("<div class='box'>", unsafe_allow_html=True)

    st.subheader("Book Your Appointment")

    with st.form("booking_form"):

        customer_name = st.text_input("Your Name")

        services = st.selectbox(
            "Select Service",
            [
                "Hair Cutting",
                "Beard Trimming",
                "Hair Spa",
                "Facial",
                "Massage",
                "Hair Color",
                "Premium Grooming"
            ]
        )

        barber = st.selectbox(
            "Choose Barber",
            [
                "Any Available",
                "Rahul",
                "Aman",
                "Imran",
                "Sajid"
            ]
        )

        booking_date = st.date_input("Select Date")

        booking_time = st.time_input("Select Time")

        submit = st.form_submit_button("Book Appointment")

    if submit:

        if customer_name == "":
            st.warning("Please enter your name.")

        else:

            cursor.execute("""
            INSERT INTO bookings
            (customer_name, service, barber, booking_date, booking_time, status)
            VALUES (?, ?, ?, ?, ?, ?)
            """, (
                customer_name,
                services,
                barber,
                str(booking_date),
                str(booking_time),
                "Pending"
            ))

            conn.commit()

            st.success("🎉 Appointment Request Submitted Successfully!")

            st.info(f"""
Name: {customer_name}

Service: {services}

Date: {booking_date}

Time: {booking_time}

Status: Pending Approval
""")

            st.balloons()

    st.markdown("</div>", unsafe_allow_html=True)

    # ---------------- CHECK STATUS ----------------
    st.markdown("---")

    st.subheader("🔔 Check Your Appointment Status")

    search_name = st.text_input("Enter Your Name")

    if st.button("Check Status"):

        cursor.execute("""
        SELECT * FROM bookings
        WHERE customer_name=?
        ORDER BY id DESC
        """, (search_name,))

        data = cursor.fetchall()

        if data:

            latest = data[0]

            status = latest[6]

            if status == "Confirmed":

                st.success(f"""
✅ Hello {latest[1]}

Your appointment is CONFIRMED.

📅 Date: {latest[4]}
⏰ Time: {latest[5]}

Please arrive on time at Taj Parlor ✂️
""")

            else:

                st.warning(f"""
⏳ Hello {latest[1]}

Your appointment is still pending approval.
Please wait for confirmation.
""")

        else:
            st.error("No booking found.")

# =========================================================
# ADMIN PANEL
# =========================================================
with tab2:

    st.markdown("<div class='box'>", unsafe_allow_html=True)

    st.subheader("🛠️ Taj Parlor Admin Panel")

    password = st.text_input(
        "Enter Admin Password",
        type="password"
    )

    if password == "taj123":

        st.success("Admin Login Successful")

        # FETCH BOOKINGS
        df = pd.read_sql_query(
            "SELECT * FROM bookings ORDER BY id DESC",
            conn
        )

        st.dataframe(df, use_container_width=True)

        st.markdown("---")

        st.subheader("Approve Appointment")

        booking_id = st.number_input(
            "Enter Booking ID",
            min_value=1,
            step=1
        )

        action = st.selectbox(
            "Select Action",
            ["Confirmed", "Rejected"]
        )

        if st.button("Update Booking Status"):

            cursor.execute("""
            UPDATE bookings
            SET status=?
            WHERE id=?
            """, (action, booking_id))

            conn.commit()

            st.success("✅ Booking Status Updated Successfully")

    else:
        st.info("Enter admin password to open admin panel.")

    st.markdown("</div>", unsafe_allow_html=True)

# ---------------- FOOTER ----------------
st.markdown("---")
st.caption("© 2026 TAJ PARLOR - Smart Booking System")