import streamlit as st
import pandas as pd
from datetime import datetime

# Page Configuration
st.set_page_config(layout="wide", page_title="Medical POS System")

# Initialize Session State (Mock Database)
if 'stock' not in st.session_state:
    st.session_state.stock = pd.DataFrame({
        'Batch': ['B101', 'B102', 'B103', 'B104'],
        'Medicine': ['Paracetamol', 'Amoxicillin', 'Azithromycin', 'Insulin'],
        'Qty': [100, 50, 30, 20],
        'Expiry Date': ['2028-05-01', '2027-08-15', '2027-12-01', '2026-10-10'],
        'Purchase Price': [5.0, 30.0, 80.0, 200.0],
        'MRP': [10.0, 50.0, 120.0, 300.0],
        'Supplier': ['Zenith Pharma', 'Apex Drugs', 'Zenith Pharma', 'BioTech Labs'],
        'Total Amount': [500.0, 1500.0, 2400.0, 4000.0],
        'Schedule_H': ['No', 'Yes', 'Yes', 'Yes']
    })

if 'bills' not in st.session_state:
    st.session_state.bills = []

if 'purchase_invoices' not in st.session_state:
    st.session_state.purchase_invoices = [
        {
            'Date': str(datetime.now().date()),
            'Type': 'Purchase',
            'Doc No': 'P001',
            'Name': 'Zenith Pharma',
            'Medicine': 'Paracetamol',
            'Batch': 'B101',
            'Qty': 100,
            'Price': 5.0,
            'Total Amount': 500.0,
            'Schedule_H': 'No'
        }
    ]

if 'confirm_print' not in st.session_state:
    st.session_state.confirm_print = False

# Top Main Menu
menu = st.radio(
    "Main Menu",
    [
        "New Bill",
        "Purchase Entry",
        "Inventory",
        "Schedule H Register",
        "Inspection Register",
        "Monthly Reminders"
    ],
    horizontal=True
)
st.markdown("---")

# --- 1. NEW BILL ---
if menu == "New Bill":
    st.header("Billing System")
    col1, col2 = st.columns(2)
    with col1:
        phone = st.text_input("Phone Number")
        name = st.text_input("Customer Name")
    with col2:
        existing_bill_nos = [b['Bill No'] for b in st.session_state.bills]
        default_bill_no = max(existing_bill_nos) if existing_bill_nos else 1
        bill_no = st.number_input("Bill Number", min_value=1, value=default_bill_no, step=1)
        date = st.date_input("Date", datetime.now())

    st.subheader("Add Items")
    c1, c2, c3 = st.columns([3, 1, 1])
    with c1:
        item = st.selectbox("Select Medicine", st.session_state.stock['Medicine'].tolist())
    with c2:
        qty = st.number_input("Quantity", min_value=1, value=1, step=1)
    with c3:
        st.write("")
        
