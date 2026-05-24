import streamlit as st
import pandas as pd
from datetime import datetime
import os

st.set_page_config(page_title="PTcare AI", layout="wide")

# ---------------- AI RISK CLASSIFICATION FUNCTION ----------------

def classify_risk(condition, symptoms):
    condition = str(condition).lower()
    symptoms = str(symptoms).lower()

    high_risk_words = [
        "severe",
        "chest pain",
        "breathing difficulty",
        "shortness of breath",
        "unable to breathe",
        "bleeding",
        "severe bleeding",
        "vomiting",
        "high fever",
        "dizziness",
        "fainting",
        "unconscious",
        "seizure",
        "confusion",
        "very weak",
        "worse"
    ]

    medium_risk_words = [
        "same",
        "mild pain",
        "not improved",
        "weakness",
        "tired",
        "fever",
        "body pain",
        "headache"
    ]

    for word in high_risk_words:
        if word in condition or word in symptoms:
            return "High Risk"

    for word in medium_risk_words:
        if word in condition or word in symptoms:
            return "Medium Risk"

    if "worse" in condition:
        return "High Risk"
    elif "same" in condition:
        return "Medium Risk"
    else:
        return "Low Risk"


# ---------------- APP HEADER ----------------

st.title("PTcare AI")
st.subheader("AI-Powered Patient Follow-Up, Appointment and Doctor Communication System")

st.info(
    "PTcare AI is a patient follow-up support tool. It does not replace emergency medical care or direct doctor consultation."
)

menu = st.sidebar.selectbox(
    "Select Portal",
    [
        "Patient Chatbot",
        "Patient Messages",
        "Doctor Dashboard",
        "Doctor Messages",
        "Analytics Dashboard"
    ]
)

# ---------------- PATIENT CHATBOT ----------------

if menu == "Patient Chatbot":

    st.write("## Patient Chatbot")

    if st.button("Start New Patient Chat"):
        st.session_state.step = 0
        st.session_state.patient_data = {}
        st.session_state.appointment_data = {}
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "Namaste, I am PTcare AI. I will help record your follow-up and connect you with your doctor. What is your full name?"
            }
        ]
        st.rerun()

    if "step" not in st.session_state:
        st.session_state.step = 0

    if "patient_data" not in st.session_state:
        st.session_state.patient_data = {}

    if "appointment_data" not in st.session_state:
        st.session_state.appointment_data = {}

    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "Namaste, I am PTcare AI. I will help record your follow-up and connect you with your doctor. What is your full name?"
            }
        ]

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    user_input = st.chat_input("Type your reply here...")

    if user_input:

        st.session_state.messages.append(
            {"role": "user", "content": user_input}
        )

        if st.session_state.step == 0:
            patient_id = "PT" + datetime.now().strftime("%Y%m%d%H%M%S")
            st.session_state.patient_data["Patient ID"] = patient_id
            st.session_state.patient_data["Name"] = user_input

            bot_reply = f"Thank you, {user_input}. Your Patient ID is {patient_id}. What is your age?"
            st.session_state.step = 1

        elif st.session_state.step == 1:
            if not user_input.isdigit():
                bot_reply = "Please enter your age as a number. Example: 26"
            else:
                st.session_state.patient_data["Age"] = user_input
                bot_reply = "Did you take your medicines regularly? Please reply Yes or No."
                st.session_state.step = 2

        elif st.session_state.step == 2:
            st.session_state.patient_data["Medicine Taken"] = user_input
            bot_reply = "How do you feel after taking medicines? Reply Better, Same, or Worse."
            st.session_state.step = 3

        elif st.session_state.step == 3:
            st.session_state.patient_data["Current Condition"] = user_input
            bot_reply = "Do you have any new symptoms? Please describe in simple words."
            st.session_state.step = 4

        elif st.session_state.step == 4:
            st.session_state.patient_data["New Symptoms"] = user_input
            st.session_state.patient_data["Date"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            risk_level = classify_risk(
                st.session_state.patient_data["Current Condition"],
                st.session_state.patient_data["New Symptoms"]
            )

            st.session_state.patient_data["Risk Level"] = risk_level

            df_new = pd.DataFrame([st.session_state.patient_data])
            followup_file = "followups.csv"

            if os.path.exists(followup_file):
                df_existing = pd.read_csv(followup_file)
                df_final = pd.concat([df_existing, df_new], ignore_index=True)
            else:
                df_final = df_new

            df_final.to_csv(followup_file, index=False)

            if risk_level == "High Risk":
                bot_reply = (
                    "Your follow-up has been saved. AI Risk Level: High Risk. "
                    "Please contact your doctor immediately or visit the nearest hospital if symptoms are severe. "
                    "Do you want to book an appointment? Reply Yes or No."
                )

            elif risk_level == "Medium Risk":
                bot_reply = (
                    "Your follow-up has been saved. AI Risk Level: Medium Risk. "
                    "Please continue monitoring your symptoms. Do you want to book an appointment? Reply Yes or No."
                )

            else:
                bot_reply = (
                    "Your follow-up has been saved. AI Risk Level: Low Risk. "
                    "Good, your condition seems stable or improving. Do you want to book an appointment? Reply Yes or No."
                )

            st.session_state.step = 5

        elif st.session_state.step == 5:
            if user_input.lower() == "yes":
                bot_reply = "Which doctor do you want to book? Choose: Dr Hari PN, Dr Devan PH, Dr Randheer Kumar, Dr Kavyasree."
                st.session_state.step = 6
            else:
                bot_reply = "Okay. Thank you. Your follow-up is completed."
                st.session_state.step = 10

        elif st.session_state.step == 6:
            st.session_state.appointment_data["Patient ID"] = st.session_state.patient_data["Patient ID"]
            st.session_state.appointment_data["Patient Name"] = st.session_state.patient_data["Name"]
            st.session_state.appointment_data["Doctor"] = user_input
            bot_reply = "Enter appointment date in this format: YYYY-MM-DD"
            st.session_state.step = 7

        elif st.session_state.step == 7:
            st.session_state.appointment_data["Appointment Date"] = user_input
            bot_reply = "Choose appointment time: 10:00 AM, 11:00 AM, 12:00 PM, 2:00 PM, 3:00 PM, 4:00 PM"
            st.session_state.step = 8

        elif st.session_state.step == 8:
            st.session_state.appointment_data["Appointment Time"] = user_input
            st.session_state.appointment_data["Booking Date"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            appointment_df = pd.DataFrame([st.session_state.appointment_data])
            appointment_file = "appointments.csv"

            if os.path.exists(appointment_file):
                existing_appointments = pd.read_csv(appointment_file)
                appointment_final = pd.concat(
                    [existing_appointments, appointment_df],
                    ignore_index=True
                )
            else:
                appointment_final = appointment_df

            appointment_final.to_csv(appointment_file, index=False)

            bot_reply = "Your appointment has been booked successfully. Thank you for using PTcare AI."
            st.session_state.step = 10

        else:
            bot_reply = "This conversation is completed. Click 'Start New Patient Chat' to begin a new chat."

        st.session_state.messages.append(
            {"role": "assistant", "content": bot_reply}
        )

        st.rerun()

# ---------------- PATIENT MESSAGES ----------------

elif menu == "Patient Messages":

    st.write("## View Doctor Messages")

    patient_name = st.text_input("Enter your name to view doctor messages")

    if st.button("View Messages"):

        if os.path.exists("doctor_messages.csv"):
            messages_df = pd.read_csv("doctor_messages.csv")

            patient_messages = messages_df[
                messages_df["Patient Name"].str.lower() == patient_name.lower()
            ]

            if len(patient_messages) > 0:
                st.success("Doctor messages found.")
                st.dataframe(patient_messages, use_container_width=True)
            else:
                st.info("No messages found for this patient name.")
        else:
            st.info("No doctor messages have been sent yet.")

# ---------------- DOCTOR DASHBOARD ----------------

elif menu == "Doctor Dashboard":

    st.write("## Doctor Dashboard")

    st.write("### Patient Follow-Up Records")

    if os.path.exists("followups.csv"):
        followups_df = pd.read_csv("followups.csv")
        st.dataframe(followups_df, use_container_width=True)

        st.write("### Patients Needing Attention")

        if "Risk Level" in followups_df.columns:
            risky_patients = followups_df[
                followups_df["Risk Level"].isin(["High Risk", "Medium Risk"])
            ]

            if len(risky_patients) > 0:
                st.warning("These patients may need doctor attention.")
                st.dataframe(risky_patients, use_container_width=True)
            else:
                st.success("No high-risk or medium-risk patients found.")
        else:
            st.info("Risk Level column not found. Please add new follow-up records.")

    else:
        st.info("No follow-up records found yet.")

    st.write("### Appointment Records")

    if os.path.exists("appointments.csv"):
        appointments_df = pd.read_csv("appointments.csv")
        st.dataframe(appointments_df, use_container_width=True)
    else:
        st.info("No appointment records found yet.")

# ---------------- DOCTOR MESSAGES ----------------

elif menu == "Doctor Messages":

    st.write("## Doctor to Patient Messaging")

    if os.path.exists("followups.csv"):
        followups_df = pd.read_csv("followups.csv")

        patient_names = followups_df["Name"].dropna().unique()

        selected_patient = st.selectbox(
            "Select Patient",
            patient_names
        )

        doctor_name = st.selectbox(
            "Select Doctor",
            [
                "Dr Hari PN",
                "Dr Devan PH",
                "Dr Randheer Kumar",
                "Dr Kavyasree"
            ]
        )

        doctor_message = st.text_area(
            "Type message to patient"
        )

        if st.button("Send Message"):

            message_data = {
                "Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "Patient Name": selected_patient,
                "Doctor": doctor_name,
                "Message": doctor_message
            }

            message_df = pd.DataFrame([message_data])
            message_file = "doctor_messages.csv"

            if os.path.exists(message_file):
                existing_messages = pd.read_csv(message_file)
                final_messages = pd.concat(
                    [existing_messages, message_df],
                    ignore_index=True
                )
            else:
                final_messages = message_df

            final_messages.to_csv(message_file, index=False)

            st.success("Message sent and saved successfully.")

        st.write("### Previous Doctor Messages")

        if os.path.exists("doctor_messages.csv"):
            messages_df = pd.read_csv("doctor_messages.csv")
            st.dataframe(messages_df, use_container_width=True)
        else:
            st.info("No doctor messages sent yet.")

    else:
        st.info("No patient records found. Please complete at least one patient follow-up first.")

# ---------------- ANALYTICS DASHBOARD ----------------

elif menu == "Analytics Dashboard":

    st.write("## Analytics Dashboard")

    if os.path.exists("followups.csv"):
        followups_df = pd.read_csv("followups.csv")

        total_followups = len(followups_df)

        if "Risk Level" in followups_df.columns:
            high_risk_count = len(followups_df[followups_df["Risk Level"] == "High Risk"])
            medium_risk_count = len(followups_df[followups_df["Risk Level"] == "Medium Risk"])
            low_risk_count = len(followups_df[followups_df["Risk Level"] == "Low Risk"])
        else:
            high_risk_count = 0
            medium_risk_count = 0
            low_risk_count = 0

        if os.path.exists("appointments.csv"):
            appointments_df = pd.read_csv("appointments.csv")
            total_appointments = len(appointments_df)
        else:
            total_appointments = 0

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Follow-Ups", total_followups)
        col2.metric("Total Appointments", total_appointments)
        col3.metric("High Risk Patients", high_risk_count)
        col4.metric("Medium Risk Patients", medium_risk_count)

        st.write("### Risk Level Distribution")

        if "Risk Level" in followups_df.columns:
            risk_counts = followups_df["Risk Level"].value_counts()
            st.bar_chart(risk_counts)
        else:
            st.info("Risk Level data not available yet.")

        st.write("### Patient Condition Distribution")

        if "Current Condition" in followups_df.columns:
            condition_counts = followups_df["Current Condition"].value_counts()
            st.bar_chart(condition_counts)
        else:
            st.info("Condition data not available yet.")

        st.write("### Follow-Up Data Table")
        st.dataframe(followups_df, use_container_width=True)

    else:
        st.info("No follow-up records found yet. Please complete patient follow-ups first.")