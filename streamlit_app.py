import streamlit as st
import pandas as pd
from datetime import datetime
import json

# Page Configuration
st.set_page_config(layout='wide', page_title='Medical POS System')

# Initialize Session State
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'menu' not in st.session_state:
    st.session_state.menu = 'New Bill'
if 'bill_counter' not in st.session_state:
    st.session_state.bill_counter = 1
if 'wanted_list' not in st.session_state:
    st.session_state.wanted_list = []
if 'customer_map' not in st.session_state:
    st.session_state.customer_map = {} # Phone -> Name
if 'doctor_map' not in st.session_state:
    st.session_state.doctor_map = {} # Phone -> Doctor Name

# Reset flag
if 'reset_form' not in st.session_state:
    st.session_state.reset_form = False

if st.session_state.reset_form:
    st.session_state.cust_phone = ""
    st.session_state.cust_name = ""
    st.session_state.doc_name = ""
    st.session_state.reset_form = False

if 'cust_phone' not in st.session_state:
    st.session_state.cust_phone = ""
if 'cust_name' not in st.session_state:
    st.session_state.cust_name = ""
if 'doc_name' not in st.session_state:
    st.session_state.doc_name = ""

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
        'Supplier': ['Zenith', 'Apex', 'Zenith', 'BioTech'],
        'Total Amount': [500.0, 1500.0, 2400.0, 4000.0],
        'Schedule_H': ['No', 'Yes', 'Yes', 'Yes'],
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
            'Schedule_H': 'No',
        }
    ]

if 'confirm_print' not in st.session_state:
    st.session_state.confirm_print = False

def update_customer_info():
    phone = st.session_state.cust_phone
    if phone in st.session_state.customer_map:
        st.session_state.cust_name = st.session_state.customer_map[phone]
    if phone in st.session_state.doctor_map:
        st.session_state.doc_name = st.session_state.doctor_map[phone]

# --- LOGIN SCREEN ---
if not st.session_state.logged_in:
    st.header('🔐 Medical POS System - Login')
    username = st.text_input('Username')
    password = st.text_input('Password', type='password')

    if st.button('Login'):
        if username == 'admin' and password == '1234':
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error('தவறான username அல்லது password!')

# --- MAIN APP (After Login) ---
else:
    # Logout button at the top right
    if st.sidebar.button('Logout'):
        st.session_state.logged_in = False
        st.rerun()

    menu_options = [
        'New Bill', 'Purchase Entry', 'Inventory',
        'Schedule H Register', 'Inspection Register',
        'Monthly Reminders', 'Expiry Alert', 'Wanted List', 'Backup & Data'
    ]

    menu = st.radio(
        'Main Menu', menu_options,
        index=menu_options.index(st.session_state.menu),
        horizontal=True,
    )
    st.session_state.menu = menu
    st.markdown('---')

    if st.session_state.wanted_list:
        st.warning('⚠️ Alert: Low stock items in Wanted List.')

    # --- 1. NEW BILL ---
    if menu == 'New Bill':
        st.header('Billing System')
        col1, col2 = st.columns(2)
        
        with col1:
            phone_input = st.text_input(
                'Customer Phone Number', 
                key='cust_phone', 
                on_change=update_customer_info
            )
            name_input = st.text_input('Customer Name', key='cust_name')
            doc_input = st.text_input('Doctor Name', key='doc_name')
            
        with col2:
            st.info(f'Current Bill Number: **{st.session_state.bill_counter}**')
            bill_no = st.session_state.bill_counter
            date = st.date_input('Date', datetime.now())

        if phone_input and name_input:
            st.session_state.customer_map[phone_input] = name_input
        if phone_input and doc_input:
            st.session_state.doctor_map[phone_input] = doc_input

        if phone_input:
            st.subheader(f'📋 Purchase History for Phone: {phone_input}')
            df_bills = pd.DataFrame(st.session_state.bills)
            if not df_bills.empty and 'Phone' in df_bills.columns:
                cust_history = df_bills[df_bills['Phone'] == phone_input]
                if not cust_history.empty:
                    st.dataframe(
                        cust_history[['Date', 'Medicine', 'Qty', 'Unit Price', 'Total']],
                        use_container_width=True,
                    )
                else:
                    st.write('No previous records found.')

        st.subheader('Add Items')
        c1, c2, c3 = st.columns([3, 1, 1])
        with c1:
            med_list = st.session_state.stock['Medicine'].tolist()
            item = st.selectbox('Select Medicine', med_list)
        with c2:
            qty = st.number_input('Quantity', min_value=1, value=1, step=1)
        with c3:
            st.write('')
            st.write('')
            add_btn = st.button('Add to Bill')

        if add_btn:
            stock_df = st.session_state.stock
            idx = stock_df[stock_df['Medicine'] == item].index[0]
            current_stock = stock_df.loc[idx, 'Qty']

            if current_stock >= qty:
                st.session_state.stock.loc[idx, 'Qty'] -= qty
                new_stock = st.session_state.stock.loc[idx, 'Qty']
                price = float(stock_df.loc[idx, 'MRP'])
                batch = str(stock_df.loc[idx, 'Batch'])
                supplier = str(stock_df.loc[idx, 'Supplier'])

                st.session_state.bills.append({
                    'Date': str(date),
                    'Bill No': bill_no,
                    'Phone': phone_input,
                    'Name': name_input,
                    'Doctor': doc_input,
                    'Medicine': item,
                    'Batch': batch,
                    'Qty': int(qty),
                    'Unit Price': price,
                    'Total': qty * price,
                })

                if new_stock <= 5:
                    if item not in [w['Medicine'] for w in st.session_state.wanted_list]:
                        st.session_state.wanted_list.append(
                            {'Medicine': item, 'Supplier': supplier, 'Current Qty': new_stock}
                        )

                st.success(f'{item} ({qty}) added to bill!')
            else:
                st.error(f'Insufficient stock! Available: {current_stock}')

        if st.session_state.bills:
            bill_df = pd.DataFrame(st.session_state.bills)
            current_bill = bill_df[bill_df['Bill No'] == bill_no]
            if not current_bill.empty:
                st.subheader('Current Bill Items')
                st.dataframe(current_bill, use_container_width=True)
                total_amt = current_bill['Total'].sum()
                st.metric('Total Bill Amount', f'₹ {total_amt:,.2f}')

        st.subheader('Complete Bill')
        payment_mode = st.radio('Select Payment Method', ['Cash', 'UPI', 'Credit'], horizontal=True)

        if st.button('Complete Bill'):
            if st.session_state.bills and any(b['Bill No'] == bill_no for b in st.session_state.bills):
                st.session_state.confirm_print = True
            else:
                st.warning('Please add items to the bill first.')

        if st.session_state.confirm_print:
            st.info(f'Bill #{bill_no} ready to complete via {payment_mode}.')
            print_choice = st.radio('Do you want to print the bill?', ['Yes', 'No'], index=0, horizontal=True)

            if st.button('Proceed & Finish'):
                if print_choice == 'Yes':
                    st.write('🖨️ Printing Bill...')
                    st.success(f'Bill #{bill_no} completed & sent to printer!')
                else:
                    st.success(f'Bill #{bill_no} completed without printing.')

                st.session_state.bill_counter += 1
                st.session_state.confirm_print = False
                st.session_state.reset_form = True
                st.rerun()

    # --- 2. PURCHASE ENTRY ---
    elif menu == 'Purchase Entry':
        st.header('Purchase Entry')
        tab1, tab2 = st.tabs(['Manual Entry', 'CSV / Excel Upload'])

        with tab1:
            st.subheader('Manual Purchase Form')
            with st.form('manual_purchase_form', clear_on_submit=True):
                col_a, col_b = st.columns(2)
                with col_a:
                    batch = st.text_input('Batch Number')
                    medicine = st.text_input('Medicine Name')
                    p_qty = st.number_input('Quantity', min_value=1, value=10)
                    expiry = st.date_input('Expiry Date')
                    supplier = st.text_input('Supplier Name')
                    types = ['Tablet', 'Capsule', 'Syrup', 'Injection', 'Ointment']
                    p_type = st.selectbox('Type', types)
                with col_b:
                    p_price = st.number_input('Purchase Price (Per Unit)', min_value=0.0, value=10.0)
                    mrp = st.number_input('MRP (Per Unit)', min_value=0.0, value=15.0)
                    s_price = st.number_input('Sales Price (Per Unit)', min_value=0.0, value=15.0)
                    total_amt = p_qty * p_price
                    st.info(f'Total Amount: ₹ {total_amt:,.2f}')

                submit_manual = st.form_submit_button('Add to Stock')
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
                            'Schedule_H': ['No'],
                        })
                        st.session_state.stock = pd.concat([st.session_state.stock, new_row], ignore_index=True)
                        st.session_state.wanted_list = [w for w in st.session_state.wanted_list if w['Medicine'] != medicine]
                        doc_no = f'P{len(st.session_state.purchase_invoices)+1:03d}'
                        st.session_state.purchase_invoices.append({
                            'Date': str(datetime.now().date()), 'Type': 'Purchase', 'Doc No': doc_no,
                            'Name': supplier, 'Medicine': medicine, 'Batch': batch,
                            'Qty': int(p_qty), 'Price': float(p_price), 'Total Amount': float(total_amt), 'Schedule_H': 'No',
                        })
                        st.success(f'{medicine} added to inventory!')
                    else:
                        st.warning('Please enter Medicine Name.')

        with tab2:
            st.subheader('Bulk Purchase Upload')
            sample_df = pd.DataFrame({
                'Medicine': ['Test Med A', 'Test Med B'],
                'Batch': ['B999', 'B888'],
                'Expiry Date': ['2029-01-01', '2028-12-31'],
                'Qty': [50, 100],
                'Purchase Price': [20.0, 50.0],
                'MRP': [40.0, 100.0],
                'Sales Price': [35.0, 90.0],
                'Type': ['Tablet', 'Capsule'],
            })
            csv_data = sample_df.to_csv(index=False).encode('utf-8')
            st.download_button('📥 Download Sample Template (CSV)', data=csv_data, file_name='sample_purchase_upload.csv', mime='text/csv')

            st.markdown('---')
            uploaded_file = st.file_uploader('Upload Purchase CSV or Excel', type=['csv', 'xlsx'])
            if uploaded_file is not None:
                if uploaded_file.name.endswith('.csv'):
                    df_new = pd.read_csv(uploaded_file)
                else:
                    df_new = pd.read_excel(uploaded_file)
                st.write('Preview of Uploaded Data:')
                st.dataframe(df_new, use_container_width=True)

                if st.button('Update Stock from File'):
                    req_cols = ['Medicine', 'Batch', 'Expiry Date', 'Qty', 'Purchase Price', 'MRP', 'Sales Price', 'Type']
                    if all(col in df_new.columns for col in req_cols):
                        df_new['Total Amount'] = df_new['Qty'] * df_new['Purchase Price']
                        df_new['Schedule_H'] = 'No'
                        st.session_state.stock = pd.concat([st.session_state.stock, df_new], ignore_index=True)
                        restocked = df_new['Medicine'].tolist()
                        st.session_state.wanted_list = [w for w in st.session_state.wanted_list if w['Medicine'] not in restocked]
                        st.success('Stock updated successfully!')
                    else:
                        st.error(f'Missing columns. Required: {", ".join(req_cols)}')

        st.markdown('---')
        if st.session_state.purchase_invoices:
            df_inv = pd.DataFrame(st.session_state.purchase_invoices)
            today_str = str(datetime.now().date())
            today_inv = df_inv[df_inv['Date'] == today_str]
            t_val = today_inv['Total Amount'].sum() if not today_inv.empty else 0.0
        else:
            t_val = 0.0
        st.metric("Today's Total Purchase Value", f'₹ {t_val:,.2f}')

    # --- 3. INVENTORY ---
    elif menu == 'Inventory':
        st.header('Current Stock Inventory')
        st.dataframe(st.session_state.stock, use_container_width=True)

    # --- 4. SCHEDULE H REGISTER ---
    elif menu == 'Schedule H Register':
        st.header('Schedule H (Rx) Register')
        df_s = st.session_state.stock
        sch_h_stock = df_s[df_s['Schedule_H'] == 'Yes']
        st.dataframe(sch_h_stock, use_container_width=True)

    # --- 5. INSPECTION REGISTER ---
    elif menu == 'Inspection Register':
        st.header('Inspection Register (Sales & Purchases)')
        filter_date = st.date_input('Select Date', datetime.now())

        st.subheader('📋 Sales Records')
        if st.session_state.bills:
            df_sales = pd.DataFrame(st.session_state.bills)
            df_s_filt = df_sales[df_sales['Date'] == str(filter_date)]
            if not df_s_filt.empty:
                st.dataframe(df_s_filt, use_container_width=True)
                s_sum = df_s_filt['Total'].sum()
                st.metric('Total Sales (Selected Date)', f'₹ {s_sum:,.2f}')
            else:
                st.info('No sales for this date.')
        else:
            st.info('No sales recorded yet.')

        st.subheader('📦 Purchase Records')
        if st.session_state.purchase_invoices:
            df_pur = pd.DataFrame(st.session_state.purchase_invoices)
            df_p_filt = df_pur[df_pur['Date'] == str(filter_date)]
            if not df_p_filt.empty:
                st.dataframe(df_p_filt, use_container_width=True)
                p_sum = df_p_filt['Total Amount'].sum()
                st.metric('Total Purchases (Selected Date)', f'₹ {p_sum:,.2f}')
            else:
                st.info('No purchases for this date.')
        else:
            st.info('No purchases recorded yet.')

    # --- 6. MONTHLY REMINDERS ---
    elif menu == 'Monthly Reminders':
        st.header('Monthly Tablet WhatsApp Reminders')
        st.info('Recurring customers (Sugar/BP tablets) list will appear here.')

    # --- 7. EXPIRY ALERT ---
    elif menu == 'Expiry Alert':
        st.header('Expiry Tracking & Alerts')
        df_temp = st.session_state.stock.copy()
        if not df_temp.empty and 'Expiry Date' in df_temp.columns:
            df_temp['Expiry Date'] = pd.to_datetime(df_temp['Expiry Date'])
            today = pd.to_datetime(datetime.now().date())
            limit_date = today + pd.Timedelta(days=90)

            df_temp['Months Remaining'] = (
                (df_temp['Expiry Date'].dt.year - today.year) * 12
                + df_temp['Expiry Date'].dt.month
                - today.month
            )

            expired_mask = df_temp['Expiry Date'] < today
            soon_mask = (df_temp['Expiry Date'] >= today) & (df_temp['Expiry Date'] <= limit_date)

            st.subheader('❗ Expired Medicines')
            if expired_mask.any():
                st.dataframe(df_temp[expired_mask], use_container_width=True)
            else:
                st.success('No expired medicines found!')

            st.subheader('⚠️ Expiring Soon (Within 3 Months)')
            if soon_mask.any():
                st.dataframe(df_temp[soon_mask], use_container_width=True)
            else:
                st.info('No medicines expiring soon.')

    # --- 8. WANTED LIST ---
    elif menu == 'Wanted List':
        st.header('🛒 Stock Wanted List (Reorder List)')
        if st.session_state.wanted_list:
            w_df = pd.DataFrame(st.session_state.wanted_list)
            st.dataframe(w_df, use_container_width=True)
            if st.button('Clear Wanted List'):
                st.session_state.wanted_list = []
                st.rerun()
        else:
            st.success('All stock levels are optimal! No reorders needed.')

    # --- 9. BACKUP & DATA ---
    elif menu == 'Backup & Data':
        st.header('Backup & Restore Data')
        st.info('Download your current data as JSON backups.')

        stock_json = st.session_state.stock.to_json(orient='records')
        st.download_button(
            label='📥 Download Stock Backup (JSON)',
            data=stock_json,
            file_name=f'stock_backup_{datetime.now().date()}.json',
            mime='application/json',
        )

        bills_json = json.dumps(st.session_state.bills, indent=2)
        st.download_button(
            label='📥 Download Sales Backup (JSON)',
            data=bills_json,
            file_name=f'bills_backup_{datetime.now().date()}.json',
            mime='application/json',
        )

    # --- BOTTOM F1-F12 SHORTCUT BUTTONS ---
    st.markdown('---')
    st.caption('Quick Action Buttons (F1 - F12)')
    f_cols = st.columns(6)

    with f_cols[0]:
        if st.button('F1: New Bill', use_container_width=True):
            st.session_state.menu = 'New Bill'
            st.rerun()
    with f_cols[1]:
        if st.button('F2: Purchase', use_container_width=True):
            st.session_state.menu = 'Purchase Entry'
            st.rerun()
    with f_cols[2]:
        if st.button('F3: Print', use_container_width=True):
            st.info('🖨️ Print triggered!')
    with f_cols[3]:
        if st.button('F4: Search', use_container_width=True):
            st.session_state.menu = 'Inventory'
            st.rerun()
    with f_cols[4]:
        if st.button('F5: Refresh', use_container_width=True):
            st.rerun()
    with f_cols[5]:
        if st.button('F6: Expiry', use_container_width=True):
            st.session_state.menu = 'Expiry Alert'
            
