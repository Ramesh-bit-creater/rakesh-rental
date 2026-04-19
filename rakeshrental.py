import streamlit as st
import pandas as pd
from datetime import datetime
import urllib.parse
import base64

# --- CONFIG & STYLING ---
st.set_page_config(page_title="Rakesh Rental Pro V4", layout="wide")

# --- DATABASE SETUP ---
DB_FILE = "rentals_v4.csv"
INV_FILE = "inventory_v4.csv"

def load_data(file, cols):
    try: return pd.read_csv(file)
    except: return pd.DataFrame(columns=cols)

# --- APP LOGIC ---
st.title("🏗️ Rakesh Equipment Multi-Vendor System")

# Inventory Load
inv_cols = ["Item", "Rate", "Deposit"]
inv_df = load_data(INV_FILE, inv_cols)
if inv_df.empty:
    inv_df = pd.DataFrame([
        {"Item": "Concrete Mixer", "Rate": 1500, "Deposit": 5000},
        {"Item": "Vibrator Machine", "Rate": 500, "Deposit": 2000}
    ])

# --- SIDEBAR: CUSTOMER INTERFACE ---
st.sidebar.header("📝 Grahak Booking (Customer)")
c_name = st.sidebar.text_input("Aapka Naam")
c_phone = st.sidebar.text_input("Mobile Number")
selected_item = st.sidebar.selectbox("Equipment Chunein", inv_df["Item"].tolist())
days = st.sidebar.number_input("Kitne Din?", min_value=1, value=1)

# Bill Calculation
item_data = inv_df[inv_df["Item"] == selected_item].iloc[0]
total_rent = item_data["Rate"] * days
grand_total = total_rent + item_data["Deposit"]

st.sidebar.info(f"Kiraya: ₹{total_rent} | Deposit: ₹{item_data['Deposit']}")
st.sidebar.subheader(f"Kul Rashi: ₹{grand_total}")

# QR Code & WhatsApp Notification
def send_booking():
    order_id = f"R-{datetime.now().strftime('%d%M%S')}"
    msg = f"Nayi Booking!\nID: {order_id}\nNaam: {c_name}\nItem: {selected_item}\nDays: {days}\nTotal: ₹{grand_total}"
    wa_url = f"https://wa.me/917991878942?text={urllib.parse.quote(msg)}"
    
    # Save to DB
    new_b = pd.DataFrame([[order_id, c_name, c_phone, selected_item, days, grand_total, datetime.now().date()]], 
                         columns=["ID", "Name", "Phone", "Item", "Days", "Total", "Date"])
    b_df = load_data(DB_FILE, ["ID", "Name", "Phone", "Item", "Days", "Total", "Date"])
    pd.concat([b_df, new_b]).to_csv(DB_FILE, index=False)
    
    return order_id, wa_url

if st.sidebar.button("Confirm Booking & Pay"):
    if c_name and c_phone:
        oid, w_url = send_booking()
        st.sidebar.success(f"Booking ID: {oid}")
        st.sidebar.markdown(f"[📲 WhatsApp Owner ko Bhejein]({w_url})")
        # Receipt Download (Simple Text Receipt)
        receipt_text = f"RAKESH RENTAL RECEIPT\nID: {oid}\nCustomer: {c_name}\nItem: {selected_item}\nTotal Paid: ₹{grand_total}\nDate: {datetime.now()}"
        b64 = base64.b64encode(receipt_text.encode()).decode()
        st.sidebar.markdown(f'<a href="data:file/txt;base64,{b64}" download="Receipt_{oid}.txt">📄 Download Rasid</a>', unsafe_allow_html=True)
    else: st.sidebar.error("Details bharein!")

# --- MAIN PAGE: CUSTOMER VIEW (QR) ---
st.subheader("🤳 Scan to Pay (Rakesh Dubey)")
# Yahan aapke GPay QR ka image tag (Dummy link replaced by your intent)
st.image("https://api.qrserver.com/v1/create-qr-code/?size=250x250&data=upi://pay?pa=rakeshdubey25798@okhdfcbank&pn=RAKESH%20DUBEY&cu=INR", caption="Scan with GPay/PhonePe")

# --- OWNER PANEL (LOCK SYSTEM) ---
st.divider()
with st.expander("🔑 Owner/Admin Panel (Password Protected)"):
    password = st.text_input("Admin Password", type="password")
    if password == "admin123":
        st.success("Welcome, Rakesh!")
        
        # 1. Vendor/Inventory Management
        st.subheader("📦 Inventory & Rate Edit")
        edited_inv = st.data_editor(inv_df, num_rows="dynamic")
        if st.button("Save Changes"):
            edited_inv.to_csv(INV_FILE, index=False)
            st.rerun()

        # 2. View All Bookings
        st.subheader("📑 Booking Records")
        all_b = load_data(DB_FILE, ["ID", "Name", "Phone", "Item", "Days", "Total", "Date"])
        st.dataframe(all_b, use_container_width=True)
    elif password != "":
        st.error("Galat Password!")

st.caption("Rental System v4.0 | Rakesh Dubey Enterprise")