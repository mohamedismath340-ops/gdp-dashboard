import streamlit as st
import pandas as pd
from datetime import datetime
import json

# Page Configuration
st.set_page_config(layout="wide", page_title="Medical POS System")

# Initialize Session State
if 'menu' not in st.session_state:
    st.session_state.menu = "New Bill"

if 'stock' not in st.session_state:
    st.session_state.stock = pd.DataFrame({
        'Batch': ['B101', 'B102', 'B103', 'B104'],
        'Medicine': ['Paracetamol', 'Amoxicillin', 'Azithromycin', 'Insulin'],
        'Qty': [100, 50, 30, 20],
        'Expiry Date': ['2028-05-01', '2026-03-15', '2027-12-01', '2026-10-10'],
        'Purchase Price': [5.0, 30.0, 80.0, 200.0],
        'MRP': [10.0, 50.0, 120.0, 300.0],
        'Sales Price': [10.0, 50.0, 120.0, 300.0],
        'Type': ['Tablet', 'Capsule', 'Tablet', 'Injection'],
        'Supplier': ['Zenith Pharma', 'Apex Drugs', 'Zenith Pharma', 'BioTech Labs'],
        'Total Amount': [500.0, 1500.0, 2400.0, 4000.0],
        'Schedule_H': ['No', 'Yes', 'Yes', 'Yes']
    })

if 'bills' not in st.session_state:
    st.session_state.bills = []

if 'purchase_invoices' not in st.session_state:
    st.session_state.purchase_invoices = [{
        'Date': str(datetime.now().date()),
        'Type': 'Purchase',
        'Doc No': 'P001',
        'Name': 'Zenith Pharma',
        'Medicine': 'Paracetamol',
        'Batch': 'B101', 'Qty': 100, 'Price': 5.0,
        'Total Amount': 500.0, 'Schedule_H': 'No'
    }]

if 'confirm_print' not in st.session_state:
    st.session_state.confirm_print = False

# Menu options
menu_options = [
    "New Bill", "Purchase Entry", "Inventory",
    "Schedule H Register", "Inspection Register",
    "Monthly Reminders", "Expiry Alert", "Backup & Data"
]

menu = st.radio(
    "Main Menu", menu_options,
    index=menu_options.index(st.session_state.menu),
    horizontal=True
)
st.session_state.menu = menu
st.markdown("---")

# --- 1. NEW BILL ---
if menu == "New Bill":
    st.header("Billing System")
    col1, col2 = st.columns(2)
    with col1:
        phone = st.text_input("Phone Number")
        name = st.text_input("Customer Name")
    with col2:
        existing_bill_nos = [b['Bill No'] for b in st.session_state.bills if isinstance(b['Bill No'], int)]
        default_bill_no = max(existing_bill_nos) + 1 if existing_bill_nos else 1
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
        st.write("")
        add_btn = st.button("Add to Bill")

    if add_btn:
        idx = st.session_state.stock[st.session_state.stock['Medicine'] == item].index[0]
        if st.session_state.stock.loc[idx, 'Qty'] >= qty:
            st.session_state.stock.loc[idx, 'Qty'] -= qty
            price = float(st.session_state.stock.loc[idx, 'MRP'])
            batch = str(st.session_state.stock.loc[idx, 'Batch'])

            st.session_state.bills.append({
                'Date': str(date),
                'Bill No': int(bill_no),
                'Phone': phone,
                'Name': name,
                'Medicine': item,
                'Batch': batch,
                'Qty': int(qty),
                'Unit Price': price,
                'Total': qty * price
            })
            st.success(f"{item} ({qty}) added to bill!")
        else:
            st.error("Insufficient stock!")

    if st.session_state.bills:
        bill_df = pd.DataFrame(st.session_state.bills)
        current_bill = bill_df[bill_df['Bill No'] == int(bill_no)]
        if not current_bill.empty:
            st.subheader("Current Bill Items")
            st.dataframe(current_bill, use_container_width=True)
            total_amt = current_bill['Total'].sum()
            st.metric("Total Bill Amount", f"₹ {total_amt:,.2f}")

    st.subheader("Complete Bill")
    payment_mode = st.radio("Select Payment Method", ["Cash", "UPI", "Credit"], horizontal=True)

    if st.button("Complete Bill"):
        st.session_state.confirm_print = True

    if st.session_state.confirm_print:
        st.info(f"Bill #{bill_no} ready to complete via {payment_mode}.")
        print_choice = st.radio("Do you want to print the bill?", ["Yes", "No"], index=0, horizontal=True)

        if st.button("Proceed"):
            if print_choice == "Yes":
                st.write("🖨️ Printing Bill... (Printer Output Triggered)")
                st.success(f"Bill #{bill_no} completed and sent to printer!")
            else:
                st.success(f"Bill #{bill_no} completed without printing.")
            st.session_state.confirm_print = False

# --- 2. PURCHASE ENTRY ---
elif menu == "Purchase Entry":
    st.header("Purchase Entry")
    tab1, tab2 = st.tabs(["Manual Entry", "CSV / Excel Upload"])

    with tab1:
        st.subheader("Manual Purchase Form")
        with st.form("manual_purchase_form", clear_on_submit=True):
            col_a, col_b = st.columns(2)
            with col_a:
                batch = st.text_input("Batch Number")
                medicine = st.text_input("Medicine Name")
                p_qty = st.number_input("Quantity", min_value=1, value=10, step=1)
                expiry = st.date_input("Expiry Date")
                supplier = st.text_input("Supplier Name")
                p_type = st.selectbox("Type", ["Tablet", "Capsule", "Syrup", "Injection", "Ointment"])
            with col_b:
                p_price = st.number_input("Purchase Price (Per Unit)", min_value=0.0, value=10.0)
                mrp = st.number_input("MRP (Per Unit)", min_value=0.0, value=15.0)
                s_price = st.number_input("Sales Price (Per Unit)", min_value=0.0, value=15.0)
                total_amt = p_qty * p_price
                st.info(f"Auto-calculated Total Amount: ₹ {total_amt:,.2f}")

            submit_manual = st.form_submit_button("Add to Stock")
            if submit_manual:
                if medicine.strip():
                    new_row = pd.DataFrame({
                        'Batch': [batch],
                        'Medicine': [medicine],
                        'Qty': [int(p_qty)],
                        'Expiry Date': [str(expiry)],
                        'Purchase Price': [float(p_price)],
                        'MRP': [float(mrp)],
                        'Sales Price': [float(s_price)],
                        'Type': [p_type],
                        'Supplier': [supplier],
                        'Total Amount': [float(total_amt)],
                        'Schedule_H': ['No']
                    })
                    st.session_state.stock = pd.concat([st.session_state.stock, new_row], ignore_index=True)

                    st.session_state.purchase_invoices.append({
                        'Date': str(datetime.now().date()),
                        'Type': 'Purchase',
                        'Doc No': f"P{len(st.session_state.purchase_invoices)+1:03d}",
                        'Name': supplier,
                        'Medicine': medicine,
                        'Batch': batch,
                        'Qty': int(p_qty),
                        'Price': float(p_price),
                        'Total Amount': float(total_amt),
                        'Schedule_H': 'No'
                    })
                    st.success(f"{medicine} added to inventory!")
                else:
                    st.warning("Please enter Medicine Name.")

    with tab2:
        st.subheader("Bulk Purchase Upload")
        sample_df = pd.DataFrame({
            'Medicine': ['Test Med A', 'Test Med B'],
            'Batch': ['B999', 'B888'],
            'Expiry Date': ['2029-01-01', '2028-12-31'],
            'Qty': [50, 100],
            'Purchase Price': [20.0, 50.0],
            'MRP': [40.0, 100.0],
            'Sales Price': [35.0, 90.0],
            'Type': ['Tablet', 'Capsule']
        })
        csv_data = sample_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Sample Template (CSV)",
            data=csv_data,
            file_name="sample_purchase_upload.csv",
            mime="text/csv"
        )

        st.markdown("---")
        uploaded_file = st.file_uploader("Upload Purchase CSV or Excel", type=['csv', 'xlsx'])
        if uploaded_file is not None:
            if uploaded_file.name.endswith('.csv'):
                df_new = pd.read_csv(uploaded_file)
            else:
                df_new = pd.read_excel(uploaded_file)
            st.write("Preview of Uploaded Data:")
            st.dataframe(df_new, use_container_width=True)

            if st.button("Update Stock from File"):
                required_cols = ['Medicine', 'Batch', 'Expiry Date', 'Qty', 'Purchase Price', 'MRP', 'Sales Price', 'Type']
                if all(col in df_new.columns for col in required_cols):
                    df_new['Total Amount'] = df_new['Qty'] * df_new['Purchase Price']
                    df_new['Schedule_H'] = 'No'
                    st.session_state.stock = pd.concat([st.session_state.stock, df_new], ignore_index=True)
                    st.success("Stock updated successfully!")
                else:
                    st.error(f"Missing required columns. Ensure columns are: {', '.join(required_cols)}")

    st.markdown("---")
    if st.session_state.purchase_invoices:
        df_inv = pd.DataFrame(st.session_state.purchase_invoices)
        today_str = str(datetime.now().date())
        today_inv = df_inv[df_inv['Date'] == today_str]
        today_total = today_inv['Total Amount'].sum() if not today_inv.empty else 0.0
    else:
        today_total = 0.0
    st.metric("Today's Total Purchase Value", f"₹ {today_total:,.2f}")

# --- 3. INVENTORY ---
elif menu == "Inventory":
    st.header("Current Stock Inventory")
    st.dataframe(st.session_state.stock, use_container_width=True)

# --- 4. SCHEDULE H REGISTER ---
elif menu == "Schedule H Register":
    st.header("Schedule H (Rx) Register")
    sch_h_stock = st.session_state.stock[st.session_state.stock['Schedule_H'] == 'Yes']
    st.dataframe(sch_h_stock, use_container_width=True)

# --- 5. INSPECTION REGISTER ---
elif menu == "Inspection Register":
    st.header("Inspection Register (Sales & Purchases)")
    filter_date = st.date_input("Select Date", datetime.now())

    st.subheader("📋 Sales Records")
    if st.session_state.bills:
        df_sales = pd.DataFrame(st.session_state.bills)
        df_sales_filtered = df_sales[df_sales['Date'] == str(filter_date)]
        if not df_sales_filtered.empty:
            st.dataframe(df_sales_filtered, use_container_width=True)
            st.metric("Total Sales (Selected Date)", f"₹ {df_sales_filtered['Total'].sum():,.2f}")
        else:
            st.info("No sales for this date.")
    else:
        st.info("No sales recorded yet.")

    st.subheader("📦 Purchase Records")
    if st.session_state.purchase_invoices:
        df_purchases = pd.DataFrame(st.session_state.purchase_invoices)
        df_purchases_filtered = df_purchases[df_purchases['Date'] == str(filter_date)]
        if not df_purchases_filtered.empty:
            st.dataframe(df_purchases_filtered, use_container_width=True)
            st.metric("Total Purchases (Selected Date)", f"₹ {df_purchases_filtered['Total Amount'].sum():,.2f}")
        else:
            st.info("No purchases for this date.")
    else:
        st.info("No purchases recorded yet.")

# --- 6. MONTHLY REMINDERS ---
elif menu == "Monthly Reminders":
    st.header("Monthly Tablet WhatsApp Reminders")
    st.info("Recurring customers (Sugar/BP tablets) list will appear here.")

# --- 7. EXPIRY ALERT ---
elif menu == "Expiry Alert":
    st.header("Expiry Tracking & Alerts")
    df_temp = st.session_state.stock.copy()
    if not df_temp.empty and 'Expiry Date' in df_temp.columns:
        df_temp['Expiry Date'] = pd.to_datetime(df_temp['Expiry Date'])
        today = pd.to_datetime(datetime.now().date())

        expired_mask = df_temp['Expiry Date'] < today
        soon_mask = (df_temp['Expiry Date'] >= today) & (df_temp['
                                                         
