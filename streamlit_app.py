import streamlit as st
import pandas as pd
from datetime import datetime

# Page Configuration
st.set_page_config(layout="wide", page_title="Medical POS System")

# Initialize Session State (Mock Database)
if 'stock' not in st.session_state:
    st.session_state.stock = pd.DataFrame({
        'Medicine': ['Paracetamol', 'Amoxicillin', 'Azithromycin', 'Insulin'],
        'Qty': [100, 50, 30, 20],
        'Price': [10, 50, 120, 300],
        'Schedule_H': [False, True, True, True]
    })

if 'bills' not in st.session_state:
    st.session_state.bills = []

# Top Main Menu
menu = st.radio(
    "Main Menu",
    ["New Bill", "Purchase Entry", "Inventory", "Schedule H Register", "Monthly Reminders"],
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
        bill_no = st.number_input("Bill Number", min_value=1, value=101)
        date = st.date_input("Date", datetime.now())

    st.subheader("Add Items")
    c1, c2, c3 = st.columns([3, 1, 1])
    with c1:
        item = st.selectbox("Select Medicine", st.session_state.stock['Medicine'].tolist())
    with c2:
        qty = st.number_input("Quantity", min_value=1, value=1)
    with c3:
        st.write("")
        st.write("")
        add_btn = st.button("Add to Bill")

    if add_btn:
        idx = st.session_state.stock[st.session_state.stock['Medicine'] == item].index[0]
        if st.session_state.stock.loc[idx, 'Qty'] >= qty:
            st.session_state.stock.loc[idx, 'Qty'] -= qty
            price = st.session_state.stock.loc[idx, 'Price']
            st.session_state.bills.append({
                'Bill No': bill_no,
                'Phone': phone,
                'Name': name,
                'Medicine': item,
                'Qty': qty,
                'Total': qty * price
            })
            st.success(f"{item} ({qty}) added to bill")
        else:
            st.error("Insufficient stock")

    if st.session_state.bills:
        st.subheader("Current Bill Items")
        bill_df = pd.DataFrame(st.session_state.bills)
        current_bill = bill_df[bill_df['Bill No'] == bill_no]
        if not current_bill.empty:
            st.dataframe(current_bill, use_container_width=True)
            total_amt = current_bill['Total'].sum()
            st.metric("Total Amount", f"₹ {total_amt}")

    st.subheader("Complete Bill")
    payment_mode = st.radio(
        "Select Payment Method",
        ["Cash", "UPI", "Credit"],
        horizontal=True
    )
    if st.button("Complete Bill"):
        st.success(f"Bill #{bill_no} completed via {payment_mode}.")

# --- 2. PURCHASE ENTRY (Excel) ---
elif menu == "Purchase Entry":
    st.header("Excel Purchase Upload")
    uploaded_file = st.file_uploader("Upload Purchase Excel", type=['xlsx'])
    if uploaded_file:
        df_new = pd.read_excel(uploaded_file)
        st.dataframe(df_new, use_container_width=True)
        if st.button("Update Stock"):
            st.session_state.stock = pd.concat([st.session_state.stock, df_new], ignore_index=True)
            st.success("Stock updated from Excel")

# --- 3. INVENTORY ---
elif menu == "Inventory":
    st.header("Current Stock")
    st.dataframe(st.session_state.stock, use_container_width=True)

# --- 4. SCHEDULE H REGISTER ---
elif menu == "Schedule H Register":
    st.header("Schedule H (Rx) Register")
    sch_h_stock = st.session_state.stock[st.session_state.stock['Schedule_H'] == True]
    st.dataframe(sch_h_stock, use_container_width=True)

# --- 5. MONTHLY REMINDERS ---
elif menu == "Monthly Reminders":
    st.header("Monthly Tablet WhatsApp Reminders")
    st.info("Recurring customers (Sugar/BP tablets) list will appear here.")

# --- BOTTOM F1-F12 SHORTCUTS ---
st.markdown("---")
st.caption("Keyboard Shortcuts (F1 - F12)")
f_cols = st.columns(6)
shortcuts = [
    "F1: New Bill", "F2: Purchase", "F3: Print", "F4: Search", "F5: Refresh", "F6: Expiry",
    "F7: Sch H", "F8: Udhar", "F9: Report", "F10: Save", "F11: Backup", "F12: Exit"
]
for i, label in enumerate(shortcuts):
    with f_cols[i % 6]:
        st.button(label, use_container_width=True)
        
