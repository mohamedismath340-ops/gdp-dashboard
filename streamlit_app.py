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
        'Purchase Price': [5, 30, 80, 200],
        'MRP': [10, 50, 120, 300],
        'Supplier': ['Zenith Pharma', 'Apex Drugs', 'Zenith Pharma', 'BioTech Labs'],
        'Total Amount': [500, 1500, 2400, 4000],
        'Schedule_H': ['No', 'Yes', 'Yes', 'Yes']
    })

if 'bills' not in st.session_state:
    st.session_state.bills = []
if 'confirm_print' not in st.session_state:
    st.session_state.confirm_print = False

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
        bill_no = st.number_input("Bill Number", min_value=1, value=len(st.session_state.bills) // 5 + 1)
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
            st.session_state.stock.loc[idx, 'Qty'] -= qty # Auto-deduct stock
            price = st.session_state.stock.loc[idx, 'MRP']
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
            st.metric("Total Bill Amount", f"₹ {total_amt}")

    st.subheader("Complete Bill")
    payment_mode = st.radio(
        "Select Payment Method",
        ["Cash", "UPI", "Credit"],
        horizontal=True
    )
    
    if st.button("Complete Bill"):
        if payment_mode:
            st.session_state.confirm_print = True
        else:
            st.warning("Please select a payment method.")

    # Print Confirmation Prompt
    if st.session_state.confirm_print:
        st.info(f"Bill #{bill_no} processed via {payment_mode}.")
        print_choice = st.radio("Do you want to print the bill?", ["Yes", "No"], index=0)
        
        if st.button("Proceed"):
            if print_choice == "Yes":
                st.write("🖨️ Printing Bill... (Printer Output Triggered)")
                st.success("Bill completed and sent to printer!")
            else:
                st.success("Bill completed without printing.")
            
            st.session_state.confirm_print = False
            st.rerun()

# --- 2. PURCHASE ENTRY (Manual & Excel) ---
elif menu == "Purchase Entry":
    st.header("Purchase Entry")
    
    tab1, tab2 = st.tabs(["Manual Entry", "Excel Upload"])
    
    with tab1:
        st.subheader("Manual Purchase Form")
        with st.form("manual_purchase_form", clear_on_submit=True):
            col_a, col_b = st.columns(2)
            with col_a:
                batch = st.text_input("Batch Number")
                medicine = st.text_input("Medicine Name")
                p_qty = st.number_input("Quantity", min_value=1, value=10)
                expiry = st.date_input("Expiry Date")
                supplier = st.text_input("Supplier Name")
                
            with col_b:
                p_price = st.number_input("Purchase Price (Per Unit)", min_value=1.0, value=10.0)
                mrp = st.number_input("MRP (Per Unit)", min_value=1.0, value=15.0)
                total_amt = st.number_input("Total Purchase Amount", min_value=1.0, value=100.0)
                sch_h = st.radio("Schedule H Drug?", ["Yes", "No"], horizontal=True)
            
            submit_manual = st.form_submit_button("Add to Stock")
            if submit_manual and medicine:
                new_row = pd.DataFrame({
                    'Batch': [batch],
                    'Medicine': [medicine],
                    'Qty': [p_qty],
                    'Expiry Date': [str(expiry)],
                    'Purchase Price': [p_price],
                    'MRP': [mrp],
                    'Supplier': [supplier],
                    'Total Amount': [total_amt],
                    'Schedule_H': [sch_h]
                })
                st.session_state.stock = pd.concat([st.session_state.stock, new_row], ignore_index=True)
                st.success(f"{medicine} added to inventory!")

    with tab2:
        st.subheader("Excel Purchase Upload")
        uploaded_file = st.file_uploader("Upload Purchase Excel", type=['xlsx'])
        if uploaded_file:
            df_new = pd.read_excel(uploaded_file)
            st.dataframe(df_new, use_container_width=True)
            if st.button("Update Stock from Excel"):
                st.session_state.stock = pd.concat([st.session_state.stock, df_new], ignore_index=True)
                st.success("Stock updated from Excel")

    st.markdown("---")
    st.metric("Today's Total Purchase Value", f"₹ {st.session_state.stock['Total Amount'].sum():,.2f}")

# --- 3. INVENTORY ---
elif menu == "Inventory":
    st.header("Current Stock Inventory")
    st.dataframe(st.session_state.stock, use_container_width=True)

# --- 4. SCHEDULE H REGISTER ---
elif menu == "Schedule H Register":
    st.header("Schedule H (Rx) Register")
    sch_h_stock = st.session_state.stock[st.session_state.stock['Schedule_H'] == 'Yes']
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
        
