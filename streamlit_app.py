import streamlit as st
import pandas as pd
from datetime import datetime

# Page Configuration
st.set_page_config(layout="wide", page_title="Medical POS & Marg Style ERP")

# --- INITIALIZE SESSION STATE ---
if 'stock' not in st.session_state:
    st.session_state.stock = pd.DataFrame({
        'Drug Name': ['PARACETAMOL', 'AMOXICILLIN', 'AZITHROMYCIN', 'INSULIN'],
        'Batch': ['B2026', 'B102', 'B103', 'B104'],
        'Expiry': ['01-28', '08-27', '12-27', '10-26'],
        'Qty': [100, 50, 30, 20],
        'Sales Rate': [30.00, 50.00, 120.00, 300.00],
        'P.Rate': [16.80, 30.00, 80.00, 200.00],
        'Rack': ['1', '2', '1', '3'],
        'H1': ['N', 'Y', 'Y', 'Y']
    })

if 'bills' not in st.session_state:
    st.session_state.bills = []

if 'purchase_invoices' not in st.session_state:
    st.session_state.purchase_invoices = []

if 'purchase_items_all' not in st.session_state:
    st.session_state.purchase_items_all = []

if 'purchase_cart' not in st.session_state:
    st.session_state.purchase_cart = []

if 'confirm_print' not in st.session_state:
    st.session_state.confirm_print = False

# --- TOP DASHBOARD METRICS BAR (Like Image Header) ---
today_str = str(datetime.now().date())

today_purchase_val = sum(inv['Total Value'] for inv in st.session_state.purchase_invoices if inv['Purchase Date'] == today_str)
today_bills = [b for b in st.session_state.bills if b['Date'] == today_str]
today_sales_val = sum(b['Total'] for b in today_bills)
cash_sales = sum(b['Total'] for b in today_bills if b.get('Payment') == 'Cash')
credit_sales = sum(b['Total'] for b in today_bills if b.get('Payment') == 'Credit')
upi_sales = sum(b['Total'] for b in today_bills if b.get('Payment') == 'UPI')

m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Today Purchase", f"₹{today_purchase_val:.2f}")
m2.metric("Today Sales", f"₹{today_sales_val:.2f}")
m3.metric("Cash Sales", f"₹{cash_sales:.2f}")
m4.metric("Credit Sales", f"₹{credit_sales:.2f}")
m5.metric("UPI Amount", f"₹{upi_sales:.2f}")

st.markdown("---")

# --- TOP MAIN MENU ---
menu = st.radio(
    "Navigation",
    ["POS / New Sale", "Purchase", "Products Master", "Stock Inventory", "H1 Register", "Daily Register"],
    horizontal=True,
    label_visibility="collapsed"
)
st.markdown("---")

# ==========================================
# 1. POS / NEW SALE (BILLING)
# ==========================================
if menu == "POS / New Sale":
    st.header("Billing System")
    col1, col2 = st.columns(2)
    with col1:
        phone = st.text_input("Phone Number")
        name = st.text_input("Customer Name")
    with col2:
        existing_bill_nos = set(b['Bill No'] for b in st.session_state.bills)
        default_bill = len(existing_bill_nos) + 1
        bill_no = st.number_input("Bill Number", min_value=1, value=default_bill)
        date = st.date_input("Date", datetime.now())

    st.subheader("Add Items")
    c1, c2, c3 = st.columns([3, 1, 1])
    with c1:
        item = st.selectbox("Select Medicine", st.session_state.stock['Drug Name'].tolist())
    with c2:
        qty = st.number_input("Quantity", min_value=1, value=1)
    with c3:
        st.write("")
        st.write("")
        add_btn = st.button("Add to Bill", use_container_width=True)

    if add_btn:
        idx = st.session_state.stock[st.session_state.stock['Drug Name'] == item].index[0]
        if st.session_state.stock.loc[idx, 'Qty'] >= qty:
            st.session_state.stock.loc[idx, 'Qty'] -= qty
            price = st.session_state.stock.loc[idx, 'Sales Rate']
            batch = st.session_state.stock.loc[idx, 'Batch']
            h1_val = st.session_state.stock.loc[idx, 'H1']
            
            st.session_state.bills.append({
                'Date': str(date), 'Bill No': bill_no, 'Phone': phone, 'Name': name,
                'Medicine': item, 'Batch': batch, 'Qty': qty, 'Unit Price': price,
                'Total': qty * price, 'H1': h1_val, 'Payment': 'Pending'
            })
            st.success(f"{item} ({qty}) added to bill")
        else:
            st.error("Insufficient stock")

    if st.session_state.bills:
        bill_df = pd.DataFrame(st.session_state.bills)
        current_bill = bill_df[bill_df['Bill No'] == bill_no]
        if not current_bill.empty:
            st.subheader("Current Bill Items")
            st.dataframe(current_bill[['Medicine', 'Batch', 'Qty', 'Unit Price', 'Total', 'H1']], use_container_width=True)
            total_amt = current_bill['Total'].sum()
            st.metric("Total Bill Amount", f"₹ {total_amt:.2f}")

    st.subheader("Complete Bill")
    payment_mode = st.radio("Select Payment Method", ["Cash", "UPI", "Credit"], horizontal=True)
    
    if st.button("Complete Bill"):
        for b in st.session_state.bills:
            if b['Bill No'] == bill_no:
                b['Payment'] = payment_mode
        st.session_state.confirm_print = True

    if st.session_state.confirm_print:
        st.info(f"Bill #{bill_no} processed via {payment_mode}.")
        print_choice = st.radio("Do you want to print the bill?", ["Yes", "No"], horizontal=True)
        if st.button("Proceed"):
            if print_choice == "Yes":
                st.success("🖨️ Bill completed and sent to printer!")
            else:
                st.success("✅ Bill completed without printing.")
            st.session_state.confirm_print = False
            st.rerun()

# ==========================================
# 2. MARG STYLE PURCHASE ENTRY & MANAGEMENT
# ==========================================
elif menu == "Purchase":
    st.subheader("📥 Marg Style Purchase Entry & Invoice Management")
    
    # --- TOP SECTION: INVOICE SEARCH & HISTORY ---
    with st.container(border=True):
        f1, f2, f3, f4, f5, f6, f7 = st.columns([1.2, 1.2, 1.5, 1, 1, 1.2, 1])
        with f1:
            from_date = st.date_input("From:", datetime.now())
        with f2:
            to_date = st.date_input("To:", datetime.now())
        with f3:
            search_inv = st.text_input("Invoice No", placeholder="Search INV...")
        with f4:
            st.write("")
            st.write("")
            search_btn = st.button("🔍 Search", use_container_width=True)
        with f5:
            st.write("")
            st.write("")
            all_btn = st.button("📋 All Invoices", use_container_width=True)
        with f6:
            st.write("")
            st.write("")
            import_toggle = st.checkbox("📥 Import Excel")
        with f7:
            st.write("")
            st.write("")
            del_inv_no = st.text_input("Del Inv No", label_visibility="collapsed", placeholder="Inv to Del")
            if st.button("🗑️ Delete", use_container_width=True):
                st.session_state.purchase_invoices = [i for i in st.session_state.purchase_invoices if i['Invoice No'] != del_inv_no]
                st.rerun()

        if import_toggle:
            uploaded_file = st.file_uploader("Upload Purchase Excel (.xlsx)", type=['xlsx'])
            if uploaded_file:
                df_xl = pd.read_excel(uploaded_file)
                st.dataframe(df_xl, use_container_width=True)
                if st.button("Confirm Excel Import"):
                    st.session_state.stock = pd.concat([st.session_state.stock, df_xl], ignore_index=True)
                    st.success("Stock updated from Excel!")

        st.caption("Purchase Invoices History")
        if st.session_state.purchase_invoices:
            df_inv = pd.DataFrame(st.session_state.purchase_invoices)
            if search_btn and search_inv:
                df_inv = df_inv[df_inv['Invoice No'].str.contains(search_inv, case=False, na=False)]
            elif not all_btn:
                df_inv = df_inv[(df_inv['Purchase Date'] >= str(from_date)) & (df_inv['Purchase Date'] <= str(to_date))]
            
            st.dataframe(df_inv, use_container_width=True, hide_index=True)
            
            # View Details of a specific Invoice
            if not df_inv.empty:
                sel_inv = st.selectbox("View Items for Invoice:", ["Select Invoice..."] + df_inv['Invoice No'].tolist())
                if sel_inv != "Select Invoice...":
                    items_for_inv = [x for x in st.session_state.purchase_items_all if x['Invoice No'] == sel_inv]
                    if items_for_inv:
                        st.dataframe(pd.DataFrame(items_for_inv), use_container_width=True, hide_index=True)
        else:
            st.info("No purchase invoices recorded yet.")

    # --- BOTTOM SECTION: MULTI-ITEM PURCHASE ENTRY ---
    with st.container(border=True):
        st.caption("Marg Style Multi-Item Purchase Entry")
        
        h1, h2, h3, h4 = st.columns([2, 1.5, 1.5, 1.5])
        with h1:
            wholesaler = st.selectbox("Wholesaler Name:", ["A.R.C AGENCIES", "ZENITH PHARMA", "APEX DRUGS", "SRI MURUGAN MEDICALS"])
        with h2:
            inv_default = f"INV-{datetime.now().year}-{len(st.session_state.purchase_invoices)+1:03d}"
            invoice_no = st.text_input("Invoice No:", value=inv_default)
        with h3:
            inv_date = st.date_input("Date:", datetime.now(), key="p_inv_date")
        with h4:
            manual_total = st.number_input("Invoice Total (₹ - Manual):", min_value=0.0, value=0.0, step=10.0)

        # Row Inputs for Adding Item to Cart
        i1, i2, i3, i4, i5, i6, i7, i8, i9 = st.columns([2, 1.2, 1, 0.8, 1, 1, 0.7, 0.8, 1.2])
        with i1:
            drug_name = st.text_input("Drug Name", placeholder="PARACETAMOL").upper()
        with i2:
            batch_no = st.text_input("Batch", placeholder="B2026").upper()
        with i3:
            expiry_str = st.text_input("Expiry (01-28)", placeholder="01-28")
        with i4:
            p_qty = st.number_input("Qty", min_value=1, value=10, key="p_qty")
        with i5:
            sales_rate = st.number_input("Sales Rate", min_value=0.0, value=30.00, step=1.0)
        with i6:
            p_rate = st.number_input("P.Rate", min_value=0.0, value=16.80, step=1.0)
        with i7:
            rack_no = st.text_input("Rack", value="1")
        with i8:
            h1_flag = st.selectbox("H1", ["N", "Y"])
        with i9:
            st.write("")
            st.write("")
            if st.button("➕ Add to Cart", type="primary", use_container_width=True):
                if drug_name and batch_no:
                    st.session_state.purchase_cart.append({
                        'S.No': len(st.session_state.purchase_cart) + 1,
                        'Drug Name': drug_name,
                        'Batch': batch_no,
                        'Expiry': expiry_str,
                        'Qty': p_qty,
                        'Sales Rate': sales_rate,
                        'P.Rate': p_rate,
                        'Rack': rack_no,
                        'H1': h1_flag,
                        'Line Total': round(p_qty * p_rate, 2)
                    })
                    st.rerun()
                else:
                    st.warning("Enter Drug Name and Batch!")

        # Cart Table Display
        if st.session_state.purchase_cart:
            cart_df = pd.DataFrame(st.session_state.purchase_cart)
            st.dataframe(cart_df, use_container_width=True, hide_index=True)
            
            calc_total = cart_df['Line Total'].sum()
            c_left, c_right = st.columns([3, 1])
            with c_left:
                if st.button("Clear Cart"):
                    st.session_state.purchase_cart = []
                    st.rerun()
            with c_right:
                st.write(f"**Calculated Cart Value:** ₹{calc_total:.2f}")

            # Save Entire Invoice Button
            if st.button("💾 Save Entire Invoice & Update Stock [F10]", type="primary", use_container_width=True):
                final_inv_val = manual_total if manual_total > 0 else calc_total
                purchase_id = f"PUR-{len(st.session_state.purchase_invoices)+1:04d}"
                
                # 1. Save Invoice Summary
                st.session_state.purchase_invoices.append({
                    'Purchase ID': purchase_id,
                    'Invoice No': invoice_no,
                    'Purchase Date':
                    
