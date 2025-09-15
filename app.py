import streamlit as st
import pandas as pd
import datetime
from mailjet_rest import Client

# -------------------
# Mailjet Settings (from Streamlit Secrets)
# -------------------
API_KEY = st.secrets["API_KEY"]
API_SECRET = st.secrets["API_SECRET"]
FROM_EMAIL = st.secrets["FROM_EMAIL"]

# -------------------
# Helper Functions
# -------------------
def generate_slots():
    slots = []
    morning = [datetime.time(h, 0) for h in range(9, 13)]
    afternoon = [datetime.time(h, 0) for h in range(14, 17)]
    return morning + afternoon

DOCTOR_AVAILABILITY = {
    "Dr. A. Singh (General)": generate_slots(),
    "Dr. P. Verma (Pediatrics)": generate_slots(),
    "Dr. R. Iyer (ENT)": generate_slots(),
    "Dr. S. Gupta (Gynecology)": generate_slots(),
}

DOCTOR_INFO = {
    "Dr. A. Singh (General)": {"specialty": "General Medicine", "img": "https://cdn-icons-png.flaticon.com/512/387/387561.png"},
    "Dr. P. Verma (Pediatrics)": {"specialty": "Pediatrics", "img": "https://cdn-icons-png.flaticon.com/512/387/387561.png"},
    "Dr. R. Iyer (ENT)": {"specialty": "Ear, Nose & Throat", "img": "https://cdn-icons-png.flaticon.com/512/387/387561.png"},
    "Dr. S. Gupta (Gynecology)": {"specialty": "Gynecology", "img": "https://cdn-icons-png.flaticon.com/512/387/387561.png"},
}

def send_email(recipient, name, doctor, date, time, urgency):
    try:
        mailjet = Client(auth=(API_KEY, API_SECRET), version='v3.1')
        data = {
            'Messages': [
                {
                    "From": {"Email": FROM_EMAIL, "Name": "Smart Clinic"},
                    "To": [{"Email": recipient, "Name": name}],
                    "Subject": "Smart Clinic - Appointment Confirmation",
                    "HTMLPart": f"""
                        <h2 style='color:#0066cc;'>Appointment Confirmation</h2>
                        <p>Hello {name},</p>
                        <p>Your appointment has been confirmed:</p>
                        <ul>
                            <li><b>Doctor:</b> {doctor}</li>
                            <li><b>Date:</b> {date}</li>
                            <li><b>Time:</b> {time}</li>
                            <li><b>Urgency Level:</b> {urgency}</li>
                        </ul>
                        <p style='color:#0066cc;'>Thank you,<br>Smart Clinic</p>
                    """
                }
            ]
        }
        result = mailjet.send.create(data=data)
        return result.status_code == 200
    except Exception as e:
        st.error(f"⚠️ Email could not be sent: {e}")
        return False

# -------------------
# Streamlit Config & Theme
# -------------------
st.set_page_config(page_title="Smart Clinic - AI Appointment System", layout="wide")

st.markdown(
    """
    <style>
    body { background-color: #f4faff; font-family: 'Segoe UI', sans-serif; }
    h1, h2, h3 { color: #004080; }
    .hero {
        background: linear-gradient(135deg, #0066cc, #0099ff);
        padding: 50px;
        border-radius: 15px;
        text-align: center;
        color: white;
        margin-bottom: 30px;
    }
    .card {
        background-color: white;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0px 4px 12px rgba(0,0,0,0.1);
        margin-bottom: 20px;
    }
    .doctor-card {
        text-align: center;
        padding: 15px;
    }
    .doctor-img {
        width: 100px;
        border-radius: 50%;
        margin-bottom: 10px;
    }
    .stButton>button {
        background-color: #0066cc;
        color: white;
        border-radius: 10px;
        padding: 10px 20px;
        font-weight: bold;
        border: none;
    }
    </style>
    """, unsafe_allow_html=True
)

# -------------------
# Session State
# -------------------
if "appointments" not in st.session_state:
    st.session_state["appointments"] = []

# -------------------
# Navigation
# -------------------
menu = st.sidebar.radio("Navigation", ["Home", "Doctors", "Booking", "Admin Dashboard"])

# -------------------
# Pages
# -------------------
if menu == "Home":
    st.markdown("<div class='hero'><h1>🏥 Smart Clinic</h1><h3>Your AI-powered appointment system</h3><p>Book smarter, wait less, and get the right care at the right time.</p></div>", unsafe_allow_html=True)
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("💡 Why Smart Clinic?")
    st.write("""
        - ⏱️ Reduce waiting times  
        - 🤖 AI triage to assess urgency  
        - 📅 Book only available slots  
        - 📧 Instant email confirmations  
        - 📊 Admin dashboard for staff  
    """)
    st.markdown("</div>", unsafe_allow_html=True)

elif menu == "Doctors":
    st.header("👨‍⚕️ Meet Our Doctors")
    cols = st.columns(2)
    for idx, (doc, info) in enumerate(DOCTOR_INFO.items()):
        with cols[idx % 2]:
            st.markdown("<div class='card doctor-card'>", unsafe_allow_html=True)
            st.image(info["img"], caption=doc, width=120)
            st.write(f"**Specialty:** {info['specialty']}")
            st.write("🕘 Available: 9AM – 1PM, 2PM – 5PM")
            st.markdown("</div>", unsafe_allow_html=True)

elif menu == "Booking":
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.header("📝 Book an Appointment")
    with st.form("booking_form", clear_on_submit=True):
        name = st.text_input("Full Name")
        email = st.text_input("Email Address")
        age = st.number_input("Age", min_value=0, max_value=120, step=1)
        symptoms = st.text_area("Describe your symptoms")
        fever = st.number_input("Fever (°C)", min_value=35.0, max_value=42.0, step=0.1)
        pain = st.slider("Pain Scale (0 = None, 10 = Severe)", 0, 10, 0)
        breathlessness = st.checkbox("Breathlessness?")
        chronic = st.checkbox("Chronic conditions?")
        doctor = st.selectbox("Choose Doctor", list(DOCTOR_AVAILABILITY.keys()))
        date = st.date_input("Preferred Date")

        booked_slots = [
            appt["Time"] for appt in st.session_state["appointments"]
            if appt["Doctor"] == doctor and appt["Date"] == str(date)
        ]

        available_slots = [
            slot.strftime("%H:%M") for slot in DOCTOR_AVAILABILITY[doctor]
            if slot.strftime("%H:%M") not in booked_slots
        ]

        if available_slots:
            time = st.selectbox("Choose Time Slot", available_slots)
        else:
            st.warning("⚠️ No free slots for this doctor on the selected date.")
            time = None

        submitted = st.form_submit_button("✅ Confirm Booking")
        if submitted and time:
            points = 0
            if fever >= 38.5: points += 2
            elif fever >= 37.5: points += 1
            if pain >= 7: points += 2
            elif pain >= 4: points += 1
            if breathlessness: points += 2
            if chronic: points += 1

            urgency = "Low"
            if points >= 5: urgency = "High"
            elif points >= 3: urgency = "Moderate"

            st.session_state["appointments"].append({
                "Name": name, "Email": email, "Age": age,
                "Doctor": doctor, "Date": str(date), "Time": time,
                "Symptoms": symptoms, "Urgency": urgency
            })

            st.success(f"✅ Appointment confirmed for {name} with {doctor} at {time} on {date}. Urgency: {urgency}")
            if email:
                if send_email(email, name, doctor, date, time, urgency):
                    st.info(f"📧 Confirmation email sent to {email}")

    st.markdown("</div>", unsafe_allow_html=True)

elif menu == "Admin Dashboard":
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.header("📊 Admin Dashboard - All Appointments")
    if st.session_state["appointments"]:
        df = pd.DataFrame(st.session_state["appointments"])
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No appointments yet.")
    st.markdown("</div>", unsafe_allow_html=True)
