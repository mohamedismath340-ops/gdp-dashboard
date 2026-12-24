import streamlit as st
import pandas as pd
from datetime import datetime

# Pageconfig
st.set_page_config(layout="wide", page_title="Medical POS")

# Mock Database
if 'stock' not in st.session_state:
    st.session_state.stock = pd.DataFrame({
        'Medicine': ['Paracetamol', 'Amoxicillin', 'Azithromycin', 'Insulin'],
        'Qty': [100, 50, 30, 20],
        'Price': [10, 50, 120, 300],
        'Schedule_H': [False, True, True, True]
    })
if 'bills' not in st.session_state:
    st.session_state.bills = []

# Sidebar Navigation
menu = st.sidebar.title("Menu")
menu = st.sidebar.radio("Go to", ["New Bill", "Purchase Entry", "Inventory", "Schedule H Register", "Settings"])

# --- NEW BILL ---
if menu == "New Bill":
    st.header("Billing System")
    col1, col2 = st.columns(2)
    with col1:
        phone = st.text_input("Phone Number")
        name = st.text_input("Customer Name")
    with col2:
        bill_no = st.number_input("Bill Number", min_value=1, value=101)
        date = st.date_input("Date", datetime.now())

    # Add items
    st.subheader("Add Items")
    item = st.selectbox("Select Medicine", st.session_state.stock['Medicine'].tolist())
    qty = st.number_input("Quantity", min_value=1, value=1)
    
    if st.button("Add to Bill"):
        # Stock deduction logic
        idx = st.session_state.stock[st.session_state.stock['Medicine'] == item].index[0]
        if st.session_state.stock.loc[idx, 'Qty'] >= qty:
            st.session_state.stock.loc[idx, 'Qty'] -= qty
            price = st.session_state.stock.loc[idx, 'Price']
            st.session_state.bills.append({
                'Bill No': bill_no, 'Phone': phone, 'Name': name,
                'Medicine': item, 'Qty': qty, 'Total': qty * price
            })
            st.success("Added to bill")
        else:
            st.error("Insufficient stock")

    # Payment
    st.subheader("Complete Bill")
    payment_mode = st.radio("Select Payment Method", ["Cash", "UPI", "Credit"], horizontal=True)
    if st.button("Complete Bill"):
        st.success(f"Bill #{bill_no} completed via {payment_mode}. WhatsApp reminder queued if applicable.")

# --- PURCHASE ENTRY (Excel) ---
elif menu == "Purchase Entry":
    st.header("Excel Purchase Upload")
    uploaded_file = st.file_uploader("Upload Purchase Excel", type=['xlsx'])
    if uploaded_file:
        df_new = pd.read_excel(uploaded_file)
        if st.button("Update Stock"):
            st.session_state.stock = pd.concat([st.session_state.stock, df_new], ignore_index=True)
            st.success("Stock updated from Excel")

# --- INVENTORY ---
elif menu == "Inventory":
    st.header("Current Stock")
    st.dataframe(st.session_state.stock)

# --- SCHEDULE H REGISTER ---
elif menu == "Schedule H Register":
    st.headers("Schedule H (Rx) Register")
    sch_h_stock = st.session_state.stock[st.session_state.stock['Schedule_H'] == True]
    st.dataframe(sch_h_stock)

# --- F1-F12 SHORTCUT PLACEHOLDERS ---
st.sidebar.markdown("---")
st.sidebar.subheader("Keyboard Shortcuts")
cols1, cols2 = st.sidebar.columns(2)
with cols1:
    st.button("F1: New Bill")
    st.button("F2: Pay")
    st.button("F3: Print")
with cols2:
    st.button("F4: Search")
    st.button("F5: Refresh")
    
