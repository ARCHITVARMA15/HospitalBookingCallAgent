#step5:Streamlit dashboard (Just for testing)

import streamlit as st 
import datetime as dt 
import requests 
import pandas as pd

st.title("Dubai Hospital Appointment Booking Portal")
base_url = st.text_input("Backend URL", "http://127.0.0.1:4444").rstrip("/")

tab_schedule, tab_cancel, tab_list = st.tabs(["Schedule", "Cancel", "List"])

with tab_schedule:
    st.header("Schedule Appointment")
    patient_name = st.text_input("Patient name", key="schedule_name")
    reason = st.text_input("Reason", key="schedule_reason")
    start_date = st.date_input("Date", value=dt.date.today() + dt.timedelta(days=1), key="schedule_date")
    start_time = st.time_input("Time", value=dt.time(9, 0), key="schedule_time")

    if st.button("Schedule", key="schedule_btn"):
        start_dt = dt.datetime.combine(start_date, start_time)
        payload = {
            "patient_name": patient_name,
            "reason": reason,
            "start_time": start_dt.isoformat()
        }
        try:
            response = requests.post(f"{base_url}/schedule_appointment/", json=payload)
            if response.status_code == 200:
                st.success("Appointment scheduled!")
                st.dataframe(pd.DataFrame([response.json()]), use_container_width=True, hide_index=True)
            else:
                st.error(f"Error {response.status_code}: {response.text}")
        except requests.exceptions.ConnectionError:
            st.error("Could not connect to backend. Make sure the server is running.")

with tab_cancel:
    st.header("Cancel Appointment")
    cancel_name = st.text_input("Patient name", key="cancel_name")
    cancel_date = st.date_input("Date", value=dt.date.today(), key="cancel_date")

    if st.button("Cancel", key="cancel_btn"):
        payload = {
            "patient_name": cancel_name,
            "date": cancel_date.isoformat()
        }
        try:
            response = requests.post(f"{base_url}/cancel_appointment/", json=payload)
            if response.status_code == 200:
                st.success("Appointment canceled!")
                st.json(response.json())
            else:
                st.error(f"Error {response.status_code}: {response.text}")
        except requests.exceptions.ConnectionError:
            st.error("Could not connect to backend. Make sure the server is running.")

with tab_list:
    st.header("List Appointments")
    list_date = st.date_input("Date", value=dt.date.today(), key="list_date")

    if st.button("List", key="list_btn"):
        payload = {
            "date": list_date.isoformat()
        }
        try:
            response = requests.post(f"{base_url}/list_appointments/", json=payload)
            if response.status_code == 200:
                appointments = response.json()
                if appointments:
                    st.write("Booked appointments:")
                    st.dataframe(pd.DataFrame(appointments), use_container_width=True, hide_index=True)
                else:
                    st.info("No appointments found for this date.")
            else:
                st.error(f"Error {response.status_code}: {response.text}")
        except requests.exceptions.ConnectionError:
            st.error("Could not connect to backend. Make sure the server is running.")




